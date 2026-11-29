import {
  type CapabilityMenu,
  type DraftPatch,
  type ModelCapability,
  type NodeConfigParam,
  type ParamIntent,
  SCHEMA_DESCRIPTION_PREFIX,
} from "@/lib/api/types";

export type ConfigMode = "search-space" | "values";

// The served row, plus what the editor holds: the typed-in `text`, the ticks it allows, its lock and
// whether the emitted seed keeps it even untouched (a transport fact, never provenance: that is `source`).
export type ConfigRow = NodeConfigParam & {
  node: string;
  text: string;
  allowed: string[];
  // Only a free-valued param reads this: an enumerable axis locks by `allowed.length <= 1`.
  locked: boolean;
  inSeed: boolean;
};

export function pickedRoute(
  rows: ConfigRow[],
  menu: CapabilityMenu | undefined,
): { model: string; caps: ModelCapability | undefined } {
  const picked = rows.find((r) => r.kind === "model");
  const model = picked?.text ?? "";
  const provider = rows.find((r) => r.role === "provider" && r.node === picked?.node)?.text ?? "";
  return { model, caps: menu?.[provider]?.[model] };
}

// Display only: emitted as ticks, it would save the model's refusals as the campaign's choice.
export function effortLadder(row: ConfigRow, caps: ModelCapability | undefined): string[] {
  if (row.role !== "effort") return row.options;
  return caps?.reasoning_efforts ?? row.options;
}

function asObj(v: unknown): Record<string, unknown> {
  return v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {};
}

// A row's text as the editor shows it: the served value unless *value* is given.
export function rowText(p: NodeConfigParam, value: unknown = p.value): string {
  if (value == null) return "";
  return p.kind === "nested" ? JSON.stringify(value, null, 1) : String(value);
}

function parseNested(raw: string): unknown {
  if (raw.trim() === "") return "";
  try {
    return JSON.parse(raw);
  } catch {
    return undefined;
  }
}

// Off the served `params` (what each node runs, a reused dataset's own contract included), never
// `node_output_schema`, which is empty while the node answers as `text`.
export function authoredOutputSchema(
  overlay: Record<string, unknown>,
  node: string,
): Record<string, unknown> | undefined {
  const schema = asObj(asObj(overlay[node]).output_schema);
  return Object.keys(schema).length > 0 ? schema : undefined;
}

export function authoredAnswerFields(
  overlay: Record<string, unknown>,
  node: string,
): string[] | undefined {
  const fields = asObj(overlay[node]).answer_fields;
  return Array.isArray(fields) ? fields.filter((f): f is string => typeof f === "string") : undefined;
}

export function descriptionSubtree(keys: readonly string[], path: string): string[] {
  const key = SCHEMA_DESCRIPTION_PREFIX + path;
  return path === "" ? [...keys] : keys.filter((k) => k === key || k.startsWith(`${key}.`));
}

// `valuesSeed` is read in `values` mode only: search-space rows are served (`webapp/CLAUDE.md` I9).
export function configRows(
  schema: Record<string, NodeConfigParam[]> | null,
  valuesSeed: Record<string, unknown>,
  mode: ConfigMode,
  node?: string,
): ConfigRow[] {
  if (!schema) return [];
  const scoped = node != null ? schema[node] : undefined;
  const entries: [string, NodeConfigParam[]][] =
    node != null ? (scoped ? [[node, scoped]] : []) : Object.entries(schema);
  return entries.flatMap(([n, params]) => {
    const seed = asObj(valuesSeed[n]);
    return params.map((p): ConfigRow => {
      const inSeed = mode === "values" && p.key in seed;
      const row = { ...p, node: n, text: rowText(p, inSeed ? seed[p.key] : p.value), inSeed };
      // A values row offers the whole menu: a fork may be steered off the permitted set (grade-C taint).
      return mode === "search-space"
        ? { ...row, allowed: p.permitted, locked: p.movable_by.length === 0 }
        : { ...row, allowed: p.options, locked: false };
    });
  });
}

export function rowIntents(rows: ConfigRow[]): ParamIntent[] {
  return rows.map((r) => ({ key: r.key, open: !r.locked, allowed: r.allowed }));
}

// Only the node's changed knobs: the server lays `config` over the draft's by its paths, a box
// emptied as `null`, the wire's clear.
export function nodeOverlayPatch(node: string, rows: ConfigRow[]): DraftPatch {
  const config: Record<string, unknown> = {};
  for (const r of rows) {
    if (r.text !== rowText(r)) {
      const value = r.text.trim() === "" ? null : parseParam(r, r.text);
      if (value !== undefined) config[r.key] = value;
    }
  }
  const narrowing = { node_narrowing: { [node]: rowIntents(rows) } };
  if (Object.keys(config).length === 0) return narrowing;
  return { config: { pipeline_overlay: { [node]: config } }, ...narrowing };
}

export function nodeLockPatch(
  schema: Record<string, NodeConfigParam[]> | null,
  node: string,
  keys: readonly string[],
  locked: boolean,
): DraftPatch {
  return nodeOverlayPatch(
    node,
    configRows(schema, {}, "search-space", node).map((r) =>
      keys.includes(r.key) ? { ...r, locked } : r,
    ),
  );
}

// The server's `Locus.name` spelling; mint it nowhere else.
export function flatConfigKey(node: string, param: string): string {
  return `${node}.${param}`;
}

// Diffed against the browser's own seed, never `SubjectReading.config`: its Python `str` reads a bool `"True"`.
export function overlayEdits(
  emitted: Record<string, Record<string, unknown>>,
  seed: Record<string, unknown>,
): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [node, params] of Object.entries(emitted)) {
    const seeded = asObj(seed[node]);
    for (const [param, value] of Object.entries(params)) {
      const was = param in seeded ? String(seeded[param]) : "";
      if (String(value) !== was) out[flatConfigKey(node, param)] = String(value);
    }
  }
  // A seeded param the emission dropped was cleared to "inherit" — still an edit.
  for (const [node, params] of Object.entries(seed)) {
    const seeded = asObj(params);
    for (const param of Object.keys(seeded)) {
      if (!(param in (emitted[node] ?? {}))) out[flatConfigKey(node, param)] = "";
    }
  }
  return out;
}

export function applyFlatEdits(
  seed: Record<string, unknown>,
  flat: ReadonlyMap<string, string>,
): Record<string, unknown> {
  if (flat.size === 0) return seed;
  const out: Record<string, unknown> = { ...seed };
  for (const [key, value] of flat) {
    const cut = key.indexOf(".");
    if (cut <= 0) continue;
    const node = key.slice(0, cut);
    const param = key.slice(cut + 1);
    out[node] = { ...asObj(out[node]), [param]: value };
  }
  return out;
}

// A seeded key whose box an edit emptied is `null`, the wire's clear: the fork drops the
// candidate's value and the layer below shows through.
export function seedOverlayFromRows(
  rows: ConfigRow[],
  edits: Record<string, string>,
): Record<string, Record<string, unknown>> {
  const overlay: Record<string, Record<string, unknown>> = {};
  for (const r of rows) {
    if (r.kind === "prompt") continue; // the fork's prompt rides `origin_prompts`, never config
    const edit = edits[flatConfigKey(r.node, r.key)];
    if (!r.inSeed && (edit === undefined || edit === r.text)) continue;
    const raw = edit ?? r.text;
    const value = raw.trim() === "" ? (r.inSeed ? null : undefined) : parseParam(r, raw);
    if (value === undefined) continue;
    (overlay[r.node] ??= {})[r.key] = value;
  }
  return overlay;
}

export function knobText(value: unknown): string {
  if (value === null || value === undefined) return "";
  return typeof value === "string" ? value : JSON.stringify(value);
}

function withinBounds(knob: NodeConfigParam, n: number): boolean {
  return (
    (knob.minimum === null || n >= knob.minimum) &&
    (knob.exclusive_minimum === null || n > knob.exclusive_minimum) &&
    (knob.maximum === null || n <= knob.maximum) &&
    (knob.exclusive_maximum === null || n < knob.exclusive_maximum)
  );
}

export function knobRange(knob: NodeConfigParam): string | null {
  const low = knob.exclusive_minimum ?? knob.minimum;
  const high = knob.exclusive_maximum ?? knob.maximum;
  if (low === null && high === null) return null;
  const open = knob.exclusive_minimum !== null || low === null ? "(" : "[";
  const close = knob.exclusive_maximum !== null || high === null ? ")" : "]";
  return `${open}${low ?? "−∞"}, ${high ?? "∞"}${close}`;
}

// The one reading of a typed-in value, by the served row's type: `undefined` is unrepresentable
// (off its bounds, a bad nested draft), which every emitter drops; a blank is null where legal.
export function parseParam(type: NodeConfigParam, text: string): unknown {
  const t = text.trim();
  if (type.kind === "number" || type.kind === "nested") {
    if (t === "") return type.nullable ? null : undefined;
    if (type.kind === "nested") return parseNested(t);
    if (type.options.includes(t)) return t;
    const n = Number(t);
    if (!Number.isFinite(n) || (type.integer && !Number.isInteger(n))) return undefined;
    return withinBounds(type, n) ? n : undefined;
  }
  if (type.kind === "bool") return t === "true";
  return t === "" && type.nullable ? null : text;
}
