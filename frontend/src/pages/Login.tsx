import { useState, type FormEvent } from "react";
import { Button, Status } from "../components/ui";
import { api, session } from "../services/api";

const DEMO_USER = import.meta.env.VITE_DEMO_USERNAME ?? "";
const DEMO_PASS = import.meta.env.VITE_DEMO_PASSWORD ?? "";

export default function Login({ onDone }: { onDone: () => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<Error | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const { token } = await api<{ token: string }>("/auth/login", { username, password });
      session.set(token);
      onDone();
    } catch (e) {
      setError(e as Error);
    } finally {
      setLoading(false);
    }
  }

  const fillDemo = () => {
    setUsername(DEMO_USER);
    setPassword(DEMO_PASS);
    setError(null);
  };

  return (
    <div className="login-backdrop flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-md animate-fade-in">
        <div className="mb-6 text-center text-white">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-900/90 shadow-lg ring-1 ring-white/20">
            <svg className="h-7 w-7" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="3" width="7" height="7" rx="2" fill="#f59e0b" />
              <rect x="14" y="3" width="7" height="7" rx="2" fill="#38bdf8" />
              <rect x="3" y="14" width="7" height="7" rx="2" fill="#6366f1" />
              <rect x="14" y="14" width="7" height="7" rx="2" fill="#10b981" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold tracking-tight">Agent Benchmark Platform</h1>
          <p className="mt-1 text-sm text-slate-300">
            Topic 7 · Reactive, Goal-Based, Autonomous, Multi-Agent &amp; Utility
          </p>
        </div>

        <section className="rounded-2xl border border-white/15 bg-white p-7 shadow-2xl">
          <h2 className="text-lg font-bold tracking-tight text-slate-900">Sign in</h2>
          <p className="mt-1 text-xs text-slate-500">
            Enter your credentials to run simulations, launch benchmarks, and inspect traces.
          </p>

          <form onSubmit={submit} className="mt-5 flex flex-col gap-4">
            <label className="flex flex-col gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-500">
              Username
              <input
                name="username"
                aria-label="Username"
                placeholder="admin"
                autoComplete="username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="input-field font-normal normal-case tracking-normal"
              />
            </label>
            <label className="flex flex-col gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-500">
              Password
              <input
                name="password"
                aria-label="Password"
                type="password"
                placeholder="••••••••••••"
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="input-field font-normal normal-case tracking-normal"
              />
            </label>
            <Button type="submit" disabled={loading} className="mt-1 w-full bg-indigo-600 py-2.5 hover:bg-indigo-700">
              {loading ? "Signing in…" : "Sign in"}
            </Button>
            <Status error={error} />
          </form>

          {DEMO_USER && DEMO_PASS && (
            <div className="mt-5 rounded-xl border border-indigo-200/80 bg-indigo-50/70 p-3.5 text-xs">
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-indigo-900">Local Demo Credentials</span>
                <button
                  type="button"
                  onClick={fillDemo}
                  className="rounded-md bg-indigo-600 px-2.5 py-1 text-[11px] font-semibold text-white transition hover:bg-indigo-700"
                >
                  Use demo login
                </button>
              </div>
              <div className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 font-mono text-[11px] text-indigo-950">
                <span className="font-sans font-medium text-indigo-700">Username:</span>
                <span className="select-all font-semibold">{DEMO_USER}</span>
                <span className="font-sans font-medium text-indigo-700">Password:</span>
                <span className="select-all font-semibold">{DEMO_PASS}</span>
              </div>
            </div>
          )}
        </section>

        <p className="mt-5 text-center text-xs text-slate-400">
          5×5 gridworld · locked doors · energy budget · fault injection
        </p>
      </div>
    </div>
  );
}
