import { useEffect, useState } from "react";
import { commands, forkPreviewRead, type ForkAsk, type RunLimitOverrides } from "@/lib/api";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useLaunch } from "@/lib/hooks/useLaunch";
import {
  type NodePrompt,
  type ParamIntent,
  type SnippetVersion,
  STEER_OUTSIDE_INFO,
} from "@/lib/api/types";
import { useRound } from "@/lib/hooks/useRound";
import { pickedAddressOf } from "@/lib/address";
import { setViewState, viewStateOf } from "@/lib/state/view-state";
import { usePlaceAt } from "@/lib/state/lineage";
import { useEntry } from "@/lib/hooks/useRegistry";
import { phaseWalks, refusalText, servedArm } from "@/lib/derivations";
import type { DocumentAt } from "@/lib/types";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import {
  Empty,
  FailureLine,
  HoverCard,
  ReadState,
  RefusedProvider,
  Said,
  refusedLine,
  useRefusedFields,
} from "@/components/ui";
import { LimitReconcile } from "./LimitReconcile";

// One empty seed: a fresh `{}` per render would re-seed `NodeConfigEditor` and drop an edit.
const NO_OVERLAY: Record<string, Record<string, unknown>> = {};

export function SteerForkPanel({
  at,
  onDone,
  onCancel,
}: {
  at: DocumentAt;
  onDone: (fork: string) => void;
  onCancel: () => void;
}) {
  const { address } = at;
  const rootCycle = useEntry(usePlaceAt(address).root);
  // The view memory the draft stands in: its top-level campaign's.
  const rootCampaign = rootCycle?.parent ?? null;
  const isLive = phaseWalks(rootCycle?.entry_kind === "cycle" ? rootCycle.state.status.run_phase : undefined);
  const round = useRound(address, at.round);
  const start = servedArm(round.arms, at.arm);
  // The editor is seeded from the panel's own edit, so a second node's patch carries the first's.
  const [prompts, setPrompts] = useState<Record<string, NodePrompt> | null>(null);
  const seeded = prompts ?? start?.prompts ?? {};
  // What the editor holds, whole: the server cuts the press to what moved off the candidate's own start.
  const [edited, setEdited] = useState<Record<string, Record<string, unknown>>>(NO_OVERLAY);
  // Each node's snippet versions, as its last patch typed them, banked by the fork as a draft's edit banks its own.
  const [versions, setVersions] = useState<Record<string, SnippetVersion[]>>({});
  const [narrowing, setNarrowing] = useState<Record<string, ParamIntent[]>>({});
  // Null while a typed limit is refused: a fork sent without it would drop it unsaid.
  const [limits, setLimits] = useState<RunLimitOverrides | null>({});
  const [refusedFields, setRefusedField] = useRefusedFields();
  const refusedText = refusedLine(refusedFields);
  const typed = [...new Map(Object.values(versions).flat().map((v) => [JSON.stringify(v), v])).values()];
  const ask: ForkAsk = {
    round: at.round,
    candidate_id: at.arm,
    start: {
      origin_prompts: seeded,
      ...(typed.length > 0 ? { snippet_versions: typed } : {}),
      pipeline_overlay: edited,
      config_overrides: limits?.nodes ? { nodes: limits.nodes } : {},
      node_narrowing: narrowing,
    },
    ...(limits?.budget ? { budget: limits.budget } : {}),
  };
  // Re-asked as it is typed, one ask in flight and the newest text next, so the last key waits behind no other's. The
  // last verdict stays drawn meanwhile; Confirm posts only the press served for what the editor holds now.
  const held = forkPreviewRead(address, ask);
  const [asked, setAsked] = useState(held);
  const answer = useRead(asked);
  const [verdict, setVerdict] = useState({ id: asked.id, read: answer });
  if (answer.status !== "loading") {
    if (verdict.read !== answer) setVerdict({ id: asked.id, read: answer });
    if (asked.id !== held.id) setAsked(held);
  }
  const asking = verdict.id !== held.id || verdict.read.status === "loading";
  const previewed = asking ? null : readyData(verdict.read);
  const press = previewed?.press ?? null;
  // What the fork meets, its steer's refusal or its launch's money: Confirm would only answer it.
  const refusal = previewed?.refusal ?? null;

  // Its ack answers a job: the panel stays until that job's fork runs, or says why it did not.
  const launch = useLaunch<"steer-fork">("steer-fork", address, onDone);
  // A press the offer is still out for waits on it, for this text alone: sent as served, dropped where the answer
  // refuses it or says of the steer what was not drawn at the press.
  const [waited, setWaited] = useState<{ id: string; steer: string | null } | null>(null);
  const waits = waited?.id === held.id;
  const pending = waits || launch.sending !== null || launch.waiting;
  // An edit is a setup nothing ran: the lineage reads `?` at and under this point while the draft stands.
  const steered = { cycle: address, candidate: pickedAddressOf(address, at) };
  useEffect(
    () => () => {
      if (viewStateOf(rootCampaign).steerEdited?.cycle === address) setViewState(rootCampaign, { steerEdited: null });
    },
    [rootCampaign, address],
  );

  const confirm = () => {
    if (asking) return setWaited({ id: held.id, steer: shownData(verdict.read)?.steer ?? null });
    if (press !== null) void launch.send("steer-fork", () => commands["fork-cycle"](press));
  };
  useEffect(() => {
    if (!waits || asking) return;
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setWaited(null);
    const drawn = previewed?.steer === "clean" || previewed?.steer === waited.steer;
    if (drawn && refusal === null) confirm();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [waits, asking]);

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

      <ReadState read={verdict.read} subject="what the campaign permits for this steer">
        {(said) => {
          if (said.steer === "clean") return null;
          const { title, detail, tone } = STEER_OUTSIDE_INFO[said.steer];
          // The set the verdict compared against, never the editor's rows.
          const permitted = Object.entries(said.permitted)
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

      <RefusedProvider value={setRefusedField}>
      <NodeSurface
        node={null}
        prompts={seeded}
        overlay={start?.resolved_params ?? NO_OVERLAY}
        address={address}
        mode="values"
        asTyped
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
          setVersions((was) => ({
            ...was,
            ...Object.fromEntries(Object.keys(fields).map((node) => [node, p.snippet_versions ?? []])),
          }));
          setPrompts(next);
          setViewState(rootCampaign, { steerEdited: steered });
        }}
        onConfigChange={(o) => {
          setEdited(o);
          setViewState(rootCampaign, { steerEdited: steered });
        }}
        onNarrowing={(nodeId, n) => setNarrowing((was) => ({ ...was, [nodeId]: n }))}
      />
      </RefusedProvider>

      <LimitReconcile address={address} onChange={setLimits} />

      {refusal && previewed?.steer !== "refused" ? <Said tone="warn" label={refusalText(refusal)} /> : null}
      {refusedText !== null ? <Said tone="warn" label={refusedText} /> : null}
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
            // Withheld by a failed or refused preview, never by one still out: that would eat the press after a key.
            disabled={pending || (!asking && press === null) || refusal !== null || limits === null || refusedText !== null}
          >
            {pending ? "Forking…" : isLive ? "Stop & steer-fork" : "Confirm steered fork"}
          </button>
        </HoverCard>
      </div>
    </div>
  );
}
