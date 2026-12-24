// The setup's served fields, and the runs of a comparison.

import type { DraftPatch, ManifestNodeOverlay, OptimizerSetup } from "@/lib/api/types";
import { CAP_AXIS_INFO } from "@/lib/api/types";
import { optimizerRosterRead } from "@/lib/api/reads";
import { childOf, type FieldSchema, type RootDraft, type RootsDraft } from "@/lib/derivations";
import { fmtValue } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import { isCapAxis, parseCapIn } from "@/lib/run-limits";
import { Button, CommitInput, Fold, ReadState, Segments, Select } from "@/components/ui";
import { Knob, knobGroups } from "./Knobs";

// `writeOnly`: the value rides Start and is stored nowhere; otherwise it is the draft patch at `path`.
export type Commit = (path: string[], value: unknown, writeOnly: boolean) => void;

type Json = Record<string, unknown>;

// A blank is sent as the field's served `blank`, else as null, which drops the draft's own value: a key left out
// would keep it.
export const patchAt = (path: string[], value: unknown): DraftPatch => path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

// On the launch form, stored nowhere, null clears the key: a blank field is the absent value.
export function setIn<T extends object>(target: T, path: string[], value: unknown): T {
  const [head, ...rest] = path;
  if (head === undefined) return target;
  const out: Json = { ...(target as Json) };
  const next = rest.length > 0 ? setIn((childOf(target, head) as Json | undefined) ?? {}, rest, value) : value;
  if (next === null || next === undefined) delete out[head];
  else out[head] = next;
  return out as T;
}

const INVALID = Symbol("invalid");

// A refused number stays INVALID, so the typed text stays on screen uncommitted.
function parse(field: FieldSchema, text: string, required: boolean, scale: number): unknown {
  const s = text.trim();
  if (s === "") return required ? INVALID : (field.blank ?? null);
  if (field.type === "integer" || field.type === "number") {
    const cap = parseCapIn(s, { integer: field.type === "integer", minimum: field.minimum, maximum: field.maximum, exclusive_minimum: field.exclusiveMinimum, scale });
    return "value" in cap ? cap.value : INVALID;
  }
  return field.pattern && !new RegExp(`^(?:${field.pattern})$`).test(s) ? INVALID : s;
}

export function SchemaFields({ schema, values, onCommit, writeOnly = false }: { schema: FieldSchema; values: unknown; onCommit: Commit; writeOnly?: boolean }) {
  return Object.entries(schema.properties ?? {}).map(([key, field]) => (
    <Field key={key} name={key} field={field} value={childOf(values, key)} required={schema.required?.includes(key) ?? false} writeOnly={writeOnly || field.writeOnly === true} onCommit={(path, v, w) => onCommit([key, ...path], v, w)} />
  ));
}

function Field({ name, field, value, required, writeOnly, onCommit }: { name: string; field: FieldSchema; value: unknown; required: boolean; writeOnly: boolean; onCommit: Commit }) {
  if (field.type === "object") {
    const inner = <SchemaFields schema={field} values={value} writeOnly={writeOnly} onCommit={onCommit} />;
    // An untitled object only nests the patch; it draws no box of its own.
    return field.title ? <fieldset><legend><b>{field.title}</b></legend>{field.description && <p className="quiet">{field.description}</p>}{inner}</fieldset> : inner;
  }
  const text = value === undefined || value === null ? "" : String(value);
  const integer = field.type === "integer";
  const numeric = integer || field.type === "number";
  // A run cap is typed in its served unit; the wire carries `scale` times it.
  const cap = isCapAxis(name) ? CAP_AXIS_INFO[name] : null;
  const scale = cap ? cap.scale : 1;
  return (
    <div className="field">
      <span>{field.title}{cap ? `, in ${cap.unit}` : ""}</span>
      {field.enum ? (
        <Select aria-label={field.title} value={text} placeholder="Pick one" options={field.enum.map((v) => ({ value: v, label: v }))} onChange={(v) => onCommit([], v, writeOnly)} />
      ) : (
        <CommitInput
          aria-label={field.title}
          value={typeof value === "number" ? String(value / scale) : text}
          type={numeric ? "number" : "text"}
          inputMode={integer ? "numeric" : numeric ? "decimal" : undefined}
          step={cap ? cap.step : integer ? 1 : numeric ? "any" : undefined}
          min={field.minimum === undefined ? undefined : field.minimum / scale}
          max={field.maximum === undefined ? undefined : field.maximum / scale}
          minLength={field.minLength}
          maxLength={field.maxLength}
          required={required}
          called={field.title}
          validate={(draft) => parse(field, draft, required, scale) !== INVALID}
          onCommit={(draft) => onCommit([], parse(field, draft, required, scale), writeOnly)}
        />
      )}
      {field.description && !(field.enum && text === "") && <small>{field.description}</small>}
    </div>
  );
}

// ---- several runs from one start

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

function nextLabel(base: string, roots: RootDraft[]): string {
  const taken = new Set(roots.map((r) => r.label));
  let label = base;
  for (let n = 2; taken.has(label); n += 1) label = `${base}_${n}`;
  return label;
}

const movesOf = (root: RootDraft): [string, unknown][] => Object.entries(root.nodes).flatMap(([node, { config }]) => Object.entries(config).map(([key, to]): [string, unknown] => [`${node}.${key}`, to]));

// *patch* laid on the root, kept sparse: a knob set back to the setup's value leaves the root.
function moved(root: RootDraft, patch: Record<string, ManifestNodeOverlay>, groups: ReturnType<typeof knobGroups>): RootDraft {
  let nodes = root.nodes;
  for (const [node, { config }] of Object.entries(patch)) {
    const rows = groups.find((g) => g.node === node)?.knobs;
    const held = Object.entries({ ...nodes[node]?.config, ...config }).filter(([key, value]) => {
      const row = rows?.find((k) => k.key === key);
      return row === undefined || !same(row.value, value);
    });
    const rest = Object.entries(nodes).filter(([n]) => n !== node);
    nodes = Object.fromEntries(held.length > 0 ? [...rest, [node, { config: Object.fromEntries(held) }]] : rest);
  }
  return { ...root, nodes };
}

export function Roots({ value, base, setup, onChange }: { value: RootsDraft; base: string; setup: OptimizerSetup; onChange: (next: RootsDraft) => void }) {
  const roster = useRead(optimizerRosterRead());
  const groups = knobGroups(setup);
  const setRoot = (i: number, root: RootDraft) => onChange({ ...value, roots: value.roots.map((r, j) => (j === i ? root : r)) });
  return (
    <ReadState read={roster} subject="the optimizers here">
      {({ optimizers }) => (
        <div className="form">
          <p className="quiet">Each run searches from this same start with its own optimizer and the same limits, so their results can be compared.</p>
          {value.roots.map((root, i) => {
            const moves = movesOf(root);
            const change = (patch: Record<string, ManifestNodeOverlay>) => setRoot(i, moved(root, patch, groups));
            return (
              <fieldset key={i}>
                <legend className="sr-only">Run {root.label}</legend>
                <div className="field-row">
                  <CommitInput aria-label="Name of this run" value={root.label} onCommit={(label) => setRoot(i, { ...root, label })} />
                  <Button onClick={() => onChange({ ...value, roots: value.roots.filter((_, j) => j !== i) })}>Take away</Button>
                </div>
                <Segments label="Optimizer" value={root.optimizer} options={optimizers.map((o) => ({ value: o.name, label: o.name }))} onChange={(optimizer) => setRoot(i, { ...root, optimizer, nodes: {} })} />
                {root.optimizer === base ? (
                  <Fold title="Its knobs" glance={moves.length === 0 ? "as set above" : `${moves.length} changed`}>
                    {groups.flatMap((g) =>
                      g.knobs.map((knob) => {
                        const own = root.nodes[g.node]?.config;
                        const runs = own !== undefined && knob.key in own ? own[knob.key] : knob.value;
                        // A root's change is no layer's: it is named against the setup alone.
                        return <Knob key={`${g.node}.${knob.key}`} node={g.node} knob={{ ...knob, declared: knob.value, value: runs, source: "unset" }} declaredAs="the setup's" onChange={change} onReset={() => change({ [g.node]: { config: { [knob.key]: knob.value } } })} />;
                      }),
                    )}
                  </Fold>
                ) : (
                  // Changed while the setup ran this root's optimizer, and still sent: said, never dropped.
                  moves.length > 0 && <p>Starts with {moves.map(([n, to]) => `${n} = ${fmtValue(to)}`).join(", ")}. <Button variant="plain" onClick={() => setRoot(i, { ...root, nodes: {} })}>Put them back</Button></p>
                )}
              </fieldset>
            );
          })}
          <Button onClick={() => onChange({ ...value, roots: [...value.roots, { label: nextLabel(base, value.roots), optimizer: base, nodes: {} }] })}>Add a run to compare</Button>
          {value.roots.length > 0 && (
            <div className="field">
              <span>Name of the comparison</span>
              <CommitInput aria-label="Name of the comparison" value={value.into} onCommit={(into) => onChange({ ...value, into })} />
            </div>
          )}
        </div>
      )}
    </ReadState>
  );
}
