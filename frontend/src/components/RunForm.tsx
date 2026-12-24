import { Select } from "./ui";

export interface RunConfig { agent: string; seed: number; scenario: string; trial: number }
export const AGENTS = ["reactive", "goal", "autonomous", "multi", "utility"];
export const SCENARIOS = ["none", "action_fault", "sensor_fault", "goal_change"];

export function RunForm({ value, onChange, agentless = false }: { value: RunConfig; onChange: (v: RunConfig) => void; agentless?: boolean }) {
  return (
    <div className="flex flex-wrap items-end gap-3.5">
      {!agentless && (
        <Select
          label="Architecture"
          options={AGENTS}
          value={value.agent}
          onChange={(e) => onChange({ ...value, agent: e.target.value })}
        />
      )}
      <Select
        label="Task seed"
        options={[1, 2, 3]}
        value={value.seed}
        onChange={(e) => onChange({ ...value, seed: +e.target.value })}
      />
      <Select
        label="Fault injection"
        options={SCENARIOS}
        value={value.scenario}
        onChange={(e) => onChange({ ...value, scenario: e.target.value })}
      />
      <label className="flex flex-col gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
        Trial (fault draw)
        <input
          type="number"
          min={0}
          max={10000}
          value={value.trial}
          onChange={(e) => onChange({ ...value, trial: +e.target.value })}
          className="input-field w-28 py-1.5 font-mono tabular-nums"
        />
      </label>
    </div>
  );
}
