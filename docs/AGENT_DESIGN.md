# Agent design

| Agent | State it keeps | Planner calls | Reaction to failure |
|---|---|---|---|
| Reactive | none | 0 | none; the same percept gives the same action |
| Goal-based | one plan | 1 | stops and records the blocking step |
| Autonomous | plan, failure history | 1 + replans (at most 4) | diagnose, replan from the current state |
| Multi-agent | private state per role | 1 per round | next round's observation |
| Utility (bonus) | count of failed (cell, action) | 0 | rescore next turn |

## Reactive: why it fails on the door tasks
Rules in order: item underfoot, pick; carrying at goal, drop; carrying, step toward goal; otherwise step
toward the parcel. On seed 2 it collects the parcel, then heads for (4,4). At (4,2) the rule says
`move down`; the door at (4,3) is locked. The percept does not change after the failure, so the same rule
fires until energy runs out. The key lies away from the goal, and nothing records that the door refused.
Seed 3 fails the same way. A hand-added "fetch the key" rule could solve a particular layout, but each new
dependency needs another rule; seed 3 has a two-key chain.

## Autonomous
The critic maps the error type to a diagnosis that goes into the next planning context. The world is never
reset. Recovery (a fault happened and the run still delivered) is reported separately from success.

## Multi-agent
Scout holds only `world.look`; Planner holds no world reference; Actor is the only caller of `world.act`.
Every exchange is a bus message with id, sender, receiver, timestamp, type, content and execution id.
In LLM mode only the Planner calls a model; Scout and Actor are deterministic programs.
**If your examiner expects three model-backed roles, this is the point to extend.**

## Utility
`U = 10*progress - 1 - 4*risk - 20*infeasible + 100*goal`, where progress is the change in shortest
remaining distance. Because that distance comes from search, this agent is well informed; its advantage
over the goal agent comes from re-deciding after each action.
