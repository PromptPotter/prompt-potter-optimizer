import { useMemo, useState, type ReactNode } from "react";
import {
  type ArmReading,
  type Evidence,
  type PairwiseComparison,
  type ReadingState,
  type SubjectReading,
  type VerificationMark,
  LIFT_SIDE_INFO,
  PREFIX_STATE_TITLES,
  READING_STATE_INFO,
} from "@/lib/api/types";
import { COPY_WITHOUT_CELLS, liftOf } from "@/lib/derivations";
import { fmtUnit, PLACEHOLDER, sideTone } from "@/lib/format";
import type { OriginChanges } from "@/lib/hooks/useLeaderEvidence";
import { useRound } from "@/lib/hooks/useRound";
import { useSearchpointCopy } from "@/lib/hooks/useSearchpointCopy";
import { cycleAddressOf, encodeCyclePath, pathLeaf, pathOfAddress, type CyclePath } from "@/lib/ids";
import type { ReadResult } from "@/lib/read-cache";
import { useViewedDashboard } from "@/lib/state/poll";
import { useViewed } from "@/lib/state/workspace";
import { selectedCandidateOf } from "@/lib/types";
import { Button, CopyButton, Empty, EstimateText, FailureLine, ReadState, Said, Term } from "@/components/ui";
import { MeasurementsPane } from "@/components/measurements/MeasurementsPane";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import { SteerForkAction } from "./SteerForkAction";
import { SubjectDiff } from "./SubjectDiff";
import { SubjectFlips, type FlipPoint } from "./SubjectFlips";
import { SubjectHeadline } from "./SubjectHeadline";
import { SubjectSignals } from "./SubjectSignals";
import { VerifyAction } from "./VerifyAction";

// A searchpoint, by its cycle and its arm on the round that measured it.
export interface DocumentAt {
  path: CyclePath;
  round: number;
  arm: string;
  label: string;
}

// The point an evidence subject resolved to, read where it ran.
export function documentAtOf(s: SubjectReading): DocumentAt {
  return { path: pathOfAddress(cycleAddressOf(s.address)), round: s.round, arm: s.candidate_id, label: s.label };
}

const flipPointOf = (s: SubjectReading): FlipPoint => {
  const at = documentAtOf(s);
  return { path: at.path, round: at.round, key: at.arm };
};

// What the searchpoint is read beside: the origin, its own evidence row, their pairing on shared cells,
// and the config diff where the roster's keys are this pair's (absent for a pin: its values draw whole).
export interface BesideOrigin {
  origin: SubjectReading | null;
  shown: SubjectReading | null;
  vsOrigin: PairwiseComparison | null;
  changes?: OriginChanges;
  read: ReadResult<Evidence>;
}

// No searchpoint to read and a read with no config are one state: nothing measured.
const nothing = <Empty>Nothing measured yet.</Empty>;

// THE reading of one searchpoint: its headline, signals, config and diff, facts, flips, cells, and its
// verify and fork. Leader's body for the pick, a pin's detail for a pin, the Candidates pick's detail.
export function SearchpointDocument({
  at,
  beside,
  head,
}: {
  at: DocumentAt | null;
  beside: BesideOrigin | null;
  head?: ReactNode;
}) {
  const viewed = useViewed();
  const { dash } = useViewedDashboard();
  const round = useRound(at?.path ?? null, at?.round ?? null);
  const arm = at?.arm ?? null;
  const label = at?.label ?? "";
  const { cfg: cfgOf } = round;
  const cfg = useMemo(() => cfgOf(arm, label), [cfgOf, arm, label]);
  const reading = round.reading(arm);
  const copy = useSearchpointCopy({
    path: at?.path ?? null,
    round: at?.round ?? null,
    arm,
    label,
    datasetName: null,
  });
  const [cells, setCells] = useState(false);
  if (at === null) return nothing;
  // Its held-out pass in flight or failed: the viewed run's line serves it, a read one is `reading.bench`.
  const onViewed = viewed !== null && encodeCyclePath(viewed.path) === encodeCyclePath(at.path);
  const lineArm = onViewed ? dash?.line.find((a) => a.reading.arm.key === at.arm && a.reading.arm.round === at.round) : undefined;
  const benchPass = lineArm?.bench?.state === "done" ? null : (lineArm?.bench ?? null);
  const candidate = selectedCandidateOf(pathLeaf(at.path).cycleId, at.round, at.arm, at.label);
  const shown = beside?.shown ?? null;
  const pending = round.unfiled
    ? "Scoring in progress — the spec and its numbers appear as this searchpoint's samples land."
    : "Round file not yet on disk.";

  return (
    <div className="subject-box">
      <FailureLine failure={copy.cellsFailure} lead={COPY_WITHOUT_CELLS} className="detail-note" />
      {beside && <SubjectSignals origin={beside.origin} shown={shown} />}
      <div className="subject-head">
        <SubjectHeadline reading={reading} />
        {head}
        <CopyButton choices={copy.choices} title={`Copy ${at.label}`} />
      </div>
      <ReadState
        read={round.read}
        subject="the searchpoint"
        idle={nothing}
        empty={() => (cfg ? null : <p className="detail-note">{pending}</p>)}
      >
        {() =>
          cfg &&
          (beside?.changes !== undefined ? (
            <SubjectDiff cfg={cfg} changes={beside.changes} read={beside.read} />
          ) : (
            <NodeSurface
              node={null}
              point={{ origin_prompts: cfg.prompts, pipeline_overlay: {} }}
              overlay={cfg.config}
              mode="values"
              compact
            />
          ))
        }
      </ReadState>
      <ArmFacts reading={reading} benchPass={benchPass} />
      {beside && (
        <SubjectFlips
          vsOrigin={beside.vsOrigin}
          partial={
            shown?.status === "proposed" || shown?.status === "measuring"
              ? { scored: shown.n_cells, expected: shown.expected_samples }
              : null
          }
          before={beside.origin && flipPointOf(beside.origin)}
          after={{ path: at.path, round: at.round, key: at.arm }}
        />
      )}
      <div className="inspector-actions">
        <Button variant="ghost" aria-expanded={cells} onClick={() => setCells((c) => !c)}>
          Cells
        </Button>
        {/* The point's own address: an L4 inner searchpoint is refused, never forked at the outer cycle. */}
        <VerifyAction candidate={candidate} path={at.path} />
        <SteerForkAction candidate={candidate} path={at.path} />
      </div>
      {cells && (
        <div className="inspector-samples">
          <MeasurementsPane
            preset={{ path: at.path, candidateId: at.arm, round: at.round, scope: "cycle", groupBy: "none" }}
          />
        </div>
      )}
    </div>
  );
}

function ArmFacts({ reading, benchPass }: { reading: ArmReading | null; benchPass: VerificationMark | null }) {
  if (reading === null) return null;
  const own = reading.own;
  const fitness = own?.fitness ?? null;
  const composite = own?.composite?.value ?? null;
  const bench = reading.bench;
  const paired = liftOf(reading.vs_reference);
  const overParent = reading.vs_reference_name;
  return (
    <div className="inspector-body">
      <Fact k="label" v={reading.arm.label} />
      {fitness != null && (
        <Fact
          k="fitness"
          v={
            <>
              <EstimateText estimate={fitness} />
              {onPanel(reading.samples)}
            </>
          }
        />
      )}
      {(benchPass != null || bench != null) && (
        <Fact
          k="bench · held out"
          hint="This same searchpoint on the held-out bench set: questions no round of the search ever read, so no candidate was chosen on them. A different set of questions from the fitness above, so the two are not differenced. Any bench lift is against the ORIGIN, not the parent."
          v={
            benchPass?.failed_as != null ? (
              <FailedPass state={benchPass.failed_as} />
            ) : benchPass != null ? (
              `${benchPass.level?.point ?? PLACEHOLDER} so far · ${benchPass.scored} of ${benchPass.rows} in flight`
            ) : bench?.level == null ? (
              `${PLACEHOLDER} of ${bench?.n}`
            ) : (
              <>
                <EstimateText estimate={bench.level} /> of {bench.n}
              </>
            )
          }
        />
      )}
      {paired != null && overParent != null && (
        <Fact
          k={overParent}
          v={fmtUnit(paired.measurand.unit, paired.rate_a)}
          hint="The candidate's PARENT — the origin at round 0, the prior round's winner after — re-scored on the samples THIS candidate measured, and the floor the promotion gate compared it against. Under elimination a candidate may run only part of the round's samples, so the parent's full-set rate is the wrong comparison and would read as a phantom lift."
        />
      )}
      {paired != null && overParent != null && (
        <Fact
          k={`lift ${overParent}`}
          hint="Mean per-cell (candidate − parent) across the cells both measured, Student-t bracketed. Pairing removes the parent's cell-to-cell variation, so this is sharper than the candidate's own mean band."
          v={
            <>
              <EstimateText estimate={paired.estimate} />
              <span className={sideTone(paired.side)}> — {LIFT_SIDE_INFO[paired.side].verdict}</span>
            </>
          }
        />
      )}
      {composite != null && <Fact k="composite" v={fmtUnit("score", composite)} />}
      <Fact
        k="winner"
        v={
          !reading.election.held
            ? "not yet elected"
            : !reading.election.selected
              ? "no"
              : reading.election.crown === "uncontested"
                ? "yes — uncontested"
                : "yes"
        }
      />
      {/* "measured on", never "cost": BACKEND spend alone — judge and optimizer carry no candidate. */}
      {reading.tokens != null && (
        <Fact
          k="measured on"
          v={`${fmtUnit("tokens", reading.tokens.input)} in · ${fmtUnit("tokens", reading.tokens.output)} out${
            reading.samples.cached ? ` · ${reading.samples.cached} replayed` : ""
          }`}
          hint={PREFIX_STATE_TITLES.replayed}
        />
      )}
      {reading.prefix != null && (
        <Fact k="prefix" v={reading.prefix.badge} hint={PREFIX_STATE_TITLES[reading.prefix.state]} />
      )}
    </div>
  );
}

// A pass that read nothing, as its served row words it: a fault sounds, any other reason stays quiet.
function FailedPass({ state }: { state: ReadingState }) {
  const { label, sentence, fault } = READING_STATE_INFO[state];
  return <Said tone={fault ? "danger" : "quiet"} label={label} sub={sentence} />;
}

// "on 12/20" where the arm is served a count sentence: short of its walk, or caught up.
function onPanel({ scored, count }: ArmReading["samples"]): string {
  if (scored == null) return "";
  return ` on ${count?.value ?? scored}`;
}

function Fact({ k, v, hint }: { k: string; v: ReactNode; hint?: string }) {
  return (
    <div className="inspector-row">
      <span className="inspector-key">{k}</span>
      {hint ? (
        <Term className="inspector-val" content={hint}>
          {v}
        </Term>
      ) : (
        <span className="inspector-val">{v}</span>
      )}
    </div>
  );
}
