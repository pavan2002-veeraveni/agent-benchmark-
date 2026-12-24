import type { Trace } from "../types";
import { AgentBadge, Badge, Button, Card } from "./ui";

export function exportJson(trace: Trace) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(trace, null, 2)], { type: "application/json" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: `trace-${trace.execution_id}.json` });
  a.click();
  URL.revokeObjectURL(url);
}

const ROLE_COLORS: Record<string, string> = {
  scout: "bg-sky-100 text-sky-800 border-sky-200",
  planner: "bg-indigo-100 text-indigo-800 border-indigo-200",
  actor: "bg-emerald-100 text-emerald-800 border-emerald-200",
};

export function TraceView({ trace }: { trace: Trace }) {
  return (
    <div className="space-y-4">
      <Card
        className={trace.success ? "border-l-4 border-l-emerald-500" : "border-l-4 border-l-rose-500"}
        title="Execution Outcome"
        action={
          <Button variant="outline" size="sm" onClick={() => exportJson(trace)}>
            <svg className="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M7 10l5 5 5-5M12 15V3" />
            </svg>
            Export JSON
          </Button>
        }
      >
        <div className="flex flex-wrap items-center gap-2.5">
          <Badge tone={trace.success ? "success" : "danger"} className="text-xs px-3 py-1">
            {trace.success ? "✓ Delivered" : "✕ Failed"}
          </Badge>
          <AgentBadge type={trace.agent_type} />
          <Badge tone="neutral">Seed {trace.seed}</Badge>
          <Badge tone={trace.scenario === "none" ? "neutral" : "warning"}>{trace.scenario}</Badge>
        </div>

        {!trace.success && trace.failure_reason && (
          <p className="mt-2.5 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm font-medium text-rose-800">
            {trace.failure_reason}
          </p>
        )}

        <div className="mt-3 grid grid-cols-2 gap-2.5 sm:grid-cols-4">
          {[
            ["Steps taken", trace.steps_taken],
            ["Energy left", trace.energy_remaining],
            ["Replans", trace.replans],
            ["Fault events", trace.fault_events.length],
          ].map(([label, val]) => (
            <div key={String(label)} className="rounded-lg border border-slate-100 bg-slate-50 px-3 py-2">
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">{label}</p>
              <p className="mt-0.5 font-mono text-base font-bold text-slate-900 tabular-nums">{val}</p>
            </div>
          ))}
        </div>

        <p className="mt-3 break-all font-mono text-[11px] text-slate-400">id: {trace.execution_id}</p>
      </Card>

      {trace.plans.length > 0 && (
        <Card
          title="Plan & Revisions"
          subtitle={`${trace.plans.length} plan${trace.plans.length === 1 ? "" : "s"} recorded · ${trace.revisions.length} replan${trace.revisions.length === 1 ? "" : "s"}`}
        >
          <div className="space-y-3">
            {trace.plans.map((p, i) => (
              <div key={i} className="space-y-2">
                {trace.revisions[i - 1] && (
                  <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900">
                    <span className="font-bold">Replan {i}</span> at step{" "}
                    <span className="font-mono font-semibold">{trace.revisions[i - 1].at_step}</span>:{" "}
                    <span className="font-semibold">{trace.revisions[i - 1].cause}</span> —{" "}
                    {trace.revisions[i - 1].diagnosis}
                  </div>
                )}
                <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
                  <div className="mb-1.5 flex items-center justify-between gap-2 text-xs">
                    <span className="font-bold text-slate-800">Plan {p.revision}</span>
                    <span className="font-mono text-[11px] text-slate-500">recorded at step {p.recorded_at_step}</span>
                  </div>
                  <div className="flex flex-wrap gap-1 font-mono text-[11px]">
                    {p.actions.length > 0 ? p.actions.map((a, idx) => (
                      <span key={idx} className="inline-flex items-center gap-1">
                        <span className="rounded border border-slate-200 bg-white px-1.5 py-0.5 text-slate-700 shadow-sm">{a}</span>
                        {idx < p.actions.length - 1 && <span className="text-slate-300">→</span>}
                      </span>
                    )) : <span className="text-slate-400">none</span>}
                  </div>
                  {[...p.validation_errors, p.planner_error].filter(Boolean).map((e) => (
                    <p key={e} className="mt-2 rounded border border-rose-200 bg-rose-50 px-2 py-1 text-xs font-medium text-rose-700">{e}</p>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {trace.fault_events.length > 0 && (
        <Card title="Injected Faults" subtitle="Fault events emitted by the shared environment">
          <ul className="space-y-2 text-xs">
            {trace.fault_events.map((f, i) => (
              <li key={i} className="flex items-start gap-2.5 rounded-lg border border-amber-200 bg-amber-50/80 px-3 py-2 text-amber-900">
                <Badge tone="warning">Step {f.step}</Badge>
                <div>
                  <span className="font-mono font-semibold">{f.kind}</span>
                  <span className="ml-2 text-amber-800">{f.detail}</span>
                </div>
              </li>
            ))}
          </ul>
        </Card>
      )}

      <Card title="Actions & Results" subtitle={`${trace.steps.length} executed steps`}>
        <div className="table-wrap custom-scroll max-h-80 overflow-auto">
          <table className="w-full text-xs">
            <thead className="sticky top-0 z-10">
              <tr><th>#</th><th>Action</th><th>Result</th><th>Pos</th><th>Energy</th></tr>
            </thead>
            <tbody>
              {trace.steps.map((s) => (
                <tr key={s.index} className={s.ok ? "" : "bg-rose-50/80 hover:bg-rose-50"}>
                  <td className="font-mono text-slate-500 tabular-nums">{s.index + 1}</td>
                  <td><code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] font-medium text-slate-800">{s.action}</code></td>
                  <td className={s.ok ? "text-slate-700" : "font-medium text-rose-700"}>
                    {s.result}
                    {s.candidates && s.candidates.length > 0 && (
                      <div className="mt-1 font-mono text-[10px] text-purple-700">
                        top U: {s.candidates.slice(0, 3).map((c) => `${c.action}(${c.utility})`).join(" · ")}
                      </div>
                    )}
                  </td>
                  <td className="font-mono text-slate-600 tabular-nums">({s.state.position.join(", ")})</td>
                  <td className="font-mono font-semibold text-slate-800 tabular-nums">{s.energy}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      {trace.messages.length > 0 && (
        <Card
          title={`Agent Message Bus (${trace.messages.length})`}
          subtitle="Explicit messages passed between Scout, Planner and Actor (no shared world reference in Planner)"
        >
          <ol className="custom-scroll max-h-80 space-y-2 overflow-auto pr-1">
            {trace.messages.map((m) => (
              <li key={m.id} className="rounded-lg border border-slate-200/80 bg-slate-50/70 p-2.5 text-xs">
                <div className="mb-1 flex flex-wrap items-center gap-1.5">
                  <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold uppercase ${ROLE_COLORS[m.sender] ?? "bg-slate-100 text-slate-700"}`}>
                    {m.sender}
                  </span>
                  <span className="text-slate-400">→</span>
                  <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold uppercase ${ROLE_COLORS[m.receiver] ?? "bg-slate-100 text-slate-700"}`}>
                    {m.receiver}
                  </span>
                  <Badge tone={m.type === "sensor_error" ? "warning" : "neutral"}>{m.type}</Badge>
                </div>
                <pre className="overflow-x-auto whitespace-pre-wrap break-words font-mono text-[11px] text-slate-600">
                  {JSON.stringify(m.content)}
                </pre>
              </li>
            ))}
          </ol>
        </Card>
      )}

      <Card title="Raw Observations">
        <details className="text-xs">
          <summary className="cursor-pointer font-medium text-indigo-600 hover:text-indigo-700">
            Show sensor percepts ({trace.steps.filter((s) => s.observation).length})
          </summary>
          <pre className="custom-scroll mt-3 max-h-80 overflow-auto rounded-lg bg-slate-900 p-3 font-mono text-[11px] text-emerald-300">
            {JSON.stringify(trace.steps.map((s) => s.observation).filter(Boolean), null, 2)}
          </pre>
        </details>
      </Card>
    </div>
  );
}
