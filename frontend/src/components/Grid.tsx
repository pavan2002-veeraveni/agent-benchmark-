import type { Pos, WorldState } from "../types";
import { ProgressBar } from "./ui";

const same = (a: Pos, b: Pos) => a[0] === b[0] && a[1] === b[1];

const KEY_STYLES: Record<string, { chip: string; icon: string }> = {
  red: { chip: "bg-rose-50 text-rose-700 border-rose-200", icon: "text-rose-600" },
  blue: { chip: "bg-sky-50 text-sky-700 border-sky-200", icon: "text-sky-600" },
};

function KeyIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="7.5" cy="15.5" r="4.5" />
      <path d="M10.7 12.3L20 3m-4 4l3 3" />
    </svg>
  );
}

function LockIcon({ open, className }: { open: boolean; className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
      <rect x="4" y="11" width="16" height="10" rx="2" />
      <path d={open ? "M8 11V7a4 4 0 017.5-2" : "M8 11V7a4 4 0 018 0v4"} />
    </svg>
  );
}

function ParcelIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16Z" />
      <path d="m3.3 7 8.7 5 8.7-5M12 22V12" />
    </svg>
  );
}

function FlagIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
      <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z" />
      <line x1="4" y1="22" x2="4" y2="15" />
    </svg>
  );
}

export function Grid({ state, maxEnergy = 34 }: { state: WorldState; maxEnergy?: number }) {
  const energyPct = Math.round((state.energy / Math.max(maxEnergy, state.energy, 1)) * 100);
  const energyColor = energyPct > 50 ? "bg-emerald-500" : energyPct > 25 ? "bg-amber-500" : "bg-rose-500";

  return (
    <div className="space-y-3">
      <div className="rounded-xl border border-slate-200/90 bg-slate-100/80 p-2.5 shadow-inner">
        <div className="mb-1.5 grid grid-cols-5 gap-1.5 px-0.5 text-center font-mono text-[10px] font-medium text-slate-400">
          {[0, 1, 2, 3, 4].map((x) => <span key={x}>x={x}</span>)}
        </div>
        <div role="grid" aria-label="gridworld" className="grid w-full grid-cols-5 gap-1.5">
          {Array.from({ length: 25 }, (_, i) => {
            const p: Pos = [i % 5, Math.floor(i / 5)];
            const hasAgent = same(state.position, p);
            const wall = state.walls.some((w) => same(w, p));
            const door = state.doors.find((d) => same(d.pos, p));
            const item = state.items.find((x) => same(x.pos, p));
            const isGoal = same(state.goal, p);
            const parts = [
              hasAgent && "agent",
              wall && "wall",
              door && `${door.colour} door`,
              item?.name,
              isGoal && "goal",
            ].filter(Boolean);
            const doorTone = door ? KEY_STYLES[door.colour] ?? KEY_STYLES.red : null;
            const itemColour = item ? item.name.split("_")[0] : "";
            const itemTone = KEY_STYLES[itemColour];

            return (
              <div
                key={i}
                role="gridcell"
                aria-label={`${p[0]},${p[1]} ${parts.join(" ")}`.trim()}
                className={`relative flex aspect-square flex-col items-center justify-center rounded-lg border text-[11px] font-semibold transition-all duration-200 ${
                  wall
                    ? "wall-pattern border-slate-800 text-slate-400 shadow-sm"
                    : isGoal
                      ? "goal-pattern border-emerald-400/90 text-emerald-800 shadow-sm"
                      : door && !door.open
                        ? door.colour === "red"
                          ? "border-rose-300 bg-rose-50/90 text-rose-700"
                          : "border-sky-300 bg-sky-50/90 text-sky-700"
                        : "border-slate-200/90 bg-white hover:border-indigo-200"
                } ${hasAgent ? "ring-2 ring-indigo-500 ring-offset-1 shadow-md" : ""}`}
              >
                <span className={`absolute left-1 top-0.5 font-mono text-[9px] font-normal ${wall ? "text-slate-400/70" : "text-slate-300"}`}>
                  {p[0]},{p[1]}
                </span>

                {wall && <span className="text-[10px] font-bold uppercase tracking-wider text-slate-300/80">wall</span>}

                {hasAgent && (
                  <span className="z-10 flex h-8 w-8 items-center justify-center rounded-full bg-indigo-600 text-xs font-extrabold text-white shadow-md ring-2 ring-white animate-pulse-soft">
                    A
                  </span>
                )}

                {!hasAgent && door && doorTone && (
                  <div className="flex flex-col items-center gap-0.5">
                    <LockIcon open={door.open} className={`h-4 w-4 ${doorTone.icon}`} />
                    <span className={`text-[10px] capitalize ${doorTone.icon}`}>
                      {door.colour}{door.open ? " open" : ""}
                    </span>
                  </div>
                )}

                {!hasAgent && item && (
                  <div className={`flex flex-col items-center gap-0.5 ${item.name === "parcel" ? "text-amber-700" : itemTone?.icon ?? "text-slate-700"}`}>
                    {item.name === "parcel" ? (
                      <ParcelIcon className="h-4 w-4 text-amber-600" />
                    ) : (
                      <KeyIcon className={`h-4 w-4 ${itemTone?.icon ?? ""}`} />
                    )}
                    <span className="text-[10px] leading-none">{item.name === "parcel" ? "parcel" : `${itemColour} key`}</span>
                  </div>
                )}

                {!hasAgent && isGoal && (
                  <div className="flex flex-col items-center gap-0.5 text-emerald-700">
                    <FlagIcon className="h-4 w-4 text-emerald-600" />
                    <span className="text-[10px] font-bold uppercase tracking-wide">goal</span>
                  </div>
                )}

                {hasAgent && isGoal && (
                  <span className="absolute bottom-0.5 rounded bg-emerald-600 px-1 text-[9px] font-bold uppercase text-white">goal</span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Telemetry bar */}
      <div className="space-y-2 rounded-lg border border-slate-200 bg-slate-50/80 p-3 text-xs">
        <div className="flex items-center justify-between gap-2">
          <span className="font-semibold text-slate-600">Energy Budget</span>
          <span className="font-mono font-bold text-slate-900 tabular-nums">{state.energy} left · Step {state.step}</span>
        </div>
        <ProgressBar value={energyPct} color={energyColor} />
        <div className="flex flex-wrap items-center gap-1.5 pt-1">
          <span className="text-[11px] font-medium text-slate-500">Keys:</span>
          {state.keys.length > 0 ? (
            state.keys.map((k) => {
              const colour = k.split("_")[0];
              const style = KEY_STYLES[colour]?.chip ?? "bg-slate-100 text-slate-700 border-slate-200";
              return (
                <span key={k} className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-semibold ${style}`}>
                  <KeyIcon className="h-3 w-3" /> {k}
                </span>
              );
            })
          ) : (
            <span className="rounded-full border border-slate-200 bg-white px-2 py-0.5 text-[11px] text-slate-400">none</span>
          )}
          <span className="ml-2 text-[11px] font-medium text-slate-500">Carrying:</span>
          {state.carrying ? (
            <span className="inline-flex items-center gap-1 rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
              <ParcelIcon className="h-3 w-3" /> {state.carrying}
            </span>
          ) : (
            <span className="rounded-full border border-slate-200 bg-white px-2 py-0.5 text-[11px] text-slate-400">nothing</span>
          )}
        </div>
      </div>

      {/* Compact legend */}
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 px-0.5 text-[11px] text-slate-500">
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-indigo-600" /> Agent</span>
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-sm bg-emerald-500" /> Goal</span>
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-sm bg-amber-500" /> Parcel</span>
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-sm bg-rose-500" /> Red key/door</span>
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-sm bg-sky-500" /> Blue key/door</span>
        <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-sm bg-slate-800" /> Wall</span>
      </div>
    </div>
  );
}
