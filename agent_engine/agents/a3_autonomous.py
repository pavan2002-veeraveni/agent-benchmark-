"""Autonomous agent: plan -> execute -> observe -> critique -> replan, at most three times.

The world is never reset. Each revision starts from the current position, keys and energy.
"""
from ..environment.env import World
from ..environment.solver import validate_plan
from ..planning import make_planner
from .base import Run

MAX_REPLANS = 3
DIAGNOSES = {
    "tool_error": "transient tool failure; state unchanged, plan the remaining steps again",
    "locked": "a door is locked; the matching key must be collected first",
    "wall": "the route crosses a wall; choose another route",
    "invalid": "the action no longer fits the state, for example because the goal moved",
    "no_item": "the expected item is not here; re-check item positions",
    "energy": "energy is exhausted; no further recovery is possible",
}


def run(world: World, planner=None, max_replans: int = MAX_REPLANS) -> dict:
    planner = planner or make_planner("offline")
    record = Run("autonomous", world, planner.name)
    failures: list[str] = []
    attempt = 0
    while True:
        obs = record.look_with_retry()
        if not obs.ok:
            return record.finish("sensor unavailable")
        plan = planner.plan(obs, "; ".join(failures))
        errors = [] if plan.error else validate_plan(plan.actions, obs)
        record.record_plan(plan, attempt, errors, obs)
        cause = None
        if plan.error or errors:
            cause, diagnosis = plan.error or errors[0], "the plan itself was unusable"
        else:
            for action in plan.actions:
                result = record.act(action)
                if not result.ok:
                    cause = f"{action!r} -> {result.message}"
                    diagnosis = DIAGNOSES.get(result.error_type, "unclassified failure")
                    break
        if world.delivered:
            return record.finish()
        if record.timed_out() or world.energy <= 0:
            return record.finish("out of energy" if world.energy <= 0 else "timeout")
        if attempt >= max_replans:
            return record.finish(f"replan limit reached; last failure: {cause}")
        attempt += 1
        failures.append(f"{cause} ({diagnosis})")
        record.revisions.append({"revision": attempt, "at_step": world.step, "cause": cause,
                                 "diagnosis": diagnosis, "energy": world.energy})
