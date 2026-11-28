"""Illustrative sample dataset: a flood-affected region around a relief hub.

NOTE: The locations are plausible names, but road lengths (km) are illustrative
values chosen for the experiment - they are NOT surveyed distances.
"""
NODES = [
    "Relief Camp (HQ)",      # 0
    "District Hospital",     # 1
    "Airport Helipad",       # 2
    "Railway Depot",         # 3
    "Village A (flooded)",   # 4
    "Village B (flooded)",   # 5
    "Town Shelter",          # 6
    "Water Plant",           # 7
    "Bridge Junction",       # 8
    "Village C (hilly)",     # 9
    "Power Substation",      # 10
    "Field Hospital",        # 11
]
TYPES = ["hub", "medical", "supply", "supply", "affected", "affected", "shelter",
         "utility", "junction", "affected", "utility", "medical"]

EDGES = [  # (u, v, km)
    (0, 1, 6), (0, 2, 9), (0, 3, 5), (0, 8, 7),
    (1, 6, 8), (1, 11, 10),
    (2, 3, 7), (2, 7, 12),
    (3, 8, 6), (3, 10, 11),
    (4, 8, 9), (4, 5, 7), (4, 6, 14),
    (5, 6, 10), (5, 9, 13),
    (6, 7, 6), (6, 11, 9),
    (7, 10, 8),
    (8, 9, 15), (8, 10, 9),
    (9, 11, 12),
    (10, 11, 14),
]

# Rescue tasks with prerequisites: (task_a, task_b) => a before b
TASKS = [
    "Assess damage", "Clear blocked roads", "Restore power", "Set up water supply",
    "Open field hospital", "Evacuate villages", "Distribute food and water",
    "Medical aid to shelters",
]
TASK_DEPS = [
    (0, 1), (0, 2), (1, 5), (1, 6), (2, 4), (2, 3), (3, 6),
    (4, 7), (5, 7), (5, 6),
]

# Relief supplies for the knapsack extension: (name, weight kg, priority value)
SUPPLIES = [
    ("Drinking water", 40, 90), ("Medical kits", 15, 100), ("Food packets", 30, 70),
    ("Blankets", 25, 40), ("Tents", 50, 60), ("Generators", 60, 75),
    ("Life jackets", 10, 55), ("Torch and batteries", 5, 30),
]
VEHICLE_CAPACITY_KG = 150
