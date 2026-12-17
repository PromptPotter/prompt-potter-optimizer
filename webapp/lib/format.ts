import {
  type Estimate,
  type MeasuredLift,
  type MeasuredUnit,
  LIFT_SIDE_INFO,
  RECENT_STEP_S,
  SAMPLE_TAG_DIGITS,
  UNIT_FORMATS,
  type MeasurandUnit,
} from "@/lib/api/types";
import { cx } from "@/lib/cx";

type LiftSide = MeasuredLift["side"];

export const PLACEHOLDER = "—";

// A row's slot as every surface prints it (`domain/bank.py::sample_tag`): `#007`.
export function fmtSampleTag(position: number): string {
  return `#${String(position).padStart(SAMPLE_TAG_DIGITS, "0")}`;
}

// A `{name}` in served words stands for the served model's field of that name.
export function filled(words: string, model: object): string {
  const fields = model as Record<string, unknown>;
  return words.replace(/\{(\w+)\}/g, (_, name: string) => String(fields[name]));
}

export function unitPlural(unit: MeasuredUnit): string {
  return `${unit}s`;
}

export function unitCount(n: number, unit: MeasuredUnit): string {
  return `${n} ${n === 1 ? unit : unitPlural(unit)}`;
}

export function cssPct(fraction: number): string {
  return `${fraction * 100}%`;
}

export function fmtSecs(s: number | null | undefined): string {
  if (typeof s !== "number" || !Number.isFinite(s)) return PLACEHOLDER;
  if (s < 1) return `${(s * 1000).toFixed(0)}ms`;
  if (s < 60) return `${s.toFixed(2)}s`;
  return `${(s / 60).toFixed(1)}m`;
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

// `RECENT_STEP_S` is counted in `llm_call_progress` heartbeats: the ray must carry them or every backend query shows a gap.
export function fmtGap(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < RECENT_STEP_S) return "";
  if (seconds < 90 * 60) return `${Math.round(seconds / 60)}m`;
  if (seconds < 36 * 3600) return `${Math.round(seconds / 3600)}h`;
  return `${Math.round(seconds / 86_400)}d`;
}

export function fmtCompact(v: number): string {
  if (v >= 1_000_000) return `${(v / 1_000_000).toFixed(1)}M`;
  if (v >= 1_000) return `${(v / 1_000).toFixed(1)}k`;
  return v.toLocaleString();
}

export function fmtBytes(n: number | null | undefined): string {
  if (n == null || !Number.isFinite(n)) return PLACEHOLDER;
  if (n < 1024) return `${Math.max(0, Math.round(n))} B`;
  if (n < 1_048_576) return `${(n / 1024).toFixed(1)} KB`;
  if (n < 1_073_741_824) return `${(n / 1_048_576).toFixed(1)} MB`;
  return `${(n / 1_073_741_824).toFixed(2)} GB`;
}

// `null` means nothing was tested.
export function fmtPValue(p: number | null): string {
  if (p == null) return PLACEHOLDER;
  if (p < 0.001) return "p<0.001 ***";
  if (p < 0.01) return `p=${p.toFixed(3)} **`;
  if (p < 0.05) return `p=${p.toFixed(2)} *`;
  return `p=${p.toFixed(2)} (ns)`;
}

const finite = (v: number | null | undefined): v is number =>
  typeof v === "number" && Number.isFinite(v);

const COMPACT_STEPS: [number, string][] = [
  [1_000_000, "M"],
  [1_000, "k"],
];

// Ties a value to its word and a bound to its pair, so a narrow line breaks only between them.
const NBSP = String.fromCharCode(0xa0);

// A plotted point in its unit's served format, where no served word can ride: money under a dollar
// keeps three significant digits, so a sub-cent value never reads as zero; a lift reads signed.
export function fmtPlotted(unit: MeasurandUnit, v: number | null | undefined, form?: Estimate["form"]): string {
  if (!finite(v)) return PLACEHOLDER;
  const f = UNIT_FORMATS[unit];
  const scaled = f.scale * v;
  const size = Math.abs(scaled);
  const lift = form === "lift";
  const digits = lift ? f.lift_digits : f.digits;
  const step = f.compact ? COMPACT_STEPS.find(([at]) => size >= at) : undefined;
  const text = step
    ? `${(size / step[0]).toFixed(1)}${step[1]}`
    : digits !== null
      ? size.toFixed(digits)
      : size > 0 && size < 1
        ? size.toPrecision(3)
        : size.toFixed(2);
  const sign = scaled < 0 ? "-" : lift ? "+" : "";
  return lift ? `${sign}${text}${NBSP}${f.lift_word}` : `${f.prefix}${sign}${text}${f.suffix}`;
}

// The cells a pool read; `null` is unknown, never 0.
export function fmtCells(n: number | null): string {
  return `${n ?? "?"} cell${n === 1 ? "" : "s"}`;
}

export function fmtSigned(v: number | null | undefined, digits: number): string {
  if (typeof v !== "number" || !Number.isFinite(v)) return PLACEHOLDER;
  return `${v >= 0 ? "+" : ""}${v.toFixed(digits)}`;
}

export function fmtLogits(v: number): string {
  return `${v.toFixed(2)} logits`;
}

// A side's served ink (`LIFT_SIDE_INFO`); no side reads as a band spanning zero.
export function sideTone(side: LiftSide | null | undefined): string {
  return cx("l4-eff", `tone-${LIFT_SIDE_INFO[side ?? "spans"].tone}`);
}

export function fmtClock(s: unknown): string {
  if (!s) return PLACEHOLDER;
  try {
    return new Date(String(s)).toLocaleTimeString();
  } catch {
    return String(s);
  }
}

export function fmtDateTime(s: unknown): string {
  if (!s) return PLACEHOLDER;
  try {
    return new Date(String(s)).toLocaleString();
  } catch {
    return String(s);
  }
}

export function fmtAgo(s: unknown): string {
  if (!s) return "";
  const t = new Date(String(s)).getTime();
  if (!Number.isFinite(t)) return "";
  const mins = Math.floor((Date.now() - t) / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days} day${days === 1 ? "" : "s"} ago`;
  const weeks = Math.floor(days / 7);
  return `${weeks} week${weeks === 1 ? "" : "s"} ago`;
}

export function fmtText(v: unknown): string {
  if (v == null || v === "") return PLACEHOLDER;
  return String(v);
}

export function fmtValue(v: unknown, opts?: { pretty?: boolean }): string {
  if (typeof v === "boolean") return v ? "ON" : "OFF";
  if (v != null && typeof v === "object") {
    try {
      return opts?.pretty ? JSON.stringify(v, null, 2) : JSON.stringify(v);
    } catch {
      return String(v);
    }
  }
  return fmtText(v);
}
