"""Utility agent (bonus): score every candidate action, take the best, re-observe.

U(a) = 10*progress - 1*energy_cost - 4*risk - 20*infeasible + 100*completes_goal

progress   = reduction in shortest remaining distance to delivery (an informed heuristic)
risk       = times this action has already failed from this cell
infeasible = the energy left afterwards cannot cover the remaining distance
"""
from dataclasses import replace

from ..environment.env import ACTIONS, Observation, World
from ..environment.solver import initial_state, shortest_plan, transition
from .base import MAX_ACTIONS, Run


def _remaining(obs: Observation, state) -> int:
    pos, keys, carrying, items, done = state
    if done:
        return 0
    plan = shortest_plan(replace(obs, position=pos, keys=keys, items=tuple(items),
                                 carrying="parcel" if carrying else None))
    return 999 if plan is None else len(plan)


def score(obs: Observation, failed: dict) -> list[dict]:
    state = initial_state(obs)
    before = _remaining(obs, state)
    scored = []
    for action in ACTIONS:
        nxt = transition(state, action, obs)
        if nxt is None:
            continue
        after = _remaining(obs, nxt)
        risk = failed.get((obs.position, action), 0)
        utility = (10 * (before - after) - 1 - 4 * risk
                   - 20 * (after > obs.energy - 1) + 100 * nxt[4])
        scored.append({"action": action, "utility": utility, "progress": before - after, "risk": risk})
    return sorted(scored, key=lambda s: -s["utility"])


def run(world: World) -> dict:
    record = Run("utility", world)
    failed: dict = {}
    for _ in range(MAX_ACTIONS):
        obs = record.look_with_retry()
        if not obs.ok:
            return record.finish("sensor unavailable")
        candidates = score(obs, failed)
        if not candidates:
            return record.finish("no valid action")
        action = candidates[0]["action"]
        result = record.act(action, obs)
        record.steps[-1]["candidates"] = candidates
        if result.delivered or world.energy <= 0:
            break
        if not result.ok:
            failed[(obs.position, action)] = failed.get((obs.position, action), 0) + 1
    return record.finish("out of energy" if world.energy <= 0 else None)
