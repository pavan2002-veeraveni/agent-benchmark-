"""CLI: python -m agent_engine.compare            (full benchmark, reports and sample traces)
     python -m agent_engine.compare --agent autonomous --seed 2 --scenario action_fault"""
import argparse
import json
from pathlib import Path

from .environment.env import World
from .environment.fault_injection import SCENARIOS
from .environment.solver import shortest_plan
from .orchestration.agent_runner import AGENTS, run_agent
from .orchestration.benchmark_runner import BenchmarkConfig, run_benchmark
from .orchestration.execution_manager import write_reports, write_trace

ROOT = Path(__file__).resolve().parents[1]


def sample_traces(planner: str, out: Path) -> None:
    def first(agent, seed, scenario, wanted):
        for trial in range(200):
            result = run_agent(agent, seed, scenario, trial, planner)
            if wanted(result):
                return result
        return None

    wanted = {
        "autonomous_recovers_tool_error": ("autonomous", 2, "action_fault",
                                           lambda r: r["success"] and r["replans"] > 0),
        "autonomous_replan_limit": ("autonomous", 3, "action_fault",
                                    lambda r: not r["success"] and r["replans"] == 3),
        "multi_agent_success_message_log": ("multi", 3, "none", lambda r: r["success"]),
        "goal_blocked_by_tool_error": ("goal", 2, "action_fault", lambda r: not r["success"]),
        "reactive_fails_locked_door": ("reactive", 2, "none", lambda r: not r["success"]),
    }
    for name, (agent, seed, scenario, check) in wanted.items():
        if result := first(agent, seed, scenario, check):
            write_trace(result, out / f"{name}.json")
    write_trace(locked_door_revision(), out / "autonomous_revises_after_locked_door.json")


def locked_door_revision() -> dict:
    """The offline planner never walks into a locked door, so this demonstration gives the agent a
    deliberately key-blind first plan. It is a labelled recovery demo, not a benchmark run."""
    from .agents import a3_autonomous
    from .planning import Plan, SearchPlanner

    class KeyBlindFirstPlan(SearchPlanner):
        name = "scripted-demo"
        calls = 0

        def plan(self, obs, context=""):
            self.calls += 1
            if self.calls == 1:
                route = ["move right"] * 4 + ["pick"] + ["move down"] * 4 + ["drop"]  # ignores the key
                return Plan(route)
            return super().plan(obs, context)

    original = a3_autonomous.validate_plan
    a3_autonomous.validate_plan = lambda plan, obs: []  # let the bad plan reach the environment
    try:
        result = a3_autonomous.run(World(2), KeyBlindFirstPlan())
    finally:
        a3_autonomous.validate_plan = original
    result["scenario"] = "demo_key_blind_first_plan"
    return result


def energy_scarcity(planner: str, out: Path, trials: int = 30) -> str:
    """Goal vs utility (and the other closed-loop agents) when energy is barely enough."""
    rows = []
    for slack in (0, 2, 4, 8):
        for scenario in ("none", "action_fault"):
            for agent in ("goal", "utility", "autonomous", "multi"):
                wins = 0
                for seed in (1, 2, 3):
                    budget = len(shortest_plan(World(seed).look())) + slack
                    wins += sum(run_agent(agent, seed, scenario, t, planner, energy=budget)["success"]
                                for t in range(trials))
                rows.append({"slack": slack, "scenario": scenario, "agent_type": agent,
                             "success_rate": round(wins / (3 * trials), 4), "runs": 3 * trials})
    (out / "energy_scarcity.json").write_text(json.dumps(rows, indent=2))
    lines = ["# Energy scarcity (energy = optimal steps + slack, seeds 1-3 pooled)", "",
             "| Slack | Scenario | Goal | Utility | Autonomous | Multi |", "|---|---|---|---|---|---|"]
    for i in range(0, len(rows), 4):
        group = rows[i:i + 4]
        cells = " | ".join(f"{r['success_rate']:.0%}" for r in group)
        lines.append(f"| {group[0]['slack']} | {group[0]['scenario']} | {cells} |")
    text = "\n".join(lines) + "\n"
    (out / "energy_scarcity.md").write_text(text)
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=sorted(AGENTS))
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--scenario", choices=SCENARIOS, default="none")
    parser.add_argument("--trial", type=int, default=0)
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--planner", choices=["offline", "llm"], default="offline")
    parser.add_argument("--out", type=Path, default=ROOT / "traces")
    args = parser.parse_args()
    if args.agent:
        print(json.dumps(run_agent(args.agent, args.seed, args.scenario, args.trial, args.planner), indent=2))
        return
    results = run_benchmark(BenchmarkConfig(trials=args.trials, planner=args.planner))
    write_reports(results, args.out / "reports")
    sample_traces(args.planner, args.out)
    if args.planner == "offline":  # skipped for LLM runs: it would add thousands of paid calls
        print(energy_scarcity(args.planner, args.out / "reports"))
    print((args.out / "reports" / "comparison_report.md").read_text().split("## By seed")[0])


if __name__ == "__main__":
    main()
