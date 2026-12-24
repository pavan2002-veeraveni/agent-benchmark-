import json
import os
import uuid
from collections import OrderedDict
from pathlib import Path

from agent_engine.environment.env import World
from agent_engine.environment.fault_injection import FaultConfig
from agent_engine.environment.solver import shortest_plan
from agent_engine.environment.tasks import TASKS
from agent_engine.analytics.comparison import to_csv, to_markdown
from agent_engine.orchestration.agent_runner import AGENTS, MANDATORY
from agent_engine.orchestration.benchmark_runner import BenchmarkConfig
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..analytics.overview import overview
from ..core.config import get_settings
from ..core.security import hash_password, make_token, rate_limit, require, verify_password
from ..models import db as m
from ..models.db import get_db
from ..repositories import experiments as repo
from ..schemas.api import AgentType, BenchmarkRequest, EnvAction, EnvInit, Login, NewUser, RunRequest
from ..services import benchmark as service
from ..services.guide import GUIDE

public = APIRouter(prefix="/api/v1")
read = APIRouter(prefix="/api/v1", dependencies=[Depends(require("viewer"))])
write = APIRouter(prefix="/api/v1", dependencies=[Depends(require("operator")), Depends(rate_limit)])
SESSIONS: OrderedDict[str, World] = OrderedDict()
MAX_SESSIONS = 100


def ok(data) -> dict:
    return {"data": data}


def found(value, what: str):
    if value is None:
        raise HTTPException(404, f"{what} not found")
    return value


@public.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("select 1"))
    return ok({"status": "ok", "database": "ok", "auth_enabled": get_settings().auth_enabled})


@public.post("/auth/login", dependencies=[Depends(rate_limit)])
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(m.User).filter_by(username=body.username))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "wrong username or password")
    return ok({"token": make_token(user.username, user.role), "role": user.role})


@public.post("/users", status_code=201, dependencies=[Depends(require("admin"))])
def add_user(body: NewUser, db: Session = Depends(get_db)):
    if db.scalar(select(m.User).filter_by(username=body.username)):
        raise HTTPException(409, "username already exists")
    db.add(m.User(username=body.username, password_hash=hash_password(body.password), role=body.role))
    db.commit()
    return ok({"username": body.username, "role": body.role})


@read.get("/agents")
def agents():
    return ok([{"type": key, "name": v[0], "mechanism": v[1], "mandatory": key in MANDATORY}
               for key, v in AGENTS.items()])


@read.get("/tasks")
def tasks():
    return ok([{"seed": s, "name": t.name, "difficulty": t.difficulty, "energy": t.energy,
                "optimal_steps": len(shortest_plan(World(s).look())),
                "state": World(s).snapshot().to_dict()} for s, t in TASKS.items()])


@write.post("/agents/{agent_type}/execute", status_code=201)
def execute(agent_type: AgentType, body: RunRequest, db: Session = Depends(get_db)):
    return ok(service.run_single(db, agent_type, body.model_dump()))


def _config(body: BenchmarkRequest) -> BenchmarkConfig:
    return BenchmarkConfig(**body.model_dump(exclude={"name", "experiment_id"}))


@write.post("/experiments", status_code=201)
def create_experiment(body: BenchmarkRequest, db: Session = Depends(get_db)):
    config = _config(body)
    return ok(repo.row_dict(repo.create(db, body.name, config.to_dict(), config.total(), "created")))


@write.post("/benchmarks/run", status_code=202)
def run_benchmark(body: BenchmarkRequest, db: Session = Depends(get_db)):
    if body.experiment_id is not None:
        experiment = found(db.get(m.Experiment, body.experiment_id, with_for_update=True), "experiment")
        if experiment.status != "created":
            raise HTTPException(409, "experiment has already been run")
        service.check_runnable(experiment.config["planner"], experiment.total)
        experiment.status = "queued"
        db.commit()
    else:
        config = _config(body)
        service.check_runnable(config.planner, config.total())
        experiment = repo.create(db, body.name, config.to_dict(), config.total(), "queued")
    if os.getenv("VERCEL"):
        # Serverless functions freeze after responding, so run synchronously on Vercel.
        service.run_job(experiment.id)
        db.refresh(experiment)
        return ok({"id": experiment.id, "status": experiment.status, "total": experiment.total})
    service.executor.submit(service.run_job, experiment.id)
    return ok({"id": experiment.id, "status": "queued", "total": experiment.total})


@read.get("/experiments")
def experiments(db: Session = Depends(get_db)):
    return ok([repo.row_dict(e) for e in repo.list_all(db)])


@read.get("/experiments/{experiment_id}")
def experiment(experiment_id: int, db: Session = Depends(get_db)):
    return ok(repo.row_dict(found(db.get(m.Experiment, experiment_id), "experiment")))


@read.get("/benchmarks/{experiment_id}/status")
def status(experiment_id: int, db: Session = Depends(get_db)):
    e = found(db.get(m.Experiment, experiment_id), "benchmark")
    return ok({"id": e.id, "status": e.status, "completed": e.completed, "total": e.total, "error": e.error})


@read.get("/benchmarks/{experiment_id}/results")
def results(experiment_id: int, limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0),
            db: Session = Depends(get_db)):
    found(db.get(m.Experiment, experiment_id), "benchmark")
    total, rows = repo.executions(db, experiment_id, limit=limit, offset=offset)
    return ok({"total": total, "items": [repo.row_dict(r) for r in rows]})


def _comparison(db: Session, experiment_id: int) -> dict:
    row = db.scalar(select(m.ComparisonResult).filter_by(experiment_id=experiment_id))
    return found(row, "comparison (is the benchmark complete?)").comparison


@read.get("/benchmarks/{experiment_id}/comparison")
def comparison(experiment_id: int, format: str = Query("json", pattern="^(json|csv|md)$"),
               db: Session = Depends(get_db)):
    data = _comparison(db, experiment_id)
    if format == "csv":
        return PlainTextResponse(to_csv(data), media_type="text/csv")
    if format == "md":
        return PlainTextResponse(to_markdown(data), media_type="text/markdown")
    return ok(data)


@read.get("/executions")
def executions(agent_type: AgentType | None = None, experiment_id: int | None = None,
               limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0),
               db: Session = Depends(get_db)):
    total, rows = repo.executions(db, experiment_id, agent_type, limit, offset)
    return ok({"total": total, "items": [repo.row_dict(r) for r in rows]})


@read.get("/traces/{execution_id}")
def trace(execution_id: str, db: Session = Depends(get_db)):
    row = db.scalar(select(m.ExecutionTrace).filter_by(execution_id=execution_id))
    return ok(found(row, "trace").trace)


@read.get("/agents/{agent_type}/messages")
def messages(agent_type: AgentType, execution_id: str | None = None,
             limit: int = Query(200, ge=1, le=1000), db: Session = Depends(get_db)):
    query = (select(m.AgentMessage).join(m.AgentExecution)
             .where(m.AgentExecution.agent_type == agent_type))
    if execution_id:
        query = query.where(m.AgentMessage.execution_id == execution_id)
    order = (m.AgentMessage.created_at.desc(), m.AgentMessage.execution_id, m.AgentMessage.sequence)
    return ok([repo.row_dict(r) for r in db.scalars(query.order_by(*order).limit(limit))])


@read.get("/analytics/overview")
def analytics_overview(db: Session = Depends(get_db)):
    return ok(overview(db))


@read.get("/analytics/agent-comparison")
def agent_comparison(experiment_id: int | None = None, db: Session = Depends(get_db)):
    if experiment_id is not None:
        return ok({"experiment_id": experiment_id, "comparison": _comparison(db, experiment_id)})
    row = repo.latest_comparison(db)
    return ok(row and {"experiment_id": row.experiment_id, "comparison": row.comparison})


@read.get("/analytics/energy-scarcity")
def energy_scarcity_report():
    """Serve the Stretch Task experiment (Utility vs Goal/Autonomous/Multi under tight energy)."""
    report = Path(__file__).resolve().parents[3] / "traces" / "reports" / "energy_scarcity.json"
    if not report.exists():
        return ok([])
    return ok(json.loads(report.read_text(encoding="utf-8")))


@read.get("/architecture-guide")
def guide():
    return ok(GUIDE)


@write.post("/environment/initialize", status_code=201)
def initialize(body: EnvInit):
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = World(body.seed, FaultConfig.scenario(body.scenario, body.after_step, body.rate),
                                 body.trial)
    while len(SESSIONS) > MAX_SESSIONS:
        SESSIONS.popitem(last=False)
    return ok({"id": session_id, **_env_view(SESSIONS[session_id])})


def _env_view(world: World) -> dict:
    observation = world.look()  # goes through the sensor, so sensor faults are visible here too
    return {"observation": observation.to_dict(), "state": world.snapshot().to_dict(),
            "delivered": world.delivered, "events": world.events}


@read.get("/environment/{session_id}/state")
def state(session_id: str):
    return ok(_env_view(found(SESSIONS.get(session_id), "environment")))


@write.post("/environment/{session_id}/actions")
def act(session_id: str, body: EnvAction):
    world = found(SESSIONS.get(session_id), "environment")
    result = world.act(body.action)
    return ok({"result": {"ok": result.ok, "message": result.message, "error_type": result.error_type},
               **_env_view(world)})


routers = [public, read, write]
