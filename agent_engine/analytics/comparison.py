import csv
import io
import json
from collections import Counter

from .metrics import aggregate, execution_metrics

COLUMNS = ["success_rate", "mean_steps", "mean_steps_successful", "recovery_rate", "mean_replans",
           "mean_planner_calls", "mean_messages", "mean_tokens", "mean_cost_usd", "mean_duration_ms",
           "mean_energy_remaining", "tool_failures", "faulted_runs", "mean_prompt_chars", "runs"]


def build_comparison(results: list[dict]) -> dict:
    tagged = [(r, execution_metrics(r)) for r in results]

    def group(*keys):
        buckets: dict = {}
        for r, m in tagged:
            buckets.setdefault(tuple(r[k] for k in keys), []).append(m)
        return [dict(zip(keys, k)) | aggregate(v) for k, v in buckets.items()]

    replans: dict = {}
    for r, _ in tagged:
        if r["agent_type"] == "autonomous":
            replans.setdefault(f"seed{r['seed']}/{r['scenario']}", Counter())[str(r["replans"])] += 1
    return {
        "planner_mode": sorted({r["planner_mode"] for r in results} - {"none"}) or ["none"],
        "by_agent": group("agent_type"),
        "by_agent_scenario": group("agent_type", "scenario"),
        "by_agent_seed_scenario": group("agent_type", "seed", "scenario"),
        "replan_distribution": {k: dict(sorted(v.items())) for k, v in replans.items()},
    }


def to_csv(comparison: dict) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, ["agent_type", "seed", "scenario", *COLUMNS], extrasaction="ignore")
    writer.writeheader()
    for row in comparison["by_agent_seed_scenario"]:
        writer.writerow({k: "unavailable" if v is None else v for k, v in row.items()})
    return out.getvalue()


def _fmt(value, pct=False) -> str:
    if value is None:
        return "n/a"
    return f"{value:.0%}" if pct else f"{value:g}" if isinstance(value, (int, float)) else str(value)


def _table(rows: list[dict], keys: list[tuple[str, str]]) -> str:
    lines = ["| " + " | ".join(t for _, t in keys) + " |", "|" + "---|" * len(keys)]
    for row in rows:
        cells = [_fmt(round(row[k], 4) if isinstance(row[k], float) else row[k], k.endswith("_rate"))
                 for k, _ in keys]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def to_markdown(comparison: dict) -> str:
    metrics = [("success_rate", "Success"), ("mean_steps", "Mean steps"), ("mean_steps_successful", "Steps if solved"), ("recovery_rate", "Recovery"),
               ("mean_replans", "Replans"), ("mean_planner_calls", "Planner calls"), ("mean_prompt_chars", "Prompt chars"),
               ("mean_messages", "Messages"), ("mean_tokens", "Tokens"), ("mean_cost_usd", "USD/task"),
               ("mean_duration_ms", "ms"), ("mean_energy_remaining", "Energy left")]
    note = ""
    if "llm" not in comparison["planner_mode"]:
        note = ("> **Offline planner run.** No model was called, so tokens and API cost are 0 by "
                "construction. These figures compare control-loop design, not LLM planning quality. "
                "`recovery` counts only runs in which a fault actually occurred.\n\n")
    return "\n".join([
        "# Comparison report", "", note + "## Overall (all seeds and scenarios)", "",
        _table(comparison["by_agent"], [("agent_type", "Agent"), *metrics]), "",
        "## By fault scenario", "",
        _table(comparison["by_agent_scenario"],
               [("agent_type", "Agent"), ("scenario", "Scenario"), *metrics]), "",
        "## By seed and scenario", "",
        _table(comparison["by_agent_seed_scenario"],
               [("agent_type", "Agent"), ("seed", "Seed"), ("scenario", "Scenario"),
                ("success_rate", "Success"), ("mean_steps", "Mean steps")]), "",
        "## Autonomous replan distribution (replans: runs)", "", "```json",
        json.dumps(comparison["replan_distribution"], indent=2), "```", ""])
