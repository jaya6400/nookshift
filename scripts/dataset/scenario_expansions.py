
SCENARIO_ADDITIONS = [
    # ── Living room ──────────────────────────────────────────────
    {
        "scenario_id": "living_room_sofa_reposition",
        "family": "living_room",
        "room_context": "A living room with a sofa facing away from the television, an armchair beside the window, and a coffee table in the center.",
        "request": "Move the sofa so it faces the television and shift the coffee table closer to it.",
        "gold_plan": {
            "goal": "Create a more practical living room seating arrangement",
            "constraints": [],
            "operations": [
                {"action": "reposition", "target": "sofa", "value": "face the television"},
                {"action": "reposition", "target": "coffee table", "value": "closer to the sofa"},
            ],
        },
    },
    {
        "scenario_id": "living_room_remove_old_lamp",
        "family": "living_room",
        "room_context": "A living room with a sofa, a floor lamp beside it, a television stand, and a large unused decorative lamp near the entrance.",
        "request": "Remove the unused decorative lamp near the entrance but keep the floor lamp beside the sofa.",
        "gold_plan": {
            "goal": "Make the living room less cluttered",
            "constraints": ["Keep the floor lamp beside the sofa"],
            "operations": [
                {"action": "remove", "target": "decorative lamp near the entrance"},
                {"action": "keep", "target": "floor lamp beside the sofa"},
            ],
        },
    },
    {
        "scenario_id": "living_room_wall_and_ceiling_recolor",
        "family": "living_room",
        "room_context": "A living room with pale yellow walls, a white ceiling, a grey sofa, and wooden furniture.",
        "request": "Make the room feel calmer by changing the walls to warm beige and the ceiling to soft white.",
        "gold_plan": {
            "goal": "Create a calmer and warmer living room",
            "constraints": [],
            "operations": [
                {"action": "recolor", "target": "walls", "value": "warm beige"},
                {"action": "recolor", "target": "ceiling", "value": "soft white"},
            ],
        },
    },
    {
        "scenario_id": "living_room_keep_sofa_reposition_chair",
        "family": "living_room",
        "room_context": "A living room with a blue sofa, a wooden armchair blocking a walkway, a coffee table, and a bookshelf.",
        "request": "Keep the blue sofa and bookshelf, but move the armchair away from the walkway.",
        "gold_plan": {
            "goal": "Improve movement through the living room",
            "constraints": ["Keep the blue sofa", "Keep the bookshelf"],
            "operations": [
                {"action": "keep", "target": "blue sofa"},
                {"action": "keep", "target": "bookshelf"},
                {"action": "reposition", "target": "wooden armchair", "value": "away from the walkway"},
            ],
        },
    },
    {
        "scenario_id": "living_room_remove_boxes_reposition_table",
        "family": "living_room",
        "room_context": "A living room with cardboard boxes beside the television stand, a coffee table near the doorway, and a beige sofa.",
        "request": "Remove the cardboard boxes and move the coffee table away from the doorway.",
        "gold_plan": {
            "goal": "Make the living room tidier and easier to navigate",
            "constraints": [],
            "operations": [
                {"action": "remove", "target": "cardboard boxes beside the television stand"},
                {"action": "reposition", "target": "coffee table", "value": "away from the doorway"},
            ],
        },
    },

    # ── Bedroom ──────────────────────────────────────────────────
    {
        "scenario_id": "bedroom_bed_reposition",
        "family": "bedroom",
        "room_context": "A bedroom with a bed positioned directly in front of a wardrobe, two bedside tables, and a reading chair near the window.",
        "request": "Move the bed away from the wardrobe so its doors can open easily.",
        "gold_plan": {
            "goal": "Improve access to the bedroom wardrobe",
            "constraints": [],
            "operations": [
                {"action": "reposition", "target": "bed", "value": "away from the wardrobe"},
            ],
        },
    },
    {
        "scenario_id": "bedroom_remove_clutter_keep_dresser",
        "family": "bedroom",
        "room_context": "A bedroom with clothes piled on a chair, storage boxes near the bed, and a wooden dresser.",
        "request": "Remove the storage boxes and clothes pile, but keep the wooden dresser.",
        "gold_plan": {
            "goal": "Make the bedroom feel tidy and organized",
            "constraints": ["Keep the wooden dresser"],
            "operations": [
                {"action": "remove", "target": "storage boxes near the bed"},
                {"action": "remove", "target": "clothes pile on the chair"},
                {"action": "keep", "target": "wooden dresser"},
            ],
        },
    },
    {
        "scenario_id": "bedroom_wall_floor_recolor",
        "family": "bedroom",
        "room_context": "A bedroom with dark blue walls, brown flooring, a white bed frame, and a wooden wardrobe.",
        "request": "Brighten the bedroom with light sage walls and a light oak floor appearance.",
        "gold_plan": {
            "goal": "Make the bedroom brighter and more relaxing",
            "constraints": [],
            "operations": [
                {"action": "recolor", "target": "walls", "value": "light sage"},
                {"action": "recolor", "target": "floor", "value": "light oak"},
            ],
        },
    },
    {
        "scenario_id": "bedroom_swap_bedside_tables",
        "family": "bedroom",
        "room_context": "A bedroom with a large bedside table on the left of the bed and a smaller bedside table on the right.",
        "request": "Swap the positions of the two bedside tables.",
        "gold_plan": {
            "goal": "Balance the bedroom layout",
            "constraints": [],
            "operations": [
                {"action": "swap", "target": "large bedside table and small bedside table", "value": "swap positions"},
            ],
        },
    },

    # ── Home office ──────────────────────────────────────────────
    {
        "scenario_id": "home_office_remove_clutter_keep_desk",
        "family": "home_office",
        "room_context": "A home office with papers scattered across the floor, empty boxes near the desk, a wooden desk, and an office chair.",
        "request": "Remove the empty boxes and scattered papers. Keep the wooden desk and office chair.",
        "gold_plan": {
            "goal": "Create a cleaner and more organized workspace",
            "constraints": ["Keep the wooden desk", "Keep the office chair"],
            "operations": [
                {"action": "remove", "target": "empty boxes near the desk"},
                {"action": "remove", "target": "scattered papers on the floor"},
                {"action": "keep", "target": "wooden desk"},
                {"action": "keep", "target": "office chair"},
            ],
        },
    },
    {
        "scenario_id": "home_office_desk_and_chair_reposition",
        "family": "home_office",
        "room_context": "A home office with a desk facing a blank wall, an office chair, and a bookshelf beside the door.",
        "request": "Move the desk closer to the window and place the office chair in front of it.",
        "gold_plan": {
            "goal": "Create a more comfortable and brighter workspace",
            "constraints": [],
            "operations": [
                {"action": "reposition", "target": "desk", "value": "closer to the window"},
                {"action": "reposition", "target": "office chair", "value": "in front of the desk"},
            ],
        },
    },
    {
        "scenario_id": "home_office_wall_recolor_keep_bookshelf",
        "family": "home_office",
        "room_context": "A home office with dark green walls, a black desk, a tall bookshelf, and a grey office chair.",
        "request": "Change the walls to a soft neutral grey while keeping the bookshelf.",
        "gold_plan": {
            "goal": "Give the home office a softer and more neutral appearance",
            "constraints": ["Keep the bookshelf"],
            "operations": [
                {"action": "recolor", "target": "walls", "value": "soft neutral grey"},
                {"action": "keep", "target": "bookshelf"},
            ],
        },
    },
    {
        "scenario_id": "home_office_swap_desk_and_bookshelf",
        "family": "home_office",
        "room_context": "A home office with a desk near the doorway and a bookshelf beside the window.",
        "request": "Swap the positions of the desk and bookshelf.",
        "gold_plan": {
            "goal": "Improve the home office arrangement",
            "constraints": [],
            "operations": [
                {"action": "swap", "target": "desk and bookshelf", "value": "swap positions"},
            ],
        },
    },

    # ── Dining room ──────────────────────────────────────────────
    {
        "scenario_id": "dining_room_remove_extra_chairs",
        "family": "dining_room",
        "room_context": "A dining room with a dining table surrounded by six chairs, although only four chairs are needed, and a sideboard against the wall.",
        "request": "Remove the two extra chairs but keep the dining table and sideboard.",
        "gold_plan": {
            "goal": "Make the dining area less crowded",
            "constraints": ["Keep the dining table", "Keep the sideboard"],
            "operations": [
                {"action": "remove", "target": "two extra dining chairs"},
                {"action": "keep", "target": "dining table"},
                {"action": "keep", "target": "sideboard"},
            ],
        },
    },
    {
        "scenario_id": "dining_room_reposition_table",
        "family": "dining_room",
        "room_context": "A dining room with a rectangular dining table pushed against one wall and four chairs around it.",
        "request": "Move the dining table to the center of the room.",
        "gold_plan": {
            "goal": "Create a more balanced dining room layout",
            "constraints": [],
            "operations": [
                {"action": "reposition", "target": "rectangular dining table", "value": "center of the room"},
            ],
        },
    },
    {
        "scenario_id": "dining_room_recolor_walls_keep_furniture",
        "family": "dining_room",
        "room_context": "A dining room with bright orange walls, a dark wooden dining table, four chairs, and a glass cabinet.",
        "request": "Change the walls to a muted cream and keep all the existing dining furniture.",
        "gold_plan": {
            "goal": "Create a softer dining room atmosphere",
            "constraints": ["Keep all existing dining furniture"],
            "operations": [
                {"action": "recolor", "target": "walls", "value": "muted cream"},
                {"action": "keep", "target": "dark wooden dining table"},
                {"action": "keep", "target": "four dining chairs"},
                {"action": "keep", "target": "glass cabinet"},
            ],
        },
    },

    # ── Kitchen ──────────────────────────────────────────────────
    {
        "scenario_id": "kitchen_remove_counter_clutter_keep_appliances",
        "family": "kitchen",
        "room_context": "A kitchen with grocery bags and loose packaging on the counter, a toaster, and a coffee machine.",
        "request": "Remove the grocery bags and loose packaging, but keep the toaster and coffee machine.",
        "gold_plan": {
            "goal": "Make the kitchen counter look cleaner",
            "constraints": ["Keep the toaster", "Keep the coffee machine"],
            "operations": [
                {"action": "remove", "target": "grocery bags on the counter"},
                {"action": "remove", "target": "loose packaging on the counter"},
                {"action": "keep", "target": "toaster"},
                {"action": "keep", "target": "coffee machine"},
            ],
        },
    },
    {
        "scenario_id": "kitchen_cabinet_recolor",
        "family": "kitchen",
        "room_context": "A kitchen with dark brown cabinets, white countertops, and stainless steel appliances.",
        "request": "Change the kitchen cabinets to a soft sage green.",
        "gold_plan": {
            "goal": "Give the kitchen a fresher appearance",
            "constraints": [],
            "operations": [
                {"action": "recolor", "target": "kitchen cabinets", "value": "soft sage green"},
            ],
        },
    },
    {
        "scenario_id": "kitchen_reposition_dining_cart",
        "family": "kitchen",
        "room_context": "A kitchen with a rolling kitchen cart blocking the refrigerator and a small dining table near the window.",
        "request": "Move the rolling kitchen cart away from the refrigerator.",
        "gold_plan": {
            "goal": "Improve access to the refrigerator",
            "constraints": [],
            "operations": [
                {"action": "reposition", "target": "rolling kitchen cart", "value": "away from the refrigerator"},
            ],
        },
    },
    {
        "scenario_id": "kitchen_swap_stools",
        "family": "kitchen",
        "room_context": "A kitchen island with a tall wooden stool on the left and a black metal stool on the right.",
        "request": "Swap the positions of the wooden stool and the black metal stool.",
        "gold_plan": {
            "goal": "Change the kitchen island seating arrangement",
            "constraints": [],
            "operations": [
                {"action": "swap", "target": "wooden stool and black metal stool", "value": "swap positions"},
            ],
        },
    },
]
