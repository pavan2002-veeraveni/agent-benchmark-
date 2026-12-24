import { AgentBadge, agentTheme, Badge, Card, Status } from "../components/ui";
import { useApi } from "../hooks/useApi";
import type { Guide } from "../types";

export default function ArchitectureGuide() {
  const { data, error, isLoading } = useApi<Guide[]>("/architecture-guide");

  return (
    <div className="space-y-6">
      {/* Defensible Insight Hero */}
      <section className="hero-banner rounded-2xl p-6 text-white shadow-card">
        <Badge tone="info" className="mb-2 border-white/20 bg-white/10 text-sky-200">
          Selection Rule &amp; Key Finding
        </Badge>
        <h2 className="text-xl font-bold tracking-tight sm:text-2xl">
          Start simple — add replanning or roles only when measurements show the simpler loop fails.
        </h2>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-300">
          Multi-Agent wins on reliability here because it <b className="text-white">re-observes and re-decides every step</b>,
          not simply because it has three roles: the single Utility-Based agent achieves the same scarce-energy recovery
          without a planner-call loop. Prefer a single closed-loop agent unless roles truly need separate tools,
          permissions, or audit trails.
        </p>
      </section>

      <Status error={error} loading={isLoading} />

      {/* Differentiators Matrix (Rubric Table!) */}
      {data && data.length > 0 && (
        <Card
          title="What Must Differ Between Architectures"
          subtitle="Structural differences enforced directly in agent_engine/agents/"
        >
          <div className="table-wrap">
            <table className="w-full text-xs">
              <thead>
                <tr>
                  <th>Architecture</th>
                  <th>Core mechanism</th>
                  <th>Must NOT have</th>
                  <th>Budget / calls</th>
                  <th>Fault tolerance</th>
                </tr>
              </thead>
              <tbody>
                {data.map((g) => (
                  <tr key={g.agent_type}>
                    <td><AgentBadge type={g.agent_type} /></td>
                    <td className="font-medium text-slate-800">{g.core_mechanism ?? "—"}</td>
                    <td>
                      <span className="rounded border border-rose-200 bg-rose-50 px-2 py-0.5 text-[11px] font-medium text-rose-700">
                        {g.must_not_have ?? "—"}
                      </span>
                    </td>
                    <td className="font-mono text-slate-700">{g.budget}</td>
                    <td className="text-slate-600">{g.fault_rate}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Detailed Cards */}
      <div className="grid gap-4 md:grid-cols-2">
        {data?.map((g) => {
          const t = agentTheme(g.agent_type);
          return (
            <Card key={g.agent_type} className="overflow-hidden hover:shadow-card-hover">
              <div className="-mx-5 -mt-5 mb-4 h-1.5" style={{ backgroundColor: t.hex }} />
              <div className="mb-3 flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <AgentBadge type={g.agent_type} />
                  <h3 className="text-base font-bold text-slate-900">{g.name}</h3>
                </div>
                <Badge tone={g.mandatory === false ? "purple" : "neutral"}>
                  {g.mandatory === false ? "Stretch / Bonus" : "Core"}
                </Badge>
              </div>

              <div className="space-y-2 text-sm">
                <p className="rounded-lg border border-emerald-200/80 bg-emerald-50/70 px-3 py-2 text-xs text-emerald-900">
                  <b className="font-bold">Choose when:</b> {g.choose_when}
                </p>
                <p className="rounded-lg border border-rose-200/80 bg-rose-50/70 px-3 py-2 text-xs text-rose-900">
                  <b className="font-bold">Avoid when:</b> {g.avoid_when}
                </p>
                {g.evidence && (
                  <p className="rounded-lg border border-indigo-200/80 bg-indigo-50/70 px-3 py-2 text-xs text-indigo-900">
                    <b className="font-bold">Benchmark evidence:</b> {g.evidence}
                  </p>
                )}
              </div>

              <div className="table-wrap mt-3">
                <table className="w-full text-xs">
                  <tbody>
                    {[
                      ["Observability", g.observability],
                      ["Fault rate", g.fault_rate],
                      ["Task complexity", g.complexity],
                      ["Coordination", g.coordination],
                      ["Budget", g.budget],
                    ].map(([k, v]) => (
                      <tr key={k}>
                        <td className="w-32 font-semibold text-slate-500">{k}</td>
                        <td className="text-slate-800">{v}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
