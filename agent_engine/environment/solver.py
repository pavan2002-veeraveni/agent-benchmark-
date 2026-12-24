"""Breadth-first search over the state an agent has observed. It never touches a live World."""
from collections import deque

from .env import ACTIONS, MOVES, SIZE, Observation


def initial_state(obs: Observation):
    return (obs.position, obs.keys, obs.carrying is not None, frozenset(obs.items), False)


def transition(state, action: str, obs: Observation):
    """Predicted next state, or None when the action would fail."""
    pos, keys, carrying, items, done = state
    if done:
        return None
    if action.startswith("move "):
        d = MOVES.get(action[5:])
        if d is None:
            return None
        nxt = (pos[0] + d[0], pos[1] + d[1])
        doors = dict(obs.doors)
        if not all(0 <= c < SIZE for c in nxt) or nxt in obs.walls:
            return None
        if nxt in doors and f"{doors[nxt]}_key" not in keys:
            return None
        return (nxt, keys, carrying, items, done)
    if action == "pick":
        here = [(p, n) for p, n in items if p == pos]
        if not here:
            return None
        name = here[0][1]
        rest = items - {here[0]}
        if name.endswith("_key"):
            return (pos, keys | {name}, carrying, rest, done)
        return (pos, keys, True, rest, done)
    if action == "drop" and pos == obs.goal and carrying:
        return (pos, keys, False, items, True)
    return None


def shortest_plan(obs: Observation) -> list[str] | None:
    start = initial_state(obs)
    queue, seen = deque([(start, [])]), {start}
    while queue:
        state, path = queue.popleft()
        if state[4]:
            return path
        for action in ACTIONS:
            nxt = transition(state, action, obs)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, path + [action]))
    return None


def validate_plan(plan: list[str], obs: Observation) -> list[str]:
    """Simulate a plan against the observed state: names, walls, keys, energy, goal completion."""
    errors, state = [], initial_state(obs)
    if len(plan) > obs.energy:
        errors.append(f"plan needs {len(plan)} energy but only {obs.energy} remains")
    for i, action in enumerate(plan):
        if action not in ACTIONS:
            return errors + [f"step {i}: unknown action {action!r}"]
        state = transition(state, action, obs)
        if state is None:
            return errors + [f"step {i}: {action!r} is not possible from the predicted state"]
    if not state[4]:
        errors.append("plan does not end in delivery")
    return errors
