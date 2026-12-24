// The pipeline as the path an example takes, and one node of it: what it does, its prompt, what it runs with.

import { useState } from "react";
import { NODE_KIND_INFO, type PipelineView, type PipelineViewNode, type RoundAudit } from "@/lib/api/types";
import { nestedPipelinesRead } from "@/lib/api/reads";
import { nodeKey, type NodeScope, type SelectedNode } from "@/lib/address";
import { interiorNodes, servedArm } from "@/lib/derivations";
import { cx } from "@/lib/cx";
import { useBackend, useConnector } from "@/lib/hooks/useConnector";
import { useRead } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import { openDoc } from "@/lib/state/workspace";
import { Button, Copy, Fold, ReadState, Rows, Segments } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { SettingsList } from "@/components/node/Settings";
import { Shape } from "@/components/node/AnswerShape";
import { Doc, Part, Prompt } from "./parts";
import { Settings } from "./Candidate";

export type Calls = RoundAudit["nodes"];

// The nodes in the order the work flows, two of one tier beside one another.
export function Path({ view, scope, on, now, note, onPick }: { view: PipelineView | null; scope: NodeScope; on?: string | null; now?: string | null; note?: (n: PipelineViewNode) => string | null; onPick?: (id: string) => void }) {
  const nodes = view?.nodes ?? [];
  const ends = nodes.filter((n) => n.kind === "io");
  const inner = [...interiorNodes(view)].sort((a, b) => a.rank - b.rank || a.tier - b.tier);
  const loops = new Set(view?.cycle ?? []);
  const [first, last] = [ends[0], ends.at(-1)];
  const pick = onPick ?? ((id: string) => openDoc("node", nodeKey({ id, scope })));
  return (
    <ol className="path" aria-label="The way an example takes">
      {first && <li className="is-end"><span className="row-in"><span /><span className="row-label">{first.description || first.id}</span></span></li>}
      {inner.map((n) => (
        <li key={n.id} className={cx(n.id === now && "is-now", n.id === on && "is-on")}>
          <button type="button" className="row-in" aria-current={n.id === on || undefined} onClick={() => pick(n.id)}>
            <span />
            <span className="row-label"><b>{n.id.replaceAll("_", " ")}</b></span>
            <span className="row-value quiet">{NODE_KIND_INFO[n.kind].label}</span>
            <span className="row-note">{note?.(n) ?? (n.description || NODE_KIND_INFO[n.kind].role)}{loops.has(n.id) && inner.find((x) => loops.has(x.id)) === n ? " Every round starts here again." : ""}</span>
          </button>
        </li>
      ))}
      {last && last !== first && <li className="is-end"><span className="row-in"><span /><span className="row-label">{last.description || last.id}</span></span></li>}
    </ol>
  );
}

function Nested({ nests }: { nests: { node: string; dataset: string }[] }) {
  const read = useRead(nestedPipelinesRead(nests));
  return (
    <ReadState read={read} subject="the pipelines inside this one">
      {({ layers, unread }) => (
        <>
          {layers.map((l) => (
            <Fold key={l.key} title={`${"Inside ".repeat(l.depth)}${l.depth === 0 ? "Inside" : "that"}: ${l.dataset}`} glance={l.connector ?? ""}>
              {interiorNodes(l.view).map((n) => (
                <Part key={n.id} title={n.id.replaceAll("_", " ")}>
                  <p>{n.description || NODE_KIND_INFO[n.kind].role}</p>
                  <SettingsList rows={l.schema?.[n.id] ?? []} />
                </Part>
              ))}
              {l.read.status === "failed" && <p className="note-empty">{l.read.failure.message}</p>}
            </Fold>
          ))}
          {unread && <p className="quiet">{unread}</p>}
        </>
      )}
    </ReadState>
  );
}

export function NodeDoc({ scene, node: selected }: { scene: Scene; node: SelectedNode | null }) {
  const read = useConnector();
  const { health } = useBackend();
  const column = scene.picked ?? scene.lead ?? scene.columns[0] ?? null;
  const round = useRound(column ? scene.address : null, column?.round ?? null);
  const arm = column ? servedArm(round.arms, column.arm) : null;
  const [scope, setScope] = useState<NodeScope>("target");
  const shown = selected?.scope ?? scope;
  const drift = scene.dash?.backend_revision ?? null;
  return (
    <ReadState read={read} subject="this run's pipeline">
      {(p) => {
        const layer = shown === "optimizer" ? p.optimizer_setup : p;
        const node = selected ? (interiorNodes(layer.view).find((n) => n.id === selected.id) ?? null) : null;
        const rows = selected ? (layer.node_config_schema[selected.id] ?? []) : [];
        const own = selected && shown === "optimizer" ? p.optimizer_setup.prompts[selected.id] : undefined;
        const live = scene.dash?.active ?? null;
        const model = rows.find((r) => r.kind === "model")?.value;
        const steps = interiorNodes(layer.view);
        // A pipeline of one step has nothing to choose: it is read right here.
        const only = shown === "target" && steps.length === 1 ? steps[0] : undefined;
        if (!selected || !node) {
          return (
            <Doc
              title={shown === "target" ? "What an example goes through" : "What the optimizer does each round"}
              lead={
                <>
                  <p className="quiet">
                    {shown === "target" ? `The program being improved, run by ${p.connector}${health ? ` (${health.status})` : ""}. Press a step to read its prompt and its settings.` : `${p.optimizer} writes ${p.optimizer_setup.arms_per_round} new candidates a round. Press a step to read what it is told.`}
                  </p>
                  {drift && drift.reported !== drift.expected && <p>Its backend {drift.unread === null ? `says it is version ${drift.reported ?? "unknown"}` : `did not say its version (${drift.unread})`}; {drift.expected} was expected.</p>}
                  <Segments label="Which pipeline" value={shown} options={[{ value: "target", label: "Being improved" }, { value: "optimizer", label: "Improving it" }]} onChange={setScope} />
                </>
              }
            >
              <Path
                view={layer.view}
                scope={shown}
                now={live?.node ?? null}
                note={(n) => {
                  const m = layer.node_config_schema[n.id]?.find((r) => r.kind === "model")?.value;
                  return typeof m === "string" ? `${n.description || NODE_KIND_INFO[n.kind].role} It runs ${m}.` : null;
                }}
              />
              {only && arm?.prompts && <Part title={`Its prompt, as ${column?.label} has it`}><Prompt prompts={arm.prompts} only={only.id} /></Part>}
              {only && <Part title="What it runs with"><SettingsList rows={layer.node_config_schema[only.id] ?? []} /></Part>}
              {shown === "optimizer" && (
                <Fold title="Its knobs">
                  {Object.entries(p.optimizer_setup.knobs).map(([id, keys]) => (
                    <Part key={id} title={<span className="mono">{id}</span>}><SettingsList rows={keys.flatMap((k) => (p.optimizer_setup.node_config_schema[id] ?? []).filter((r) => r.key === k))} /></Part>
                  ))}
                </Fold>
              )}
              {p.nests.length > 0 && <Nested nests={p.nests} />}
              <div className="acts"><Copy data={{ pipeline: p.view, runs_with: p.params }}>Copy the pipeline</Copy></div>
            </Doc>
          );
        }
        const prompts = shown === "target" ? (arm?.prompts ?? null) : own ? { [selected.id]: { fields: own.fields, shots: [] } } : null;
        return (
          <Doc
            title={node.id.replaceAll("_", " ")}
            lead={
              <>
                <p>{node.description || NODE_KIND_INFO[node.kind].role}</p>
                <p className="quiet">
                  {typeof model === "string" ? `It runs ${model}.` : `${NODE_KIND_INFO[node.kind].label}, no model of its own.`}
                  {shown === "target" && column ? ` Shown as ${column.label} runs it.` : ""}
                </p>
                <div className="acts">
                  <Button variant="plain" onClick={() => openDoc("node")}>The whole pipeline</Button>
                  {shown === "optimizer" && <Button variant="plain" onClick={() => openDoc("steps")}>What it said in this run</Button>}
                </div>
              </>
            }
          >
            {prompts?.[selected.id] && <Part title={shown === "target" ? "Its prompt" : "What it is told"}><Prompt prompts={prompts} only={selected.id} /></Part>}
            {own && own.versions_declared > 1 && <p className="quiet">Prompt {own.version} of the {own.versions_declared} this step declares.</p>}
            <Part title="What it runs with"><SettingsList rows={rows} /></Part>
            {shown === "target" && arm?.resolved_params && <Fold title={`As ${column?.label ?? "the candidate"} set it`}><Settings params={arm.resolved_params} /></Fold>}
            <Fold title="The shape of its answer"><Shape schema={layer.node_output_schema[selected.id]} /></Fold>
            <Fold title="What the search may touch"><Rows items={rows.filter((r) => r.movable_by.length > 0).map((r) => ({ key: r.key, label: r.key.replaceAll("_", " "), note: r.permitted.length > 1 ? `one of ${r.permitted.join(", ")}` : r.summary }))} empty="Nothing here is searched." /></Fold>
            <div className="acts"><Copy data={{ id: node.id, prompts: prompts?.[selected.id] ?? null, settings: Object.fromEntries(rows.map((r) => [r.key, r.value])) }}>Copy this step</Copy></div>
          </Doc>
        );
      }}
    </ReadState>
  );
}
