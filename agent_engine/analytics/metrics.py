from statistics import mean

from .cost_calculator import cost_usd, total_tokens


def execution_metrics(result: dict) -> dict:
    faults = result["fault_events"]
    return {
        "success": result["success"],
        "steps": result["steps_taken"],
        "duration_ms": result["duration_ms"],
        "cost_usd": cost_usd(result["usage"]),
        "tokens": total_tokens(result["usage"]),
        "planner_calls": len(result["usage"]),
        "prompt_chars": sum(u["prompt_chars"] for u in result["usage"]),
        "fault_experienced": bool(faults),
        "recovered": result["success"] if faults else None,
        "replans": result["replans"],
        "tool_failures": sum(e["kind"] in ("sensor_error", "action_error") for e in faults),
        "messages": len(result["messages"]),
        "rounds": result.get("rounds"),
        "energy_remaining": result["energy_remaining"],
    }


def _mean(values) -> float | None:
    """None if any value is unavailable, rather than averaging what happens to be there."""
    values = list(values)
    if not values or any(v is None for v in values):
        return None
    return round(mean(values), 6)


def aggregate(rows: list[dict]) -> dict:
    faulted = [r for r in rows if r["fault_experienced"]]
    return {
        "runs": len(rows),
        "success_rate": _mean(float(r["success"]) for r in rows),
        "mean_steps": _mean(r["steps"] for r in rows),
        "mean_steps_successful": _mean(r["steps"] for r in rows if r["success"]),
        "mean_duration_ms": _mean(r["duration_ms"] for r in rows),
        "mean_cost_usd": _mean(r["cost_usd"] for r in rows),
        "mean_tokens": _mean(r["tokens"] for r in rows),
        "mean_planner_calls": _mean(r["planner_calls"] for r in rows),
        "mean_prompt_chars": _mean(r["prompt_chars"] for r in rows),
        "faulted_runs": len(faulted),
        "recovery_rate": _mean(float(r["success"]) for r in faulted),
        "mean_replans": _mean(r["replans"] for r in rows),
        "tool_failures": sum(r["tool_failures"] for r in rows),
        "mean_messages": _mean(r["messages"] for r in rows),
        "mean_energy_remaining": _mean(r["energy_remaining"] for r in rows),
    }
