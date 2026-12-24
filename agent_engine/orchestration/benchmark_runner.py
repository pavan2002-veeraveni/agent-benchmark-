"""Every architecture gets the same (seed, scenario, trial) grid and the same fault draws rule."""
from dataclasses import asdict, dataclass, field
from typing import Callable

from ..environment.fault_injection import SCENARIOS
from .agent_runner import MANDATORY, run_agent


@dataclass
class BenchmarkConfig:
    agents: list[str] = field(default_factory=lambda: list(MANDATORY))
    seeds: list[int] = field(default_factory=lambda: [1, 2, 3])
    scenarios: list[str] = field(default_factory=lambda: list(SCENARIOS))
    trials: int = 10
    planner: str = "offline"
    after_step: int = 5
    rate: float = 0.3

    def total(self) -> int:
        return len(self.agents) * len(self.seeds) * len(self.scenarios) * self.trials

    def to_dict(self) -> dict:
        return asdict(self)


def run_benchmark(config: BenchmarkConfig, on_result: Callable[[dict], None] | None = None) -> list[dict]:
    results = []
    for agent in config.agents:
        for seed in config.seeds:
            for scenario in config.scenarios:
                for trial in range(config.trials):
                    result = run_agent(agent, seed, scenario, trial, config.planner,
                                       config.after_step, config.rate)
                    results.append(result)
                    if on_result:
                        on_result(result)
    return results
