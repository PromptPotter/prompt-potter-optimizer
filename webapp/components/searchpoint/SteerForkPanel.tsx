import { useRef, useState } from "react";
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
import { useEntry } from "@/lib/hooks/useRegistry";
import { phaseWalks, refusalText, searchPoint } from "@/lib/derivations";
import type { SelectedCandidate } from "@/lib/types";
import type { PipelineAt } from "@/lib/hooks/useConnector";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import { Empty, FailureLine, HoverCard, ReadState, Said } from "@/components/ui";
import { LimitReconcile } from "./LimitReconcile";

// One empty seed: a fresh `{}` per render would re-seed `NodeConfigEditor` and drop an edit.
const NO_OVERLAY: Record<string, Record<string, unknown>> = {};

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
  const startPrompts = start?.origin_prompts ?? {};
  const overlay = start?.pipeline_overlay ?? NO_OVERLAY;
  const [pickedOverlay, setPickedOverlay] = useState<Record<
    string,
    Record<string, unknown>
  > | null>(null);
  // The fork runs the candidate's own record; only the operator's edit is a steer.
  const preview = useRead(forkPreviewRead(path, pickedOverlay ?? {}));
  const checking = preview.status === "loading";
  const previewed = readyData(preview);
  const refused = previewed?.steer === "refused";
  // What the fork's launch meets, as a Start's refusal: Confirm would only answer it.
  const launchRefusal = previewed?.refusal ?? null;

  // Refs, not state: a blur firing just before the Confirm click is already reflected.
  const editedPrompts = useRef<Record<string, NodePrompt> | null>(null);
  // The snippet versions the same edit typed, banked by the fork as a draft's edit banks its own.
  const editedVersions = useRef<SnippetVersion[]>([]);
  const editedOverlay = useRef<Record<string, Record<string, unknown>> | null>(null);
  const editedNarrowing = useRef<Record<string, ParamIntent[]>>({});
  const limits = useRef<RunLimitOverrides>({});

  // Its ack answers a job: the panel stays until that job's fork runs, or says why it did not.
  const launch = useLaunch<"steer-fork">("steer-fork", encodeCyclePath(path), onDone);
  const pending = launch.sending !== null || launch.waiting;

  const confirm = () => {
    const { budget, nodes } = limits.current;
    // The server starts from the candidate's own prompts; only an edit rides the start.
    const cycleStart: CycleStart = {
      ...(editedPrompts.current ? { origin_prompts: editedPrompts.current } : {}),
      ...(editedVersions.current.length > 0 ? { snippet_versions: editedVersions.current } : {}),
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

      {!start &&
        (round.read.status === "failed" ? (
          <FailureLine failure={round.read.failure} lead="Could not read this searchpoint." />
        ) : (
          <Empty>
            This searchpoint isn&apos;t loaded yet — its prompt appears here once it is, and
            seeds the fork&apos;s origin.
          </Empty>
        ))}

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
        point={searchPoint(startPrompts, overlay)}
        overlay={overlay}
        pipelineAt={pipelineAt}
        mode="values"
        writtenIn={{ path }}
        onApply={(p) => {
          // The editor writes fields; each node's shots ride the start unchanged.
          const fields = p.origin_prompts ?? {};
          editedPrompts.current = Object.fromEntries(
            Object.entries(fields).flatMap(([node, f]) => {
              const seeded = startPrompts[node];
              return seeded ? [[node, { fields: f, shots: seeded.shots }]] : [];
            }),
          );
          // The patch's own: one it leaves out clears what an earlier one typed.
          editedVersions.current = p.snippet_versions ?? [];
        }}
        onConfigChange={(o) => {
          const edit = editOf(o, overlay);
          editedOverlay.current = edit;
          setPickedOverlay(edit);
        }}
        onNarrowing={(nodeId, n) => {
          editedNarrowing.current = { ...editedNarrowing.current, [nodeId]: n };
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
            disabled={pending || checking || refused || launchRefusal !== null}
          >
            {pending ? "Forking…" : isLive ? "Stop & steer-fork" : "Confirm steered fork"}
          </button>
        </HoverCard>
      </div>
    </div>
  );
}
