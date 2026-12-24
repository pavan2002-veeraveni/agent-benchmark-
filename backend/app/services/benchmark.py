"""Background benchmark jobs and single runs. The engine itself knows nothing about this layer."""
import logging
import os
from concurrent.futures import ThreadPoolExecutor

from agent_engine.analytics.comparison import build_comparison
from agent_engine.orchestration.agent_runner import run_agent
from agent_engine.orchestration.benchmark_runner import BenchmarkConfig, run_benchmark
from sqlalchemy import update

from ..core.config import get_settings
from ..models import db as m
from ..repositories import experiments as repo

log = logging.getLogger("agentbench")
executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="benchmark")


def check_runnable(planner: str, total: int) -> None:
    if planner != "llm":
        return
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("planner 'llm' needs OPENAI_API_KEY on the server")
    if total > get_settings().llm_max_runs:
        raise ValueError(f"{total} LLM runs exceeds LLM_MAX_RUNS={get_settings().llm_max_runs}")


def run_job(experiment_id: int) -> None:
    with m.SessionLocal() as db:
        experiment = db.get(m.Experiment, experiment_id)
        try:
            experiment.status = "running"
            db.commit()

            def store(result: dict) -> None:
                repo.save_execution(db, experiment_id, result)
                experiment.completed += 1
                db.commit()

            results = run_benchmark(BenchmarkConfig(**experiment.config), store)
            db.add(m.ComparisonResult(experiment_id=experiment_id, comparison=build_comparison(results)))
            experiment.status = "completed"
            db.commit()
            log.info("experiment %s completed: %s executions", experiment_id, len(results))
        except Exception as exc:
            log.exception("experiment %s failed", experiment_id)
            db.rollback()
            experiment.status, experiment.error = "failed", f"{type(exc).__name__}: see server log"
            db.commit()


def run_single(db, agent_type: str, request: dict) -> dict:
    check_runnable(request["planner"], 1)
    result = run_agent(agent_type, **request)
    experiment = repo.create(db, f"single {agent_type} seed {request['seed']}", request, 1, "running",
                             kind="single")
    repo.save_execution(db, experiment.id, result)
    experiment.status, experiment.completed = "completed", 1
    db.commit()
    return result


def fail_orphans() -> None:
    """Jobs run in this process, so anything still active at startup was interrupted."""
    with m.SessionLocal() as db:
        db.execute(update(m.Experiment).where(m.Experiment.status.in_(["queued", "running"]))
                   .values(status="failed", error="interrupted by server restart"))
        db.commit()
