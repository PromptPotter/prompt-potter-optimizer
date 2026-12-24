// A node's settings, typed by their served rows: read as a list, or edited where its host may write.

import { Fragment, useMemo, useState } from "react";
import { MOVABLE_AGENT_LABELS, type CapabilityMenu, type DraftPatch, type ModelCapability, type NodeConfigParam, type ParamIntent } from "@/lib/api/types";
import type { NodeScope } from "@/lib/address";
import { configRows, flatConfigKey, knobRange, nodeOverlayPatch, parseParam, pickedRoute, rowIntents, seedOverlayFromRows, type ConfigMode, type ConfigRow } from "@/lib/derivations";
import { useNodeSchema } from "@/lib/hooks/useConnector";
import { useStableContent } from "@/lib/stable";
import { Button, Check, CommitInput, Fold, ReadState, Rows, Select } from "@/components/ui";

export const inWords = (key: string) => key.split(".").at(-1)!.replaceAll("_", " ");

const searchedBy = (row: NodeConfigParam): string =>
  row.movable_by.length > 0
    ? `the ${row.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(" and the ")} may change it`
    : row.never_axis === "cost_lever"
      ? "never searched: it moves the price, not the answer"
      : row.never_axis === "schema_owned"
        ? "never searched: it is the shape the answer is read by"
        : row.held
          ? "held still for this run"
          : "";

// The one widget a value is typed into. `blank` is what an emptied field means to its host: the value
// below (`inherit`) or the setting's own null.
export function Value({ type, name, text, blank, disabled = false, onCommit }: { type: NodeConfigParam; name: string; text: string; blank: "inherit" | "null"; disabled?: boolean; onCommit: (text: string) => void }) {
  if (type.kind === "bool") return <Check checked={text === "true"} disabled={disabled} onChange={(on) => onCommit(String(on))}>{name}</Check>;
  if (type.kind === "enum" && !type.axis.length) {
    const options = [...new Set([...(text ? [text] : []), ...type.options])];
    return <Select aria-label={name} value={text} disabled={disabled} options={options.map((o) => ({ value: o, label: o }))} onChange={onCommit} />;
  }
  const field = {
    value: text,
    disabled,
    "aria-label": name,
    placeholder: [blank === "inherit" ? "as it is" : type.nullable ? "off" : "", ...type.options].filter(Boolean).join(" · ") || undefined,
    // Out of bounds stays on screen, unsent.
    validate: (d: string) => (blank === "inherit" && d.trim() === "") || parseParam(type, d) !== undefined,
    onCommit,
  };
  return type.kind === "nested" ? <CommitInput rows={6} className="mono" {...field} /> : <CommitInput inputMode={type.kind === "number" ? (type.integer ? "numeric" : "decimal") : undefined} {...field} />;
}

function ModelFacts({ caps }: { caps: ModelCapability }) {
  const facts: [string, string | null][] = [
    ["Reads up to", caps.context_length_text],
    ["Writes up to", caps.max_output_tokens_text],
    ["Price per million tokens", caps.input_usd_per_mtok_text === null && caps.output_usd_per_mtok_text === null ? null : `${caps.input_usd_per_mtok_text ?? "?"} in · ${caps.output_usd_per_mtok_text ?? "?"} out${caps.provider ? ` on ${caps.provider}` : ""}`],
    ["Reads", caps.modality || null],
    ["Reasoning efforts", caps.reasoning_efforts === null ? null : caps.reasoning_efforts.join(", ") || "none"],
    ["Refuses", caps.refused_efforts.join(", ") || null],
    ["Same answer at", caps.indistinct_efforts?.join(", ") || null],
    ["Said by", caps.fetched_at ? `${caps.source} · ${caps.fetched_at.slice(0, 10)}` : caps.source],
  ];
  return (
    <Fold title={`About ${caps.display_name || caps.model}`}>
      <Rows items={facts.filter((f) => f[1] !== null).map(([label, value]) => ({ key: label, label, value }))} />
    </Fold>
  );
}

// An axis: where it starts, and which values the search may pick.
function Axis({ row, name, narrow, readOnly, onText, onAllowed }: { row: ConfigRow; name: string; narrow: boolean; readOnly: boolean; onText: ((v: string) => void) | undefined; onAllowed: (allowed: string[]) => void }) {
  const [typed, setTyped] = useState("");
  const values = [...new Set([...(row.text ? [row.text] : []), ...row.axis.map((a) => a.value), ...row.allowed])];
  const open = { any: values, permitted: row.permitted, none: [row.text] }[row.pickable];
  const add = () => {
    const v = typed.trim();
    if (v && !row.allowed.includes(v)) onAllowed([...row.allowed, v]);
    setTyped("");
  };
  return (
    <>
      <Select aria-label={name} value={row.text} disabled={readOnly || !onText} options={values.map((v) => ({ value: v, label: v, disabled: !open.includes(v) }))} onChange={(v) => onText?.(v)} />
      {narrow && !readOnly && (
        <Fold title="What the search may pick" glance={row.allowed.length <= 1 ? "held at this one" : `${row.allowed.length} values`}>
          <div className="ticks">
            {values.map((v) => (
              <Check
                key={v}
                checked={row.allowed.includes(v)}
                disabled={row.axis.some((a) => a.value === v && a.inert)}
                onChange={(on) => {
                  const next = on ? [...row.allowed, v] : row.allowed.filter((x) => x !== v);
                  if (next.length > 0) onAllowed(next);
                }}
              >
                {v}
              </Check>
            ))}
          </div>
          <div className="field-row">
            <input value={typed} aria-label={`Another value for ${name}`} placeholder={row.kind === "model" ? "another model" : "another value"} onChange={(e) => setTyped(e.target.value)} />
            <Button disabled={!typed.trim()} onClick={add}>Add</Button>
          </div>
        </Fold>
      )}
    </>
  );
}

// What a node runs with, as a list. Everything a row says is served.
export function SettingsList({ rows }: { rows: readonly NodeConfigParam[] }) {
  return (
    <Rows
      empty="It has no settings beside its prompt."
      items={rows
        .filter((r) => r.kind !== "prompt" && r.kind !== "description")
        .map((r) => ({
          key: r.key,
          label: inWords(r.key),
          value: <span className="mono">{r.value === null || r.value === "" ? "–" : typeof r.value === "object" ? JSON.stringify(r.value) : String(r.value)}</span>,
          note: [r.source === "evolved" ? "set by this candidate" : "", searchedBy(r)].filter(Boolean).join(" · ") || null,
        }))}
    />
  );
}

export function SettingsEditor({
  mode,
  scope,
  address,
  overlay,
  node,
  capabilities,
  onApply,
  onNarrowing,
  onChange,
  hidden = [],
}: {
  mode: ConfigMode;
  scope: NodeScope;
  address: string | null;
  overlay: Record<string, unknown>;
  node: string | undefined;
  capabilities: CapabilityMenu | undefined;
  onApply?: ((patch: DraftPatch) => void) | undefined;
  onNarrowing?: ((node: string, rows: ParamIntent[]) => void) | undefined;
  onChange?: ((overlay: Record<string, Record<string, unknown>>) => void) | undefined;
  hidden?: readonly string[];
}) {
  const { read, config, reach } = useNodeSchema(scope, address);
  // Keyed on its content: an answer holding the same values keeps an edit in flight.
  const base = useStableContent(useMemo(() => configRows(config, overlay, mode, node), [config, overlay, mode, node]));
  const [rows, setRows] = useState(base);
  const [touched, setTouched] = useState<ReadonlySet<string>>(() => new Set());
  const [lockPressed, setLockPressed] = useState(false);
  const [prev, setPrev] = useState(base);
  if (base !== prev) {
    setPrev(base);
    setRows(base);
    setTouched(new Set());
    setLockPressed(false);
  }
  const narrow = onApply !== undefined || onNarrowing !== undefined;
  const writes = onApply !== undefined || onChange !== undefined;
  const drawn = (r: ConfigRow) => r.kind !== "prompt" && r.kind !== "description" && !hidden.includes(r.key);

  const persist = (next: ConfigRow[], marks: ReadonlySet<string>) => {
    if (node !== undefined) onApply?.(nodeOverlayPatch(node, next));
    for (const n of new Set(next.map((r) => r.node))) onNarrowing?.(n, rowIntents(next.filter((r) => r.node === n)));
    const edits = Object.fromEntries(next.filter((r) => marks.has(flatConfigKey(r.node, r.key))).map((r) => [flatConfigKey(r.node, r.key), r.text]));
    onChange?.(seedOverlayFromRows(base, edits));
  };
  const update = (i: number, patch: Partial<ConfigRow>) => {
    const next = rows.map((r, j) => (j === i ? { ...r, ...patch } : r));
    const marks = patch.text === undefined ? touched : new Set([...touched, flatConfigKey(next[i]!.node, next[i]!.key)]);
    setRows(next);
    setTouched(marks);
    persist(next, marks);
  };
  // Served, the node's one lock; never a fold of the rows' ticks.
  const tuning = node === undefined ? undefined : reach?.[node];
  const locked = (tuning?.params_locked ?? false) !== lockPressed;
  const toggleLock = () => {
    const next = rows.map((r) => (r.lockable && r.kind !== "description" ? { ...r, locked: !locked } : r));
    setRows(next);
    setLockPressed(!lockPressed);
    persist(next, touched);
  };
  const { model, caps } = pickedRoute(rows, capabilities);
  const shown = rows.filter(drawn);

  return (
    <ReadState read={read} subject="what this node runs with">
      {() => (
        <div className="form">
          {shown.length === 0 && <p className="quiet">It has no settings beside its prompt.</p>}
          {rows.map((r, i) => {
            if (!drawn(r)) return null;
            const lead = node === undefined && shown.find((x) => x.node === r.node) === r && new Set(shown.map((x) => x.node)).size > 1;
            const readOnly = !writes || r.pickable === "none";
            const name = inWords(r.key);
            const ignored = caps?.unsupported_params?.includes(r.key);
            const axis = r.kind === "model" || r.kind === "enum";
            return (
              <Fragment key={`${r.node}.${r.key}`}>
                {lead && <h3 className="mono">{r.node}</h3>}
                <div className="field">
                  {r.kind !== "bool" && <span>{name}</span>}
                  {axis ? (
                    <Axis row={r} name={name} narrow={narrow} readOnly={readOnly} onText={writes ? (text) => update(i, { text }) : undefined} onAllowed={(allowed) => update(i, { allowed })} />
                  ) : (
                    <Value type={r} name={name} text={r.text} blank="inherit" disabled={readOnly} onCommit={(text) => update(i, { text })} />
                  )}
                  <small>
                    {r.summary}
                    {knobRange(r) ? ` Between ${knobRange(r)}.` : ""}
                    {ignored ? ` ${model} does not take this, so it changes nothing.` : ""}
                    {!narrow || axis || !r.lockable ? ` ${searchedBy(r)}` : ""}
                  </small>
                  {narrow && r.lockable && !axis && <Check checked={!r.locked} onChange={(on) => update(i, { locked: !on })}>The search may change it</Check>}
                  {r.kind === "model" && caps && <ModelFacts caps={caps} />}
                </div>
              </Fragment>
            );
          })}
          {narrow && tuning && tuning.lockable > 0 && <Check checked={!locked} onChange={toggleLock}>The search may change this node&apos;s settings at all</Check>}
        </div>
      )}
    </ReadState>
  );
}
