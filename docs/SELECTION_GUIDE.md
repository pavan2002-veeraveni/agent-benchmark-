# Selection guide

| Task trait | Choose | Evidence from this benchmark (offline planner) |
|---|---|---|
| Current percept is sufficient, no ordering constraints | Reactive | 100% on seed 1 and 0 planner calls; 0% on the door seeds |
| Stable world, reliable tools, auditable plan wanted | Goal-based | 100% with no faults on 1 planner call; 7% under action faults, 0% after a goal change |
| Occasional failures or changing goals, tight budget | Autonomous | 100% after goal change with 2 calls; 40% under 30% action faults (replan cap) |
| Frequent failures, or roles needing separate permissions and audit | Multi-agent | 90% under action faults, at about 23 planner calls and 69 messages per run |
| Scarce energy combined with tool failures (bonus) | Utility-based | 79% at slack=8 with action faults vs 6% for Goal-based and 32% for Autonomous |

## By budget
Calls per task, lowest first: reactive 0, utility 0 (search heuristic), goal 1, autonomous 1-4, multi about 18-23.

## By observability
Reactive needs the percept to be sufficient. Goal-based needs it to stay true. Autonomous, utility-based, and
multi-agent re-observe, so they tolerate change.

## The point to defend
Multi-agent wins on reliability here because it **re-observes and re-decides every step**, not because it
has three roles: the single utility agent gets the same success rates in the scarcity experiment. Prefer
one closed-loop agent unless roles truly need different tools, permissions or models.
More sophistication is not automatically better: with no faults, goal-based matches every planning agent
at the lowest planner cost.
