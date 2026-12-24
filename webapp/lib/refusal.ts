import {
  ACT_WORDS,
  CAP_AXIS_INFO,
  STOP_REASON_INFO,
  type CapAxis,
  type CapAxisInfo,
  type NextAct,
  type Refusal,
  type StopReading,
} from "@/lib/api/types";

const isCapAxis = (key: string): key is CapAxis => key in CAP_AXIS_INFO;

/** An act past a stop in the page's words: what pressing its kind does and the field it fills, or the file read. */
export function actText(act: NextAct): string {
  if (act.reads) return `read ${act.reads}`;
  const leaf = act.field.split(".").at(-1) ?? "";
  const name = isCapAxis(leaf) ? CAP_AXIS_INFO[leaf].title.toLowerCase() : leaf.replaceAll("_", " ");
  const field = name && (act.value !== "" ? `${name} (${act.value})` : name);
  return [act.kind && ACT_WORDS[act.kind], field].filter(Boolean).join(": ");
}

/** *said*, then the acts past it in the browser's words: a stop's or a refusal's. */
export function withActs(said: string, acts: readonly NextAct[]): string {
  const spelled = [...new Set(acts.map(actText))];
  return spelled.length > 0 ? `${said} Next: ${spelled.join("; ")}.`.trim() : said;
}

type RefusalSaid = Readonly<{
  message: Refusal["message"];
  next_acts: readonly NextAct[];
  notes: readonly string[];
}>;

/** A served refusal in the browser's words: its sentence, its acts, then its notes; null where none stands. */
export function refusalText(refusal: RefusalSaid): string;
export function refusalText(refusal: RefusalSaid | null): string | null;
export function refusalText(refusal: RefusalSaid | null): string | null {
  if (refusal === null) return null;
  return [withActs(refusal.message, refusal.next_acts), ...refusal.notes].join(" ");
}

/** What to do past a stop, as its reason's served next step and the acts its reader may press. */
export const stopStep = (stop: StopReading, acts: readonly NextAct[]): string =>
  withActs(stop.stop_reason === null ? "" : STOP_REASON_INFO[stop.stop_reason].next_step, acts);

export interface CapBounds {
  integer?: boolean | undefined;
  minimum?: number | null | undefined;
  maximum?: number | null | undefined;
  exclusive_minimum?: number | null | undefined;
}

// Blank names no cap; REFUSED (malformed or out of bounds) is neither, so the typed text stays to fix.
export type Cap = { value: number } | { blank: true } | { refused: true };

// An omitted `minimum` floors at 0; a null one is no floor.
function bounded(n: number, { integer = false, minimum = 0, maximum, exclusive_minimum }: CapBounds): Cap {
  const out =
    !Number.isFinite(n) ||
    (integer && !Number.isInteger(n)) ||
    (minimum != null && n < minimum) ||
    (maximum != null && n > maximum) ||
    (exclusive_minimum != null && n <= exclusive_minimum);
  return out ? { refused: true } : { value: n };
}

/** The wire value of what a person typed in the axis's own unit, bounded on the wire. */
export function parseCap(raw: string, spec: CapBounds & { scale?: number }): Cap {
  const s = raw.trim();
  if (s === "") return { blank: true };
  const typed = Number(s);
  return Number.isFinite(typed) ? bounded(typed * (spec.scale ?? 1), spec) : { refused: true };
}

/** A cap's wire value as a person types it: in the axis's unit, one of it singular. */
export function capText(axis: CapAxisInfo, value: number): string {
  const n = value / axis.scale;
  if (axis.unit === "USD") return `$${n.toFixed(2)}`;
  return `${n.toLocaleString()} ${n === 1 ? axis.unit.replace(/s$/, "") : axis.unit}`;
}
