import { CAP_AXIS_INFO, type CapAxis } from "@/lib/api/types";
import { capText, parseCap } from "@/lib/refusal";
import type { DraftPatch } from "@/lib/state/draft";

/** The part of JSON Schema a set-up step is served in. */
export interface FieldSchema {
  type?: string;
  title?: string;
  description?: string;
  enum?: string[];
  minimum?: number;
  exclusiveMinimum?: number;
  maximum?: number;
  minLength?: number;
  maxLength?: number;
  pattern?: string;
  /** Rides this start alone, stored on no draft. */
  writeOnly?: boolean;
  default?: unknown;
  /** What an emptied field sends. */
  blank?: unknown;
  required?: string[];
  properties?: Record<string, FieldSchema>;
}

type Json = Record<string, unknown>;
const obj = (v: unknown): Json => (v !== null && typeof v === "object" && !Array.isArray(v) ? (v as Json) : {});

export const patchAt = (path: readonly string[], value: unknown): DraftPatch =>
  path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

export const readAt = (from: unknown, path: readonly string[]): unknown => path.reduce<unknown>((at, key) => obj(at)[key], from);

/** *target* with one place written; null takes the key out: a blank field is the absent value. */
export function setIn<T extends object>(target: T, path: readonly string[], value: unknown): T {
  const [head, ...rest] = path;
  if (head === undefined) return target;
  const out: Json = { ...(target as Json) };
  const next = rest.length > 0 ? setIn(obj(out[head]), rest, value) : value;
  if (next === null || next === undefined) delete out[head];
  else out[head] = next;
  return out as T;
}

export interface Leaf {
  path: string[];
  field: FieldSchema;
  required: boolean;
  /** Not stored: it goes with the Start. */
  once: boolean;
  axis: CapAxis | null;
  group: FieldSchema;
}

/** A step's fields, flat, each at the path its answer is sent to. */
export function leavesOf(schema: FieldSchema, path: string[] = [], once = false): Leaf[] {
  return Object.entries(schema.properties ?? {}).flatMap(([key, field]) => {
    const at = [...path, key];
    const w = once || field.writeOnly === true;
    if (field.properties) return leavesOf(field, at, w);
    return [{ path: at, field, required: schema.required?.includes(key) === true, once: w, axis: key in CAP_AXIS_INFO ? (key as CapAxis) : null, group: schema }];
  });
}

/** The launch's own fields before anything is typed. */
export const seeded = (schema: FieldSchema): Json =>
  Object.values(schema.properties ?? {})
    .flatMap((step) => leavesOf(step))
    .reduce<Json>((held, l) => (l.once && l.field.default !== undefined ? setIn(held, l.path, l.field.default) : held), {});

/** What was typed as its wire value, or undefined where the field cannot hold it. */
export function parseLeaf({ field, required, once, axis }: Leaf, text: string): unknown {
  const t = text.trim();
  if (t === "") return required ? undefined : once ? null : (field.blank ?? null);
  if (field.type === "number" || field.type === "integer") {
    const cap = parseCap(t, {
      integer: field.type === "integer",
      minimum: field.minimum ?? null,
      maximum: field.maximum,
      exclusive_minimum: field.exclusiveMinimum,
      scale: axis === null ? 1 : CAP_AXIS_INFO[axis].scale,
    });
    return "value" in cap ? cap.value : undefined;
  }
  if (field.pattern !== undefined && !new RegExp(field.pattern).test(t)) return undefined;
  if (field.maxLength !== undefined && t.length > field.maxLength) return undefined;
  return t;
}

/** A stored value as its box shows it; a blank's own word is an empty box. */
export function leafText({ field, axis }: Leaf, value: unknown): string {
  if (value === null || value === undefined || value === field.blank) return "";
  if (typeof value === "number") return String(axis === null ? value : value / CAP_AXIS_INFO[axis].scale);
  return typeof value === "string" || typeof value === "boolean" ? String(value) : JSON.stringify(value);
}

export const leafSaid = (l: Leaf, value: unknown): string | null =>
  typeof value === "number" && l.axis !== null ? capText(CAP_AXIS_INFO[l.axis], value) : leafText(l, value) || null;

export interface RootDraft {
  label: string;
  optimizer: string;
  /** A setting sits here only while this one runs it unlike the set-up above. */
  nodes: Record<string, { config: Json }>;
}

/** The first free name for one more to compare. */
export function rootLabel(roots: readonly RootDraft[], optimizer: string): string {
  const taken = roots.map((r) => r.label);
  for (let n = 1; ; n++) {
    const label = n === 1 ? optimizer : `${optimizer}_${n}`;
    if (!taken.includes(label)) return label;
  }
}
