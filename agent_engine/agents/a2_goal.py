"""Goal-based agent: observe once, plan, validate, record, execute open loop. Never replans."""
from ..environment.env import World
from ..environment.solver import validate_plan
from ..planning import make_planner
from .base import Run


def run(world: World, planner=None) -> dict:
    planner = planner or make_planner("offline")
    record = Run("goal", world, planner.name)
    obs = record.look_with_retry()
    if not obs.ok:
        return record.finish("sensor unavailable")
    plan = planner.plan(obs)
    errors = [] if plan.error else validate_plan(plan.actions, obs)
    record.record_plan(plan, 0, errors, obs)  # recorded before anything is executed
    if plan.error or errors:
        return record.finish(f"plan rejected: {plan.error or errors[0]}")
    for i, action in enumerate(plan.actions):
        result = record.act(action)
        if not result.ok:
            return record.finish(f"plan blocked: {result.message}",
                                 {"plan_index": i, "action": action, "result": result.message})
    return record.finish("plan finished without delivery")
