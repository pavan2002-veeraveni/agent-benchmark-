from dataclasses import asdict

from agent_engine.analytics.metrics import execution_metrics
from agent_engine.environment.env import World
from agent_engine.environment.solver import shortest_plan
from agent_engine.environment.tasks import get_task
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import db as m


def create(db: Session, name: str, config: dict, total: int, status: str, kind: str = "benchmark"):
    experiment = m.Experiment(name=name, config=config, total=total, status=status, kind=kind)
    db.add(experiment)
    db.commit()
    return experiment


def task_row(db: Session, experiment_id: int, seed: int) -> m.BenchmarkTask:
    row = db.scalar(select(m.BenchmarkTask).filter_by(experiment_id=experiment_id, seed=seed))
    if row:
        return row
    definition = asdict(get_task(seed))
    for key in ("items", "doors"):  # JSON object keys must be strings
        definition[key] = {f"{x},{y}": v for (x, y), v in definition[key].items()}
    definition["walls"] = sorted(definition["walls"])
    row = m.BenchmarkTask(experiment_id=experiment_id, seed=seed, definition=definition,
                          optimal_steps=len(shortest_plan(World(seed).look())))
    db.add(row)
    db.flush()
    return row


def save_execution(db: Session, experiment_id: int, result: dict) -> None:
    """One transaction per execution: all of its rows are stored, or none are."""
    task = task_row(db, experiment_id, result["seed"])
    eid = result["execution_id"]
    db.add(m.AgentExecution(
        id=eid, experiment_id=experiment_id, task_id=task.id,
        **{k: result[k] for k in ("agent_type", "seed", "scenario", "trial", "planner_mode", "success",
                                  "failure_reason", "steps_taken", "energy_remaining", "replans",
                                  "duration_ms")}))
    db.flush()
    db.add_all(m.ExecutionStep(execution_id=eid, step_index=s["index"], action=s["action"][:64],
                               **{k: s[k] for k in ("ok", "result", "error_type", "energy", "state")})
               for s in result["steps"])
    db.add_all(m.AgentMessage(id=x["id"], execution_id=eid, sequence=i, sender=x["sender"],
                              receiver=x["receiver"], message_type=x["type"], content=x["content"],
                              sent_at=x["timestamp"]) for i, x in enumerate(result["messages"]))
    db.add_all(m.FaultEvent(execution_id=eid, **e) for e in result["fault_events"])
    db.add_all(m.ModelUsage(execution_id=eid, **u) for u in result["usage"])
    db.add_all(m.AgentMetric(execution_id=eid, name=k, value=None if v is None else float(v))
               for k, v in execution_metrics(result).items())
    db.add(m.ExecutionTrace(execution_id=eid, trace=result))


def list_all(db: Session, limit: int = 100):
    return db.scalars(select(m.Experiment).order_by(m.Experiment.id.desc()).limit(limit)).all()


def executions(db: Session, experiment_id: int | None = None, agent_type: str | None = None,
               limit: int = 100, offset: int = 0):
    query = select(m.AgentExecution)
    if experiment_id is not None:
        query = query.filter_by(experiment_id=experiment_id)
    if agent_type:
        query = query.filter_by(agent_type=agent_type)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    order = (m.AgentExecution.created_at.desc(), m.AgentExecution.id)
    return total, db.scalars(query.order_by(*order).limit(limit).offset(offset)).all()


def latest_comparison(db: Session) -> m.ComparisonResult | None:
    return db.scalar(select(m.ComparisonResult).order_by(m.ComparisonResult.id.desc()).limit(1))


def row_dict(row) -> dict:
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}
