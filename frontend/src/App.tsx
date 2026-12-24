import { useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import { Button, Status } from "./components/ui";
import { useApi } from "./hooks/useApi";
import AgentComparison from "./pages/AgentComparison";
import AgentExecution from "./pages/AgentExecution";
import ArchitectureGuide from "./pages/ArchitectureGuide";
import Dashboard from "./pages/Dashboard";
import Environment from "./pages/Environment";
import ExecutionTraces from "./pages/ExecutionTraces";
import Login from "./pages/Login";
import { session } from "./services/api";

const PAGES = [
  ["/", "Dashboard", Dashboard, "M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-4 0h4"],
  ["/environment", "Simulator", Environment, "M4 4h7v7H4V4zm9 0h7v7h-7V4zM4 13h7v7H4v-7zm9 0h7v7h-7v-7z"],
  ["/execute", "Agents", AgentExecution, "M13 10V3L4 14h7v7l9-11h-7z"],
  ["/comparison", "Comparison", AgentComparison, "M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"],
  ["/traces", "Traces", ExecutionTraces, "M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"],
  ["/guide", "Selection guide", ArchitectureGuide, "M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"],
] as const;

export default function App() {
  const client = useQueryClient();
  const [signedIn, setSignedIn] = useState(() => session.get() !== null);
  const health = useApi<{ auth_enabled: boolean }>("/health");
  useEffect(() => {
    const signOut = () => setSignedIn(false);
    window.addEventListener("unauthorized", signOut);
    return () => window.removeEventListener("unauthorized", signOut);
  }, []);

  if (!health.data) {
    return (
      <div className="mx-auto flex min-h-screen max-w-md items-center justify-center p-6">
        <div className="w-full"><Status error={health.error} loading={health.isLoading} /></div>
      </div>
    );
  }
  if (health.data.auth_enabled && !signedIn) {
    return <Login onDone={() => { client.clear(); setSignedIn(true); }} />;
  }

  return (
    <div className="flex min-h-screen flex-col">
      <header className="lab-glass sticky top-0 z-30 border-b border-slate-200/80 shadow-sm">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-4 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-2.5 pr-2">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-slate-900 shadow-sm ring-1 ring-slate-900/10">
              <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none">
                <rect x="3" y="3" width="7" height="7" rx="2" fill="#f59e0b" />
                <rect x="14" y="3" width="7" height="7" rx="2" fill="#38bdf8" />
                <rect x="3" y="14" width="7" height="7" rx="2" fill="#6366f1" />
                <rect x="14" y="14" width="7" height="7" rx="2" fill="#10b981" />
              </svg>
            </div>
            <div className="leading-tight">
              <h1 className="text-sm font-bold tracking-tight text-slate-900">Agent Benchmark</h1>
              <p className="text-[11px] font-medium text-slate-500">Topic 7 · Control-Loop Lab</p>
            </div>
          </div>

          <nav aria-label="Main navigation" className="flex flex-1 flex-wrap items-center gap-1">
            {PAGES.map(([path, label, , iconPath]) => (
              <NavLink
                key={path}
                to={path}
                end
                className={({ isActive }) =>
                  `inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition-all duration-150 ${
                    isActive
                      ? "bg-slate-900 text-white shadow-sm"
                      : "text-slate-600 hover:bg-slate-200/70 hover:text-slate-900"
                  }`
                }
              >
                <svg className="h-4 w-4 shrink-0 opacity-80" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                  <path d={iconPath} />
                </svg>
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-2">
            <span className="hidden items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold text-emerald-700 sm:inline-flex">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
              API Live
            </span>
            {health.data.auth_enabled && (
              <Button variant="outline" size="sm" onClick={() => { session.set(null); client.clear(); setSignedIn(false); }}>
                Sign out
              </Button>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 animate-fade-in">
        <Routes>{PAGES.map(([path, , Page]) => <Route key={path} path={path} element={<Page />} />)}</Routes>
      </main>

      <footer className="mt-8 border-t border-slate-200/70 bg-white/60">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-3 text-xs text-slate-500 sm:px-6">
          <span>Topic 7 — Reactive · Goal-Based · Autonomous · Multi-Agent · Utility-Based (Bonus)</span>
          <span className="font-mono text-[11px]">5×5 Gridworld · 3 Seeds · 4 Fault Scenarios</span>
        </div>
      </footer>
    </div>
  );
}
