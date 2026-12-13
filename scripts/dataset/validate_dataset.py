"""Validate generated NookShift train/test JSONL files."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "nookshift"
ALLOWED_ACTIONS = {"keep", "remove", "recolor", "reposition", "swap"}
REQUIRED_PLAN_FIELDS = {"goal", "constraints", "operations"}
REQUIRED_ROLES = ["user", "assistant"]
EXPECTED_HARD_CASES = {
    "hard_separate_wall_recolors",
    "hard_renter_preservation",
    "hard_multiple_action_types",
    "hard_swap_two_furniture_items",
    "hard_recolor_and_keep",
}


def load_jsonl(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                raise ValueError(f"{path.name}:{line_number}: blank JSONL line")
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"{path.name}:{line_number}: invalid JSON: {error}"
                ) from error
    return rows


def validate_plan(row):
    messages = row.get("messages")
    if not isinstance(messages, list) or len(messages) != 2:
        raise ValueError(f"{row.get('dataset_id')}: expected exactly two messages")

    roles = [message.get("role") for message in messages]
    if roles != REQUIRED_ROLES:
        raise ValueError(f"{row.get('dataset_id')}: invalid message roles {roles}")

    if not isinstance(messages[0].get("content"), str) or not messages[0]["content"].strip():
        raise ValueError(f"{row.get('dataset_id')}: empty user message")

    try:
        plan = json.loads(messages[1]["content"])
    except (TypeError, json.JSONDecodeError) as error:
        raise ValueError(f"{row.get('dataset_id')}: assistant target is not JSON") from error

    if not isinstance(plan, dict) or set(plan) != REQUIRED_PLAN_FIELDS:
        raise ValueError(
            f"{row.get('dataset_id')}: Plan must contain exactly "
            f"{sorted(REQUIRED_PLAN_FIELDS)}"
        )

    if not isinstance(plan["goal"], str) or not plan["goal"].strip():
        raise ValueError(f"{row.get('dataset_id')}: invalid goal")

    if not isinstance(plan["constraints"], list) or not all(
        isinstance(item, str) and item.strip() for item in plan["constraints"]
    ):
        raise ValueError(f"{row.get('dataset_id')}: constraints must be strings")

    if not isinstance(plan["operations"], list) or not plan["operations"]:
        raise ValueError(f"{row.get('dataset_id')}: operations must be a non-empty list")

    for index, operation in enumerate(plan["operations"]):
        if not isinstance(operation, dict):
            raise ValueError(f"{row.get('dataset_id')}: operation {index} is not an object")

        if set(operation) - {"action", "target", "value"}:
            raise ValueError(
                f"{row.get('dataset_id')}: operation {index} has unsupported fields"
            )

        if operation.get("action") not in ALLOWED_ACTIONS:
            raise ValueError(
                f"{row.get('dataset_id')}: unsupported action "
                f"{operation.get('action')!r}"
            )

        if not isinstance(operation.get("target"), str) or not operation["target"].strip():
            raise ValueError(f"{row.get('dataset_id')}: operation {index} has no target")

        if "value" in operation and (
            not isinstance(operation["value"], str) or not operation["value"].strip()
        ):
            raise ValueError(f"{row.get('dataset_id')}: operation {index} has invalid value")

    # Round-trip check: serialized target must parse and serialize consistently.
    canonical = json.dumps(plan, ensure_ascii=False, separators=(",", ":"))
    if json.loads(canonical) != plan:
        raise ValueError(f"{row.get('dataset_id')}: JSON round-trip failed")

    return plan


def validate_rows(rows, expected_split):
    ids = set()
    inputs = set()

    for row in rows:
        dataset_id = row.get("dataset_id")
        if not isinstance(dataset_id, str) or not dataset_id:
            raise ValueError("A row has no dataset_id")
        if dataset_id in ids:
            raise ValueError(f"Duplicate dataset_id: {dataset_id}")
        ids.add(dataset_id)

        if row.get("split") != expected_split:
            raise ValueError(
                f"{dataset_id}: expected split {expected_split!r}, "
                f"got {row.get('split')!r}"
            )

        user_content = row["messages"][0]["content"]
        if user_content in inputs:
            raise ValueError(f"Duplicate user input in {expected_split}: {dataset_id}")
        inputs.add(user_content)

        validate_plan(row)

    return ids, inputs


def main():
    train = load_jsonl(DATA_DIR / "train.jsonl")
    test = load_jsonl(DATA_DIR / "test.jsonl")
    review = load_jsonl(DATA_DIR / "review_sample.jsonl")

    train_ids, train_inputs = validate_rows(train, "train")
    test_ids, test_inputs = validate_rows(test, "test")
    review_ids, _ = validate_rows(review, "train")

    overlap = train_inputs & test_inputs
    if overlap:
        raise ValueError(f"Train/test user-input leakage: {len(overlap)} duplicate inputs")

    if not review_ids.issubset(train_ids):
        raise ValueError("Review sample contains rows not present in train.jsonl")

    test_case_ids = {
        row["dataset_id"] for row in test
        if row.get("generated_with") == "handwritten"
    }
    missing_hard_cases = EXPECTED_HARD_CASES - test_case_ids
    if missing_hard_cases:
        raise ValueError(f"Missing handwritten test cases: {sorted(missing_hard_cases)}")

    if any(row.get("generated_with") == "handwritten" for row in train):
        raise ValueError("A handwritten hard case has leaked into training data")

    if any(row.get("generated_with", "").startswith("openrouter:") for row in test):
        raise ValueError("OpenRouter paraphrasing must not be applied to test rows")

    provenance_path = DATA_DIR / "provenance.json"
    if not provenance_path.exists():
        raise FileNotFoundError("Missing provenance.json")
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))

    print("Dataset validation passed.")
    print(f"Train: {len(train)} rows")
    print(f"Test: {len(test)} rows")
    print(f"Handwritten hard cases: {len(test_case_ids)}")
    print(f"Review sample: {len(review)} rows")
    print(f"Train/test exact-input overlap: {len(overlap)}")
    print(f"Provenance: {provenance_path}")


if __name__ == "__main__":
    main()
