import {
  type CapabilityMenu,
  type DraftPatch,
  type ModelCapability,
  type NodeConfigParam,
  SCHEMA_DESCRIPTION_PREFIX,
} from "@/lib/api/types";
import { settingText, settingValue } from "@/lib/setting";

// The served row, plus what the editor holds: the typed-in `text`, the ticks it allows and its lock.
export type ConfigRow = NodeConfigParam & {
  text: string;
  allowed: string[];
  locked: boolean;
};

export function pickedRoute(
  rows: ConfigRow[],
  menu: CapabilityMenu | null,
): { model: string; caps: ModelCapability | undefined } {
  const model = rows.find((r) => r.kind === "model")?.text ?? "";
  const provider = rows.find((r) => r.role === "provider")?.text ?? "";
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

// One node's served rows as an editor holds them. An untouched axis states nothing: its ticks are the served ones, the
// menu beside them `axis`'s.
export const configRows = (params: readonly NodeConfigParam[]): ConfigRow[] =>
  params.map((p) => ({ ...p, text: settingText(p, p.value), locked: p.movable_by.length === 0, allowed: p.permitted }));

type Locks = NonNullable<NonNullable<DraftPatch["config"]>["optimizer_narrowing"]>;

// Only the locks pressed and the ticks moved off what is served: `optimizer_narrowing`.
function movedLocks(node: string, rows: ConfigRow[]): Locks {
  const locks: Locks = {};
  for (const r of rows) {
    const open = r.locked === (r.movable_by.length > 0) ? { open: !r.locked } : {};
    const allowed = r.allowed.join("\n") === r.permitted.join("\n") ? {} : { allowed: r.allowed };
    const lock = { ...open, ...allowed };
    if (Object.keys(lock).length > 0) (locks[node] ??= {})[r.key] = lock;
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
  return { config: { ...overlay, optimizer_narrowing: movedLocks(node, rows) } };
}

export const nodeLockPatch = (node: string, params: readonly NodeConfigParam[], keys: readonly string[], locked: boolean): DraftPatch =>
  nodeOverlayPatch(node, configRows(params).map((r) => (keys.includes(r.key) ? { ...r, locked } : r)));
