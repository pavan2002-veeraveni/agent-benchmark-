import { useMutation } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Grid } from "../components/Grid";
import { RunForm, type RunConfig } from "../components/RunForm";
import { AgentBadge, Badge, Button, Card, Status } from "../components/ui";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { Task, Trace, WorldState } from "../types";

interface Env { id: string; state: WorldState; observation: WorldState; delivered: boolean; result?: { message: string } }

const SPEEDS = [
  { label: "0.5×", ms: 750 },
  { label: "1×", ms: 380 },
  { label: "2×", ms: 180 },
];

export default function Environment() {
  const [config, setConfig] = useState<RunConfig>({ agent: "autonomous", seed: 2, scenario: "none", trial: 0 });
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(380);
  const tasks = useApi<Task[]>("/tasks");
  const run = useMutation({
    mutationFn: ({ agent, ...body }: RunConfig) => api<Trace>(`/agents/${agent}/execute`, body),
    onSuccess: () => { setFrame(0); setPlaying(true); },
  });
  const manual = useMutation({
    mutationFn: async (move: { id: string; action: string } | null): Promise<Env> => {
      if (!move) return api<Env>("/environment/initialize", { seed: config.seed, scenario: config.scenario, trial: config.trial });
      const next = await api<Env>(`/environment/${move.id}/actions`, { action: move.action });
      return { ...next, id: move.id };
    },
  });
  const trace = run.data;
  const total = trace?.steps.length ?? 0;

  useEffect(() => {
    if (!playing) return;
    if (frame >= total) { setPlaying(false); return; }
    const timer = setTimeout(() => setFrame((f) => f + 1), speed);
    return () => clearTimeout(timer);
  }, [playing, frame, total, speed]);

  // Keyboard shortcuts during manual play
  useEffect(() => {
    if (!manual.data || manual.data.delivered) return;
    const map: Record<string, string> = {
      ArrowUp: "move up", w: "move up", W: "move up",
      ArrowDown: "move down", s: "move down", S: "move down",
      ArrowLeft: "move left", a: "move left", A: "move left",
      ArrowRight: "move right", d: "move right", D: "move right",
      p: "pick", P: "pick", e: "drop", E: "drop", " ": "drop",
    };
    const onKey = (ev: KeyboardEvent) => {
      const tag = (ev.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "SELECT") return;
      const action = map[ev.key];
      if (!action || manual.isPending) return;
      ev.preventDefault();
      manual.mutate({ id: manual.data!.id, action });
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [manual]);

  const reset = () => { setPlaying(false); setFrame(0); run.reset(); manual.reset(); };
  const task = tasks.data?.find((t) => t.seed === config.seed);
  const state = manual.data?.state ?? (trace && frame > 0 ? trace.steps[frame - 1].state : task?.state);
  const step = trace && frame > 0 ? trace.steps[frame - 1] : undefined;

  return (
    <div className="space-y-5">
      <Card
        title="Gridworld Simulator"
        subtitle="Replay a real agent execution step by step, or play manually to feel how doors, keys, energy, and faults behave."
      >
        <div className="flex flex-col gap-4">
          <RunForm value={config} onChange={(v) => { setConfig(v); reset(); }} />
          <div className="flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3">
            <Button
              disabled={run.isPending}
              onClick={() => {
                manual.reset();
                trace && frame < total ? setPlaying(true) : run.mutate(config);
              }}
            >
              {playing ? "Playing…" : trace && frame > 0 && frame < total ? "Resume" : "Start simulation"}
            </Button>
            <Button variant="outline" disabled={!playing} onClick={() => setPlaying(false)}>Pause</Button>
            <Button variant="outline" onClick={reset}>Reset</Button>
            <Button variant="subtle" onClick={() => { reset(); manual.mutate(null); }}>Play it yourself</Button>

            <div className="ml-auto flex items-center gap-1.5 text-xs text-slate-500">
              <span className="font-medium">Speed:</span>
              {SPEEDS.map((s) => (
                <button
                  key={s.label}
                  onClick={() => setSpeed(s.ms)}
                  className={`rounded-md px-2 py-1 font-mono text-xs font-semibold transition ${
                    speed === s.ms ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  }`}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </Card>

      <Status error={tasks.error ?? run.error ?? manual.error} loading={tasks.isLoading || run.isPending} />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,28rem)_1fr]">
        <Card
          title={task ? `Seed ${task.seed}: ${task.name}` : "5×5 Grid"}
          subtitle={task ? `Optimal: ${task.optimal_steps} steps · Initial energy: ${task.energy}` : undefined}
          action={task && <Badge tone={task.difficulty === "easy" ? "success" : task.difficulty === "difficult" ? "danger" : "warning"}>{task.difficulty}</Badge>}
        >
          {state && <Grid state={state} maxEnergy={task?.energy ?? 34} />}
        </Card>

        <Card title={manual.data ? "Manual Control" : "Live Playback Feed"}>
          {manual.data ? (
            <div className="space-y-4 text-sm">
              <div className="flex flex-col items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 p-4">
                <Button variant="outline" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "move up" })}>↑ Up</Button>
                <div className="flex gap-2">
                  <Button variant="outline" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "move left" })}>← Left</Button>
                  <Button variant="outline" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "move down" })}>↓ Down</Button>
                  <Button variant="outline" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "move right" })}>→ Right</Button>
                </div>
                <div className="mt-2 flex gap-2">
                  <Button variant="subtle" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "pick" })}>Pick (P)</Button>
                  <Button className="bg-emerald-600 hover:bg-emerald-700" disabled={manual.isPending} onClick={() => manual.mutate({ id: manual.data!.id, action: "drop" })}>Drop / Deliver (E)</Button>
                </div>
                <p className="mt-1 text-[11px] text-slate-400">Keyboard: Arrow keys / WASD to move · P to pick · E to drop</p>
              </div>

              {manual.data.delivered ? (
                <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 font-semibold text-emerald-800">
                  Delivered! Task complete in {manual.data.state.step} steps.
                </div>
              ) : manual.data.result?.message && (
                <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 font-mono text-xs text-slate-700">
                  Last result: <b>{manual.data.result.message}</b>
                </div>
              )}

              {!manual.data.observation.ok && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs font-medium text-amber-800">
                  Sensor fault: {manual.data.observation.error}
                </div>
              )}
            </div>
          ) : trace ? (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center gap-2">
                <AgentBadge type={trace.agent_type} />
                <Badge tone={trace.scenario === "none" ? "neutral" : "warning"}>{trace.scenario}</Badge>
                <span className="ml-auto font-mono text-xs font-semibold text-slate-600">
                  Frame {frame} / {total}
                </span>
              </div>

              {/* Scrubber */}
              <div>
                <input
                  type="range"
                  aria-label="Timeline scrubber"
                  min={0}
                  max={total}
                  value={frame}
                  onChange={(e) => { setPlaying(false); setFrame(+e.target.value); }}
                  className="h-2 w-full cursor-pointer appearance-none rounded-lg bg-slate-200 accent-indigo-600"
                />
                <div className="mt-1 flex justify-between font-mono text-[10px] text-slate-400">
                  <span>Start (step 0)</span>
                  <span>End (step {total})</span>
                </div>
              </div>

              {step && (
                <div className={`rounded-xl border p-3.5 text-sm ${step.ok ? "border-slate-200 bg-slate-50" : "border-rose-200 bg-rose-50"}`}>
                  <div className="flex items-center justify-between gap-2">
                    <code className="rounded bg-white px-2 py-0.5 font-mono text-xs font-bold text-slate-900 shadow-sm">{step.action}</code>
                    <Badge tone={step.ok ? "success" : "danger"}>{step.ok ? "ok" : step.error_type ?? "error"}</Badge>
                  </div>
                  <p className={`mt-2 text-sm font-medium ${step.ok ? "text-slate-700" : "text-rose-700"}`}>{step.result}</p>
                </div>
              )}

              {frame === total && (
                <div className={`rounded-xl border p-3.5 text-sm font-semibold ${trace.success ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-rose-200 bg-rose-50 text-rose-800"}`}>
                  {trace.success ? `✓ Delivered in ${trace.steps_taken} steps (${trace.energy_remaining} energy left, ${trace.replans} replans)` : `✕ Failed: ${trace.failure_reason}`}
                </div>
              )}

              {/* Compact recent history */}
              <div className="custom-scroll max-h-56 overflow-auto rounded-lg border border-slate-200">
                <table className="w-full text-xs">
                  <thead className="sticky top-0"><tr><th>Step</th><th>Action</th><th>Result</th></tr></thead>
                  <tbody>
                    {trace.steps.slice(0, frame).reverse().map((s) => (
                      <tr
                        key={s.index}
                        onClick={() => { setPlaying(false); setFrame(s.index + 1); }}
                        className={`cursor-pointer ${s.index + 1 === frame ? "bg-indigo-50" : s.ok ? "" : "bg-rose-50/70"}`}
                      >
                        <td className="font-mono text-slate-500">{s.index + 1}</td>
                        <td className="font-mono font-medium">{s.action}</td>
                        <td className={s.ok ? "text-slate-600" : "font-medium text-rose-700"}>{s.result}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50/70 px-6 py-12 text-center">
              <p className="text-sm font-semibold text-slate-800">Ready to simulate</p>
              <p className="mt-1 max-w-sm text-xs text-slate-500">
                Choose an architecture, seed, and fault scenario above, then click <b>Start simulation</b> to replay an episode or <b>Play it yourself</b> to navigate with keyboard or mouse.
              </p>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
