"""Dashboard figures, computed in SQL from stored executions."""
from sqlalchemy import Float, Integer, cast, distinct, func, select
from sqlalchemy.orm import Session

from ..models import db as m


def overview(db: Session) -> dict:
    E, M = m.AgentExecution, m.AgentMetric
    rate = func.avg(cast(cast(E.success, Integer), Float))

    def metric(name: str, agent: str | None = None):
        """Average of a stored metric; None if there is no data or any value is unavailable."""
        query = select(func.avg(M.value), func.count(), func.count(M.value)).where(M.name == name)
        if agent:
            query = query.join(E, E.id == M.execution_id).where(E.agent_type == agent)
        average, rows, known = db.execute(query).one()
        return average if rows and rows == known else None

    def recovery(agent: str | None = None):
        query = select(func.avg(M.value)).where(M.name == "recovered")  # NULL = no fault occurred
        if agent:
            query = query.join(E, E.id == M.execution_id).where(E.agent_type == agent)
        return db.scalar(query)

    experiments = db.scalar(select(func.count()).select_from(m.Experiment))
    total, success, steps = db.execute(select(func.count(), rate, func.avg(E.steps_taken))).one()
    agents = [
        {"agent_type": a, "executions": n, "success_rate": s, "mean_steps": float(st),
         "mean_cost_usd": metric("cost_usd", a), "recovery_rate": recovery(a)}
        for a, n, s, st in db.execute(
            select(E.agent_type, func.count(distinct(E.id)), rate, func.avg(E.steps_taken))
            .group_by(E.agent_type).order_by(E.agent_type))
    ]
    return {"experiments": experiments, "executions": total, "success_rate": success,
            "mean_steps": None if steps is None else float(steps), "mean_cost_usd": metric("cost_usd"),
            "recovery_rate": recovery(), "agents": agents}
