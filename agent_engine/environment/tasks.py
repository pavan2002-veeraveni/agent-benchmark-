"""Three seeded benchmark tasks. Layouts are fixed per seed so every architecture sees the same world.

Coordinates are (x, y); x grows to the right, y grows downward.
"""
from dataclasses import dataclass, field

Pos = tuple[int, int]


@dataclass(frozen=True)
class Task:
    seed: int
    name: str
    difficulty: str
    start: Pos
    goal: Pos
    alternate_goal: Pos  # used by the "goal changed" fault
    energy: int
    items: dict[Pos, str] = field(default_factory=dict)
    doors: dict[Pos, str] = field(default_factory=dict)
    walls: frozenset[Pos] = frozenset()


TASKS: dict[int, Task] = {
    1: Task(1, "Open delivery", "easy", start=(0, 0), goal=(4, 4), alternate_goal=(0, 4), energy=30,
            items={(2, 0): "parcel"}),
    # Both the goal and the changed goal sit behind a red door, so the key stays mandatory.
    2: Task(2, "Locked depot", "intermediate", start=(0, 0), goal=(4, 4), alternate_goal=(3, 4), energy=30,
            items={(4, 0): "parcel", (0, 4): "red_key"},
            doors={(4, 3): "red"}, walls=frozenset({(2, 4), (3, 3)})),
    # Dependency chain: blue key -> blue door -> red key -> red door -> goal.
    3: Task(3, "Key chain", "difficult", start=(0, 0), goal=(4, 4), alternate_goal=(3, 4), energy=34,
            items={(4, 0): "parcel", (2, 2): "blue_key", (0, 4): "red_key"},
            doors={(4, 3): "red", (0, 3): "blue"},
            walls=frozenset({(2, 4), (3, 3), (1, 4), (1, 1), (3, 2)})),
}


def get_task(seed: int) -> Task:
    if seed not in TASKS:
        raise ValueError(f"unknown seed {seed}; expected one of {sorted(TASKS)}")
    return TASKS[seed]
