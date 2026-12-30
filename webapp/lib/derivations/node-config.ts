import type { ForkAsk } from "@/lib/api";
import {
  type CapabilityMenu,
  type DraftPatch,
  type ModelCapability,
  type NodeConfigParam,
  SCHEMA_DESCRIPTION_PREFIX,
} from "@/lib/api/types";
import { settingText, settingValue } from "@/lib/setting";

// The served row, plus what the editor holds: the typed-in `text`, the ticks it allows, its lock and
// whether the emitted seed keeps it even untouched (a transport fact, never provenance: that is `source`).
export type ConfigRow = NodeConfigParam & {
  node: string;
  text: string;
  allowed: string[];
  locked: boolean;
  inSeed: boolean;
};

export function pickedRoute(
  rows: ConfigRow[],
  menu: CapabilityMenu | null,
): { model: string; caps: ModelCapability | undefined } {
  const picked = rows.find((r) => r.kind === "model");
  const model = picked?.text ?? "";
  const provider = rows.find((r) => r.role === "provider" && r.node === picked?.node)?.text ?? "";
  return { model, caps: menu?.[provider]?.[model] };
}

function asObj(v: unknown): Record<string, unknown> {
  return v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {};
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

// *seed* is what a point ran, laid over the rows; an editor of the served rows lays none (`webapp/CLAUDE.md` I9).
export function configRows(
  schema: Record<string, NodeConfigParam[]> | null,
  seed: Record<string, unknown>,
  node?: string,
): ConfigRow[] {
  if (!schema) return [];
  const scoped = node != null ? schema[node] : undefined;
  const entries: [string, NodeConfigParam[]][] =
    node != null ? (scoped ? [[node, scoped]] : []) : Object.entries(schema);
  return entries.flatMap(([n, params]) => {
    const laid = asObj(seed[n]);
    return params.map((p): ConfigRow => {
      const inSeed = p.key in laid;
      // The lock is the served flag, seeded or not: a steer fork's held param starts held.
      const locked = p.movable_by.length === 0;
      // An untouched axis states nothing: its ticks are the served ones, the menu beside them `axis`'s.
      return { ...p, node: n, text: settingText(p, inSeed ? laid[p.key] : p.value), inSeed, locked, allowed: p.permitted };
    });
  });
}

type Locks = NonNullable<NonNullable<NonNullable<ForkAsk["start"]>["config"]>["optimizer_narrowing"]>;

// Per node, only the locks pressed and the ticks moved off what is served: `optimizer_narrowing`, on a draft and a fork.
export function movedLocks(rows: ConfigRow[]): Locks {
  const locks: Locks = {};
  for (const r of rows) {
    const open = r.locked === (r.movable_by.length > 0) ? { open: !r.locked } : {};
    const allowed = r.allowed.join("\n") === r.permitted.join("\n") ? {} : { allowed: r.allowed };
    const lock = { ...open, ...allowed };
    if (Object.keys(lock).length > 0) (locks[r.node] ??= {})[r.key] = lock;
  }
  return locks;
}

// Only the node's changed knobs: the server lays `config` over the draft's by its paths, a box
// emptied as `null`, the wire's clear.
export function nodeOverlayPatch(node: string, rows: ConfigRow[]): DraftPatch {
  const config: Record<string, unknown> = {};
  for (const r of rows) {
    if (r.text !== settingText(r, r.value)) config[r.key] = settingValue(r, r.text);
  }
  const overlay = Object.keys(config).length > 0 ? { pipeline_overlay: { [node]: config } } : {};
  return { config: { ...overlay, optimizer_narrowing: movedLocks(rows) } };
}

export function nodeLockPatch(
  schema: Record<string, NodeConfigParam[]> | null,
  node: string,
  keys: readonly string[],
  locked: boolean,
): DraftPatch {
  return nodeOverlayPatch(
    node,
    configRows(schema, {}, node).map((r) =>
      keys.includes(r.key) ? { ...r, locked } : r,
    ),
  );
}

// The server's `Locus.name` spelling; mint it nowhere else.
export function flatConfigKey(node: string, param: string): string {
  return `${node}.${param}`;
}

// A key whose box an edit emptied is `null`, the wire's clear: the fork runs without the value.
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
    if (raw.trim() === "" && raw === r.text) continue;
    (overlay[r.node] ??= {})[r.key] = settingValue(r, raw);
  }
  return overlay;
}
