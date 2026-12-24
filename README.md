# Topic 7: Agent Benchmarking Platform

Four agent architectures (plus a utility-based bonus) on one 5x5 gridworld with locked doors, an energy
budget and fault injection, with a FastAPI backend, PostgreSQL storage and a React dashboard.

**Features:** three seeded tasks; action, sensor and goal-change faults; bounded autonomous replanning;
message-passing team; benchmark runner with JSON/CSV/Markdown reports; trace export; sign-in with roles.

**Stack:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, PostgreSQL 16; React, TypeScript, Vite, Tailwind,
Recharts, TanStack Query. Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Setup
Prerequisites: Python 3.11+ (developed on 3.13), Node 22, PostgreSQL 16. Or just Docker:
[docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md).

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                    # replace every <placeholder>
createuser -P agent && createdb -O agent agentbench     # or any PostgreSQL 16; match DATABASE_URL
```

## Run
```bash
# macOS / Linux, from the repository root
export PYTHONPATH=.:backend
alembic upgrade head
uvicorn app.main:app --port 8000
# second terminal
cd frontend && npm ci && npm run dev                    # http://localhost:5173
```
Windows PowerShell: `$env:PYTHONPATH=".;backend"` instead of `export`.

## Each task, from the command line (no database needed)
```bash
python -m agent_engine.compare --agent reactive   --seed 2
python -m agent_engine.compare --agent goal       --seed 2 --scenario action_fault
python -m agent_engine.compare --agent autonomous --seed 2 --scenario action_fault
python -m agent_engine.compare --agent multi      --seed 3
python -m agent_engine.compare --agent utility    --seed 3
python -m agent_engine.compare                          # full benchmark, reports and sample traces
```

## LLM planner
Set `OPENAI_API_KEY`, `LLM_MODEL` and the two price variables in your shell (the CLI does not read `.env`;
the backend does not export `.env` to the engine either), then add `--planner llm --trials 1`.
This makes paid calls. **The LLM path is tested with a fake client only; it has not been run against a real model.**

## Tests
```bash
createdb -O agent agentbench_test      # this database is wiped by the tests
TEST_DATABASE_URL=postgresql+psycopg://agent:PASSWORD@localhost:5432/agentbench_test pytest
cd frontend && npm test && npm run build
```

## Traces and results
Sample traces are in `traces/`; export any run from the Traces page or `GET /api/v1/traces/{id}`.
`autonomous_revises_after_locked_door.json` is a **scripted demonstration**: its first plan deliberately
ignores the key, because the offline planner would never walk into the door. The multi-agent message log
is in `multi_agent_success_message_log.json`.

To read results: compare "steps if solved", not only mean steps; recovery counts faulted runs only; offline
cost is 0 because no model is called. See [docs/RESULTS_ANALYSIS.md](docs/RESULTS_ANALYSIS.md) and
[docs/SELECTION_GUIDE.md](docs/SELECTION_GUIDE.md).

## Reflection
Building the four architectures against one environment showed that the differences between them are
mostly differences in when they look. The reactive agent looks constantly but remembers nothing, so it
solves the open task and repeats the same refused move at a locked door until its energy is gone. The
goal-based agent looks once. That makes it cheap and optimal in a stable world, and helpless when a tool
fails or the goal moves. The autonomous agent looks again only when something breaks, which handled every
goal change with a single extra planner call, but its three-replan limit became the binding constraint
when failures were frequent on the longer tasks. The multi-agent team was the most reliable, yet the
credit belongs to re-observing every round rather than to having three roles: a single utility-based agent
matched it in the scarce-energy experiment without a planner-call loop, although it leans on search for its progress estimate. Its price is about an order of magnitude
more planner calls than the autonomous agent, plus message traffic.

Two cautions shaped how I read the numbers. First, the offline planner is a search algorithm that never
reasons wrongly, so these results measure control-loop design, not language-model quality, and the cost
column is empty until a real model is run. Second, small design choices changed the conclusions: an early
goal-change fault moved the goal somewhere easier and made the reactive agent look excellent. Fixing the
task mattered more than tuning any agent. It also showed why each result should be traced back to individual
runs before it is believed, especially when comparing steps across runs that stopped early on faults.

My selection rule is to start with the simplest loop that can observe what it needs, add replanning when
failures are real, and add roles only when responsibilities or audit trails truly need to be separated.
