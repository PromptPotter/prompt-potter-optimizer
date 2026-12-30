import { CAP_AXIS_INFO, type CapAxis, type CapAxisInfo, type NodeConfigParam } from "@/lib/api/types";

// What a typed-in value is, as its served row says. The wire carries `scale` times what is typed.
type Bounds = "integer" | "options" | "minimum" | "exclusive_minimum" | "maximum" | "exclusive_maximum";
export type Setting = Partial<Pick<NodeConfigParam, Bounds>> & {
  kind: NodeConfigParam["kind"];
  scale?: number;
};

export function isCapAxis(key: string): key is CapAxis {
  return key in CAP_AXIS_INFO;
}

export const capSetting = (axis: CapAxis): Setting => ({ kind: "number", ...CAP_AXIS_INFO[axis] });

// A cap's wire value as an operator types it: in the axis's unit, one of it singular.
export function capText(axis: Pick<CapAxisInfo, "unit" | "scale">, value: number): string {
  const n = value / axis.scale;
  return `${n} ${n === 1 ? axis.unit.replace(/s$/, "") : axis.unit}`;
}

// A scaled number less what binary arithmetic adds: 57 at a scale of 0.01 is 0.57.
const plain = (n: number) => Number(n.toPrecision(12));

// *value* as its box shows it, a structure laid by *indent*.
export function settingText({ scale = 1 }: Setting, value: unknown, indent = 1): string {
  if (value === null || value === undefined) return "";
  if (typeof value === "object") return JSON.stringify(value, null, indent);
  return String(typeof value === "number" ? (scale === 1 ? value : plain(value / scale)) : value);
}

export function settingRange(row: NodeConfigParam): string | null {
  const low = row.exclusive_minimum ?? row.minimum;
  const high = row.exclusive_maximum ?? row.maximum;
  if (low === null && high === null) return null;
  const open = row.exclusive_minimum !== null || low === null ? "(" : "[";
  const close = row.exclusive_maximum !== null || high === null ? ")" : "]";
  return `${open}${low ?? "−∞"}, ${high ?? "∞"}${close}`;
}

// The one reading of a typed-in value: a blank is null, the wire's clear, and a text the kind does not read goes as
// typed, for the server to refuse in its own words.
export function settingValue({ kind, scale = 1 }: Setting, text: string): unknown {
  const t = text.trim();
  if (t === "") return null;
  if (kind === "bool") return t === "true";
  if (kind === "nested") {
    try {
      return JSON.parse(t);
    } catch {
      return t;
    }
  }
  if (kind !== "number" || !Number.isFinite(Number(t))) return text;
  return scale === 1 ? Number(t) : plain(Number(t) * scale);
}

// THE wording of a number its row does not take, in the unit it is typed in; no server is asked.
export const settingRefusal = (row: Setting) => (text: string): string | null => {
  const n = settingValue(row, text);
  if (n === null || row.options?.includes(text.trim())) return null;
  const { integer, scale = 1, minimum: least, maximum: most, exclusive_minimum: above } = row;
  let should: string;
  if (typeof n !== "number") should = "a number";
  else if (integer && !Number.isInteger(n)) should = "a whole number";
  else if (least != null && n < least) should = `${least / scale} or more`;
  else if (most != null && n > most) should = `${most / scale} or less`;
  else if (above != null && n <= above) should = `more than ${above / scale}`;
  else return null;
  return `“${text}” should be ${should}`;
};
