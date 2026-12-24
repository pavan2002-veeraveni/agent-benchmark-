"""The shared 5x5 gridworld. All architectures use only look() and act()."""
from dataclasses import dataclass

from .fault_injection import FaultConfig, FaultInjector
from .tasks import Pos, get_task

SIZE = 5
MOVES: dict[str, Pos] = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
ACTIONS = tuple(f"move {d}" for d in MOVES) + ("pick", "drop")


@dataclass(frozen=True)
class Observation:
    """One sensor reading. A failed reading carries no world state."""
    ok: bool
    step: int
    error: str | None = None
    position: Pos | None = None
    energy: int = 0
    keys: frozenset = frozenset()
    carrying: str | None = None
    items: tuple = ()   # ((pos, name), ...)
    doors: tuple = ()   # ((pos, colour), ...)
    walls: tuple = ()
    goal: Pos | None = None

    def to_dict(self) -> dict:
        if not self.ok:
            return {"ok": False, "step": self.step, "error": self.error}
        return {
            "ok": True, "step": self.step, "position": list(self.position), "energy": self.energy,
            "keys": sorted(self.keys), "carrying": self.carrying, "goal": list(self.goal),
            "items": [{"pos": list(p), "name": n} for p, n in self.items],
            "doors": [{"pos": list(p), "colour": c, "open": f"{c}_key" in self.keys} for p, c in self.doors],
            "walls": [list(p) for p in self.walls],
        }


@dataclass(frozen=True)
class ActionResult:
    ok: bool
    message: str
    error_type: str | None = None  # tool_error | locked | wall | invalid | no_item | energy | delivered
    delivered: bool = False


class World:
    def __init__(self, seed: int = 1, faults: FaultConfig | None = None, trial: int = 0,
                 energy: int | None = None):
        task = get_task(seed)
        self.task, self.seed, self.trial = task, seed, trial
        self.faults = faults or FaultConfig()
        self._injector = FaultInjector(self.faults, seed, trial)
        self.position: Pos = task.start
        self.energy = task.energy if energy is None else energy
        self.goal: Pos = task.goal
        self.items = dict(task.items)
        self.doors = dict(task.doors)
        self.walls = task.walls
        self.keys: set[str] = set()
        self.carrying: str | None = None
        self.delivered = False
        self.step = 0
        self.events: list[dict] = []  # fault events, separate from action results

    def _record(self, kind: str, detail: str) -> None:
        self.events.append({"step": self.step, "kind": kind, "detail": detail})

    def snapshot(self) -> Observation:
        """Ground truth, bypassing faults. For the UI and logs only; agents must call look()."""
        return Observation(True, self.step, None, self.position, self.energy, frozenset(self.keys),
                           self.carrying, tuple(sorted(self.items.items())),
                           tuple(sorted(self.doors.items())), tuple(sorted(self.walls)), self.goal)

    def look(self) -> Observation:
        if self._injector.should_fail("sensor", self.step):
            self._record("sensor_error", "sensor error: try again")
            return Observation(False, self.step, "sensor error: try again")
        return self.snapshot()

    def act(self, action: str) -> ActionResult:
        if self.delivered:
            return ActionResult(False, "run already complete", "invalid")
        if self.energy <= 0:
            return ActionResult(False, "out of energy", "energy")
        self.step += 1
        self.energy -= 1
        result = self._apply(action.strip().lower())
        self._maybe_change_goal()
        return result

    def _apply(self, action: str) -> ActionResult:
        if action not in ACTIONS:
            return ActionResult(False, f"unknown action {action!r}", "invalid")
        if self._injector.should_fail("action", self.step):
            self._record("action_error", f"tool error on {action!r}")
            return ActionResult(False, "tool error: action not executed", "tool_error")
        if action.startswith("move "):
            dx, dy = MOVES[action[5:]]
            nxt = (self.position[0] + dx, self.position[1] + dy)
            if not all(0 <= c < SIZE for c in nxt) or nxt in self.walls:
                return ActionResult(False, "wall", "wall")
            if nxt in self.doors and f"{self.doors[nxt]}_key" not in self.keys:
                return ActionResult(False, f"locked: needs {self.doors[nxt]}_key", "locked")
            self.position = nxt
            return ActionResult(True, f"at {nxt}")
        if action == "pick":
            item = self.items.pop(self.position, None)
            if item is None:
                return ActionResult(False, "nothing here", "no_item")
            if item.endswith("_key"):
                self.keys.add(item)
            else:
                self.carrying = item
            return ActionResult(True, f"picked {item}")
        if self.position == self.goal and self.carrying:
            self.carrying, self.delivered = None, True
            return ActionResult(True, "DELIVERED", "delivered", True)
        return ActionResult(False, "cannot drop here", "invalid")

    def _maybe_change_goal(self) -> None:
        if (self.faults.goal_change and not self.delivered and self.goal != self.task.alternate_goal
                and self.step > self.faults.after_step):
            self.goal = self.task.alternate_goal
            self._record("goal_changed", f"goal moved to {self.goal}")
