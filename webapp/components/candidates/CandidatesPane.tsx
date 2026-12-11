import { memo, useEffect, useMemo, useState, type ReactNode } from "react";
import { CANDIDATES_EMPTY_WORDS, HEALTH_GRADE_INFO, type ServedDashboard } from "@/lib/api/types";
import { MASK_LENS_DEBOUNCE_MS } from "@/lib/cadence";
import { useCellTerms } from "@/lib/hooks/useConnector";
import { usePickedCandidate } from "@/lib/hooks/usePickedCandidate";
import { DendrogramStrip, usePairedTree } from "./DendrogramStrip";
import { plotSeries } from "./series";
import { CandidatesToolbar } from "./CandidatesToolbar";
import { FreedForest } from "./FreedForest";
import { useCandidatesModel, type CandidatesModel } from "./useCandidatesModel";
import { Empty, Loading, Pane, Plot, ReadState, Said } from "@/components/ui";
import { barValueLabel, plotAxis } from "@/lib/derivations";
import { fmtUnit } from "@/lib/format";
import { Criterion } from "@/components/criterion/Criterion";
import { ApplyScenarioPanel } from "@/components/candidates/ApplyScenarioPanel";
import { TopStrip } from "@/components/dashboard/layout/TopStrip";
import { ScoringInspector } from "@/components/dashboard/scoring/ScoringInspector";
import { lensOf, maskOf, type ScoringMask } from "@/lib/state/scoring-mask";
import { FitnessRankSummary } from "./FitnessRankSummary";
import { SampleSetControl } from "./SampleSetControl";
import { cx } from "@/lib/cx";
import { LINEAGE_WARMING, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/poll";
import { pickCandidate, setViewKeys, useKeys } from "@/lib/state/workspace";
import { costLane } from "@/components/dashboard/scoring/SpendPane";
import { TreePairing } from "./TreePairing";
import { stepsLane, useTimeLane } from "./TimeLane";

// How the origin reads as a start, where its round says so.
const OriginStart = memo(function OriginStart({ dash }: { dash: ServedDashboard }) {
  const said = dash.rounds.find((r) => r.round === 0)?.health.origin ?? null;
  if (said === null) return null;
  return (
    <div className="box-full">
      <Said tone={said.tone} label={said.label} value={said.value} sub={said.sub} detail={said.detail} />
    </div>
  );
});

// A critical round is the run's pinned line (`dash.said`); a degraded one is read under the timeline.
const DegradedRounds = memo(function DegradedRounds({ dash }: { dash: ServedDashboard }) {
  const { rounds } = dash;
  const degraded = useMemo(() => rounds.filter((r) => r.health.grade === "degraded"), [rounds]);
  if (degraded.length === 0) return null;
  return (
    <ul className="rounds-degraded box-full" aria-label="Degraded rounds">
      {degraded.map(({ round, health: { grade, reading } }) =>
        reading ? (
          <li key={round}>
            <Said tone={HEALTH_GRADE_INFO[grade].tone} label={reading.title} detail={reading.advice} />
          </li>
        ) : null,
      )}
    </ul>
  );
});

// The run's health, which needs only its dashboard: it stands round the bars, and without them.
function Health({ dash, children }: { dash: ServedDashboard | null; children: ReactNode }) {
  return (
    <>
      <TopStrip />
      {children}
      {dash && <OriginStart dash={dash} />}
      {dash && <DegradedRounds dash={dash} />}
    </>
  );
}

// The bars are the lineage tree's rows, so they wait on that read as well as the dashboard.
export function CandidatesPane() {
  const { dash, read } = useViewedDashboard();
  const { tree, treeRead } = useViewedLineage();
  if (dash && tree !== null) return <ReadCandidatesPane dash={dash} />;
  return (
    <Pane read={read} subject={CANDIDATES}>
      <Health dash={dash}>
        <ReadState
          read={treeRead}
          subject={CANDIDATES}
          idle={<Loading className="lineage-empty">Reading {CANDIDATES}…</Loading>}
          className="lineage-empty"
        >
          {() => <Loading className="lineage-empty">{LINEAGE_WARMING}</Loading>}
        </ReadState>
      </Health>
    </Pane>
  );
}

const CANDIDATES = "this run’s candidates";

function ReadCandidatesPane({ dash }: { dash: ServedDashboard }) {
  const m = useCandidatesModel(dash);
  const { views, maskOpen, drilled } = m;
  // The one x-axis, derived from the bars' own rows: a run drawn as a bar holds no round.
  const axis = useMemo(
    () => plotAxis(views.map((v) => ({ key: v.key, round: v.reading ? v.reading.arm.round : null, label: v.label }))),
    [views],
  );
  const lane = useTimeLane(views, axis);
  const tree = usePairedTree(views, axis);
  const series = useMemo(() => plotSeries(m.seriesCtx), [m.seriesCtx]);
  const keys = useKeys();
  // Docked, the cost lane reads on the bars' own axis: a bar's bill is its arm's, joined on `arm.key`.
  const cost = useMemo(
    () =>
      keys.costDocked && !m.areCycles
        ? [costLane(dash, axis, views.map((v) => ({ round: v.reading?.arm.round ?? null, arm: v.reading?.arm.key ?? null })), keys)]
        : [],
    [dash, axis, views, keys, m.areCycles],
  );
  const picked = usePickedCandidate();
  const pickedSlot = views.findIndex((v) => v.key === m.selectedKey);
  const standing = views.findIndex((v) => v.reading !== null && v.node.facts.stands);

  return (
    <Pane
      toolbar={<CandidatesToolbar model={m} />}
      detail={
        picked && {
          label: `Scoring · ${picked.label}`,
          onClose: () => pickCandidate(null),
          children: <ScoringInspector selected={picked} />,
        }
      }
    >
      <Health dash={dash}>
      {/* Freed, the tree leaves the bars a row of their own: they take the row's width. */}
      <div className={cx("fitness-body", (m.treeFreed || maskOpen) && "box-full", maskOpen && "mask-open")}>
        {m.pickedSet && <SampleSetControl rounds={m.history} coverage={m.coverage} overlap={m.overlap} unit={m.unit} />}
        <div className="fitness-chart-wrap">
          {/* Lanes with no reading to draw say so, never stand blank (I1). */}
          {views.every((v) => v.reading === null) && (
            <Empty className="lineage-empty">
              {CANDIDATES_EMPTY_WORDS[views.length === 0 ? "no_candidates" : "no_reading"]}
            </Empty>
          )}
          <Plot
            axis={axis}
            playhead={lane.placed[lane.k]?.x ?? null}
            hint="Hover, press or ← → a lane to read it here."
            lanes={[
              {
                key: "fitness",
                label: "Fitness",
                sub: "per candidate",
                series,
                axisLabels: true,
                // served: each arm's `samples.count` caption; a run's bar holds none.
                captions: views.map((v) => v.reading?.samples.count?.value ?? null),
                crown: standing < 0 ? null : standing,
                pulse: m.inFlightIndices,
                rule: m.divergenceBoundary,
                current: pickedSlot < 0 ? null : pickedSlot,
                onPick: (i) => m.onSelect(i === pickedSlot ? null : (views[i] ?? null)),
                said: (i) => {
                  const v = views[i];
                  return v ? `${v.label} — ${barValueLabel(m.metric, v)}` : "";
                },
                reading: (i) =>
                  [views[i]?.label, ...series.flatMap((sr) => (sr.values[i] == null ? [] : [`${sr.label} ${fmtUnit(sr.unit, sr.values[i])}`]))].join(" · "),
              },
              ...cost,
              {
                key: "lineage",
                label: "Lineage",
                sub: m.treeFreed ? "freed below" : "what each continues",
                control: <TreePairing freed={m.treeFreed} setFreed={m.setTreeFreed} candidates={m.candidates} />,
                height: tree.height,
                body: !drilled && !m.treeFreed && (
                  <DendrogramStrip
                    geo={tree}
                    views={views}
                    metric={m.metric}
                    pickedAddress={m.selectedKey}
                    onSelect={m.onSelect}
                    forkedFrom={m.forkedFrom}
                    onFreeHierarchy={m.onFreeHierarchy}
                  />
                ),
                current: null,
                said: () => "",
              },
              stepsLane(lane),
            ]}
          />
        </div>
        {maskOpen && !drilled && <LensCriterion model={m} />}
        {maskOpen && !drilled && (
          <ApplyScenarioPanel
            path={m.viewedPath}
            isLive={m.isLive}
            criterion={m.lensCriterion}
            fork={m.lensFork}
          />
        )}
      </div>
      </Health>
      {m.treeFreed && <FreedForest dash={dash} />}
    </Pane>
  );
}

// The panel's edit is a draft, committed to the address's lens once it rests. It re-seeds from the
// lens, else the served criterion; a pending edit rides a move within its campaign, as the key does.
function LensCriterion({ model: m }: { model: CandidatesModel }) {
  const cellTerms = useCellTerms();
  const keyed: ScoringMask = m.lens === null ? m.served.mask : maskOf(m.lens);
  const campaign = m.viewedPath?.[0]?.campaignId ?? null;
  const seed = { address: m.viewedAddress, campaign, lens: m.lens, mask: keyed, edited: false };
  const [draft, setDraft] = useState(seed);
  const own = lensOf(draft.mask, cellTerms, m.served);
  const moved = draft.address !== m.viewedAddress;
  if (moved && draft.edited && draft.campaign === campaign && m.lens === draft.lens) {
    setDraft({ ...draft, address: m.viewedAddress });
  } else if (moved || (m.lens !== draft.lens && m.lens !== own)) {
    setDraft(seed);
  } else if (m.lens !== draft.lens) {
    setDraft({ ...draft, lens: m.lens, edited: false });
  }

  useEffect(() => {
    if (!draft.edited) return;
    // Only an edit arms the commit: a moved served criterion never writes the draft.
    const t = setTimeout(() => {
      setViewKeys({ lens: own });
      setDraft((d) => ({ ...d, edited: false }));
    }, MASK_LENS_DEBOUNCE_MS);
    return () => clearTimeout(t);
  }, [draft, own]);

  return (
    <Criterion
      className="fitness-mask"
      startRung={1}
      mask={draft.mask}
      onMask={(mask) => setDraft((d) => ({ ...d, mask, edited: true }))}
      anchors={m.served.anchors}
      formula={m.lensCriterion}
      note="Read this branch under a criterion it was not scored on. Every cell the run recorded is re-graded and folded, as a run under it would — the elections are re-decided, never re-run."
      summary={<FitnessRankSummary views={m.views} shift={m.lensShift} criterion={m.lens !== null} />}
    />
  );
}
