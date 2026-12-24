"""Scout -> Planner -> Actor team that shares nothing but messages on a bus.

Only the Scout can read the world and only the Actor can change it. The Planner has no world
reference. In LLM mode the Planner makes its own model call each round; Scout and Actor are
deterministic programs, since sensing and validation need no model.
"""
import uuid
from datetime import datetime, timezone

from ..environment.env import ACTIONS, Observation, World
from ..planning import make_planner
from .base import MAX_ACTIONS, Run


class MessageBus:
    def __init__(self, execution_id: str):
        self.execution_id = execution_id
        self.history: list[dict] = []
        self._queues: dict[str, list] = {}

    def send(self, sender: str, receiver: str, kind: str, content: dict, payload=None) -> None:
        message = {"id": str(uuid.uuid4()), "sender": sender, "receiver": receiver,
                   "timestamp": datetime.now(timezone.utc).isoformat(), "type": kind,
                   "content": content, "execution_id": self.execution_id}
        self.history.append(message)
        self._queues.setdefault(receiver, []).append((message, payload))

    def receive(self, who: str) -> list:
        return self._queues.pop(who, [])


class Scout:
    def __init__(self, world: World, bus: MessageBus):
        self._look, self.bus = world.look, bus

    def step(self) -> None:
        obs = self._look()
        self.bus.send("scout", "planner", "observation" if obs.ok else "sensor_error", obs.to_dict(), obs)


class Planner:
    def __init__(self, planner, bus: MessageBus, record: Run):
        self.planner, self.bus, self.record = planner, bus, record
        self.failures: list[str] = []

    def step(self) -> str | None:
        """Returns a fatal error, if any."""
        obs: Observation | None = None
        for message, payload in self.bus.receive("planner"):
            if message["type"] == "action_result" and not message["content"]["ok"]:
                self.failures.append(message["content"]["message"])
            elif message["type"] == "observation":
                obs = payload
        if obs is None:
            return None  # no usable reading this round; wait for the next one
        plan = self.planner.plan(obs, "; ".join(self.failures[-2:]))
        self.record.record_usage("planner", plan)
        if plan.error or not plan.actions:
            return plan.error or "planner returned no action"
        sub_goal = f"need key, goal {list(obs.goal)}" if obs.doors and not obs.keys else (
            f"deliver to {list(obs.goal)}" if obs.carrying else "collect parcel")
        self.bus.send("planner", "actor", "instruction",
                      {"action": plan.actions[0], "sub_goal": sub_goal, "energy_seen": obs.energy})
        return None


class Actor:
    def __init__(self, bus: MessageBus, record: Run):
        self.bus, self.record = bus, record

    def step(self) -> None:
        for message, _ in self.bus.receive("actor"):
            action = message["content"].get("action")
            if action not in ACTIONS:
                self.bus.send("actor", "planner", "action_result",
                              {"action": action, "ok": False, "message": "rejected: not an allowed action"})
                continue
            result = self.record.act(action)
            self.bus.send("actor", "planner", "action_result",
                          {"action": action, "ok": result.ok, "message": result.message})


def run(world: World, planner=None) -> dict:
    planner = planner or make_planner("offline")
    record = Run("multi", world, planner.name)
    bus = MessageBus(record.id)
    scout, brain, actor = Scout(world, bus), Planner(planner, bus, record), Actor(bus, record)
    failure, rounds = None, 0
    while rounds < MAX_ACTIONS and not world.delivered and world.energy > 0 and not record.timed_out():
        rounds += 1
        scout.step()
        failure = brain.step()
        if failure:
            break
        actor.step()
    record.messages = bus.history
    result = record.finish(failure or ("out of energy" if world.energy <= 0 else "round limit reached"))
    result["rounds"] = rounds
    return result
