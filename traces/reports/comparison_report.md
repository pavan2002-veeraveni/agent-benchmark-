# Comparison report

> **Offline planner run.** No model was called, so tokens and API cost are 0 by construction. These figures compare control-loop design, not LLM planning quality. `recovery` counts only runs in which a fault actually occurred.

## Overall (all seeds and scenarios)

| Agent | Success | Mean steps | Steps if solved | Recovery | Replans | Planner calls | Prompt chars | Messages | Tokens | USD/task | ms | Energy left |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reactive | 33% | 25.1083 | 11.325 | 31% | 0 | 0 | 0 | 0 | 0 | 0 | 0.4658 | 6.225 |
| goal | 52% | 15.2667 | 17.4194 | 0% | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.4818 | 16.0667 |
| autonomous | 85% | 17.6667 | 17.9902 | 69% | 0.8417 | 1.8417 | 1368.72 | 0 | 0 | 0 | 0.6241 | 13.6667 |
| multi | 98% | 19.15 | 18.7692 | 97% | 0 | 19.15 | 12911.7 | 58.7417 | 0 | 0 | 4.7868 | 12.1833 |

## By fault scenario

| Agent | Scenario | Success | Mean steps | Steps if solved | Recovery | Replans | Planner calls | Prompt chars | Messages | Tokens | USD/task | ms | Energy left |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reactive | none | 33% | 24.6667 | 10 | n/a | 0 | 0 | 0 | 0 | 0 | 0 | 0.3511 | 6.6667 |
| reactive | action_fault | 33% | 25.1 | 11.3 | 29% | 0 | 0 | 0 | 0 | 0 | 0 | 0.5755 | 6.2333 |
| reactive | sensor_fault | 33% | 24.6667 | 10 | 31% | 0 | 0 | 0 | 0 | 0 | 0 | 0.6603 | 6.6667 |
| reactive | goal_change | 33% | 26 | 14 | 33% | 0 | 0 | 0 | 0 | 0 | 0 | 0.2764 | 5.3333 |
| goal | none | 100% | 17.6667 | 17.6667 | n/a | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.5249 | 13.6667 |
| goal | action_fault | 7% | 8.0667 | 10 | 0% | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.4175 | 23.2667 |
| goal | sensor_fault | 100% | 17.6667 | 17.6667 | n/a | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.5187 | 13.6667 |
| goal | goal_change | 0% | 17.6667 | n/a | 0% | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.466 | 13.6667 |
| autonomous | none | 100% | 17.6667 | 17.6667 | n/a | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.4467 | 13.6667 |
| autonomous | action_fault | 40% | 14.6667 | 12.9167 | 36% | 2.3667 | 3.3667 | 2759.53 | 0 | 0 | 0 | 1.0137 | 16.6667 |
| autonomous | sensor_fault | 100% | 17.6667 | 17.6667 | n/a | 0 | 1 | 668.667 | 0 | 0 | 0 | 0.4428 | 13.6667 |
| autonomous | goal_change | 100% | 20.6667 | 20.6667 | 100% | 1 | 2 | 1378 | 0 | 0 | 0 | 0.5932 | 10.6667 |
| multi | none | 100% | 17.6667 | 17.6667 | n/a | 0 | 17.6667 | 11709.3 | 53 | 0 | 0 | 3.7268 | 13.6667 |
| multi | action_fault | 90% | 22.9333 | 21.7037 | 89% | 0 | 22.9333 | 16085.1 | 68.8 | 0 | 0 | 5.0966 | 8.4 |
| multi | sensor_fault | 100% | 17.6667 | 17.6667 | 100% | 0 | 17.6667 | 11709.3 | 58.1667 | 0 | 0 | 4.0941 | 13.6667 |
| multi | goal_change | 100% | 18.3333 | 18.3333 | 100% | 0 | 18.3333 | 12143 | 55 | 0 | 0 | 6.2297 | 13 |

## By seed and scenario

| Agent | Seed | Scenario | Success | Mean steps |
|---|---|---|---|---|
| reactive | 1 | none | 100% | 10 |
| reactive | 1 | action_fault | 100% | 11.3 |
| reactive | 1 | sensor_fault | 100% | 10 |
| reactive | 1 | goal_change | 100% | 14 |
| reactive | 2 | none | 0% | 30 |
| reactive | 2 | action_fault | 0% | 30 |
| reactive | 2 | sensor_fault | 0% | 30 |
| reactive | 2 | goal_change | 0% | 30 |
| reactive | 3 | none | 0% | 34 |
| reactive | 3 | action_fault | 0% | 34 |
| reactive | 3 | sensor_fault | 0% | 34 |
| reactive | 3 | goal_change | 0% | 34 |
| goal | 1 | none | 100% | 10 |
| goal | 1 | action_fault | 20% | 8.3 |
| goal | 1 | sensor_fault | 100% | 10 |
| goal | 1 | goal_change | 0% | 10 |
| goal | 2 | none | 100% | 19 |
| goal | 2 | action_fault | 0% | 8.7 |
| goal | 2 | sensor_fault | 100% | 19 |
| goal | 2 | goal_change | 0% | 19 |
| goal | 3 | none | 100% | 24 |
| goal | 3 | action_fault | 0% | 7.2 |
| goal | 3 | sensor_fault | 100% | 24 |
| goal | 3 | goal_change | 0% | 24 |
| autonomous | 1 | none | 100% | 10 |
| autonomous | 1 | action_fault | 100% | 11.3 |
| autonomous | 1 | sensor_fault | 100% | 10 |
| autonomous | 1 | goal_change | 100% | 15 |
| autonomous | 2 | none | 100% | 19 |
| autonomous | 2 | action_fault | 20% | 16.8 |
| autonomous | 2 | sensor_fault | 100% | 19 |
| autonomous | 2 | goal_change | 100% | 21 |
| autonomous | 3 | none | 100% | 24 |
| autonomous | 3 | action_fault | 0% | 15.9 |
| autonomous | 3 | sensor_fault | 100% | 24 |
| autonomous | 3 | goal_change | 100% | 26 |
| multi | 1 | none | 100% | 10 |
| multi | 1 | action_fault | 100% | 11.3 |
| multi | 1 | sensor_fault | 100% | 10 |
| multi | 1 | goal_change | 100% | 10 |
| multi | 2 | none | 100% | 19 |
| multi | 2 | action_fault | 100% | 25 |
| multi | 2 | sensor_fault | 100% | 19 |
| multi | 2 | goal_change | 100% | 20 |
| multi | 3 | none | 100% | 24 |
| multi | 3 | action_fault | 70% | 32.5 |
| multi | 3 | sensor_fault | 100% | 24 |
| multi | 3 | goal_change | 100% | 25 |

## Autonomous replan distribution (replans: runs)

```json
{
  "seed1/none": {
    "0": 10
  },
  "seed1/action_fault": {
    "0": 2,
    "1": 4,
    "2": 3,
    "3": 1
  },
  "seed1/sensor_fault": {
    "0": 10
  },
  "seed1/goal_change": {
    "1": 10
  },
  "seed2/none": {
    "0": 10
  },
  "seed2/action_fault": {
    "1": 1,
    "3": 9
  },
  "seed2/sensor_fault": {
    "0": 10
  },
  "seed2/goal_change": {
    "1": 10
  },
  "seed3/none": {
    "0": 10
  },
  "seed3/action_fault": {
    "3": 10
  },
  "seed3/sensor_fault": {
    "0": 10
  },
  "seed3/goal_change": {
    "1": 10
  }
}
```
