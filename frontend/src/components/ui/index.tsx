import { clsx, type ClassValue } from "clsx";
import type { ButtonHTMLAttributes, ReactNode, SelectHTMLAttributes } from "react";
import { twMerge } from "tailwind-merge";

export const cn = (...c: ClassValue[]) => twMerge(clsx(c));

export interface AgentTheme {
  label: string;
  hex: string;
  bg: string;
  soft: string;
  border: string;
  text: string;
  dot: string;
  ring: string;
  bar: string;
}

export const AGENT_THEME: Record<string, AgentTheme> = {
  reactive: {
    label: "Reactive",
    hex: "#d97706",
    bg: "bg-amber-50",
    soft: "bg-amber-50/70",
    border: "border-amber-200",
    text: "text-amber-800",
    dot: "bg-amber-500",
    ring: "ring-amber-500/30 border-amber-500",
    bar: "bg-amber-500",
  },
  goal: {
    label: "Goal-Based",
    hex: "#0284c7",
    bg: "bg-sky-50",
    soft: "bg-sky-50/70",
    border: "border-sky-200",
    text: "text-sky-800",
    dot: "bg-sky-500",
    ring: "ring-sky-500/30 border-sky-500",
    bar: "bg-sky-500",
  },
  autonomous: {
    label: "Autonomous",
    hex: "#4f46e5",
    bg: "bg-indigo-50",
    soft: "bg-indigo-50/70",
    border: "border-indigo-200",
    text: "text-indigo-800",
    dot: "bg-indigo-500",
    ring: "ring-indigo-500/30 border-indigo-500",
    bar: "bg-indigo-500",
  },
  multi: {
    label: "Multi-Agent",
    hex: "#059669",
    bg: "bg-emerald-50",
    soft: "bg-emerald-50/70",
    border: "border-emerald-200",
    text: "text-emerald-800",
    dot: "bg-emerald-500",
    ring: "ring-emerald-500/30 border-emerald-500",
    bar: "bg-emerald-500",
  },
  utility: {
    label: "Utility-Based",
    hex: "#9333ea",
    bg: "bg-purple-50",
    soft: "bg-purple-50/70",
    border: "border-purple-200",
    text: "text-purple-800",
    dot: "bg-purple-500",
    ring: "ring-purple-500/30 border-purple-500",
    bar: "bg-purple-500",
  },
};

export const agentTheme = (type: string): AgentTheme =>
  AGENT_THEME[type] ?? {
    label: type,
    hex: "#475569",
    bg: "bg-slate-100",
    soft: "bg-slate-50",
    border: "border-slate-200",
    text: "text-slate-700",
    dot: "bg-slate-500",
    ring: "ring-slate-500/30 border-slate-500",
    bar: "bg-slate-500",
  };

export function Card({
  title,
  subtitle,
  action,
  children,
  className,
}: {
  title?: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={cn("card-surface p-5", className)}>
      {(title || action) && (
        <header className="mb-4 flex flex-wrap items-start justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            {title && <h2 className="text-sm font-semibold tracking-tight text-slate-800">{title}</h2>}
            {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
          </div>
          {action && <div className="flex items-center gap-2">{action}</div>}
        </header>
      )}
      {children}
    </section>
  );
}

export function Button({
  variant = "primary",
  size = "md",
  className,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "outline" | "ghost" | "danger" | "subtle";
  size?: "sm" | "md";
}) {
  const styles: Record<string, string> = {
    primary: "bg-slate-900 text-white shadow-sm hover:bg-indigo-600 active:bg-indigo-700",
    outline: "border border-slate-300 bg-white text-slate-700 shadow-sm hover:border-slate-400 hover:bg-slate-50",
    subtle: "bg-indigo-50 text-indigo-700 border border-indigo-200/80 hover:bg-indigo-100",
    ghost: "text-slate-600 hover:bg-slate-100 hover:text-slate-900",
    danger: "bg-rose-600 text-white shadow-sm hover:bg-rose-700",
  };
  const sizes: Record<string, string> = {
    sm: "px-2.5 py-1.5 text-xs gap-1.5",
    md: "px-3.5 py-2 text-sm gap-2",
  };
  return (
    <button
      className={cn(
        "inline-flex items-center justify-center rounded-lg font-medium transition-all duration-150 disabled:cursor-not-allowed disabled:opacity-45",
        styles[variant],
        sizes[size],
        className,
      )}
      {...props}
    />
  );
}

export function Select({
  label,
  options,
  className,
  ...props
}: SelectHTMLAttributes<HTMLSelectElement> & {
  label: string;
  options: (string | number)[];
}) {
  return (
    <label className={cn("flex flex-col gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500", className)}>
      {label}
      <select className="input-field py-1.5 pr-8 font-medium normal-case tracking-normal" {...props}>
        {options.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>
    </label>
  );
}

export function Badge({
  tone = "neutral",
  children,
  className,
}: {
  tone?: "neutral" | "success" | "danger" | "warning" | "info" | "purple";
  children: ReactNode;
  className?: string;
}) {
  const tones = {
    neutral: "bg-slate-100 text-slate-700 border-slate-200",
    success: "bg-emerald-50 text-emerald-700 border-emerald-200",
    danger: "bg-rose-50 text-rose-700 border-rose-200",
    warning: "bg-amber-50 text-amber-800 border-amber-200",
    info: "bg-sky-50 text-sky-700 border-sky-200",
    purple: "bg-purple-50 text-purple-700 border-purple-200",
  };
  return (
    <span className={cn("inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold whitespace-nowrap", tones[tone], className)}>
      {children}
    </span>
  );
}

export function AgentBadge({ type, className }: { type: string; className?: string }) {
  const t = agentTheme(type);
  return (
    <span className={cn("inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap", t.bg, t.border, t.text, className)}>
      <span className={cn("h-1.5 w-1.5 rounded-full", t.dot)} />
      {t.label}
    </span>
  );
}

export function StatCard({
  label,
  value,
  hint,
  accent = "bg-indigo-500",
  icon,
}: {
  label: string;
  value: ReactNode;
  hint?: string;
  accent?: string;
  icon?: ReactNode;
}) {
  return (
    <div className="card-surface group relative overflow-hidden p-4 hover:shadow-card-hover">
      <div className={cn("absolute inset-x-0 top-0 h-1 opacity-85 transition-opacity group-hover:opacity-100", accent)} />
      <div className="flex items-start justify-between gap-2">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{label}</p>
        {icon && <span className="rounded-lg bg-slate-100 p-1.5 text-slate-500 transition-colors group-hover:bg-slate-200/70">{icon}</span>}
      </div>
      <p className="mt-2 text-2xl font-bold tracking-tight text-slate-900 tabular-nums">{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  );
}

export function ProgressBar({ value, color = "bg-indigo-500", className }: { value: number; color?: string; className?: string }) {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div className={cn("h-2 w-full overflow-hidden rounded-full bg-slate-100", className)}>
      <div className={cn("h-full rounded-full transition-all duration-300", color)} style={{ width: `${clamped}%` }} />
    </div>
  );
}

export function EmptyState({ title, description, action }: { title: string; description: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50/70 px-6 py-10 text-center">
      <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full bg-white text-slate-400 shadow-sm ring-1 ring-slate-200">
        <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75">
          <path strokeLinecap="round" strokeLinejoin="round" d="M4 7h16M4 12h16M4 17h10" />
        </svg>
      </div>
      <p className="text-sm font-semibold text-slate-800">{title}</p>
      <p className="mt-1 max-w-sm text-xs text-slate-500">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export const Status = ({ error, loading }: { error?: unknown; loading?: boolean }) =>
  error ? (
    <div role="alert" className="flex items-start gap-2.5 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
      <svg className="mt-0.5 h-4 w-4 shrink-0 text-rose-500" viewBox="0 0 20 20" fill="currentColor">
        <path fillRule="evenodd" d="M18 10A8 8 0 1 1 2 10a8 8 0 0 1 16 0ZM9 6a1 1 0 1 1 2 0v4a1 1 0 1 1-2 0V6Zm1 9a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5Z" clipRule="evenodd" />
      </svg>
      <span>{(error as Error).message}</span>
    </div>
  ) : loading ? (
    <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white/80 px-3.5 py-2.5 text-sm text-slate-600 shadow-sm">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-indigo-600" />
      <span>Loading…</span>
    </div>
  ) : null;

export const pct = (v: number | null | undefined) => (v == null ? "n/a" : `${(v * 100).toFixed(0)}%`);
export const num = (v: number | null | undefined, digits = 1) => (v == null ? "n/a" : v.toFixed(digits));
