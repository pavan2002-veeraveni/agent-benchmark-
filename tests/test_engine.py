import inspect
from types import SimpleNamespace

import pytest

from agent_engine.agents import a1_reactive, a3_autonomous, a4_multi
from agent_engine.analytics.cost_calculator import cost_usd
from agent_engine.analytics.metrics import aggregate, execution_metrics
from agent_engine.compare import locked_door_revision
from agent_engine.environment.env import World
from agent_engine.environment.fault_injection import FaultConfig
from agent_engine.environment.solver import shortest_plan, validate_plan
from agent_engine.environment.tasks import TASKS
from agent_engine.orchestration.agent_runner import MANDATORY, run_agent
from agent_engine.orchestration.benchmark_runner import BenchmarkConfig, run_benchmark
from agent_engine.planning import LLMPlanner, parse_plan


def stable(result):
    """Everything that must be identical between two runs of the same configuration."""
    return (result["success"], result["steps_taken"], result["replans"], result["energy_remaining"],
            [(s["action"], s["result"]) for s in result["steps"]])


def test_initial_state():
    w = World(1)
    assert (w.position, w.energy, w.step, w.carrying, w.keys) == ((0, 0), 30, 0, None, set())
    with pytest.raises(ValueError):
        World(9)


def test_movement_walls_and_invalid_actions():
    w = World(1)
    assert w.act("move right").ok and w.position == (1, 0)
    assert w.act("move up").error_type == "wall"
    assert w.act("fly").error_type == "invalid"
    assert (w.step, w.energy) == (3, 27)


def test_locked_door_needs_key():
    w = World(2)
    w.position = (4, 2)
    assert w.act("move down").error_type == "locked" and w.position == (4, 2)
    w.keys.add("red_key")
    assert w.act("move down").ok


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_optimal_plan_collects_and_delivers(seed):
    w = World(seed)
    plan = shortest_plan(w.look())
    assert validate_plan(plan, w.look()) == []
    results = [w.act(a) for a in plan]
    assert all(r.ok for r in results) and w.delivered and w.energy == TASKS[seed].energy - len(plan)


def test_difficulty_increases():
    lengths = [len(shortest_plan(World(s).look())) for s in (1, 2, 3)]
    assert lengths == sorted(lengths) and len(set(lengths)) == 3


def test_energy_exhaustion():
    w = World(1, energy=1)
    assert w.act("move right").ok
    assert w.act("move right").error_type == "energy" and w.position == (1, 0)


def test_action_fault_only_after_step_five():
    w = World(1, FaultConfig(action=True, rate=1.0))
    assert all(w.act(a).ok for a in ["move down", "move down", "move up", "move up", "move right"])
    before = w.position
    assert w.act("move right").error_type == "tool_error"
    assert w.position == before and w.events[0]["kind"] == "action_error"


def test_sensor_fault_is_not_an_observation():
    w = World(1, FaultConfig(sensor=True, rate=1.0))
    w.step = 6
    obs = w.look()
    assert not obs.ok and obs.position is None and w.events[0]["kind"] == "sensor_error"


def test_goal_change():
    w = World(1, FaultConfig(goal_change=True, after_step=0))
    w.act("move right")
    assert w.goal == TASKS[1].alternate_goal


def test_reactive_is_stateless_and_fails_on_door():
    assert list(inspect.signature(a1_reactive.decide).parameters) == ["percept"]
    percept = World(2).look()
    assert a1_reactive.decide(percept) == a1_reactive.decide(percept)
    assert run_agent("reactive", 1)["success"]
    for seed in (2, 3):
        result = run_agent("reactive", seed)
        assert not result["success"] and result["plans"] == []
        assert any(s["error_type"] == "locked" for s in result["steps"])


@pytest.mark.parametrize("seed", [1, 2, 3])
@pytest.mark.parametrize("agent", ["goal", "autonomous", "multi", "utility"])
def test_clean_runs_succeed_optimally(agent, seed):
    result = run_agent(agent, seed)
    assert result["success"] and result["steps_taken"] == len(shortest_plan(World(seed).look()))


def test_goal_agent_stops_without_replanning():
    result = run_agent("goal", 2, "action_fault", rate=1.0)
    assert not result["success"] and result["replans"] == 0 and len(result["plans"]) == 1
    assert result["blocked_at"]["plan_index"] == 5


def test_autonomous_is_bounded_and_never_resets():
    result = run_agent("autonomous", 2, "action_fault", rate=1.0)
    assert not result["success"] and result["replans"] == a3_autonomous.MAX_REPLANS
    energies = [s["energy"] for s in result["steps"]]
    assert energies == sorted(energies, reverse=True) and len(set(energies)) == len(energies)
    assert all(p["recorded_at_step"] >= 5 for p in result["plans"][1:])


def test_autonomous_revises_after_locked_door():
    result = locked_door_revision()
    assert result["success"] and "locked" in result["revisions"][0]["cause"]


def test_multi_agent_messages():
    result = run_agent("multi", 2)
    first = result["messages"][:3]
    assert [(m["sender"], m["receiver"]) for m in first] == [
        ("scout", "planner"), ("planner", "actor"), ("actor", "planner")]
    assert set(first[0]) == {"id", "sender", "receiver", "timestamp", "type", "content", "execution_id"}
    assert len(result["messages"]) == 3 * result["rounds"]
    assert "world" not in inspect.signature(a4_multi.Planner.__init__).parameters


@pytest.mark.parametrize("agent", MANDATORY + ["utility"])
@pytest.mark.parametrize("scenario", ["action_fault", "sensor_fault", "goal_change"])
def test_reproducible(agent, scenario):
    assert stable(run_agent(agent, 2, scenario, 3)) == stable(run_agent(agent, 2, scenario, 3))


def test_benchmark_grid_and_recovery_metric():
    results = run_benchmark(BenchmarkConfig(seeds=[2], scenarios=["none", "action_fault"], trials=2))
    assert len(results) == 16
    clean = aggregate([execution_metrics(r) for r in results if r["scenario"] == "none"])
    assert clean["recovery_rate"] is None and clean["faulted_runs"] == 0


def test_cost_is_never_invented():
    usage = [{"planner": "llm", "input_tokens": 1000, "output_tokens": 500}]
    assert cost_usd(usage, (1.0, 2.0)) == pytest.approx(0.002)
    assert cost_usd([{"planner": "llm", "input_tokens": None, "output_tokens": None}], (1, 1)) is None
    assert cost_usd([{"planner": "offline", "input_tokens": 0, "output_tokens": 0}]) == 0.0


def fake_client(text):
    response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))],
                               usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5))
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **_: response)))


def test_llm_output_is_validated():
    assert parse_plan('{"plan": ["Move Right "]}') == ["move right"]
    for bad in ["nope", "[]", '{"plan": ["rm -rf"]}', '{"plan": [1]}']:
        with pytest.raises(ValueError):
            parse_plan(bad)
    plan = LLMPlanner(fake_client('{"plan": ["teleport"]}')).plan(World(1).look())
    assert plan.error and plan.input_tokens == 10
