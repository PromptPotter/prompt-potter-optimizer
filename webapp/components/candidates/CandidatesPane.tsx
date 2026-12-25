import { memo, useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { CANDIDATES_EMPTY_WORDS, HEALTH_GRADE_INFO, type ServedDashboard } from "@/lib/api/types";
import { MASK_LENS_DEBOUNCE_MS } from "@/lib/cadence";
import { useCellBindings } from "@/lib/hooks/useConnector";
import { usePickedCandidate } from "@/lib/hooks/usePickedCandidate";
import { DendrogramStrip, usePairedTree } from "./DendrogramStrip";
import { plotSeries } from "./series";
import { CandidatesToolbar } from "./CandidatesToolbar";
import { FreedForest } from "./FreedForest";
import { useCandidateBars } from "./useCandidateBars";
import { Empty, Loading, Pane, Plot, ReadState, Said } from "@/components/ui";
import { barValueLabel, cycleAt, overlapRung, plotAxis, shownMetrics, type AxisSlot } from "@/lib/derivations";
import { fmtPlotted } from "@/lib/format";
import { Criterion } from "@/components/criterion/Criterion";
import { ApplyScenarioPanel } from "@/components/candidates/ApplyScenarioPanel";
import { TopStrip } from "@/components/dashboard/layout/TopStrip";
import { ScoringInspector } from "@/components/dashboard/scoring/ScoringInspector";
import { lensOf, maskOf, type ScoringMask, type ServedScoring } from "@/lib/state/scoring-mask";
import { useDevice, useViewState } from "@/lib/state/view-state";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { pathOfAddress, type CyclePath } from "@/lib/ids";
import type { CandidateBar } from "@/lib/types";
import type { LensShift } from "@/lib/api/types";
import { FitnessRankSummary } from "./FitnessRankSummary";
import { OverlapTriggers } from "./OverlapTriggers";
import { SampleSetControl } from "./SampleSetControl";
import { cx } from "@/lib/cx";
import { LINEAGE_WARMING, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/poll";
import { navigate, pickCandidate, setViewKeys, useKeys, usePick, useViewed } from "@/lib/state/workspace";
import { costLane } from "./CostLane";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";
import { TreePairing } from "./TreePairing";
import { stepsLane, useTimeLane } from "./TimeLane";
import { barRound } from "./lineage-tree";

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
const NONE_AHEAD: ServedDashboard["ahead"] = [];

// Where the slots ahead sit among the bars: after the line's arms, before the first bar holding no
// reading (an inner run). `spliced` lays them in, `gapped` holds an empty place for each, and a bar's
// index and its slot's convert both ways.
function slotLayout(views: readonly { reading: unknown }[], n: number) {
  const found = views.findIndex((v) => v.reading === null);
  const cut = found < 0 ? views.length : found;
  const spliced = <T,>(xs: readonly T[], mid: readonly T[]): T[] => [...xs.slice(0, cut), ...mid, ...xs.slice(cut)];
  return {
    spliced,
    gapped: <T,>(xs: readonly T[], gap: T): T[] => spliced(xs, Array.from({ length: n }, () => gap)),
    slotOf: (v: number) => (v < cut ? v : v + n),
    viewOf: (i: number) => (i < cut ? i : i < cut + n ? -1 : i - n),
  };
}

function ReadCandidatesPane({ dash }: { dash: ServedDashboard }) {
  const { isLive } = useViewedDashboard();
  const viewed = useViewed();
  const viewedPath = viewed?.path ?? null;
  const keys = useKeys();
  const overlay = useViewedLineage();
  const bars = useCandidateBars(overlay.index);
  const { views, areCycles, viewedNode, overlap } = bars;
  // The drawn campaign's own (`pathCampaign`), as its lanes are: an inner run's panel is not its outer's.
  const maskOpen = useViewState(overlay.tree?.address ?? null, "maskOpen");
  const showCache = useDevice("showCache");
  const drilled = viewedNode?.entry_kind === "candidate";
  const displayMetric = dash.display_metric;
  const metrics = useMemo(() => shownMetrics(keys.metrics, displayMetric), [keys.metrics, displayMetric]);
  const { metric, forkedFrom, revealLane, treeFreed, setTreeFreed, candidates } = useCampaignForest({
    path: viewedPath,
    displayMetric,
  });
  const onSelect = useCallback((v: CandidateBar | null) => {
    // A cycle bar is no arm: there is nothing to inspect. An arm is picked on the cycle that ran
    // it: a fork's bars lead with its parent's rounds below the cut.
    if (!v?.reading) pickCandidate(null);
    else pickCandidate({ round: v.reading.arm.round, arm: v.reading.arm.key }, pathOfAddress(v.key));
  }, []);
  const onFreeHierarchy = useCallback(
    (cycle: { address: string }) => {
      revealLane(cycle.address);
      navigate({ path: pathOfAddress(cycle.address) });
    },
    [revealLane],
  );
  const pickedAddress = usePick()?.address ?? null;
  const selectedKey = views.some((v) => v.key === pickedAddress) ? pickedAddress : null;
  const lensed = cycleAt(overlay.index, viewedPath)?.facts.deep;
  // served: where a fork carrying the lens cuts; a drilled card's bars are runs, cut nowhere.
  const lensFork = drilled ? null : (lensed?.lens_fork ?? null);
  const divergenceBoundary = useMemo(() => {
    if (!lensFork?.parts) return null;
    const idx = views.findIndex((v) => {
      const round = barRound(v);
      return round !== null && round >= lensFork.round;
    });
    return idx >= 0 ? idx : null;
  }, [lensFork, views]);
  // Each arm with a cell out, as its own line row says: arms racing abreast pulse together.
  const inFlight = useMemo(() => views.flatMap((v, i) => (v.reading && v.inFlight ? [i] : [])), [views]);
  const rung = overlapRung(keys, bars);
  const overlapBasis = keys.samples != null ? keys.samples.length : overlap == null ? null : overlap.positions.length;
  const seriesCtx = useMemo(
    () => ({
      metrics,
      // `lens_value` is served under a lens alone.
      showMask: maskOpen && keys.lens !== null,
      showCache,
      showOverlap: rung > 0,
      views,
      overlapBasis,
      benchBasis: dash.bench_line_n,
      displayMetric,
    }),
    [metrics, maskOpen, keys.lens, showCache, rung, views, overlapBasis, dash.bench_line_n, displayMetric],
  );
  // The one x-axis, the whole run's: the cycle's line, then a slot per candidate the viewed moment is
  // behind (`dash.ahead`, which holds no value), then the inner runs it holds, which hold no round, so
  // a round's band stays one. Only a cycle is behind a head.
  const ahead = viewedNode?.entry_kind === "cycle" ? dash.ahead : NONE_AHEAD;
  const lay = useMemo(() => slotLayout(views, ahead.length), [views, ahead.length]);
  const axis = useMemo(
    () =>
      plotAxis(
        lay.spliced<AxisSlot>(
          views.map((v) => ({ key: v.key, round: v.reading ? v.reading.arm.round : null, label: v.label, ahead: false })),
          ahead.map((a) => ({ key: a.address, round: a.arm.round, label: a.arm.label, ahead: true })),
        ),
      ),
    [lay, views, ahead],
  );
  const laneBars = useMemo(
    () =>
      lay.spliced(
        views.map((v) => ({ key: v.key, round: barRound(v), arm: v.reading?.arm.key ?? null })),
        ahead.map((a) => ({ key: a.address, round: a.arm.round, arm: a.arm.key })),
      ),
    [lay, views, ahead],
  );
  const lane = useTimeLane(laneBars, axis);
  // The paired tree is the bars' rows: each at its own slot's centre.
  const treeAxis = useMemo(() => ({ ...axis, centers: views.map((_, v) => axis.centers[lay.slotOf(v)]!) }), [axis, views, lay]);
  const tree = usePairedTree(views, treeAxis);
  const pinMarks = usePinMarks();
  const series = useMemo(() => {
    const drawn = plotSeries(seriesCtx);
    const fitness = drawn[0];
    return [
      ...drawn.map((sr) =>
        sr.grain === "round"
          ? sr
          : {
              ...sr,
              values: lay.gapped(sr.values, null),
              lo: sr.lo && lay.gapped(sr.lo, null),
              hi: sr.hi && lay.gapped(sr.hi, null),
              hollow: sr.hollow && lay.gapped(sr.hollow, false),
              unknown: sr.unknown && lay.gapped(sr.unknown, false),
            },
      ),
      // Each pin a point in its Leader ink, on its bar's own fitness: a mark, never a second value.
      ...pinMarks.flatMap(({ address, ink }) => {
        const at = views.findIndex((v) => v.key === address);
        if (at < 0 || !fitness) return [];
        return [
          {
            key: `pin:${address}`,
            label: `pinned ${views[at]?.label ?? address}`,
            ink,
            unit: fitness.unit,
            grain: "slot" as const,
            mark: "point" as const,
            values: lay.gapped(views.map((_, i) => (i === at ? (fitness.values[i] ?? null) : null)), null),
          },
        ];
      }),
    ];
  }, [seriesCtx, lay, pinMarks, views]);
  // Docked, the cost lane reads on the bars' own axis: a bar's bill is its arm's, joined on `arm.key`;
  // a slot ahead has no bill.
  const cost = useMemo(
    () =>
      keys.costDocked && !areCycles
        ? [
            costLane(
              dash,
              axis,
              lay.spliced(
                views.map((v) => ({ round: v.reading?.arm.round ?? null, arm: v.reading?.arm.key ?? null })),
                ahead.map((a) => ({ round: a.arm.round, arm: null })),
              ),
              keys,
            ),
          ]
        : [],
    [dash, axis, lay, views, ahead, keys, areCycles],
  );
  const picked = usePickedCandidate();
  const pickedSlot = lay.slotOf(views.findIndex((v) => v.key === selectedKey));
  const standing = lay.slotOf(views.findIndex((v) => v.reading !== null && v.node.facts.stands));
  const viewAt = (i: number) => views[lay.viewOf(i)];

  return (
    <Pane
      toolbar={<CandidatesToolbar dash={dash} bars={bars} drilled={drilled} />}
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
      <div className={cx("fitness-body", (treeFreed || maskOpen) && "box-full", maskOpen && "mask-open")}>
        {keys.samples != null && !areCycles && (
          <SampleSetControl rounds={bars.history} coverage={bars.coverage} overlap={overlap} unit={dash.measured_unit} />
        )}
        {overlap != null && !areCycles && <OverlapTriggers overlap={overlap} />}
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
                captions: lay.gapped(
                  views.map((v) => v.reading?.samples.count?.value ?? null),
                  null,
                ),
                crown: standing < 0 ? null : standing,
                pulse: inFlight.map(lay.slotOf),
                rule: divergenceBoundary === null ? null : lay.slotOf(divergenceBoundary),
                current: pickedSlot < 0 ? null : pickedSlot,
                onPick: (i) => onSelect(i === pickedSlot ? null : (viewAt(i) ?? null)),
                said: (i) => {
                  const v = viewAt(i);
                  return v ? `${v.label} — ${barValueLabel(metric, v)}` : "";
                },
                reading: (i) =>
                  [viewAt(i)?.label, ...series.flatMap((sr) => (sr.values[i] == null ? [] : [`${sr.label} ${fmtPlotted(sr.unit, sr.values[i])}`]))].join(" · "),
              },
              ...cost,
              {
                key: "lineage",
                label: "Lineage",
                sub: treeFreed ? "freed below" : "what each continues",
                control: <TreePairing freed={treeFreed} setFreed={setTreeFreed} candidates={candidates} />,
                height: tree.height,
                body: !drilled && !treeFreed && (
                  <DendrogramStrip
                    geo={tree}
                    views={views}
                    metric={metric}
                    pickedAddress={selectedKey}
                    onSelect={onSelect}
                    forkedFrom={forkedFrom}
                    onFreeHierarchy={onFreeHierarchy}
                  />
                ),
                current: null,
                said: () => "",
              },
              stepsLane(lane),
            ]}
          />
        </div>
        {maskOpen && !drilled && (
          <LensCriterion
            viewedPath={viewedPath}
            viewedAddress={viewed?.address ?? null}
            lensCriterion={lensed?.lens_criterion ?? null}
            views={views}
            lensShift={viewedNode?.entry_kind === "cycle" ? (viewedNode.facts.deep?.lens_shift ?? null) : null}
          />
        )}
        {maskOpen && !drilled && (
          <ApplyScenarioPanel path={viewedPath} isLive={isLive} fork={lensFork} />
        )}
      </div>
      </Health>
      {treeFreed && <FreedForest dash={dash} />}
    </Pane>
  );
}

// The panel's edit is a draft, committed to the address's lens once it rests. It re-seeds from the
// lens, else the served criterion; a pending edit rides a move within its campaign, as the key does.
function LensCriterion({
  viewedPath,
  viewedAddress,
  lensCriterion,
  views,
  lensShift,
}: {
  viewedPath: CyclePath | null;
  viewedAddress: string | null;
  lensCriterion: string | null;
  views: CandidateBar[];
  lensShift: LensShift | null;
}) {
  const cellBindings = useCellBindings();
  const served: ServedScoring & { anchors: Readonly<Record<string, number>> | null } = useServedCriterion();
  const { lens } = useKeys();
  const keyed: ScoringMask = lens === null ? served.mask : maskOf(lens);
  const campaign = viewedPath?.[0]?.campaignId ?? null;
  const seed = { address: viewedAddress, campaign, lens, mask: keyed, edited: false };
  const [draft, setDraft] = useState(seed);
  const own = lensOf(draft.mask, cellBindings, served);
  const moved = draft.address !== viewedAddress;
  if (moved && draft.edited && draft.campaign === campaign && lens === draft.lens) {
    setDraft({ ...draft, address: viewedAddress });
  } else if (moved || (lens !== draft.lens && lens !== own)) {
    setDraft(seed);
  } else if (lens !== draft.lens) {
    setDraft({ ...draft, lens, edited: false });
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
      anchors={served.anchors}
      formula={lensCriterion}
      note="Read this branch under a criterion it was not scored on. Every cell the run recorded is re-graded and folded, as a run under it would — the elections are re-decided, never re-run."
      summary={<FitnessRankSummary views={views} shift={lensShift} criterion={lens !== null} />}
    />
  );
}
