import { useMemo, useState, type ReactNode } from "react";
import { Button, type Column, CopyButton, DataTable, Details, Empty, EstimateText, FailureLine, Loading, NoRun, ReadState, Said, SegmentedControl } from "@/components/ui";
import { WinHead } from "@/components/desk/WinHead";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import { SubjectSignals } from "@/components/searchpoint/SubjectSignals";
import { VerifyAction } from "@/components/searchpoint/VerifyAction";
import { MeasurementsPane } from "@/components/measurements/MeasurementsPane";
import type { ObserveState } from "@/lib/address";
import {
  ARM_END_INFO,
  LIFT_SIDE_INFO,
  PREFIX_STATE_TITLES,
  READING_STATE_INFO,
  type ArmReading,
  type CellRow,
  type DatasetItem,
  type PairwiseComparison,
  type SubjectReading,
} from "@/lib/api/types";
import { COPY_WITHOUT_CELLS, liftOf } from "@/lib/derivations";
import { fmtSampleTag, PLACEHOLDER } from "@/lib/format";
import { useCells } from "@/lib/hooks/useCells";
import { useFiles } from "@/lib/hooks/useFiles";
import { useLeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { usePickedCandidate } from "@/lib/hooks/usePickedCandidate";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import { useSearchpointCopy } from "@/lib/hooks/useSearchpointCopy";
import { useCycleAt } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { openWindow, pin, setViewKeys, usePick, usePins, useViewed } from "@/lib/state/workspace";
import { PromptText } from "./PromptText";

const ASK = { config: true } as const;

// One candidate, whole: its idea, whether it beat what it came from, the examples it fixed and broke, its text
// with what changed marked, then its settings and every number. No pick reads the best one.
export function CandidateWindow() {
  const viewed = useViewed();
  const pick = usePick();
  const picked = usePickedCandidate();
  const observed = useObserveSubject();
  const best = observed.point;
  const point = useMemo(
    (): typeof best => (picked ? { round: picked.round, key: picked.arm, label: picked.label, title: picked.label } : pick ? null : best),
    [picked, pick, best],
  );
  const { dash, read } = useViewedDashboard();
  const evidence = useLeaderEvidence(point, ASK);
  if (viewed === null) return <NoRun />;
  if (!dash) return <ReadState read={read} subject="this candidate">{() => null}</ReadState>;
  if (point === null) return pick ? <Loading /> : <Empty>Nothing is measured yet. The first candidate shows here once its examples are in.</Empty>;
  return (
    <Whole
      key={`${viewed.address}/${point.key}`}
      address={viewed.address}
      at={{ round: point.round, arm: point.key, label: point.title }}
      evidence={evidence}
      which={
        !pick && observed.options.length > 1 ? (
          <SegmentedControl<ObserveState> options={observed.options} value={observed.state} onChange={(observe) => setViewKeys({ observe })} ariaLabel="Which candidate" />
        ) : null
      }
    />
  );
}

function Whole({ address, at, evidence, which }: {
  address: string;
  at: { round: number; arm: string; label: string };
  evidence: ReturnType<typeof useLeaderEvidence>;
  which: ReactNode;
}) {
  const round = useRound(address, at.round);
  const first = useRound(address, 0);
  const { dash } = useViewedDashboard();
  const files = useFiles(address)("fork-cycle");
  const pins = usePins();
  const reading = round.reading(at.arm);
  const start = round.start(at.arm);
  const arm = round.arms.find((a) => a.reading.arm.key === at.arm) ?? null;
  const cfg = round.cfg(at.arm, at.label);
  const origin = first.arms.find((a) => a.reading.arm.round === 0)?.prompts ?? null;
  const copy = useSearchpointCopy({ address, ...at });
  const [marks, setMarks] = useState(true);
  const own = pins.find((p) => p.address === evidence.shown?.address) ?? (evidence.shown ? { address: evidence.shown.address, lens: null, samples: null } : null);
  const held = own !== null && pins.includes(own);
  const isStart = at.round === 0;
  const lineArm = dash?.line.find((a) => a.reading.arm.key === at.arm && a.reading.arm.round === at.round);
  return (
    <div className="cand">
      <WinHead><span className="head-result">{at.label} · {reading?.own?.fitness?.point ?? "?"}</span></WinHead>
      {which}
      {reading && <Idea reading={reading} />}
      {arm?.validation_failures.map((f, i) => (
        <p key={i} className="quiet">{f.axis}: {f.value}{f.allowed.length > 0 && `, wanted ${f.allowed.join(", ")}`}</p>
      ))}
      <div className="cand-acts">
        <CopyButton choices={copy.choices} title={`Copy ${at.label}`}>Copy</CopyButton>
        {files && <Button onClick={() => openWindow("steer")}>Change it by hand</Button>}
        {own && <Button aria-pressed={held} onClick={() => pin(own)}>{held ? "Held to compare" : "Hold to compare"}</Button>}
        <VerifyAction candidate={at} address={address} />
      </div>
      <FailureLine failure={copy.cellsFailure} lead={COPY_WITHOUT_CELLS} />
      {!isStart && <Moved vs={evidence.vsOrigin} before={evidence.origin} after={{ address, ...at }} />}
      <ReadState read={round.read} subject="this candidate" idle={null}>
        {() =>
          start === null ? (
            <Empty>Its text shows here once it is written.</Empty>
          ) : (
            <section className="better" aria-label="Its prompt">
              <header className="better-head">
                <h3>Its prompt</h3>
                {!isStart && origin && <Button variant="ghost" className="more" aria-pressed={marks} onClick={() => setMarks((m) => !m)}>{marks ? "Hide the changes" : "Show the changes"}</Button>}
              </header>
              <PromptText prompts={start.origin_prompts} before={!isStart && marks ? origin : null} />
            </section>
          )
        }
      </ReadState>
      {arm?.evidence_grounding && (
        <blockquote className="cand-cites">
          <p>{arm.evidence_grounding.citation}</p>
          <footer>the example it was written for{arm.evidence_grounding.row !== null && `, number ${arm.evidence_grounding.row}`}</footer>
        </blockquote>
      )}
      <Details
        summary="Its answers, one by one"
        lazy={() => <MeasurementsPane preset={{ address, candidateId: at.arm, round: at.round, scope: "cycle", groupBy: "none" }} />}
      />
      {cfg && (
        <Details
          summary="Models and settings"
          lazy={() => <NodeSurface node={null} point={{ origin_prompts: cfg.prompts, pipeline_overlay: {} }} overlay={cfg.config} address={address} mode="values" compact />}
        />
      )}
      <Details
        summary="Every number"
        lazy={() => (
          <>
            <SubjectSignals origin={evidence.origin} shown={evidence.shown} />
            {reading && <Numbers address={address} reading={reading} bench={lineArm?.bench ?? null} />}
          </>
        )}
      />
    </div>
  );
}

function Idea({ reading }: { reading: ArmReading }) {
  const { own, end, samples } = reading;
  const lift = liftOf(reading.vs_reference);
  const info = lift && LIFT_SIDE_INFO[lift.side];
  return (
    <section className="cand-idea">
      <p className="cand-what">{reading.changes_description || (reading.arm.round === 0 ? "Your prompt, as you gave it." : "No change was written down.")}</p>
      <p className="cand-score">
        <strong>{own?.fitness?.point ?? "Not measured"}</strong>
        {own?.fitness?.band && <span className="quiet"> {own.fitness.band}</span>}
        <span className="quiet"> on {samples.scored ?? "?"}{samples.expected !== null && samples.expected !== samples.scored ? ` of ${samples.expected}` : ""} examples</span>
      </p>
      {lift && info && (
        <p className={`outcome-sure is-${lift.side}`}>
          {lift.estimate.text} {reading.vs_reference_name ?? "over its parent"} ({lift.rate_a_text}): {info.verdict}
        </p>
      )}
      {end && <Said tone={ARM_END_INFO[end].tone} label={ARM_END_INFO[end].label} detail={ARM_END_INFO[end].sentence} />}
    </section>
  );
}

interface Point {
  address: string;
  round: number;
  arm: string;
}
interface Flip {
  key: string;
  item: DatasetItem | undefined;
  was: CellRow | undefined;
  now: CellRow | undefined;
}
// Every example it answered, whatever round asked: the pair pools them all.
const cellsAt = (p: Point | null) => p && { address: p.address, candidateId: p.arm, scope: "cycle" as const };
// An answer read empty is said so; one not read is the placeholder.
const said = (c: CellRow | undefined) => (c === undefined ? PLACEHOLDER : c.predicted || "(empty)");
const COLUMNS: readonly Column<Flip>[] = [
  { id: "sample", label: "Example", width: "minmax(12ch, 2.4fr)", wrap: true, cell: (f) => <span className="clamp">{f.item ? `${fmtSampleTag(f.item.position)} ${f.item.query}` : PLACEHOLDER}</span> },
  { id: "was", label: "Before", width: "minmax(7ch, 1fr)", wrap: true, cell: (f) => said(f.was) },
  { id: "now", label: "Now", width: "minmax(7ch, 1fr)", wrap: true, cell: (f) => said(f.now) },
  { id: "want", label: "Right", width: "minmax(7ch, 1fr)", wrap: true, cell: (f) => f.item?.ground_truth ?? PLACEHOLDER },
];

// The examples that changed hands against the start: what it fixed, then what it broke; a row opens its answer.
function Moved({ vs, before, after }: { vs: PairwiseComparison | null; before: SubjectReading | null; after: Point }) {
  const was = useCells(cellsAt(before && { address: before.cycle.address, round: before.round, arm: before.candidate_id })).read;
  const now = useCells(cellsAt(after)).read;
  const wasBody = shownData(was);
  const nowBody = shownData(now);
  if (!vs || vs.hit.state !== "read") return vs ? <p className="quiet">{READING_STATE_INFO[vs.hit.state].sentence}</p> : null;
  const items = new Map([...(wasBody?.samples ?? []), ...(nowBody?.samples ?? [])].map((it) => [it.sample_key, it]));
  const cell = (body: typeof wasBody, it: DatasetItem | undefined) => it && body?.cells.find((c) => c.position === it.position);
  const rows = (keys: string[]) => keys.map((key): Flip => ({ key, item: items.get(key), was: cell(wasBody, items.get(key)), now: cell(nowBody, items.get(key)) }));
  const table = (title: string, kind: string, keys: string[]) =>
    keys.length > 0 && (
      <section className={`moved is-${kind}`}>
        <h3><strong>{keys.length}</strong> {title}</h3>
        <DataTable ariaLabel={title} columns={COLUMNS} rows={rows(keys)} getRowId={(f) => f.key} onRowClick={(f) => f.now && openWindow("answer", f.now.answer)} />
      </section>
    );
  return (
    <>
      <FailureLine failure={failureOf(was) ?? failureOf(now)} lead="Could not read the examples that moved." />
      {table("now right", "gained", vs.gained)}
      {table("now wrong", "lost", vs.lost)}
      {vs.gained.length + vs.lost.length === 0 && <p className="quiet">No example changed hands.</p>}
    </>
  );
}

function Numbers({ address, reading, bench }: { address: string; reading: ArmReading; bench: import("@/lib/api/types").VerificationMark | null }) {
  const parts = useCycleAt(address)?.facts.graded_parts;
  const { own, election, tokens, prefix } = reading;
  const rows: [string, ReactNode][] = [];
  if (own?.fitness) rows.push([parts?.fitness ?? "score", <EstimateText key="f" estimate={own.fitness} />]);
  if (own?.composite) rows.push([parts?.composite ?? "with cost and length", own.composite.point]);
  if (bench) {
    rows.push([
      "held-back examples",
      bench.failed_as !== null ? READING_STATE_INFO[bench.failed_as].sentence : <>{bench.level ? <EstimateText estimate={bench.level} /> : PLACEHOLDER} on {bench.scored} of {bench.rows}</>,
    ]);
  }
  rows.push(["chosen", !election.held ? "not decided yet" : election.selected ? (election.crown === "uncontested" ? "yes, unopposed" : "yes") : "no"]);
  if (tokens) rows.push(["measured with", `${tokens.input_text} in, ${tokens.output_text} out${reading.samples.cached ? `, ${reading.samples.cached} replayed` : ""}`]);
  if (prefix) rows.push(["prompt cache", <span key="p" title={PREFIX_STATE_TITLES[prefix.state]}>{prefix.badge}</span>]);
  return <dl className="facts">{rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
}
