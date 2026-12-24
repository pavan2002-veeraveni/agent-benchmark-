"""Planners: a deterministic offline search planner and an LLM planner behind one interface."""
import json
from dataclasses import dataclass

from . import runtime
from .environment.env import ACTIONS, Observation
from .environment.solver import shortest_plan

MAX_PLAN = 60
SYSTEM = (
    "You plan in a 5x5 grid world. (x,y): x grows right, y grows down. Walls block movement. A door "
    "needs the matching key. Pick up the parcel, take it to the goal, then 'drop'. Each action costs "
    f"1 energy. Allowed actions: {', '.join(ACTIONS)}. "
    'Reply only with JSON: {"plan": ["move right", "pick"]}. Give the shortest complete plan.'
)


@dataclass
class Plan:
    actions: list[str]
    input_tokens: int | None = 0
    output_tokens: int | None = 0
    prompt_chars: int = 0
    error: str | None = None


def parse_plan(text: str) -> list[str]:
    """Strict parsing of model output: JSON object, list of allow-listed strings, bounded length."""
    data = json.loads(text)
    plan = data.get("plan") if isinstance(data, dict) else None
    if not isinstance(plan, list) or len(plan) > MAX_PLAN:
        raise ValueError("expected {'plan': [...]} with at most 60 actions")
    actions = [a.strip().lower() if isinstance(a, str) else None for a in plan]
    if any(a not in ACTIONS for a in actions):
        raise ValueError("plan contains an action outside the allow-list")
    return actions


def _prompt(obs: Observation, context: str) -> str:
    return f"State: {json.dumps(obs.to_dict())}\nPrevious failures: {context or 'none'}"


class SearchPlanner:
    """Offline baseline. No model is called, so token usage and API cost are zero."""
    name = "offline"

    def plan(self, obs: Observation, context: str = "") -> Plan:
        chars = len(SYSTEM) + len(_prompt(obs, context))
        actions = shortest_plan(obs)
        if actions is None:
            return Plan([], prompt_chars=chars, error="no path to delivery from this state")
        return Plan(actions, prompt_chars=chars)


class LLMPlanner:
    name = "llm"

    def __init__(self, client=None):
        self.client = client

    def plan(self, obs: Observation, context: str = "") -> Plan:
        prompt = _prompt(obs, context)
        chars = len(SYSTEM) + len(prompt)
        try:
            reply = runtime.chat(SYSTEM, prompt, self.client)
        except Exception as exc:  # provider failures are a visible run failure, not a crash
            return Plan([], None, None, chars, f"LLM call failed: {type(exc).__name__}")
        try:
            actions, error = parse_plan(reply.text), None
        except ValueError as exc:
            actions, error = [], f"unusable model output: {exc}"
        return Plan(actions, reply.input_tokens, reply.output_tokens, chars, error)


def make_planner(mode: str):
    if mode == "offline":
        return SearchPlanner()
    if mode == "llm":
        return LLMPlanner()
    raise ValueError(f"unknown planner mode {mode!r}")
