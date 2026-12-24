import { SAMPLE_TAG_DIGITS } from "@/lib/api/types";

export const PLACEHOLDER = "?";

// A row's slot as every surface prints it (`domain/bank.py::sample_tag`): `#007`.
export function fmtSampleTag(position: number): string {
  return `#${String(position).padStart(SAMPLE_TAG_DIGITS, "0")}`;
}

// A `{name}` in served words stands for the served model's field of that name.
export function filled(words: string, model: object): string {
  const fields = model as Record<string, unknown>;
  return words.replace(/\{(\w+)\}/g, (_, name: string) => String(fields[name]));
}

export function unitCount(n: number, unit: string): string {
  return `${n} ${unit}${n === 1 ? "" : "s"}`;
}

export function fmtDuration(sec: number | null): string {
  if (sec == null || !Number.isFinite(sec) || sec < 0) return PLACEHOLDER;
  if (sec < 10) return `${sec.toFixed(1)}s`;
  if (sec < 90) return `${Math.round(sec)}s`;
  const m = Math.round(sec / 60);
  if (m < 90) return `${m}m`;
  const h = Math.floor(m / 60);
  const rm = m % 60;
  return rm === 0 ? `${h}h` : `${h}h ${rm}m`;
}

export function fmtBytes(n: number | null | undefined): string {
  if (n == null || !Number.isFinite(n)) return PLACEHOLDER;
  if (n < 1024) return `${Math.max(0, Math.round(n))} B`;
  if (n < 1_048_576) return `${(n / 1024).toFixed(1)} KB`;
  if (n < 1_073_741_824) return `${(n / 1_048_576).toFixed(1)} MB`;
  return `${(n / 1_073_741_824).toFixed(2)} GB`;
}

export const fmtClock = (s: string): string => new Date(s).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

export function fmtAgo(s: string | null | undefined): string {
  if (!s) return "";
  const t = new Date(s).getTime();
  if (!Number.isFinite(t)) return "";
  const mins = Math.floor((Date.now() - t) / 60000);
  if (mins < 1) return "just now";
  // One piece, so a narrow row never leaves "ago" on a line alone.
  if (mins < 60) return `${mins}\u00a0min\u00a0ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}\u00a0h\u00a0ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${unitCount(days, "day")} ago`;
  return `${unitCount(Math.floor(days / 7), "week")} ago`;
}

export function fmtValue(v: unknown): string {
  if (typeof v === "boolean") return v ? "on" : "off";
  if (v == null || v === "") return PLACEHOLDER;
  return typeof v === "object" ? JSON.stringify(v) : String(v);
}
