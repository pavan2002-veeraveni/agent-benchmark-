"""Deterministic fault switch.

A draw depends on (seed, trial, tool, call number), so a run is reproducible, and a retried
call gets a fresh draw. (Drawing from the step number alone would make a failed sensor read
fail forever, because reading does not advance the step.)
"""
import random
from dataclasses import asdict, dataclass

SCENARIOS = ("none", "action_fault", "sensor_fault", "goal_change")


@dataclass(frozen=True)
class FaultConfig:
    sensor: bool = False
    action: bool = False
    goal_change: bool = False
    after_step: int = 5
    rate: float = 0.3

    def __post_init__(self):
        if not 0 <= self.rate <= 1 or self.after_step < 0:
            raise ValueError("rate must be in [0,1] and after_step >= 0")

    @classmethod
    def scenario(cls, name: str, after_step: int = 5, rate: float = 0.3) -> "FaultConfig":
        if name not in SCENARIOS:
            raise ValueError(f"unknown fault scenario {name!r}; expected one of {SCENARIOS}")
        return cls(sensor=name == "sensor_fault", action=name == "action_fault",
                   goal_change=name == "goal_change", after_step=after_step, rate=rate)

    def to_dict(self) -> dict:
        return asdict(self)


class FaultInjector:
    def __init__(self, config: FaultConfig, seed: int, trial: int):
        self.config, self.seed, self.trial = config, seed, trial
        self._calls = {"sensor": 0, "action": 0}

    def should_fail(self, tool: str, step: int) -> bool:
        if not getattr(self.config, tool) or step <= self.config.after_step:
            return False
        self._calls[tool] += 1
        key = f"{self.seed}:{self.trial}:{tool}:{self._calls[tool]}"
        return random.Random(key).random() < self.config.rate
