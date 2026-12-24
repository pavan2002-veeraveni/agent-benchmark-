import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AgentBadge, agentTheme, Badge, Button, Card, EmptyState, num, pct, ProgressBar, StatCard, Status } from "../components/ui";
import { useApi } from "../hooks/useApi";
import type { Overview } from "../types";

export default function Dashboard() {
  const { data, error, isLoading } = useApi<Overview>("/analytics/overview");
  if (!data) return <Status error={error} loading={isLoading} />;

  const stats = [
    { label: "Experiments", value: data.experiments, hint: "Benchmark & single runs", accent: "bg-slate-700" },
    { label: "Executions", value: data.executions, hint: "Total agent episodes", accent: "bg-indigo-500" },
    { label: "Success rate", value: pct(data.success_rate), hint: "Delivered parcels", accent: "bg-emerald-500" },
    { label: "Mean steps", value: num(data.mean_steps), hint: "Across all executions", accent: "bg-sky-500" },
    { label: "Mean API cost", value: data.mean_cost_usd == null ? "n/a" : `$${num(data.mean_cost_usd, 4)}`, hint: "USD per task (0 offline)", accent: "bg-purple-500" },
    { label: "Fault recovery", value: pct(data.recovery_rate), hint: "Faulted runs solved", accent: "bg-amber-500" },
  ];

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <section className="hero-banner relative overflow-hidden rounded-2xl p-6 text-white shadow-card sm:p-8">
        <div className="pointer-events-none absolute -right-12 -top-12 h-56 w-56 rounded-full bg-indigo-500/25 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-16 right-1/3 h-48 w-48 rounded-full bg-sky-400/20 blur-3xl" />
        <div className="relative flex flex-wrap items-center justify-between gap-6">
          <div className="max-w-2xl space-y-2">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-indigo-200">
              Topic 7 Assessment · Evidence-Based Selection
            </div>
            <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">
              Four architectures, one gridworld — measured with numbers.
            </h2>
            <p className="text-sm leading-relaxed text-slate-300">
              More sophistication is not always better: simpler architectures often win on cost and reliability.
              Compare Reactive, Goal-Based, Autonomous, Multi-Agent, and Utility-Based agents across locked doors,
              tight energy budgets, and injected faults.
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <Link to="/comparison">
              <Button className="bg-indigo-500 text-white hover:bg-indigo-400">Run Benchmark</Button>
            </Link>
            <Link to="/environment">
              <Button variant="outline" className="border-white/25 bg-white/10 text-white hover:bg-white/20 hover:text-white">
                Open Simulator
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 gap-3.5 md:grid-cols-3 lg:grid-cols-6">
        {stats.map((s) => (
          <StatCard key={s.label} label={s.label} value={s.value} hint={s.hint} accent={s.accent} />
        ))}
      </div>

      {/* Summary table + live chart */}
      <div className="grid gap-5 lg:grid-cols-[1.45fr_1fr]">
        <Card title="Agent Performance" subtitle="Aggregated across all stored executions in PostgreSQL">
          {data.agents.length === 0 ? (
            <EmptyState
              title="No executions yet"
              description="Run a benchmark from the Comparison page or execute a single agent run to populate live metrics."
              action={<Link to="/comparison"><Button size="sm">Launch benchmark</Button></Link>}
            />
          ) : (
            <div className="table-wrap">
              <table className="w-full text-sm">
                <thead>
                  <tr>
                    <th>Architecture</th>
                    <th>Runs</th>
                    <th>Success</th>
                    <th>Mean steps</th>
                    <th>Recovery</th>
                    <th>USD/task</th>
                  </tr>
                </thead>
                <tbody>
                  {data.agents.map((a) => {
                    const t = agentTheme(a.agent_type);
                    return (
                      <tr key={a.agent_type}>
                        <td><AgentBadge type={a.agent_type} /></td>
                        <td className="font-mono tabular-nums">{a.executions}</td>
                        <td>
                          <div className="flex min-w-[110px] items-center gap-2">
                            <ProgressBar value={a.success_rate * 100} color={t.bar} />
                            <span className="w-9 text-right font-mono text-xs font-semibold tabular-nums">{pct(a.success_rate)}</span>
                          </div>
                        </td>
                        <td className="font-mono tabular-nums">{num(a.mean_steps)}</td>
                        <td className="font-mono tabular-nums">{pct(a.recovery_rate)}</td>
                        <td className="font-mono tabular-nums">{num(a.mean_cost_usd, 4)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        <Card title="Success Rate by Architecture" subtitle="Delivered parcels across stored runs">
          {data.agents.length === 0 ? (
            <EmptyState
              title="Waiting for benchmark data"
              description="Charts appear automatically after your first execution."
            />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={data.agents} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="agent_type" fontSize={11} tickLine={false} axisLine={{ stroke: "#cbd5e1" }} />
                <YAxis fontSize={11} tickLine={false} axisLine={false} domain={[0, 1]} tickFormatter={(v) => pct(v)} />
                <Tooltip
                  formatter={(v: number) => [pct(v), "Success rate"]}
                  contentStyle={{ borderRadius: "0.75rem", border: "1px solid #e2e8f0", boxShadow: "0 8px 24px -6px rgba(15,23,42,.12)" }}
                />
                <Bar dataKey="success_rate" radius={[6, 6, 0, 0]} isAnimationActive={false}>
                  {data.agents.map((a) => <Cell key={a.agent_type} fill={agentTheme(a.agent_type).hex} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>
      </div>

      {/* Assessment Seed & Rubric Overview */}
      <div className="grid gap-4 md:grid-cols-3">
        {[
          { seed: "Seed 1", title: "Open delivery", diff: "Easy", tone: "success" as const, energy: "30 energy", desc: "No locked doors. Validates baseline loop — Reactive can solve it directly with zero planning." },
          { seed: "Seed 2", title: "Locked depot", diff: "Intermediate", tone: "warning" as const, energy: "30 energy", desc: "Red key required before the red door guarding the goal. Separates reactive from planning agents." },
          { seed: "Seed 3", title: "Key chain", diff: "Difficult", tone: "danger" as const, energy: "34 energy", desc: "Blue key → blue door → red key → red door → goal. Stresses replan limits under action faults." },
        ].map((t) => (
          <Card key={t.seed} className="hover:shadow-card-hover">
            <div className="flex items-center justify-between gap-2">
              <span className="font-mono text-xs font-semibold text-slate-400">{t.seed}</span>
              <div className="flex items-center gap-1.5">
                <Badge tone={t.tone}>{t.diff}</Badge>
                <Badge tone="neutral">{t.energy}</Badge>
              </div>
            </div>
            <h3 className="mt-2 text-sm font-bold text-slate-900">{t.title}</h3>
            <p className="mt-1 text-xs leading-relaxed text-slate-500">{t.desc}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}
