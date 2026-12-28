import { CAP_AXIS_INFO, type CapAxis, type CapAxisInfo } from "@/lib/api/types";

export interface CapBounds {
  integer?: boolean | undefined;
  minimum?: number | null | undefined;
  maximum?: number | null | undefined;
  exclusive_minimum?: number | null | undefined;
}

// Blank names no cap; REFUSED (malformed or out of bounds) is neither, so the typed text stays to fix.
export type Cap = { value: number } | { blank: true } | { refused: string };

// An omitted `minimum` floors at 0; a null one is no floor.
function bounded(n: number, { integer = false, minimum = 0, maximum, exclusive_minimum }: CapBounds): Cap {
  if (!Number.isFinite(n)) return { refused: "a number" };
  if (integer && !Number.isInteger(n)) return { refused: "a whole number" };
  if (minimum != null && n < minimum) return { refused: `${minimum} or more` };
  if (maximum != null && n > maximum) return { refused: `${maximum} or less` };
  if (exclusive_minimum != null && n <= exclusive_minimum) return { refused: `more than ${exclusive_minimum}` };
  return { value: n };
}

export function isCapAxis(key: string): key is CapAxis {
  return key in CAP_AXIS_INFO;
}

// The wire value of what an operator typed in the axis's unit, bounded on the wire.
export function parseCapIn(raw: string, spec: CapBounds & { scale: number }): Cap {
  const s = raw.trim();
  return s === "" ? { blank: true } : bounded(Number(s) * spec.scale, spec);
}

// A `CommitInput`'s refusal of a number that rides a later press, so no server is asked as it is typed.
export const capRefusal = (spec: CapBounds & { scale: number }) => (raw: string): string | null => {
  const cap = parseCapIn(raw, spec);
  return "refused" in cap ? `“${raw}” should be ${cap.refused}` : null;
};

// A cap's wire value as an operator types it: in the axis's unit, one of it singular.
export function capText(axis: CapAxisInfo, value: number): string {
  const n = value / axis.scale;
  return `${n} ${n === 1 ? axis.unit.replace(/s$/, "") : axis.unit}`;
}

// The one number field, drawn as text: a `type="number"` hands over "" for what the browser cannot read,
// so a mistyped cap would leave as no cap. What is typed reaches `parseCapIn`, which holds the bounds.
export const numberInput = ({ integer }: CapBounds) =>
  ({ type: "text", inputMode: integer ? "numeric" : "decimal" }) as const;
