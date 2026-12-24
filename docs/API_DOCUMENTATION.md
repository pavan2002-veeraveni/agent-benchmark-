# API

Interactive OpenAPI docs: `http://localhost:8000/docs`. Success: `{"data": ...}`;
errors: `{"error": {"code", "message"}}`. Send `Authorization: Bearer <token>` when authentication is on.

| Method and path | Role |
|---|---|
| GET /api/v1/health, POST /api/v1/auth/login | public |
| POST /api/v1/users | admin |
| GET /api/v1/agents, /tasks, /architecture-guide | viewer |
| GET /api/v1/experiments, /experiments/{id}, /executions | viewer |
| GET /api/v1/benchmarks/{id}/status, /results, /comparison?format=json\|csv\|md | viewer |
| GET /api/v1/traces/{execution_id}, /agents/{agent_type}/messages | viewer |
| GET /api/v1/analytics/overview, /analytics/agent-comparison | viewer |
| GET /api/v1/environment/{id}/state | viewer |
| POST /api/v1/experiments, /benchmarks/run, /agents/{agent_type}/execute | operator |
| POST /api/v1/environment/initialize, /environment/{id}/actions | operator |
