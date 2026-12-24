"""Reactive agent: current percept -> first matching rule -> action. No plan, no memory."""
from ..environment.env import Observation, World
from .base import MAX_ACTIONS, Run


def _toward(src, dst) -> str:
    if src[0] != dst[0]:
        return "move right" if dst[0] > src[0] else "move left"
    return "move down" if dst[1] > src[1] else "move up"


def decide(percept: Observation) -> str | None:
    """A pure function of one percept. It has nowhere to store history."""
    here = percept.position
    if any(pos == here for pos, _ in percept.items):
        return "pick"
    if percept.carrying:
        return "drop" if here == percept.goal else _toward(here, percept.goal)
    parcel = next((pos for pos, name in percept.items if name == "parcel"), None)
    return _toward(here, parcel) if parcel else None


def run(world: World) -> dict:
    record = Run("reactive", world)
    # The loop counter and the retry bound belong to the harness; decide() never sees them.
    for _ in range(MAX_ACTIONS):
        percept = record.look_with_retry()
        if not percept.ok:
            return record.finish("sensor unavailable")
        action = decide(percept)
        if action is None:
            return record.finish("no rule matched the percept")
        result = record.act(action, percept)
        if result.delivered:
            break
        if result.error_type == "energy" or world.energy <= 0:
            return record.finish("out of energy")
    return record.finish()
