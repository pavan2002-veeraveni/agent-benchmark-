# Architecture

```mermaid
flowchart TD
  U[User] --> F[React frontend]
  F -->|REST /api/v1| B[FastAPI backend]
  B --> A[Authentication and roles]
  B --> S[Benchmark service]
  B --> N[Analytics queries]
  B --> P[(PostgreSQL)]
  S --> O[Agent orchestrator]
  S --> P
  N --> P
  O --> R[Reactive]
  O --> G[Goal-based]
  O --> X[Autonomous]
  O --> M[Multi-agent]
  M --> SC[Scout] --> PL[Planner] --> AC[Actor]
  R & G & X & AC --> W[Shared gridworld]
  W --> FI[Fault injection]
  G & X & PL --> PN[Planner interface: offline search or LLM via runtime.py]
```

## Decisions
| Decision | Reason |
|---|---|
| `agent_engine` imports nothing from FastAPI | Runs from the CLI and is testable alone |
| Two planners behind one interface | The benchmark is reproducible and free offline; an LLM can be switched on |
| Fault injection lives inside the environment | Identical for every architecture |
| One background worker thread, no Redis | Enough for a single-node assessment; jobs interrupted by restart are marked failed |
| The browser never talks to PostgreSQL | The diagram's database-to-frontend arrow is served through the API |
| Signed tokens and PBKDF2 from the standard library | Authentication without extra dependencies |
| Hand-written shadcn-style components | No generator step |
