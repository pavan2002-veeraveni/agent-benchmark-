from datetime import datetime

from sqlalchemy import (CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint,
                        create_engine, func)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from ..core.config import get_settings


class Base(DeclarativeBase):
    type_annotation_map = {dict: JSONB, list: JSONB}


class Stamped:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


def _fk(target: str):
    return mapped_column(ForeignKey(target, ondelete="CASCADE"), index=True)


class User(Stamped, Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(16))
    __table_args__ = (CheckConstraint("role in ('viewer','operator','admin')", name="ck_user_role"),)


class Experiment(Stamped, Base):
    __tablename__ = "experiments"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(16), default="benchmark")
    status: Mapped[str] = mapped_column(String(16), default="created", index=True)
    config: Mapped[dict]
    total: Mapped[int] = mapped_column(default=0)
    completed: Mapped[int] = mapped_column(default=0)
    error: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        CheckConstraint("status in ('created','queued','running','completed','failed')", name="ck_exp_status"),
        CheckConstraint("kind in ('benchmark','single')", name="ck_exp_kind"),
    )


class BenchmarkTask(Stamped, Base):
    __tablename__ = "benchmark_tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    experiment_id: Mapped[int] = _fk("experiments.id")
    seed: Mapped[int]
    definition: Mapped[dict]
    optimal_steps: Mapped[int]
    __table_args__ = (UniqueConstraint("experiment_id", "seed", name="uq_task_seed"),)


class AgentExecution(Stamped, Base):
    __tablename__ = "agent_executions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    experiment_id: Mapped[int] = _fk("experiments.id")
    task_id: Mapped[int] = _fk("benchmark_tasks.id")
    agent_type: Mapped[str] = mapped_column(String(16))
    seed: Mapped[int]
    scenario: Mapped[str] = mapped_column(String(32))
    trial: Mapped[int]
    planner_mode: Mapped[str] = mapped_column(String(16))
    success: Mapped[bool]
    failure_reason: Mapped[str | None] = mapped_column(Text)
    steps_taken: Mapped[int]
    energy_remaining: Mapped[int]
    replans: Mapped[int]
    duration_ms: Mapped[float]
    __table_args__ = (
        Index("ix_exec_group", "agent_type", "seed", "scenario"),
        CheckConstraint("replans between 0 and 3", name="ck_exec_replans"),
        CheckConstraint("steps_taken >= 0 and energy_remaining >= 0", name="ck_exec_nonneg"),
    )


class ExecutionStep(Stamped, Base):
    __tablename__ = "execution_steps"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = _fk("agent_executions.id")
    step_index: Mapped[int]
    action: Mapped[str] = mapped_column(String(64))
    ok: Mapped[bool]
    result: Mapped[str] = mapped_column(Text)
    error_type: Mapped[str | None] = mapped_column(String(32))
    energy: Mapped[int]
    state: Mapped[dict]
    __table_args__ = (UniqueConstraint("execution_id", "step_index", name="uq_step"),)


class ExecutionTrace(Stamped, Base):
    __tablename__ = "execution_traces"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = mapped_column(
        ForeignKey("agent_executions.id", ondelete="CASCADE"), unique=True)
    trace: Mapped[dict]


class AgentMessage(Stamped, Base):
    __tablename__ = "agent_messages"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    execution_id: Mapped[str] = _fk("agent_executions.id")
    sequence: Mapped[int]
    sender: Mapped[str] = mapped_column(String(16))
    receiver: Mapped[str] = mapped_column(String(16))
    message_type: Mapped[str] = mapped_column(String(32))
    content: Mapped[dict]
    sent_at: Mapped[str] = mapped_column(String(40))


class FaultEvent(Stamped, Base):
    __tablename__ = "fault_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = _fk("agent_executions.id")
    step: Mapped[int]
    kind: Mapped[str] = mapped_column(String(32))
    detail: Mapped[str] = mapped_column(Text)


class AgentMetric(Stamped, Base):
    __tablename__ = "agent_metrics"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = _fk("agent_executions.id")
    name: Mapped[str] = mapped_column(String(40))
    value: Mapped[float | None]  # NULL means unavailable, never zero
    __table_args__ = (UniqueConstraint("execution_id", "name", name="uq_metric"),)


class ModelUsage(Stamped, Base):
    __tablename__ = "model_usage"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = _fk("agent_executions.id")
    role: Mapped[str] = mapped_column(String(16))
    planner: Mapped[str] = mapped_column(String(16))
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
    prompt_chars: Mapped[int]


class ComparisonResult(Stamped, Base):
    __tablename__ = "comparison_results"
    id: Mapped[int] = mapped_column(primary_key=True)
    experiment_id: Mapped[int] = mapped_column(
        ForeignKey("experiments.id", ondelete="CASCADE"), unique=True)
    comparison: Mapped[dict]


engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_db():
    with SessionLocal() as session:
        yield session
