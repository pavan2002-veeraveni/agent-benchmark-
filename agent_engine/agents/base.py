"""Run recording shared by the agents. It holds the log only, never decision logic."""
import time
import uuid

from ..environment.env import ActionResult, Observation, World

MAX_ACTIONS = 60
MAX_SENSOR_RETRIES = 8
TIMEOUT_SECONDS = 120


class Run:
    def __init__(self, agent_type: str, world: World, planner_mode: str = "none"):
        self.id = str(uuid.uuid4())
        self.agent_type, self.world, self.planner_mode = agent_type, world, planner_mode
        self.steps: list[dict] = []
        self.plans: list[dict] = []
        self.revisions: list[dict] = []
        self.messages: list[dict] = []
        self.usage: list[dict] = []
        self.started = time.perf_counter()

    def timed_out(self) -> bool:
        return time.perf_counter() - self.started > TIMEOUT_SECONDS

    def act(self, action: str, observation: Observation | None = None) -> ActionResult:
        result = self.world.act(action)
        self.steps.append({
            "index": len(self.steps), "action": action, "ok": result.ok, "result": result.message,
            "error_type": result.error_type, "energy": self.world.energy,
            "observation": observation.to_dict() if observation else None,
            "state": self.world.snapshot().to_dict(),
        })
        return result

    def look_with_retry(self) -> Observation:
        obs = self.world.look()
        for _ in range(MAX_SENSOR_RETRIES):
            if obs.ok:
                break
            obs = self.world.look()
        return obs

    def record_plan(self, plan, revision: int, errors: list[str], obs: Observation) -> None:
        self.plans.append({"revision": revision, "actions": plan.actions, "validation_errors": errors,
                           "planner_error": plan.error, "recorded_at_step": obs.step,
                           "observation": obs.to_dict()})
        self.record_usage("planner", plan)

    def record_usage(self, role: str, plan) -> None:
        self.usage.append({"role": role, "planner": self.planner_mode, "input_tokens": plan.input_tokens,
                           "output_tokens": plan.output_tokens, "prompt_chars": plan.prompt_chars})

    def finish(self, failure_reason: str | None = None, blocked_at: dict | None = None) -> dict:
        ok = self.world.delivered
        return {
            "execution_id": self.id, "agent_type": self.agent_type, "seed": self.world.seed,
            "trial": self.world.trial, "planner_mode": self.planner_mode,
            "fault_config": self.world.faults.to_dict(), "success": ok,
            "failure_reason": None if ok else failure_reason or "action limit reached",
            "blocked_at": blocked_at, "steps_taken": self.world.step,
            "energy_remaining": self.world.energy, "replans": len(self.revisions),
            "duration_ms": round((time.perf_counter() - self.started) * 1000, 3),
            "steps": self.steps, "plans": self.plans, "revisions": self.revisions,
            "messages": self.messages, "fault_events": self.world.events, "usage": self.usage,
        }
