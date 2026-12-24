# Benchmark methodology

- Grid: 4 architectures x 3 seeds x 4 scenarios x 10 trials = 480 runs.
- Scenarios: `none`; `action_fault` and `sensor_fault` (30% per call after step 5); `goal_change`
  (the goal moves once, after step 5).
- Fault draws are keyed on (seed, trial, tool, call number): reproducible, and the same rule for every
  agent. Agents make different calls, so they do not meet faults at identical moments.
- Offline planner: deterministic breadth-first search over the observed state.

## Metric definitions
- success: parcel delivered. mean steps: all runs; "steps if solved" covers successes only, because an
  agent that stops early looks cheap.
- recovery rate: successes among runs where at least one fault event occurred. It does not prove the
  agent did anything clever: a reactive agent that simply retries also counts.
- planner calls and prompt characters: measured; they indicate relative LLM spend but are not tokens or dollars.
- cost: 0 with no model call; with an LLM, reported tokens x configured prices; unavailable otherwise.
- execution time: local compute only in offline mode; varies between machines.

## Task optima
| Seed | Difficulty | Optimal steps | Energy |
|---|---|---|---|
| 1 | easy | 10 | 30 |
| 2 | intermediate | 19 | 30 |
| 3 | difficult | 24 | 34 |

These come from exhaustive search and are checked by replaying them in the environment (`pytest`).
The assessment asks for **hand-played** counts: use "Play it yourself" on the Simulator page and record yours.

Optimal paths (x right, y down):
1. R R pick D D D D R R drop
2. D D D D pick U U U U R R R R pick D D D D drop
3. D D R R pick D L L D pick U U U U R R R R pick D D D D drop

One optimal solution per seed; others may exist.

## Threats to validity
The offline planner never makes reasoning errors, so goal-based and autonomous look better at planning
than an LLM would. Three small tasks. Multi-agent has no retry cap while autonomous is capped at 3 replans.
