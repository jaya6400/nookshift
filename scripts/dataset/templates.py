"""Deterministic, offline wording templates for NookShift dataset examples."""

import copy
import re

HELD_OUT_TEMPLATE_IDS = {6, 7}

TEMPLATES = [
    "Room context: {room_context}\nRequest: {request}",
    "You are given this room description: {room_context}\nThe user wants: {request}",
    "Describe a suitable redesign plan for this room.\nRoom: {room_context}\nInstructions: {request}",
    "A user is planning changes to the following room:\n{room_context}\nTheir request is: {request}",
    "Use the room information below to understand the user's redesign request.\nRoom details: {room_context}\nDesired changes: {request}",
    "Plan the requested room changes using only the visible room context.\nContext: {room_context}\nUser request: {request}",
    "Please interpret the following interior-design request accurately.\nExisting room: {room_context}\nRequested outcome: {request}",
    "Create a structured plan for the user's requested changes.\nRoom description: {room_context}\nWhat the user asked for: {request}",
]


def clean_text(value):
    """Normalize accidental missing or repeated whitespace."""
    value = re.sub(r"[ \t]+", " ", value.strip())
    return value


def build_examples(scenarios, seed=42):
    """Return deterministic examples. Gold plans are copied, never generated."""
    examples = []

    for scenario in scenarios:
        required = {
            "scenario_id", "family", "room_context", "request", "gold_plan"
        }
        missing = required - set(scenario)
        if missing:
            raise ValueError(
                f"Scenario {scenario.get('scenario_id', '<unknown>')} "
                f"is missing fields: {sorted(missing)}"
            )

        room_context = clean_text(scenario["room_context"])
        request = clean_text(scenario["request"])

        for template_id, template in enumerate(TEMPLATES):
            user_content = template.format(
                room_context=room_context,
                request=request,
            )
            examples.append({
                "dataset_id": f"{scenario['scenario_id']}__template_{template_id}",
                "scenario_id": scenario["scenario_id"],
                "family": scenario["family"],
                "template_id": template_id,
                "user_content": user_content,
                "gold_plan": copy.deepcopy(scenario["gold_plan"]),
                "generated_with": "offline_template",
            })

    return examples
