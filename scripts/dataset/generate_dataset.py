"""Generate NookShift JSONL data from hand-designed scenarios."""

import argparse
import copy
import json
import os
import random
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from .scenarios import SCENARIOS
    from .templates import build_examples, HELD_OUT_TEMPLATE_IDS
except ImportError:
    from scenarios import SCENARIOS
    from templates import build_examples, HELD_OUT_TEMPLATE_IDS


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "nookshift"
CACHE_FILE = Path(__file__).resolve().parent / "cache" / "training_paraphrases.jsonl"
PROMPT_FILE = Path(__file__).resolve().parent / "prompts" / "paraphrase.txt"

# These are deliberately handwritten, test-only cases.
HARD_CASES = [
    {
        "case_id": "hard_separate_wall_recolors",
        "room_context": (
            "A bedroom with a visible left wall painted blue and a visible "
            "right wall painted grey. The bed and wardrobe are already in place."
        ),
        "request": (
            "Paint the left wall sage green and the right wall warm white. "
            "Keep the bed and wardrobe."
        ),
        "gold_plan": {
            "goal": "Give the bedroom a softer two-tone color scheme",
            "constraints": ["Keep the existing bed and wardrobe"],
            "operations": [
                {"action": "recolor", "target": "left wall", "value": "sage green"},
                {"action": "recolor", "target": "right wall", "value": "warm white"},
                {"action": "keep", "target": "bed"},
                {"action": "keep", "target": "wardrobe"},
            ],
        },
    },
    {
        "case_id": "hard_renter_preservation",
        "room_context": (
            "A rented living room with a sofa, bookshelf, floor lamp, "
            "and framed family photographs on the wall."
        ),
        "request": (
            "Make the room feel less crowded by moving the floor lamp beside "
            "the bookshelf. Keep the sofa, bookshelf, and family photographs. "
            "Do not drill holes or make structural changes."
        ),
        "gold_plan": {
            "goal": "Make the living room feel less crowded",
            "constraints": [
                "Renter-friendly changes only",
                "No drilling or structural changes",
                "Keep the sofa, bookshelf, and family photographs",
            ],
            "operations": [
                {"action": "reposition", "target": "floor lamp", "value": "beside the bookshelf"},
                {"action": "keep", "target": "sofa"},
                {"action": "keep", "target": "bookshelf"},
                {"action": "keep", "target": "framed family photographs"},
            ],
        },
    },
    {
        "case_id": "hard_multiple_action_types",
        "room_context": (
            "A home office with cardboard boxes beside the desk, a black desk, "
            "a wooden bookcase, and pale yellow walls."
        ),
        "request": (
            "Remove the cardboard boxes, recolor the walls light grey, "
            "and keep the desk and bookcase."
        ),
        "gold_plan": {
            "goal": "Create a cleaner, calmer home office",
            "constraints": ["Keep the existing desk and bookcase"],
            "operations": [
                {"action": "remove", "target": "cardboard boxes"},
                {"action": "recolor", "target": "walls", "value": "light grey"},
                {"action": "keep", "target": "desk"},
                {"action": "keep", "target": "bookcase"},
            ],
        },
    },
    {
        "case_id": "hard_swap_two_furniture_items",
        "room_context": (
            "A living room containing a two-seater sofa near the window "
            "and a three-seater sofa along the opposite wall."
        ),
        "request": "Swap the positions of the two-seater sofa and three-seater sofa.",
        "gold_plan": {
            "goal": "Change the living room seating arrangement",
            "constraints": ["Keep both existing sofas"],
            "operations": [
                {
                    "action": "swap",
                    "target": "two-seater sofa and three-seater sofa",
                    "value": "swap positions",
                }
            ],
        },
    },
    {
        "case_id": "hard_recolor_and_keep",
        "room_context": (
            "A living room with a dark wooden floor, a beige sofa, "
            "and a tall bookshelf."
        ),
        "request": (
            "Change the floor to a light oak appearance. Keep the beige sofa "
            "and tall bookshelf."
        ),
        "gold_plan": {
            "goal": "Make the living room floor look lighter",
            "constraints": ["Keep the existing sofa and bookshelf"],
            "operations": [
                {"action": "recolor", "target": "floor", "value": "light oak"},
                {"action": "keep", "target": "beige sofa"},
                {"action": "keep", "target": "tall bookshelf"},
            ],
        },
    },
]


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def make_row(dataset_id, scenario_id, family, template_id, user_content,
             gold_plan, split, generated_with):
    return {
        "dataset_id": dataset_id,
        "scenario_id": scenario_id,
        "family": family,
        "template_id": template_id,
        "split": split,
        "generated_with": generated_with,
        "messages": [
            {"role": "user", "content": user_content},
            {
                "role": "assistant",
                "content": json.dumps(
                    gold_plan, ensure_ascii=False, separators=(",", ":")
                ),
            },
        ],
    }


def choose_test_families(scenarios, seed):
    """Hold out whole scenario families, using a stable seeded selection."""
    families = sorted({scenario["family"] for scenario in scenarios})
    if len(families) < 2:
        raise ValueError("At least two distinct scenario families are required.")

    rng = random.Random(seed)
    rng.shuffle(families)
    target = max(1, round(len(families) * 0.2))
    target = min(target, len(families) - 1)
    return set(families[:target])


def load_cache():
    cache = {}
    if CACHE_FILE.exists():
        with CACHE_FILE.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    item = json.loads(line)
                    cache[item["dataset_id"]] = item
    return cache


def call_openrouter(user_content, model, api_key, prompt_template):
    prompt = prompt_template.format(user_content=user_content)
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://nookshift-jd.vercel.app/",
            "X-Title": "NookShift Dataset Paraphrasing",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))

    rewritten = result["choices"][0]["message"]["content"].strip()
    if not rewritten or len(rewritten) < 30:
        raise ValueError("OpenRouter returned an empty or suspiciously short paraphrase.")
    return rewritten


def paraphrase_training_rows(rows, model, api_key):
    cache = load_cache()
    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")
    now = datetime.now(timezone.utc).isoformat()
    changed = 0

    for row in rows:
        dataset_id = row["dataset_id"]
        cached = cache.get(dataset_id)

        if cached and cached.get("model") == model:
            rewritten = cached["user_content"]
        else:
            original = row["messages"][0]["content"]
            rewritten = call_openrouter(original, model, api_key, prompt_template)
            cache[dataset_id] = {
                "dataset_id": dataset_id,
                "model": model,
                "prompt_version": "nookshift-paraphrase-v1",
                "created_at": now,
                "user_content": rewritten,
            }
            changed += 1

        row["messages"][0]["content"] = rewritten
        row["generated_with"] = f"openrouter:{model}"

    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with CACHE_FILE.open("w", encoding="utf-8") as handle:
        for key in sorted(cache):
            handle.write(json.dumps(cache[key], ensure_ascii=False) + "\n")

    print(f"Paraphrased {changed} training rows; reused cached outputs where available.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--review-size", type=int, default=100)
    parser.add_argument(
        "--paraphrase",
        action="store_true",
        help="Paraphrase training inputs using OpenRouter. Disabled by default.",
    )
    args = parser.parse_args()

    examples = build_examples(SCENARIOS, seed=args.seed)
    test_families = choose_test_families(SCENARIOS, args.seed)

    train_rows = []
    test_rows = []

    for example in examples:
        family_held_out = example["family"] in test_families
        template_held_out = example["template_id"] in HELD_OUT_TEMPLATE_IDS

        common = (
            example["dataset_id"],
            example["scenario_id"],
            example["family"],
            example["template_id"],
            example["user_content"],
            example["gold_plan"],
        )

        if family_held_out or template_held_out:
            test_rows.append(make_row(*common, "test", "offline_template"))
        else:
            train_rows.append(make_row(*common, "train", "offline_template"))

    for case in HARD_CASES:
        test_rows.append(make_row(
            dataset_id=case["case_id"],
            scenario_id=case["case_id"],
            family="handwritten_hard_case",
            template_id="handwritten",
            user_content=(
                f"Room context: {case['room_context']}\n"
                f"Request: {case['request']}"
            ),
            gold_plan=case["gold_plan"],
            split="test",
            generated_with="handwritten",
        ))

    if args.paraphrase:
        api_key = os.environ.get("OPENROUTER_API_KEY")
        model = os.environ.get("OPENROUTER_MODEL")
        if not api_key or not model:
            raise SystemExit(
                "Set OPENROUTER_API_KEY and OPENROUTER_MODEL before using --paraphrase."
            )
        paraphrase_training_rows(train_rows, model, api_key)

    rng = random.Random(args.seed)
    rng.shuffle(train_rows)
    rng.shuffle(test_rows)

    review_rows = copy.deepcopy(train_rows[:max(0, args.review_size)])

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_jsonl(DATA_DIR / "train.jsonl", train_rows)
    write_jsonl(DATA_DIR / "test.jsonl", test_rows)
    write_jsonl(DATA_DIR / "review_sample.jsonl", review_rows)

    provenance = {
        "dataset": "NookShift room redesign planning",
        "format": "chat messages with JSON Plan assistant targets",
        "seed": args.seed,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "scenario_count": len(SCENARIOS),
        "scenario_families_held_out_for_test": sorted(test_families),
        "held_out_template_ids": sorted(HELD_OUT_TEMPLATE_IDS),
        "handwritten_hard_cases": [case["case_id"] for case in HARD_CASES],
        "train_rows": len(train_rows),
        "test_rows": len(test_rows),
        "review_sample_rows": len(review_rows),
        "paraphrasing_enabled": args.paraphrase,
        "paraphrase_model": os.environ.get("OPENROUTER_MODEL") if args.paraphrase else None,
        "paraphrase_cache": str(CACHE_FILE.relative_to(ROOT)),
        "paraphrase_prompt_version": "nookshift-paraphrase-v1" if args.paraphrase else None,
        "gold_plan_source": "programmatic scenario definitions and handwritten hard cases",
        "image_input": "none; Qwen receives text room context and request only",
    }
    (DATA_DIR / "provenance.json").write_text(
        json.dumps(provenance, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Generated {len(train_rows)} training rows.")
    print(f"Generated {len(test_rows)} test rows, including {len(HARD_CASES)} hard cases.")
    print(f"Generated {len(review_rows)} review rows.")
    print(f"Test-only scenario families: {sorted(test_families)}")


if __name__ == "__main__":
    main()
