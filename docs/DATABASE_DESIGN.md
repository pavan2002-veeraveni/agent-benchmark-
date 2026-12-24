# Database design

```mermaid
erDiagram
  experiments ||--o{ benchmark_tasks : has
  experiments ||--o{ agent_executions : contains
  experiments ||--o| comparison_results : produces
  benchmark_tasks ||--o{ agent_executions : defines
  agent_executions ||--o{ execution_steps : has
  agent_executions ||--|| execution_traces : has
  agent_executions ||--o{ agent_messages : has
  agent_executions ||--o{ fault_events : has
  agent_executions ||--o{ agent_metrics : has
  agent_executions ||--o{ model_usage : has
  users
```

- `agent_metrics` is one row per (execution, name). `NULL` means unavailable or not applicable
  (`recovered` is NULL when no fault occurred), never zero.
- `execution_traces.trace` keeps the whole run as JSONB for export; the other tables are the queryable form.
- Foreign keys cascade and are indexed; checks constrain statuses, roles and `replans between 0 and 3`.

Commands: `alembic upgrade head`, `alembic revision --autogenerate -m "..."`, `alembic check`.
Schema dump: `database/schema.sql`.
