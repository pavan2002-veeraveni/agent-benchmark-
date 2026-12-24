export type Pos = [number, number];
export interface WorldState {
  ok: boolean; step: number; error?: string; position: Pos; energy: number; keys: string[];
  carrying: string | null; goal: Pos; items: { pos: Pos; name: string }[];
  doors: { pos: Pos; colour: string; open: boolean }[]; walls: Pos[];
}
export interface Step {
  index: number; action: string; ok: boolean; result: string; error_type: string | null;
  energy: number; state: WorldState; observation: unknown;
  candidates?: { action: string; utility: number; progress: number; risk: number }[];
}
export interface Trace {
  execution_id: string; agent_type: string; seed: number; scenario: string; success: boolean;
  failure_reason: string | null; steps_taken: number; energy_remaining: number; replans: number;
  planner_mode?: string; duration_ms?: number;
  steps: Step[];
  plans: { revision: number; actions: string[]; validation_errors: string[]; planner_error: string | null; recorded_at_step: number }[];
  revisions: { revision: number; at_step: number; cause: string; diagnosis: string; energy?: number }[];
  messages: { id: string; sender: string; receiver: string; type: string; content: Record<string, unknown>; timestamp?: string }[];
  fault_events: { step: number; kind: string; detail: string }[];
}
export interface Execution {
  id: string; agent_type: string; seed: number; scenario: string; trial: number;
  success: boolean; steps_taken: number; replans: number; failure_reason: string | null;
  energy_remaining?: number; duration_ms?: number;
}
export type Row = Record<string, number | string | null>;
export interface Comparison {
  planner_mode: string[];
  by_agent: Row[];
  by_agent_scenario: Row[];
  by_agent_seed_scenario?: Row[];
  replan_distribution: Record<string, Record<string, number>>;
}
export interface Overview {
  experiments: number; executions: number; success_rate: number | null; mean_steps: number | null;
  mean_cost_usd: number | null; recovery_rate: number | null;
  agents: { agent_type: string; executions: number; success_rate: number; mean_steps: number; mean_cost_usd: number | null; recovery_rate: number | null }[];
}
export interface Guide {
  agent_type: string; name: string; mandatory?: boolean;
  core_mechanism?: string; must_not_have?: string; evidence?: string;
  choose_when: string; avoid_when: string; observability: string;
  fault_rate: string; complexity: string; coordination: string; budget: string;
}
export interface Task { seed: number; name: string; difficulty: string; energy: number; optimal_steps: number; state: WorldState }
export interface EnergyScarcityRow { slack: number; scenario: string; agent_type: string; success_rate: number; runs: number }
