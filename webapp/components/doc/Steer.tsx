// Going on from one candidate as a new branch, with its prompt, settings or limits changed by hand.

import { useEffect, useState } from "react";
import { commands, forkPreviewRead, type ForkAsk, type RunLimitOverrides } from "@/lib/api";
import { CAP_AXIS_INFO, STEER_OUTSIDE_INFO, type Budget, type DraftPatch, type NodePrompt, type OptimizerLimit, type ParamIntent, type SnippetVersion } from "@/lib/api/types";
import { pickedAddressOf } from "@/lib/address";
import { budgetAxis, phaseWalks, refusalText } from "@/lib/derivations";
import { useConnector } from "@/lib/hooks/useConnector";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useRound } from "@/lib/hooks/useRound";
import { capInput, parseCap, parseCapIn, type CapBounds } from "@/lib/run-limits";
import { usePlaceAt } from "@/lib/state/lineage";
import { useDashboard } from "@/lib/state/dashboard";
import { setViewState, viewStateOf } from "@/lib/state/view-state";
import { closeDoc, navigate } from "@/lib/state/workspace";
import { Button, FailureLine, Fold, ReadState, RefusedProvider, Said, refusedLine, useRefusedFields } from "@/components/ui";
import type { Column } from "@/components/picture/columns";
import type { Scene } from "@/components/picture/useScene";
import { NodeEditor } from "@/components/node/NodeEditor";
import { Doc } from "./parts";

// One empty seed: a fresh `{}` per render would re-seed the editor and drop an edit.
const NO_OVERLAY: Record<string, Record<string, unknown>> = {};
const NO_PROMPTS: Record<string, NodePrompt> = {};

const ROUNDS = CAP_AXIS_INFO.rounds;
const WALL = CAP_AXIS_INFO.wall_clock_s;
const keyOf = (l: OptimizerLimit) => `${l.node}.${l.knob}`;
const boundsOf = (l: OptimizerLimit): CapBounds => (l.integer ? { integer: true } : { maximum: 1 });
const isRefused = (typed: string | undefined, bounds: CapBounds) => typed !== undefined && "refused" in parseCap(typed, bounds);

// A refused entry answers null, which holds the send: blank alone inherits the parent's.
function Limits({ address, onChange }: { address: string; onChange: (limits: RunLimitOverrides | null) => void }) {
  const { dash } = useDashboard(address);
  const left = dash?.fork_remainder ?? null;
  const declared = dash?.run_limits.optimizer ?? [];
  const [f, setF] = useState<{ rounds: string; wall: string; optimizer: Record<string, string> }>({ rounds: "", wall: "", optimizer: {} });
  const parentWall = dash ? budgetAxis(dash.run_limits.budget, "wall_clock_s") : null;
  const caps = dash?.cap_lines ?? [];
  const set = (next: typeof f) => {
    setF(next);
    if (isRefused(next.rounds, ROUNDS) || "refused" in parseCapIn(next.wall, WALL) || declared.some((l) => isRefused(next.optimizer[keyOf(l)], boundsOf(l)))) return onChange(null);
    const nodes: Record<string, { config: Record<string, number> }> = {};
    for (const l of declared) {
      const typed = next.optimizer[keyOf(l)];
      if (typed === undefined) continue;
      const cap = parseCap(typed, boundsOf(l));
      if ("value" in cap) (nodes[l.node] ??= { config: {} }).config[l.knob] = cap.value;
    }
    const budget: Budget = {};
    const rounds = parseCap(next.rounds, ROUNDS);
    if ("value" in rounds) budget.rounds = rounds.value;
    const wall = parseCapIn(next.wall, WALL);
    if ("value" in wall) budget.wall_clock_s = wall.value;
    onChange({ ...(Object.keys(budget).length ? { budget } : {}), ...(Object.keys(nodes).length ? { nodes } : {}) });
  };
  const as = (v: number | string | null | undefined) => (v === null || v === undefined ? "as it is" : String(v));
  return (
    <div className="form">
      <div className="field">
        <label htmlFor="fork-rounds">{ROUNDS.title}</label>
        <input id="fork-rounds" {...capInput(ROUNDS)} value={f.rounds} aria-invalid={isRefused(f.rounds, ROUNDS) || undefined} placeholder={as(left?.rounds)} onChange={(e) => set({ ...f, rounds: e.target.value })} />
        <small>{left?.parent_rounds != null ? `${left.rounds_closed} of ${left.parent_rounds} are used; left blank, the branch runs the rest.` : "This run has no limit of rounds."}</small>
      </div>
      <div className="field">
        <label htmlFor="fork-wall">{WALL.title}, in {WALL.unit}</label>
        <input id="fork-wall" {...capInput(WALL)} value={f.wall} aria-invalid={"refused" in parseCapIn(f.wall, WALL) || undefined} placeholder={as(typeof parentWall === "number" ? parentWall / WALL.scale : parentWall)} onChange={(e) => set({ ...f, wall: e.target.value })} />
        <small>Left blank, it is as in this run.</small>
      </div>
      <p className="quiet">{caps.length ? `${caps.join(" · ")}: one budget the branch shares with this run.` : "Money has no limit here. Set one under Money."}</p>
      {declared.map((l) => (
        <div key={keyOf(l)} className="field">
          <label htmlFor={`fork-${keyOf(l)}`}>{l.label}</label>
          <input id={`fork-${keyOf(l)}`} type="number" min={0} max={l.integer ? undefined : 1} step={l.integer ? 1 : 0.01} value={f.optimizer[keyOf(l)] ?? ""} aria-invalid={isRefused(f.optimizer[keyOf(l)], boundsOf(l)) || undefined} placeholder={as(l.value)} onChange={(e) => set({ ...f, optimizer: { ...f.optimizer, [keyOf(l)]: e.target.value } })} />
        </div>
      ))}
    </div>
  );
}

function Panel({ column, address, onDone }: { column: Column; address: string; onDone: () => void }) {
  const rootCycle = useEntry(usePlaceAt(address).root);
  // The view memory the draft stands in: its top-level campaign's.
  const rootCampaign = rootCycle?.parent ?? null;
  const live = phaseWalks(rootCycle?.entry_kind === "cycle" ? rootCycle.state.status.run_phase : undefined);
  const round = useRound(address, column.round);
  const start = round.start(column.arm);
  const pipeline = shownData(useConnector(address));
  // The editor is seeded from the panel's own edit, so a second node's patch carries the first's.
  const [prompts, setPrompts] = useState<Record<string, NodePrompt> | null>(null);
  const seeded = prompts ?? start?.origin_prompts ?? NO_PROMPTS;
  // What the editor holds, whole: the server cuts the press to what moved off the candidate's own start.
  const [edited, setEdited] = useState(NO_OVERLAY);
  const [versions, setVersions] = useState<Record<string, SnippetVersion[]>>({});
  const [narrowing, setNarrowing] = useState<Record<string, ParamIntent[]>>({});
  // Null while a typed limit is refused: a branch sent without it would drop it unsaid.
  const [limits, setLimits] = useState<RunLimitOverrides | null>({});
  const [refusedFields, setRefusedField] = useRefusedFields();
  const refusedText = refusedLine(refusedFields);
  const typed = [...new Map(Object.values(versions).flat().map((v) => [JSON.stringify(v), v])).values()];
  const ask: ForkAsk = {
    round: column.round,
    candidate_id: column.arm,
    start: {
      origin_prompts: seeded,
      ...(typed.length > 0 ? { snippet_versions: typed } : {}),
      pipeline_overlay: edited,
      config_overrides: limits?.nodes ? { nodes: limits.nodes } : {},
      node_narrowing: narrowing,
    },
    ...(limits?.budget ? { budget: limits.budget } : {}),
  };
  // Re-asked on every edit: the button posts the press served for what the editor holds now.
  const preview = useRead(forkPreviewRead(address, ask));
  const previewed = readyData(preview);
  const press = previewed?.press ?? null;
  const refusal = previewed?.refusal ?? null;
  const launch = useLaunch<"steer-fork">("steer-fork", address, (fork) => navigate({ cycle: fork }));
  const pending = launch.sending !== null || launch.waiting;
  // An edit is a setup nothing ran: every number resting on this candidate reads `?` while it stands.
  const steered = { cycle: address, candidate: pickedAddressOf(address, { round: column.round, arm: column.arm }) };
  const mark = () => setViewState(rootCampaign, { steerEdited: steered });
  useEffect(
    () => () => {
      if (viewStateOf(rootCampaign).steerEdited?.cycle === address) setViewState(rootCampaign, { steerEdited: null });
    },
    [rootCampaign, address],
  );
  const apply = (p: DraftPatch) => {
    // The editor writes every node's fields, laid over the seed; each node's shots ride unchanged.
    const fields = p.origin_prompts ?? {};
    setPrompts(Object.fromEntries(Object.entries(seeded).map(([node, was]) => { const f = fields[node]; return [node, f ? { fields: f, shots: was.shots } : was]; })));
    // A node's versions are its last patch's: one it leaves out clears what an earlier one typed.
    setVersions((was) => ({ ...was, ...Object.fromEntries(Object.keys(fields).map((node) => [node, p.snippet_versions ?? []])) }));
    mark();
  };
  return (
    <>
      {!start && <ReadState read={round.read} subject="this candidate">{() => <p>Its prompt is still being read.</p>}</ReadState>}
      <RefusedProvider value={setRefusedField}>
        <NodeEditor
          node={null}
          address={address}
          prompts={seeded}
          overlay={start?.pipeline_overlay ?? NO_OVERLAY}
          mode="values"
          capabilities={pipeline?.model_capabilities}
          banks
          onApply={apply}
          onConfig={(o) => { setEdited(o); mark(); }}
          onNarrowing={(node, rows) => setNarrowing((was) => ({ ...was, [node]: rows }))}
        />
      </RefusedProvider>
      <Fold title="How far the branch may go" glance={limits?.budget || limits?.nodes ? "changed" : "as this run"}><Limits address={address} onChange={setLimits} /></Fold>
      <div className="press-bar">
        <ReadState read={preview} subject="what this branch may do">
          {(v) => {
            if (v.steer === "clean") return null;
            const { title, detail, tone } = STEER_OUTSIDE_INFO[v.steer];
            const permitted = Object.entries(v.permitted).map(([node, models]) => `${node}: ${models.join(", ")}`).join(" · ");
            return <p className={`said tone-${tone}`}><b>{title}</b><span className="said-detail">{detail} It may use {permitted || "no model on any node"}.</span></p>;
          }}
        </ReadState>
        {refusal && previewed?.steer !== "refused" && <p className="note-failure">{refusalText(refusal)}</p>}
        {refusedText !== null && <p className="note-failure">{refusedText}</p>}
        <FailureLine failure={launch.failure} />
        {/* Offered only with the press served for what the editor holds: a pending, failed or refused preview withholds it. */}
        <Button variant="primary" disabled={pending || press === null || refusal !== null || limits === null || refusedText !== null} onClick={() => press !== null && void launch.send("steer-fork", () => commands["fork-cycle"](press))}>
          {pending ? "Branching…" : live ? "Stop this run and go on from here" : "Go on from here"}
        </Button>
        {launch.said && <p role="status">{launch.said}</p>}
        <Button variant="plain" disabled={pending} onClick={onDone}>Leave it as it is</Button>
      </div>
    </>
  );
}

export function SteerDoc({ scene }: { scene: Scene }) {
  const column = scene.picked ?? scene.lead;
  if (!column) return <Doc title="Pick a candidate to go on from"><p>Press a column in the picture.</p></Doc>;
  const { dash } = scene;
  return (
    <Doc
      title={<>Go on from {column.label}</>}
      lead={<p>A new branch starts at this prompt and searches on. Change what you like first, or nothing. This run stays as it is.{dash?.live ? " It stops, because one run holds the slot." : ""}</p>}
    >
      {dash?.said && dash.live && <Said said={dash.said} />}
      <Panel key={column.address} column={column} address={scene.address} onDone={closeDoc} />
    </Doc>
  );
}
