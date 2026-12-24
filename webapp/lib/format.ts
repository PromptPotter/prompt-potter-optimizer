import { SAMPLE_TAG_DIGITS } from "@/lib/api/types";

export const PLACEHOLDER = "—";

// A row's slot as every surface prints it (`domain/bank.py::sample_tag`): `#007`.
export const sampleTag = (position: number): string => `#${String(position).padStart(SAMPLE_TAG_DIGITS, "0")}`;

export const count = (n: number, one: string, many = `${one}s`): string => `${n.toLocaleString()} ${n === 1 ? one : many}`;

export function secs(s: number | null | undefined): string {
  if (typeof s !== "number" || !Number.isFinite(s) || s < 0) return PLACEHOLDER;
  if (s < 1) return `${(s * 1000).toFixed(0)} ms`;
  if (s < 90) return `${s < 10 ? s.toFixed(1) : Math.round(s)} s`;
  const m = Math.round(s / 60);
  return m < 90 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`;
}

export function bytes(n: number | null | undefined): string {
  if (n == null || !Number.isFinite(n)) return PLACEHOLDER;
  const steps = ["B", "KB", "MB", "GB"];
  let at = 0;
  for (; n >= 1024 && at < steps.length - 1; at++) n /= 1024;
  return `${at === 0 ? n : n.toFixed(1)} ${steps[at]!}`;
}

export const when = (iso: string): string => new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
export const clock = (iso: string): string => new Date(iso).toLocaleTimeString();

export function ago(iso: string): string {
  const mins = Math.floor((Date.now() - new Date(iso).getTime()) / 60_000);
  if (!Number.isFinite(mins)) return "";
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins} min ago`;
  if (mins < 36 * 60) return `${Math.round(mins / 60)} h ago`;
  return `${count(Math.round(mins / 1440), "day")} ago`;
}

/** Any served value as text: a list or a record as JSON, nothing as the placeholder. */
export function value(v: unknown): string {
  if (v == null || v === "") return PLACEHOLDER;
  if (typeof v === "boolean") return v ? "on" : "off";
  return typeof v === "object" ? JSON.stringify(v) : String(v as string | number);
}

/** An id of ours as words: `task_intent` → `Task intent`. */
export const words = (id: string): string => {
  const s = id.replaceAll("_", " ").replace(/^l1 /, "");
  return s.charAt(0).toUpperCase() + s.slice(1);
};

/** A version's served label as a page says it: `C4.2` → version 4.2, the start's `C0` → your prompt. */
export const versionName = (label: string): string =>
  /^C0$/.test(label) ? "your prompt" : label.replace(/^C(?=\d)/, "version ");
