// The optimizer a run is searched by, its knobs, and what its candidates' prompts may borrow.

import { useState } from "react";
import { LAYER_SET_BY, POOL_SOURCE_INFO, type DraftCampaignWire, type DraftPatch, type ManifestNodeOverlay, type NodeConfigParam, type OptimizerSetup, type PoolRow } from "@/lib/api/types";
import { optimizerRosterRead } from "@/lib/api/reads";
import { knobRange, knobText, parseParam, promptFieldLabel } from "@/lib/derivations";
import { fmtValue } from "@/lib/format";
import { useConnector } from "@/lib/hooks/useConnector";
import type { DraftEdit } from "@/lib/hooks/useIngestFlow";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { Button, Check, FailureLine, Fold, ReadState, Segments } from "@/components/ui";
import { Value, inWords } from "@/components/node/Settings";

type PoolList = "active" | "packs";
const held = (pool: PoolRow, list: PoolList): string[] => (list === "active" ? pool.active : pool.packs.filter((p) => p.on).map((p) => p.name));

// A pool's list toggled by one item, built at the write's turn from the pool the served draft holds then: a
// second press inside the first's ack builds on the first, never on the list a tick drew.
export function poolToggle(pool: string, list: PoolList, item: string): (served: DraftCampaignWire) => DraftPatch {
  return (served) => {
    const now = served.pipeline.optimizer_setup.pools.find((p) => p.pool === pool);
    if (!now) return {};
    const was = held(now, list);
    const next = was.includes(item) ? was.filter((p) => p !== item) : [...was, item];
    return { config: { optimization: { nodes: { [now.initializer]: { config: { [list]: next } } } } } };
  };
}

// Each member's knob rows, in `knobs`' order: the rows of `node_config_schema` it names.
export function knobGroups(setup: OptimizerSetup): { node: string; knobs: NodeConfigParam[] }[] {
  return Object.entries(setup.knobs).map(([node, keys]) => {
    const rows = setup.node_config_schema[node] ?? [];
    return { node, knobs: keys.flatMap((key) => rows.filter((r) => r.key === key)) };
  });
}

// `declared` is what a change is named against: the optimizer's own here, the setup's on a root of a comparison.
export function Knob({ node, knob: k, declaredAs, onChange, onReset }: { node: string; knob: NodeConfigParam; declaredAs: string; onChange: (patch: Record<string, ManifestNodeOverlay>) => void; onReset: () => void }) {
  const changed = JSON.stringify(k.value) !== JSON.stringify(k.declared);
  const range = knobRange(k);
  return (
    <div className="field">
      {k.kind !== "bool" && <span>{inWords(k.key)}</span>}
      <Value type={k} name={inWords(k.key)} text={knobText(k.value)} blank="null" onCommit={(text) => onChange({ [node]: { config: { [k.key]: parseParam(k, text) } } })} />
      <small>{k.summary || k.description}{range ? ` Between ${range}.` : ""}</small>
      {changed && (
        <small>
          Changed from {declaredAs} {fmtValue(k.declared)}{LAYER_SET_BY[k.source] ? ` ${LAYER_SET_BY[k.source]}` : ""}. <Button variant="plain" onClick={onReset}>Put it back</Button>
        </small>
      )}
    </div>
  );
}

function Pool({ pool, onApply }: { pool: PoolRow; onApply: (edit: DraftEdit) => void }) {
  const noun = POOL_SOURCE_INFO[pool.source];
  const [query, setQuery] = useState("");
  const many = pool.offered.length > 12;
  const offered = pool.offered.filter((o) => o.kind !== "entry" || !many || (query.trim() !== "" && o.label.toLowerCase().includes(query.trim().toLowerCase())));
  return (
    <Fold title={pool.source === "partition" ? "Worked examples it may show" : "Phrasings it may borrow"} glance={pool.fills.map((f) => (f.most === null ? `${f.entries}` : `up to ${f.most} of ${f.entries}`)).join(" · ")}>
      <p>{pool.source === "partition" ? "Rows of your data kept out of scoring. A candidate may carry some of them in its prompt, each with its answer." : "Ready phrasings, installed or kept from your own edits. A candidate may take one as it is, or change it."}</p>
      {pool.packs.map((p) => <Check key={p.name} checked={p.on} onChange={() => onApply(poolToggle(pool.pool, "packs", p.name))}>{p.name} ({p.entries})</Check>)}
      {pool.refused.map((r) => <FailureLine key={r.message} failure={{ message: r.message }} />)}
      {pool.fills.length > 0 && <p className="quiet">They may stand in {pool.fills.map((f) => promptFieldLabel(f.part).toLowerCase()).join(", ")}.</p>}
      {pool.offered.length > 0 && (
        <>
          {many && <input value={query} aria-label={`Find ${noun.many}`} placeholder={`Find among ${pool.offered.length}`} onChange={(e) => setQuery(e.target.value)} />}
          <div className="ticks">
            {offered.map((o) => {
              const on = pool.active.includes(o.path);
              // The last one stays: a pool keeps at least one.
              return <Check key={o.path} checked={on} disabled={on && pool.active.length === 1} onChange={() => onApply(poolToggle(pool.pool, "active", o.path))}>{o.kind === "part" ? promptFieldLabel(o.label) : o.label}{o.kind === "entry" ? "" : ` (${o.entries})`}</Check>;
            })}
          </div>
        </>
      )}
    </Fold>
  );
}

export function OptimizerSetup_({ onApply }: { onApply: (edit: DraftEdit) => void }) {
  const p = shownData(useConnector());
  const roster = useRead(optimizerRosterRead());
  if (!p) return null;
  const setup = p.optimizer_setup;
  const groups = knobGroups(setup);
  const isMain = (node: string, key: string) => setup.main.some(([n, k]) => n === node && k === key);
  const main = setup.main.flatMap(([node, key]) => groups.find((g) => g.node === node)?.knobs.filter((k) => k.key === key).map((knob) => ({ node, knob })) ?? []);
  const rest = groups.map((g) => ({ ...g, knobs: g.knobs.filter((k) => !isMain(g.node, k.key)) })).filter((g) => g.knobs.length > 0);
  const set = (patch: Record<string, ManifestNodeOverlay>) => onApply({ config: { optimization: { nodes: patch } } });
  // `null` drops the draft's own value, so what lies below shows through.
  const reset = (node: string, key: string) => onApply({ config: { optimization: { nodes: { [node]: { config: { [key]: null } } } } } });
  return (
    <ReadState read={roster} subject="the optimizers here">
      {({ optimizers, default: first }) => {
        const entry = optimizers.find((o) => o.name === p.optimizer);
        const own = entry?.paper ? "the paper's" : "its default";
        return (
          <div className="form">
            <Segments label="Optimizer" value={p.optimizer} options={optimizers.map((o) => ({ value: o.name, label: o.name === first ? `${o.name}, the usual` : o.name }))} onChange={(name) => name !== p.optimizer && onApply({ config: { optimization: { optimizer: name } } })} />
            {entry && <p className="quiet">{entry.paper ? `Runs ${entry.paper} as its paper set it up` : entry.origin === null ? "PromptPotter's own" : `Installed from ${entry.origin}`}, version {entry.version}. It tests {setup.arms_per_round} new candidates a round: {setup.proposers.map((x) => x.makes).join(", ")}. Every optimizer is scored and billed the same way here.</p>}
            {main.map(({ node, knob }) => <Knob key={`${node}.${knob.key}`} node={node} knob={knob} declaredAs={own} onChange={set} onReset={() => reset(node, knob.key)} />)}
            {setup.pools.filter((x) => x.fills.length > 0 || x.packs.length > 0 || x.refused.length > 0).map((x) => <Pool key={x.pool} pool={x} onApply={onApply} />)}
            {rest.length > 0 && (
              <Fold title="Every other knob" glance={String(rest.reduce((n, g) => n + g.knobs.length, 0))}>
                {rest.map((g) => (
                  <section key={g.node} className="form">
                    <h3 className="mono">{g.node}</h3>
                    {g.knobs.map((k) => <Knob key={k.key} node={g.node} knob={k} declaredAs={own} onChange={set} onReset={() => reset(g.node, k.key)} />)}
                  </section>
                ))}
              </Fold>
            )}
          </div>
        );
      }}
    </ReadState>
  );
}
