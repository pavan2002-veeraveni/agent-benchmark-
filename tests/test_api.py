"""API and persistence tests against a real PostgreSQL database (TEST_DATABASE_URL)."""
import os
import time

import pytest

URL = os.getenv("TEST_DATABASE_URL")
if not URL:
    pytest.skip("set TEST_DATABASE_URL to run database tests", allow_module_level=True)
os.environ.update(DATABASE_URL=URL, AUTH_ENABLED="true", ADMIN_PASSWORD="test-password-123",
                  SECRET_KEY="test-only-key", RATE_LIMIT_PER_MINUTE="1000")

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import func, select  # noqa: E402

from app.core.security import make_token  # noqa: E402
from app.main import app  # noqa: E402
from app.models import db as m  # noqa: E402


@pytest.fixture(scope="module")
def client():
    m.Base.metadata.drop_all(m.engine)
    m.Base.metadata.create_all(m.engine)
    with TestClient(app) as c:
        token = c.post("/api/v1/auth/login", json={"username": "admin", "password": "test-password-123"})
        c.headers["Authorization"] = f"Bearer {token.json()['data']['token']}"
        yield c


def count(model):
    with m.SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(model))


def wait(client, eid):
    for _ in range(600):
        data = client.get(f"/api/v1/benchmarks/{eid}/status").json()["data"]
        if data["status"] in ("completed", "failed"):
            return data
        time.sleep(0.1)
    raise AssertionError("benchmark did not finish")


def test_authentication_and_roles(client):
    assert client.get("/api/v1/agents", headers={"Authorization": ""}).status_code == 401
    assert client.get("/api/v1/agents", headers={"Authorization": "Bearer x.y"}).status_code == 401
    viewer = {"Authorization": f"Bearer {make_token('v', 'viewer')}"}
    assert client.get("/api/v1/agents", headers=viewer).status_code == 200
    assert client.post("/api/v1/benchmarks/run", json={}, headers=viewer).status_code == 403
    expired = {"Authorization": f"Bearer {make_token('v', 'admin', ttl=-1)}"}
    assert client.get("/api/v1/agents", headers=expired).status_code == 401
    assert client.post("/api/v1/auth/login", json={"username": "admin", "password": "no"}).status_code == 401


@pytest.mark.parametrize("body", [{"trials": 0}, {"agents": ["x"]}, {"seeds": [4]}, {"rate": 2},
                                  {"unknown": 1}])
def test_validation(client, body):
    response = client.post("/api/v1/benchmarks/run", json=body)
    assert response.status_code == 422 and response.json()["error"]["message"]


def test_llm_without_key_is_refused(client, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert client.post("/api/v1/benchmarks/run", json={"planner": "llm"}).status_code == 400


def test_full_benchmark_persists_everything(client):
    body = {"seeds": [2], "scenarios": ["none", "action_fault"], "trials": 3}
    started = client.post("/api/v1/benchmarks/run", json=body)
    assert started.status_code == 202
    eid = started.json()["data"]["id"]
    assert wait(client, eid) | {"error": None} == {"id": eid, "status": "completed", "completed": 24,
                                                   "total": 24, "error": None}
    for model in (m.AgentExecution, m.ExecutionTrace):
        assert count(model) == 24
    for model in (m.ExecutionStep, m.AgentMessage, m.FaultEvent, m.AgentMetric, m.ModelUsage):
        assert count(model) > 0
    items = client.get(f"/api/v1/benchmarks/{eid}/results").json()["data"]["items"]
    multi = next(i for i in items if i["agent_type"] == "multi")
    trace = client.get(f"/api/v1/traces/{multi['id']}").json()["data"]
    messages = client.get(f"/api/v1/agents/multi/messages?execution_id={multi['id']}&limit=1000").json()["data"]
    assert [x["id"] for x in messages] == [x["id"] for x in trace["messages"]]
    comparison = client.get(f"/api/v1/benchmarks/{eid}/comparison").json()["data"]
    assert len(comparison["by_agent"]) == 4
    assert "reactive" in client.get(f"/api/v1/benchmarks/{eid}/comparison?format=csv").text
    overview = client.get("/api/v1/analytics/overview").json()["data"]
    assert overview["executions"] == 24 and overview["mean_cost_usd"] == 0
    stored = {a["agent_type"]: a["success_rate"] for a in overview["agents"]}
    assert stored == pytest.approx(
        {r["agent_type"]: r["success_rate"] for r in comparison["by_agent"]}, abs=1e-5)


def test_single_run_and_created_experiment(client):
    run = client.post("/api/v1/agents/autonomous/execute", json={"seed": 1})
    assert run.status_code == 201 and run.json()["data"]["success"]
    eid = client.post("/api/v1/experiments", json={"seeds": [1], "trials": 1}).json()["data"]["id"]
    assert client.post("/api/v1/benchmarks/run", json={"experiment_id": eid}).status_code == 202
    assert wait(client, eid)["status"] == "completed"
    assert client.post("/api/v1/benchmarks/run", json={"experiment_id": eid}).status_code == 409


def test_environment_session(client):
    env = client.post("/api/v1/environment/initialize", json={"seed": 1}).json()["data"]
    moved = client.post(f"/api/v1/environment/{env['id']}/actions", json={"action": "move right"}).json()
    assert moved["data"]["state"]["position"] == [1, 0]
    bad = client.post(f"/api/v1/environment/{env['id']}/actions", json={"action": "jump"})
    assert bad.status_code == 422
    assert client.get("/api/v1/environment/nope/state").status_code == 404
    assert client.get("/api/v1/traces/nope").status_code == 404
