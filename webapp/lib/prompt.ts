import { useMemo } from "react";
import { evidenceRead } from "@/lib/api";
import { PROMPT_FIELD_INFO, type HierarchyCandidate } from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { below, type Run } from "@/lib/state/run";
import { value } from "@/lib/format";

/** A step of the line a version grew along: what that version's configuration was, field by field. */
export interface Along {
  /** The version's sheet key. */
  version: string;
  label: string;
  config: Readonly<Record<string, string>>;
}

export interface GrownField {
  /** `node.field`, as the configuration names it. */
  id: string;
  node: string;
  field: string;
  label: string;
  steps: { version: string; label: string; text: string }[];
}

const isText = (field: string) => field in PROMPT_FIELD_INFO;
const ORDER = Object.keys(PROMPT_FIELD_INFO);
const cut = (id: string): [string, string] => [id.slice(0, id.indexOf(".")), id.slice(id.indexOf(".") + 1)];

/** The words of the last step, each field with every text it was on the way; a field nobody ever wrote is left out. */
export function fieldsOf(along: readonly Along[]): GrownField[] {
  const ids = new Set(along.flatMap((a) => Object.keys(a.config).filter((id) => isText(cut(id)[1]))));
  const nodes = [...new Set([...ids].map((id) => cut(id)[0]))];
  return [...ids]
    .map((id) => {
      const [node, field] = cut(id);
      const steps = along.map((a) => ({ version: a.version, label: a.label, text: a.config[id] ?? "" }));
      return { id, node, field, label: PROMPT_FIELD_INFO[field]?.label ?? field, steps };
    })
    .filter((f) => f.steps.some((s) => s.text !== ""))
    .sort((a, b) => nodes.indexOf(a.node) - nodes.indexOf(b.node) || ORDER.indexOf(a.field) - ORDER.indexOf(b.field));
}

export interface Moved {
  id: string;
  was: string;
  now: string;
  version: string;
  label: string;
}

/** The settings, none of them words, that moved along the way: each at the step that moved it last. */
export function movedOf(along: readonly Along[]): Moved[] {
  const out = new Map<string, Moved>();
  along.forEach((a, i) => {
    const was = along[i - 1]?.config;
    if (!was) return;
    for (const id of new Set([...Object.keys(was), ...Object.keys(a.config)])) {
      if (isText(cut(id)[1]) || was[id] === a.config[id]) continue;
      out.set(id, { id, was: out.get(id)?.was ?? value(was[id]), now: value(a.config[id]), version: a.version, label: a.label });
    }
  });
  return [...out.values()].filter((m) => m.was !== m.now);
}

/** The whole prompt as text, to paste anywhere: each node's fields in their served order. */
export const promptText = (fields: readonly GrownField[]): string =>
  fields.flatMap((f) => f.steps.at(-1)?.text || []).join("\n\n");

/** The line *version* grew along, the start first and itself last: each from the one it was written from. */
export function useAlong(run: Run, version: HierarchyCandidate | null): { along: Along[] | null; read: ReadResult<unknown> } {
  const line = useMemo(() => {
    const out: string[] = [];
    for (let at = version?.address ?? null; at !== null && !out.includes(at); at = run.versions.get(at)?.facts.descends_from ?? null)
      out.unshift(at);
    return out;
  }, [version, run.versions]);
  const read = useRead(line.length > 0 ? evidenceRead(line, { config: true }, false) : null);
  const body = shownData(read);
  const along = useMemo(
    () =>
      body === null
        ? null
        : line.flatMap((address): Along[] => {
            const config = body.subjects.find((s) => s.address === address)?.config;
            return config ? [{ version: below(address), label: run.versions.get(address)?.label ?? address, config }] : [];
          }),
    [body, line, run.versions],
  );
  return { along, read };
}
