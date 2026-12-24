from ..agents import a1_reactive, a2_goal, a3_autonomous, a4_multi, a5_utility
from ..environment.env import World
from ..environment.fault_injection import FaultConfig
from ..planning import make_planner

AGENTS = {
    "reactive": ("Reactive", "condition-action rules on the current percept", a1_reactive.run, False),
    "goal": ("Goal-Based", "one validated plan, executed open loop", a2_goal.run, True),
    "autonomous": ("Autonomous", "plan, critique and replan (max 3)", a3_autonomous.run, True),
    "multi": ("Multi-Agent", "Scout, Planner and Actor over a message bus", a4_multi.run, True),
    "utility": ("Utility-Based", "highest-utility action each turn (bonus)", a5_utility.run, False),
}
MANDATORY = ["reactive", "goal", "autonomous", "multi"]


def run_agent(agent_type: str, seed: int, scenario: str = "none", trial: int = 0, planner: str = "offline",
              after_step: int = 5, rate: float = 0.3, energy: int | None = None) -> dict:
    if agent_type not in AGENTS:
        raise ValueError(f"unknown agent {agent_type!r}; expected one of {sorted(AGENTS)}")
    _, _, fn, uses_planner = AGENTS[agent_type]
    world = World(seed, FaultConfig.scenario(scenario, after_step, rate), trial, energy)
    result = fn(world, make_planner(planner)) if uses_planner else fn(world)
    result["scenario"] = scenario
    return result
