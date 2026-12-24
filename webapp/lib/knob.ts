import type { NodeConfigParam, NodeOutputSchema, ParamIntent } from "@/lib/api/types";

/** A served value as its box shows it. */
export const knobText = (v: unknown): string =>
  v === null || v === undefined ? "" : typeof v === "object" ? JSON.stringify(v, null, 1) : String(v as string | number | boolean);

const within = (p: NodeConfigParam, n: number): boolean =>
  (p.minimum === null || n >= p.minimum) &&
  (p.exclusive_minimum === null || n > p.exclusive_minimum) &&
  (p.maximum === null || n <= p.maximum) &&
  (p.exclusive_maximum === null || n < p.exclusive_maximum);

/** What was typed, as the wire's value: undefined where the setting cannot hold it, null where it is emptied. */
export function parseKnob(p: NodeConfigParam, text: string): unknown {
  const t = text.trim();
  if (t === "") return null;
  if (p.kind === "nested") {
    try {
      return JSON.parse(t) as unknown;
    } catch {
      return undefined;
    }
  }
  if (p.kind === "bool") return t === "true";
  if (p.kind !== "number" || p.options.includes(t)) return text;
  const n = Number(t);
  return Number.isFinite(n) && (!p.integer || Number.isInteger(n)) && within(p, n) ? n : undefined;
}

export function knobRange(p: NodeConfigParam): string | null {
  const [low, high] = [p.exclusive_minimum ?? p.minimum, p.exclusive_maximum ?? p.maximum];
  if (low === null && high === null) return null;
  if (high === null) return `${p.exclusive_minimum !== null ? "above" : "from"} ${low}`;
  return low === null ? `up to ${high}` : `${low} to ${high}`;
}

/** What the search may do with a setting, as the draft or a fork is told: the served state until pressed otherwise. */
export const intentOf = (p: NodeConfigParam): ParamIntent => ({ key: p.key, open: p.movable_by.length > 0, allowed: p.permitted });

/** A node's intents whole, one changed: the server replaces a node's list, never merges it. */
export const intentsWith = (params: readonly NodeConfigParam[], held: readonly ParamIntent[], next: ParamIntent): ParamIntent[] =>
  params.map((p) => (p.key === next.key ? next : (held.find((h) => h.key === p.key) ?? intentOf(p))));

export type Shape = Record<string, unknown>;
const obj = (v: unknown): Shape => (v !== null && typeof v === "object" && !Array.isArray(v) ? (v as Shape) : {});
const leaf = (type: string, description: string): Shape =>
  type === "array" ? { type, description, items: { type: "string" } } : { type, description };

const FIELD: Shape = leaf("string", "");

/** The object schema that holds *at*'s fields, a list's in its items. */
const inside = (s: Shape): Shape => (s.type === "array" ? obj(s.items) : s);

export const shapeFields = (s: Shape): [string, Shape][] => Object.entries(obj(inside(s).properties)).map(([k, v]) => [k, obj(v)]);

function withFields(s: Shape, fields: readonly (readonly [string, Shape])[]): Shape {
  const held = { ...inside(s), type: "object", properties: Object.fromEntries(fields) };
  return s.type === "array" ? { ...s, items: held } : held;
}

/** The schema with one field replaced, renamed, or taken out (null), at its place. */
export const shapeWith = (s: Shape, name: string, to: readonly [string, Shape] | null): Shape =>
  withFields(
    s,
    shapeFields(s).flatMap((f) => (f[0] !== name ? [f] : to === null ? [] : [to])),
  );

export function shapeAdd(s: Shape): Shape {
  const taken = shapeFields(s).map(([k]) => k);
  let i = taken.length + 1;
  while (taken.includes(`field_${i}`)) i++;
  return withFields(s, [...shapeFields(s), [`field_${i}`, FIELD]]);
}

export const retyped = (field: Shape, type: string): Shape =>
  type === "object"
    ? { ...withFields({}, [["field_1", FIELD]]), description: field.description ?? "" }
    : leaf(type, typeof field.description === "string" ? field.description : "");

/** The answer's schema a node was given: what it runs, never the read-only outline, which is empty while it answers as text. */
export function shapeOf(params: Record<string, unknown>, node: string): { schema: Shape; answers: string[] } | null {
  const own = obj(params[node]);
  const schema = obj(own.output_schema);
  if (Object.keys(schema).length === 0) return null;
  return { schema, answers: Array.isArray(own.answer_fields) ? own.answer_fields.map(String) : [] };
}

export const EDITABLE = (out: NodeOutputSchema | null | undefined): string[] => out?.editable_types ?? ["string"];
