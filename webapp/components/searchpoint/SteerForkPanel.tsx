import { useEffect, useMemo, useRef, useState } from "react";
import {
  commands,
  cycleAddress,
  forkPreviewRead,
  type RunLimitOverrides,
  type CycleStart,
} from "@/lib/api";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useLaunch } from "@/lib/hooks/useLaunch";
import {
  type NodePrompt,
  type ParamIntent,
  type SnippetVersion,
  STEER_OUTSIDE_INFO,
} from "@/lib/api/types";
import { useRound } from "@/lib/hooks/useRound";
import { encodeCyclePath, pathRoot, type CyclePath } from "@/lib/ids";
import { pickedAddressOf } from "@/lib/address";
import { setViewState, viewStateOf } from "@/lib/state/view-state";
import { useEntry } from "@/lib/hooks/useRegistry";
import { configRows, phaseWalks, refusalText, rowIntents, searchPoint } from "@/lib/derivations";
import type { SelectedCandidate } from "@/lib/types";
import { useNodeSchema, type PipelineAt } from "@/lib/hooks/useConnector";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import { Empty, FailureLine, HoverCard, ReadState, Said } from "@/components/ui";
import { LimitReconcile } from "./LimitReconcile";

// One empty seed: a fresh `{}` per render would re-seed `NodeConfigEditor` and drop an edit.
const NO_OVERLAY: Record<string, Record<string, unknown>> = {};
const NO_PROMPTS: Record<string, NodePrompt> = {};

const sameFields = (a: NodePrompt | undefined, b: NodePrompt | undefined) =>
  JSON.stringify(a?.fields) === JSON.stringify(b?.fields);

// The editor hands back the candidate's whole config with the edit laid in; the steer is the edit.
function editOf(
  next: Record<string, Record<string, unknown>>,
  seeded: Record<string, unknown>,
): Record<string, Record<string, unknown>> {
  const out: Record<string, Record<string, unknown>> = {};
  for (const [node, cfg] of Object.entries(next)) {
    const was = (seeded[node] ?? {}) as Record<string, unknown>;
    const moved = Object.entries(cfg).filter(([k, v]) => JSON.stringify(v) !== JSON.stringify(was[k]));
    if (moved.length > 0) out[node] = Object.fromEntries(moved);
  }
  return out;
}

export function SteerForkPanel({
  candidate,
  path,
  pipelineAt,
  onDone,
  onCancel,
}: {
  candidate: SelectedCandidate;
  path: CyclePath;
  pipelineAt: PipelineAt | null;
  onDone: () => void;
  onCancel: () => void;
}) {
  const root = pathRoot(path);
  const rootCycle = useEntry(encodeCyclePath([root]));
  const isLive = phaseWalks(rootCycle?.entry_kind === "cycle" ? rootCycle.state.status.run_phase : undefined);
  const round = useRound(path, candidate.round);
  const start = round.start(candidate.arm);
  const startPrompts = start?.origin_prompts ?? NO_PROMPTS;
  const overlay = start?.pipeline_overlay ?? NO_OVERLAY;
  // The editor is seeded from the panel's own edit, so a second node's patch carries the first's.
  const [prompts, setPrompts] = useState<Record<string, NodePrompt> | null>(null);
  const seeded = prompts ?? startPrompts;
  const point = useMemo(() => searchPoint(seeded, overlay), [seeded, overlay]);
  // The editor's rows as seeded: the editor reports every node's intents on any edit, and only a
  // node whose intents moved off its seed rides the start; the rest inherit the campaign's.
  const schema = useNodeSchema(pipelineAt, "target").config;
  const seededIntents = (node: string) => JSON.stringify(rowIntents(configRows(schema, overlay, "values", node)));
  const [pickedOverlay, setPickedOverlay] = useState<Record<
    string,
    Record<string, unknown>
  > | null>(null);
  // The fork runs the candidate's own record; only the operator's edit is a steer.
  const preview = useRead(forkPreviewRead(path, pickedOverlay ?? {}));
  const previewed = readyData(preview);
  const refused = previewed?.steer === "refused";
  // What the fork's launch meets, as a Start's refusal: Confirm would only answer it.
  const launchRefusal = previewed?.refusal ?? null;

  // Refs, not state: a blur firing just before the Confirm click is already reflected.
  const editedPrompts = useRef<Record<string, NodePrompt> | null>(null);
  // Each node's snippet versions, as its last patch typed them, banked by the fork as a draft's edit banks its own.
  const editedVersions = useRef<Record<string, SnippetVersion[]>>({});
  const editedOverlay = useRef<Record<string, Record<string, unknown>> | null>(null);
  const editedNarrowing = useRef<Record<string, ParamIntent[]>>({});
  const limits = useRef<RunLimitOverrides>({});

  // Its ack answers a job: the panel stays until that job's fork runs, or says why it did not.
  const launch = useLaunch<"steer-fork">("steer-fork", encodeCyclePath(path), onDone);
  const pending = launch.sending !== null || launch.waiting;
  // An edit is a setup nothing ran: the lineage reads `?` at and under this point while the draft stands.
  const address = pickedAddressOf(encodeCyclePath(path), { round: candidate.round, arm: candidate.arm });
  const own = encodeCyclePath(path);
  const steered = { cycle: own, candidate: address };
  useEffect(
    () => () => {
      if (viewStateOf(root.campaignId).steerEdited?.cycle === own) setViewState(root.campaignId, { steerEdited: null });
    },
    [root.campaignId, own],
  );

  const confirm = () => {
    const { budget, nodes } = limits.current;
    // The server starts from the candidate's own prompts; only an edit rides the start, every edited node.
    const edited = Object.entries(editedPrompts.current ?? {}).filter(([node, p]) => !sameFields(p, startPrompts[node]));
    const versions = edited.flatMap(([node]) => editedVersions.current[node] ?? []);
    const cycleStart: CycleStart = {
      ...(edited.length > 0 ? { origin_prompts: Object.fromEntries(edited) } : {}),
      ...(versions.length > 0 ? { snippet_versions: versions } : {}),
      pipeline_overlay: editedOverlay.current ?? {},
      config_overrides: nodes ? { nodes } : {},
      ...(Object.keys(editedNarrowing.current).length > 0
        ? { node_narrowing: editedNarrowing.current }
        : {}),
    };
    void launch.send("steer-fork", () =>
      commands["fork-cycle"]({
        ...cycleAddress(path),
        round: candidate.round,
        candidate_id: candidate.arm,
        start: cycleStart,
        ...(budget ? { budget } : {}),
      }),
    );
  };

  return (
    <div className="steer-fork">
      <p className="steer-fork-sub">
        Review or edit this searchpoint&apos;s evolved prompt, model &amp; parameters,
        then fork-continue optimizing from it. Edits are optional.
      </p>

      {!start && (
        <ReadState read={round.read} subject="this searchpoint">
          {() => (
            <Empty>
              This searchpoint isn&apos;t loaded yet — its prompt appears here once it is, and
              seeds the fork&apos;s origin.
            </Empty>
          )}
        </ReadState>
      )}

      <ReadState read={preview} subject="what the campaign permits for this steer">
        {(verdict) => {
          if (verdict.steer === "clean") return null;
          const { title, detail, tone } = STEER_OUTSIDE_INFO[verdict.steer];
          // The set the verdict compared against, never the editor's rows.
          const permitted = Object.entries(verdict.permitted)
            .map(([node, models]) => `${node}: ${models.join(", ")}`)
            .join(" · ");
          return (
            <Said
              tone={tone}
              label={title}
              detail={`${detail} Permitted — ${permitted || "no model on any node"}.`}
            />
          );
        }}
      </ReadState>

      <NodeSurface
        node={null}
        point={point}
        overlay={overlay}
        pipelineAt={pipelineAt}
        mode="values"
        writtenIn={{ path }}
        onApply={(p) => {
          // The editor writes every node's fields, laid over the seed; each node's shots ride unchanged.
          const fields = p.origin_prompts ?? {};
          const next = Object.fromEntries(
            Object.entries(seeded).map(([node, was]) => {
              const f = fields[node];
              return [node, f ? { fields: f, shots: was.shots } : was];
            }),
          );
          // A node's versions are its last patch's: one it leaves out clears what an earlier one typed.
          for (const node of Object.keys(next)) {
            if (!sameFields(next[node], seeded[node])) editedVersions.current[node] = p.snippet_versions ?? [];
          }
          editedPrompts.current = next;
          setPrompts(next);
          setViewState(root.campaignId, { steerEdited: steered });
        }}
        onConfigChange={(o) => {
          const edit = editOf(o, overlay);
          editedOverlay.current = edit;
          setPickedOverlay(edit);
          if (Object.keys(edit).length > 0) setViewState(root.campaignId, { steerEdited: steered });
        }}
        onNarrowing={(nodeId, n) => {
          const { [nodeId]: _was, ...others } = editedNarrowing.current;
          editedNarrowing.current = JSON.stringify(n) === seededIntents(nodeId) ? others : { ...others, [nodeId]: n };
        }}
      />

      <LimitReconcile path={path} onChange={(l) => (limits.current = l)} />

      {launchRefusal ? <Said tone="warn" label={refusalText(launchRefusal)} /> : null}
      <FailureLine failure={launch.failure} lead="fork:" />

      <div className="steer-fork-actions">
        <button type="button" className="steer-fork-cancel" onClick={onCancel} disabled={pending}>
          Cancel
        </button>
        <HoverCard content="Mint a fork rooted at this searchpoint, carrying your edits. Tagged operator_steered in lineage.">
          <button
            type="button"
            className="steer-fork-confirm"
            onClick={confirm}
            // Offered only with the preview's verdict in hand: a pending or a failed preview withholds it.
            disabled={pending || previewed === null || refused || launchRefusal !== null}
          >
            {pending ? "Forking…" : isLive ? "Stop & steer-fork" : "Confirm steered fork"}
          </button>
        </HoverCard>
      </div>
    </div>
  );
}
