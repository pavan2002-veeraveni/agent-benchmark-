from typing import Literal

from agent_engine.environment.env import ACTIONS
from agent_engine.environment.fault_injection import SCENARIOS
from pydantic import BaseModel, ConfigDict, Field, field_validator

AgentType = Literal["reactive", "goal", "autonomous", "multi", "utility"]
Scenario = Literal[SCENARIOS]
Planner = Literal["offline", "llm"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Strict):
    username: str = Field(max_length=64)
    password: str = Field(max_length=128)


class NewUser(Strict):
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=10, max_length=128)
    role: Literal["viewer", "operator", "admin"]


class BenchmarkRequest(Strict):
    name: str = Field("benchmark", min_length=1, max_length=120)
    agents: list[AgentType] = Field(["reactive", "goal", "autonomous", "multi"], min_length=1, max_length=5)
    seeds: list[Literal[1, 2, 3]] = Field([1, 2, 3], min_length=1, max_length=3)
    scenarios: list[Scenario] = Field(list(SCENARIOS), min_length=1, max_length=4)
    trials: int = Field(10, ge=1, le=50)
    planner: Planner = "offline"
    after_step: int = Field(5, ge=0, le=60)
    rate: float = Field(0.3, ge=0, le=1)
    experiment_id: int | None = None

    @field_validator("agents", "seeds", "scenarios")
    @classmethod
    def unique(cls, values):
        return list(dict.fromkeys(values))


class RunRequest(Strict):
    seed: Literal[1, 2, 3] = 1
    scenario: Scenario = "none"
    trial: int = Field(0, ge=0, le=10_000)
    planner: Planner = "offline"
    after_step: int = Field(5, ge=0, le=60)
    rate: float = Field(0.3, ge=0, le=1)
    energy: int | None = Field(None, ge=1, le=100)


class EnvInit(Strict):
    seed: Literal[1, 2, 3] = 1
    scenario: Scenario = "none"
    trial: int = Field(0, ge=0, le=10_000)
    after_step: int = Field(5, ge=0, le=60)
    rate: float = Field(0.3, ge=0, le=1)


class EnvAction(Strict):
    action: Literal[ACTIONS]
