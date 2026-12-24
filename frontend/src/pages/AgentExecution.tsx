import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Grid } from "../components/Grid";
import { RunForm, type RunConfig } from "../components/RunForm";
import { TraceView } from "../components/TraceView";
import { agentTheme, Badge, Button, Card, Status } from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { Trace } from "../types";

interface Agent { type: string; name: string; mechanism: string; mandatory: boolean }

const MUST_NOT: Record<string, string> = {
  reactive: "No plan or memory",
  goal: "No silent replanning",
  autonomous: "No human approval",
  multi: "Not one single prompt",
  utility: "Scores energy & risk",
};

export default function AgentExecution() {
  const [config, setConfig] = useState<RunConfig>({ agent: "multi", seed: 2, scenario: "none", trial: 0 });
  const agents = useApi<Agent[]>("/agents");
  const run = useMutation({ mutationFn: ({ agent, ...body }: RunConfig) => api<Trace>(`/agents/${agent}/execute`, body) });
  const last = run.data?.steps[run.data.steps.length - 1];

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-lg font-bold tracking-tight text-slate-900">Run an Agent Architecture</h2>
        <p className="text-xs text-slate-500">
          Select one of the five distinct implementations and execute it against the shared gridworld.
        </p>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {agents.data?.map((a) => {
          const active = config.agent === a.type;
          const t = agentTheme(a.type);
          return (
            <button
              key={a.type}
              onClick={() => setConfig({ ...config, agent: a.type })}
              className={`group relative flex flex-col items-start rounded-xl border bg-white p-4 text-left transition-all duration-150 ${
                active
                  ? `ring-2 ${t.ring} shadow-card-hover`
                  : "border-slate-200 shadow-sm hover:-translate-y-0.5 hover:border-slate-300 hover:shadow-card"
              }`}
            >
              <div className={`mb-2.5 flex w-full items-center justify-between gap-2`}>
                <span className={`h-2.5 w-2.5 rounded-full ${t.dot}`} />
                <Badge tone={a.mandatory ? "neutral" : "purple"}>{a.mandatory ? "Core" : "Bonus"}</Badge>
              </div>
              <p className="text-sm font-bold text-slate-900">{a.name}</p>
              <p className="mt-1 text-xs leading-relaxed text-slate-500">{a.mechanism}</p>
              {MUST_NOT[a.type] && (
                <span className={`mt-3 rounded-md border px-2 py-0.5 text-[10px] font-semibold ${t.bg} ${t.border} ${t.text}`}>
                  {MUST_NOT[a.type]}
                </span>
              )}
            </button>
          );
        })}
      </div>

      <Card title="Execution Parameters">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <RunForm value={config} onChange={setConfig} />
          <Button disabled={run.isPending} onClick={() => run.mutate(config)} className="bg-indigo-600 hover:bg-indigo-700">
            {run.isPending ? "Running…" : "Run agent"}
          </Button>
        </div>
      </Card>

      <Status error={agents.error ?? run.error} loading={run.isPending} />

      {run.data && (
        <div className="grid gap-5 lg:grid-cols-[24rem_1fr]">
          <Card title="Final World State" className="h-fit lg:sticky lg:top-24">
            {last && <Grid state={last.state} maxEnergy={config.seed === 3 ? 34 : 30} />}
          </Card>
          <TraceView trace={run.data} />
        </div>
      )}
    </div>
  );
}
