# Codebase analysis

## What was supplied
The Topic 7 assessment, a build brief, a target folder tree and an architecture diagram.
**No existing repository, `runtime.py`, Topic 2 gridworld or Topics 1-3 code was supplied**, so nothing
could be inspected or reused, and compatibility with Topics 1-3 is **not verified**.

## Reusable components
Only the assessment's starter code, used as a reference.

## Defects found in the starter code and how they are handled
| Starter behaviour | Effect | Here |
|---|---|---|
| Sensor fault drawn from `seed + step`; `look()` does not advance the step | A failed read fails forever on retry | Draw per call |
| Energy decremented before the check | The last unit of energy is unusable | Check, then consume |
| Executor stops only on `locked`, `wall`, `out of energy` | A tool error is ignored and the plan silently desynchronises | Any failed action blocks |
| One door at (3,3) on an open grid | The door can be walked around | Walls make keys mandatory |

## Integrating your own Topics 1-3 code
1. `agent_engine/runtime.py`: expose your client through `get_client()`; it needs an OpenAI-compatible
   `chat.completions.create`.
2. A Topic 2 gridworld: the agents depend only on `look()`, `act()`, `position`, `energy`, `goal` and `delivered`.
3. Re-run `pytest` after either change.

## Potential compatibility issues
Coordinate convention (here x right, y down), action strings (`move up`, `pick`, `drop`), Python 3.11+.

## Implementation sequence followed
Environment, agents, benchmark, backend and database, frontend, integration, documentation.
