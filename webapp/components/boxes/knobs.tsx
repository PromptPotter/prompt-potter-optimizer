// A setting, a prompt field and a pool, each drawn once: read where nothing takes an edit, typed where something does.

import { useState } from "react";
import { libraryRead } from "@/lib/api/reads";
import { LAYER_SET_BY, MOVABLE_AGENT_LABELS, POOL_SOURCE_INFO, type DraftCampaignWire, type DraftPatch, type ModelCapability, type NodeConfigParam, type OptimizerSetup, type PoolRow } from "@/lib/api/types";
import { knobRange, knobText, parseParam, promptField, withSnippet, type ConfigRow } from "@/lib/derivations";
import { fmtValue } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import { Field, Fig, Fold, Icon, List, Quiet, Reading } from "../ui";

export const words = (key: string): string => key.replaceAll("_", " ");

type Range = Parameters<typeof knobRange>[0];
const said = (k: NodeConfigParam): string => [k.summary, knobRange(k as Range) ? `Range ${knobRange(k as Range)}.` : ""].filter(Boolean).join(" ");

// One field a value is typed into, by the served row's kind. `blank` is what an emptied one means.
export function KnobField({ row, name, text, onText, blank = "null" }: { row: NodeConfigParam; name: string; text: string; onText: (text: string) => void; blank?: "null" | "inherit" }) {
  const changed = JSON.stringify(row.value) !== JSON.stringify(row.declared);
  const hint = (
    <>
      {said(row)}
      {changed ? ` Was ${fmtValue(row.declared)}${LAYER_SET_BY[row.source] ? `, ${LAYER_SET_BY[row.source]}` : ""}.` : ""}
    </>
  );
  const values = row.axis.length > 0 ? row.axis.filter((a) => !a.inert && (row.pickable === "any" || row.permitted.includes(a.value))).map((a) => a.value) : row.options;
  const choice = row.kind === "enum" || (row.kind === "model" && values.length > 0);
  return (
    <Field
      name={name}
      value={text}
      hint={hint}
      onCommit={onText}
      off={row.pickable === "none"}
      kind={row.kind === "bool" ? "tick" : choice ? "choice" : row.kind === "number" ? "number" : "text"}
      choices={choice ? [...new Set([...values, ...(text ? [text] : [])])].map((value) => ({ value, label: value })) : undefined}
      rows={row.kind === "nested" ? 6 : 0}
      placeholder={blank === "inherit" ? "as it is" : row.nullable ? "off" : undefined}
      check={(t) => (blank === "inherit" && t.trim() === "") || parseParam(row, t) !== undefined}
    />
  );
}

// Each member's settings in the order it serves them.
export const knobGroups = (setup: OptimizerSetup): { node: string; knobs: NodeConfigParam[] }[] =>
  Object.entries(setup.knobs).map(([node, keys]) => ({ node, knobs: keys.flatMap((key) => (setup.node_config_schema[node] ?? []).filter((r) => r.key === key)) }));

export const mainKnobs = (setup: OptimizerSetup): { node: string; knob: NodeConfigParam }[] =>
  setup.main.flatMap(([node, key]) => (setup.node_config_schema[node] ?? []).filter((r) => r.key === key).map((knob) => ({ node, knob })));

export const optimizerPatch = (node: string, config: Record<string, unknown>): DraftPatch => ({ config: { optimization: { nodes: { [node]: { config } } } } });

// An optimizer's setting: typed where a draft takes it, else what it runs at.
export function OptimizerKnob({ node, knob, edit }: { node: string; knob: NodeConfigParam; edit: ((patch: DraftPatch) => void) | null }) {
  if (edit === null) return <Fig name={words(knob.key)} value={fmtValue(knob.value)} note={said(knob)} />;
  const changed = JSON.stringify(knob.value) !== JSON.stringify(knob.declared);
  return (
    <div className="knob">
      <KnobField row={knob} name={words(knob.key)} text={knobText(knob.value)} onText={(t) => edit(optimizerPatch(node, { [knob.key]: parseParam(knob, t) }))} />
      {changed ? (
        // `null`, the wire's clear: the layer below shows through.
        <button type="button" className="act" onClick={() => edit(optimizerPatch(node, { [knob.key]: null }))}>
          Back to {fmtValue(knob.declared)}
        </button>
      ) : null}
    </div>
  );
}

type PoolList = "active" | "packs";
// A pool's list toggled by one item, built from the pool the served draft holds at the write's turn, so a second
// press builds on the first.
const poolToggle =
  (pool: string, list: PoolList, item: string) =>
  (served: DraftCampaignWire): DraftPatch | null => {
    const now = served.pipeline.optimizer_setup.pools.find((p) => p.pool === pool);
    if (!now) return null;
    const was = list === "active" ? now.active : now.packs.filter((p) => p.on).map((p) => p.name);
    return optimizerPatch(now.initializer, { [list]: was.includes(item) ? was.filter((p) => p !== item) : [...was, item] });
  };

// What a new prompt may borrow from: written blocks, or your own rows as worked examples.
export function Pools({ pools, edit }: { pools: readonly PoolRow[]; edit: ((patch: ReturnType<typeof poolToggle>) => void) | null }) {
  return pools
    .filter((p) => p.fills.length > 0 || p.packs.length > 0 || p.refused.length > 0)
    .map((pool) => {
      const noun = POOL_SOURCE_INFO[pool.source];
      const lands = pool.fills.map((f) => `${f.entries} ${f.entries === 1 ? noun.one : noun.many} in ${promptField(f.part).label.toLowerCase()}${f.most === null ? "" : `, at most ${f.most} at once`}`);
      const tick = (list: PoolList, item: string, label: string, on: boolean) =>
        edit === null ? (
          <Quiet key={item}>
            {label}
            {on ? "" : ", not in play"}
          </Quiet>
        ) : (
          <Field key={item} name={label} kind="tick" value={String(on)} onCommit={() => edit(poolToggle(pool.pool, list, item))} />
        );
      return (
        <Fold key={pool.pool} name={`May borrow ${lands.length > 0 ? lands.join("; ") : `no ${noun.many}`}`}>
          {pool.packs.map((p) => tick("packs", p.name, `${p.name} (${p.entries})`, p.on))}
          {pool.offered.slice(0, 40).map((o) => tick("active", o.path, `${o.label} (${o.entries})`, pool.active.includes(o.path)))}
          {pool.offered.length > 40 ? <Quiet>{pool.offered.length - 40} more, each named one by one in the settings of {words(pool.initializer)}.</Quiet> : null}
          {pool.refused.map((r) => (
            <Quiet key={r.message}>{r.message}</Quiet>
          ))}
        </Fold>
      );
    });
}

const PRICE = (c: ModelCapability) => (c.input_usd_per_mtok_text === null && c.output_usd_per_mtok_text === null ? null : `${c.input_usd_per_mtok_text ?? "?"} in, ${c.output_usd_per_mtok_text ?? "?"} out per million tokens`);
export const modelNote = (caps: ModelCapability | undefined): string | null =>
  caps ? [PRICE(caps), caps.context_length_text && `${caps.context_length_text} context`, caps.reasoning_note].filter(Boolean).join(". ") || null : null;

// A node's settings. `onRow` takes an edit of one row; a search's row also says who may move it, and `narrows` lets a
// hand say what it may be moved to.
export function NodeRows({ rows, caps, onRow, narrows = false, blank = "null" }: { rows: readonly ConfigRow[]; caps?: ModelCapability | undefined; onRow: ((key: string, change: Partial<ConfigRow>) => void) | null; narrows?: boolean; blank?: "null" | "inherit" }) {
  const shown = rows.filter((r) => r.kind !== "prompt");
  if (shown.length === 0) return <Quiet>This step has no settings.</Quiet>;
  return shown.map((r) => {
    const moves = r.movable_by.length > 0 ? `${r.movable_by.map((a) => MOVABLE_AGENT_LABELS[a]).join(" and ")} may change this.` : "";
    const note = r.kind === "model" ? modelNote(caps) : null;
    const dropped = caps?.unsupported_params?.includes(r.key) ? `${caps.model} ignores this.` : "";
    const name = words(r.key);
    return (
      <div key={r.key} className="knob">
        {onRow === null ? <Fig name={name} value={r.text || "not set"} note={[said(r), note].filter(Boolean).join(" ")} /> : <KnobField row={r} name={name} text={r.text} blank={blank} onText={(text) => onRow(r.key, { text })} />}
        {onRow !== null && note ? <Quiet>{note}</Quiet> : null}
        {dropped ? <Quiet>{dropped}</Quiet> : null}
        {narrows && onRow !== null && r.lockable ? (
          <button type="button" className="act" aria-pressed={!r.locked} onClick={() => onRow(r.key, { locked: !r.locked })}>
            <Icon name={r.locked ? "lock" : "open"} /> {r.locked ? "Held as it is" : "The search may change it"}
          </button>
        ) : moves ? (
          <Quiet>
            <Icon name="open" /> {moves}
          </Quiet>
        ) : null}
        {narrows && onRow !== null && r.axis.length > 1 ? <Allowed row={r} onRow={onRow} /> : null}
      </div>
    );
  });
}

// Which of an axis's values the search may pick: one left holds it there, none is no choice.
function Allowed({ row, onRow }: { row: ConfigRow; onRow: (key: string, change: Partial<ConfigRow>) => void }) {
  const values = [...new Set([...row.axis.map((a) => a.value), ...row.allowed])];
  return (
    <Fold name={`The search may pick ${row.allowed.length} of ${values.length}`}>
      {values.map((v) => (
        <Field
          key={v}
          name={v}
          kind="tick"
          value={String(row.allowed.includes(v))}
          off={row.allowed.length === 1 && row.allowed[0] === v}
          onCommit={(on) => onRow(row.key, { allowed: on === "true" ? [...row.allowed, v] : row.allowed.filter((a) => a !== v) })}
        />
      ))}
      <Field
        name={row.kind === "model" ? "Another model" : "Another value"}
        value=""
        onCommit={(v) => {
          if (v.trim() !== "" && !row.allowed.includes(v.trim())) onRow(row.key, { allowed: [...row.allowed, v.trim()] });
        }}
      />
    </Fold>
  );
}

// A step's prompt, field by field. An edit sends one field; a line of the library lands after what it says.
export function PromptFields({ fields, names, onField }: { fields: Readonly<Record<string, string>>; names: readonly string[]; onField: ((name: string, text: string) => void) | null }) {
  const [adding, setAdding] = useState<string | null>(null);
  if (onField === null) {
    const set = names.filter((n) => fields[n]);
    if (set.length === 0) return <Quiet>This step has no prompt.</Quiet>;
    return set.map((n) => (
      <div key={n} className="prompt">
        <h4>{promptField(n).label}</h4>
        <p className="text">{fields[n]}</p>
      </div>
    ));
  }
  return (
    <>
      {names.map((n) => {
        const { label, hint, rows } = promptField(n);
        return <Field key={n} name={label} hint={hint} rows={rows ?? 3} value={fields[n] ?? ""} onCommit={(t) => onField(n, t)} />;
      })}
      <Fold name="Add a line from the library">
        <Snippets
          onPick={(suits, text) => {
            const at = names.find((n) => suits.includes(n)) ?? names[0];
            if (at === undefined) return;
            onField(at, withSnippet(fields[at] ?? "", text));
            setAdding(promptField(at).label);
          }}
        />
        {adding ? <Quiet>Added to {adding.toLowerCase()}.</Quiet> : null}
      </Fold>
    </>
  );
}

function Snippets({ onPick }: { onPick: (suits: readonly string[], text: string) => void }) {
  const library = useRead(libraryRead());
  const [find, setFind] = useState("");
  return (
    <Reading read={library} what="the library">
      {({ snippets, sources, refused }) => {
        const shown = snippets.filter((s) => `${s.text} ${s.tags.join(" ")} ${s.suits.join(" ")}`.toLowerCase().includes(find.toLowerCase()));
        return (
          <>
            <Field name="Find a line" value={find} onCommit={setFind} />
            <List
              name="Lines"
              empty="No line says that."
              rows={shown.map((s) => {
                const cited = s.provenance.kind === "cited" ? s.provenance.source : null;
                const work = sources.find((x) => x.id === cited);
                return { key: `${s.pack}.${s.id}`, line: s.text, sub: work ? `${work.first_author}, ${work.short_title}, ${work.year}` : "written here", onPress: () => onPick(s.suits, s.text) };
              })}
            />
            {refused.map((r) => (
              <Quiet key={r.message}>{r.message}</Quiet>
            ))}
          </>
        );
      }}
    </Reading>
  );
}
