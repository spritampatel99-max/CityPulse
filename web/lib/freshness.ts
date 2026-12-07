import type { Freshness } from "./types";

export const FRESHNESS_LABELS: Record<Freshness, string> = {
  live: "Live",
  recent: "Recently updated",
  historical: "Historical",
  simulated: "Simulated demo",
  unavailable: "Unavailable"
};

export const FRESHNESS_STYLES: Record<Freshness, string> = {
  live: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-100",
  recent: "bg-sky-100 text-sky-800 dark:bg-sky-900 dark:text-sky-100",
  historical: "bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-100",
  simulated: "bg-violet-100 text-violet-800 dark:bg-violet-900 dark:text-violet-100",
  unavailable: "bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-200"
};

export const STATUS_STYLES: Record<string, string> = {
  submitted: "bg-slate-200 text-slate-800 dark:bg-slate-800 dark:text-slate-100",
  under_review: "bg-sky-100 text-sky-800 dark:bg-sky-900 dark:text-sky-100",
  assigned: "bg-indigo-100 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-100",
  in_progress: "bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-100",
  resolved: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-100",
  rejected: "bg-rose-100 text-rose-800 dark:bg-rose-900 dark:text-rose-100",
  closed: "bg-slate-300 text-slate-800 dark:bg-slate-700 dark:text-slate-100"
};
