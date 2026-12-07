"""Hand-designed NookShift scenarios and their programmatic gold plans.

These are the source of truth for dataset labels.
Do not generate or modify gold plans with an LLM.
"""

SCENARIOS = [
    {
        "scenario_id": "living_room_clutter",
        "family": "living_room",
        "room_context": (
            "A small living room with a two-seater sofa, a coffee table, "
            "a bookshelf, a floor lamp, and clothes piled on an accent chair. "
            "The walls are light grey."
        ),
        "request": (
            "Make the room feel less cluttered. Remove the clothes pile "
            "from the chair and move the floor lamp beside the sofa. "
            "Keep the bookshelf."
        ),
        "gold_plan": {
            "goal": "Make the living room feel less cluttered",
            "constraints": ["Keep the existing bookshelf"],
            "operations": [
                {
                    "action": "remove",
                    "target": "clothes pile on accent chair",
                },
                {
                    "action": "reposition",
                    "target": "floor lamp",
                    "value": "beside the sofa",
                },
                {
                    "action": "keep",
                    "target": "bookshelf",
                },
            ],
        },
    },
    {
        "scenario_id": "bedroom_wall_recolor",
        "family": "bedroom",
        "room_context": (
            "A bedroom with a double bed, two bedside tables, "
            "a wardrobe, a desk, and pale blue walls."
        ),
        "request": (
            "Give the bedroom a warmer and calmer look. Repaint the walls "
            "warm beige, but keep all the existing furniture."
        ),
        "gold_plan": {
            "goal": "Make the bedroom warmer and calmer",
            "constraints": ["Keep all existing furniture"],
            "operations": [
                {
                    "action": "recolor",
                    "target": "walls",
                    "value": "warm beige",
                },
            ],
        },
    },
    {
        "scenario_id": "home_office_reposition",
        "family": "home_office",
        "room_context": (
            "A home office with a desk against the back wall, "
            "an office chair, a bookcase, a desk lamp, and a window "
            "on the left wall."
        ),
        "request": (
            "I want more natural light while working. Move the desk "
            "closer to the window and keep the bookcase where it is."
        ),
        "gold_plan": {
            "goal": "Make the home office brighter for working",
            "constraints": ["Keep the bookcase in its current position"],
            "operations": [
                {
                    "action": "reposition",
                    "target": "desk",
                    "value": "closer to the window",
                },
                {
                    "action": "keep",
                    "target": "bookcase",
                },
            ],
        },
    },
    {
        "scenario_id": "living_room_sofa_swap",
        "family": "living_room",
        "room_context": (
            "A living room with a two-seater sofa on the left side, "
            "a three-seater sofa on the right side, a coffee table "
            "between them, and a television opposite the sofas."
        ),
        "request": (
            "The seating arrangement feels awkward. Swap the positions "
            "of the two-seater and three-seater sofas. Leave the coffee "
            "table and television alone."
        ),
        "gold_plan": {
            "goal": "Improve the living room seating arrangement",
            "constraints": [
                "Keep the coffee table in its current position",
                "Keep the television in its current position",
            ],
            "operations": [
                {
                    "action": "swap",
                    "target": "two-seater sofa and three-seater sofa",
                    "value": "swap positions",
                },
            ],
        },
    },
    {
        "scenario_id": "kitchen_counter_clutter",
        "family": "kitchen",
        "room_context": (
            "A compact kitchen with upper cabinets, lower cabinets, "
            "a refrigerator, a sink, and a countertop covered with "
            "small appliances and loose containers."
        ),
        "request": (
            "Make the kitchen counter look cleaner. Remove the loose "
            "containers from the countertop, but keep the appliances "
            "and cabinets."
        ),
        "gold_plan": {
            "goal": "Make the kitchen countertop look cleaner",
            "constraints": [
                "Keep the small appliances",
                "Keep all cabinets",
            ],
            "operations": [
                {
                    "action": "remove",
                    "target": "loose containers on countertop",
                },
            ],
        },
    },
    {
        "scenario_id": "bedroom_multi_recolor",
        "family": "bedroom",
        "room_context": (
            "A bedroom with a wooden bed frame, white wardrobe, "
            "two bedside tables, cream walls, and a white ceiling."
        ),
        "request": (
            "Use a soft sage green on the walls and a warm white "
            "on the ceiling. Do not change the furniture."
        ),
        "gold_plan": {
            "goal": "Create a softer and more relaxing bedroom",
            "constraints": ["Keep all existing furniture"],
            "operations": [
                {
                    "action": "recolor",
                    "target": "walls",
                    "value": "soft sage green",
                },
                {
                    "action": "recolor",
                    "target": "ceiling",
                    "value": "warm white",
                },
            ],
        },
    },
    {
        "scenario_id": "living_room_rug_reposition",
        "family": "living_room",
        "room_context": (
            "A living room with a sofa, an armchair, a coffee table, "
            "and a patterned rug positioned partly underneath the sofa."
        ),
        "request": (
            "Make the seating area feel more connected. Reposition "
            "the rug so it sits centrally under the sofa and armchair."
        ),
        "gold_plan": {
            "goal": "Make the living room seating area feel connected",
            "constraints": [],
            "operations": [
                {
                    "action": "reposition",
                    "target": "patterned rug",
                    "value": "centrally under the sofa and armchair",
                },
            ],
        },
    },
    {
        "scenario_id": "home_office_remove_and_recolor",
        "family": "home_office",
        "room_context": (
            "A home office with a desk, office chair, monitor, "
            "a stack of cardboard boxes beside the desk, and dark "
            "grey walls."
        ),
        "request": (
            "Make this workspace brighter and tidier. Remove the "
            "cardboard boxes and recolor the walls soft off-white."
        ),
        "gold_plan": {
            "goal": "Make the workspace brighter and tidier",
            "constraints": [],
            "operations": [
                {
                    "action": "remove",
                    "target": "cardboard boxes beside the desk",
                },
                {
                    "action": "recolor",
                    "target": "walls",
                    "value": "soft off-white",
                },
            ],
        },
    },
    {
        "scenario_id": "dining_room_keep_and_reposition",
        "family": "dining_room",
        "room_context": (
            "A dining room with a rectangular dining table, six chairs, "
            "a sideboard, a pendant light, and a large potted plant "
            "near the doorway."
        ),
        "request": (
            "Improve the flow around the dining table. Move the potted "
            "plant into the empty corner and keep the sideboard."
        ),
        "gold_plan": {
            "goal": "Improve movement around the dining table",
            "constraints": ["Keep the sideboard"],
            "operations": [
                {
                    "action": "reposition",
                    "target": "large potted plant",
                    "value": "into the empty corner",
                },
                {
                    "action": "keep",
                    "target": "sideboard",
                },
            ],
        },
    },
    {
        "scenario_id": "living_room_floor_recolor",
        "family": "living_room",
        "room_context": (
            "A living room with a sofa, television stand, coffee table, "
            "bookshelf, and dark brown flooring."
        ),
        "request": (
            "Give the room a lighter appearance by changing the floor "
            "to a light natural oak tone. Keep the sofa and bookshelf."
        ),
        "gold_plan": {
            "goal": "Give the living room a lighter appearance",
            "constraints": [
                "Keep the sofa",
                "Keep the bookshelf",
            ],
            "operations": [
                {
                    "action": "recolor",
                    "target": "floor",
                    "value": "light natural oak",
                },
                {
                    "action": "keep",
                    "target": "sofa",
                },
                {
                    "action": "keep",
                    "target": "bookshelf",
                },
            ],
        },
    },
]

try:
    from .scenario_expansions import SCENARIO_ADDITIONS
except ImportError:
    from scenario_expansions import SCENARIO_ADDITIONS

SCENARIOS.extend(SCENARIO_ADDITIONS)
