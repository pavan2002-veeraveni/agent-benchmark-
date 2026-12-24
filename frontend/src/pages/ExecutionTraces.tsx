import { useState } from "react";
import { AGENTS } from "../components/RunForm";
import { TraceView } from "../components/TraceView";
import { AgentBadge, Badge, Button, Card, EmptyState, Select, Status } from "../components/ui";
import { useApi } from "../hooks/useApi";
import type { Execution, Trace } from "../types";

export default function ExecutionTraces() {
  const [agent, setAgent] = useState("all");
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const list = useApi<{ total: number; items: Execution[] }>(
    `/executions?limit=25&offset=${page * 25}${agent === "all" ? "" : `&agent_type=${agent}`}`,
  );
  const trace = useApi<Trace>(`/traces/${selected}`, selected !== null);
  const total = list.data?.total ?? 0;

  return (
    <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.25fr)]">
      <Card
        title="Execution History"
        subtitle={`${total} stored run${total === 1 ? "" : "s"}`}
        action={
          <Select
            label="Filter"
            options={["all", ...AGENTS]}
            value={agent}
            onChange={(e) => { setAgent(e.target.value); setPage(0); }}
          />
        }
        className="h-fit lg:sticky lg:top-24"
      >
        <Status error={list.error} loading={list.isLoading} />
        <div className="table-wrap custom-scroll max-h-[65vh] overflow-auto">
          <table className="w-full text-xs">
            <thead className="sticky top-0 z-10">
              <tr><th>Architecture</th><th>Seed</th><th>Scenario</th><th>Status</th><th>Steps</th><th /></tr>
            </thead>
            <tbody>
              {list.data?.items.map((e) => (
                <tr
                  key={e.id}
                  onClick={() => setSelected(e.id)}
                  className={`cursor-pointer ${selected === e.id ? "bg-indigo-50/90 hover:bg-indigo-50" : ""}`}
                >
                  <td><AgentBadge type={e.agent_type} /></td>
                  <td className="font-mono font-semibold">{e.seed}</td>
                  <td className="font-mono text-slate-600">{e.scenario} <span className="text-slate-400">#{e.trial}</span></td>
                  <td>
                    <Badge tone={e.success ? "success" : "danger"}>{e.success ? "delivered" : "failed"}</Badge>
                  </td>
                  <td className="font-mono tabular-nums">{e.steps_taken}</td>
                  <td className="text-right">
                    <button
                      className="font-semibold text-indigo-600 hover:text-indigo-800"
                      onClick={(ev) => { ev.stopPropagation(); setSelected(e.id); }}
                    >
                      View →
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-3 flex items-center justify-between gap-2 text-xs text-slate-500">
          <span className="font-mono">
            Page {page + 1} of {Math.max(1, Math.ceil(total / 25))}
          </span>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage(page - 1)}>Previous</Button>
            <Button variant="outline" size="sm" disabled={(page + 1) * 25 >= total} onClick={() => setPage(page + 1)}>Next</Button>
          </div>
        </div>
      </Card>

      <div>
        <Status error={trace.error} loading={trace.isFetching} />
        {trace.data ? (
          <TraceView trace={trace.data} />
        ) : (
          <EmptyState
            title="Select an execution trace"
            description="Click any row on the left to inspect its plan revisions, injected faults, step-by-step actions, and multi-agent message bus log."
          />
        )}
      </div>
    </div>
  );
}
