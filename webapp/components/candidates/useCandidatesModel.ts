import { useCallback, useMemo, useState } from "react";
import { activeSeries, type SeriesCtx } from "./series";
import { type PlotGeometry, geomEqual } from "./FitnessChart";
import {
  setCandidatesState,
  showOverlapOf,
  toggleMetric,
  useCandidatesState,
  useMetrics,
} from "@/lib/state/candidates";
import { useCandidateBars } from "./useCandidateBars";
import { useViewedDashboard } from "@/lib/state/poll";
import { candidateSubject, withMask } from "@/lib/api/reads";
import { useCompareSelection } from "@/lib/state/compare-selection";
import { useSelection } from "@/lib/state/selection";
import { lensOf, useMaskState } from "@/lib/state/scoring-mask";
import { useCellTerms } from "@/lib/hooks/useConnector";
import type { HierarchyCycle, ServedDashboard, DisplayMetric } from "@/lib/api/types";
import { cycleAt } from "@/lib/derivations";
import { pickedAddressOf } from "@/lib/address";
import { encodeCyclePath, pathOfAddress } from "@/lib/ids";
import { useWorkspace } from "@/lib/state/workspace";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { useViewedLineage } from "@/lib/state/lineage";
import type { CandidateBar } from "@/lib/types";
import { barRound } from "./lineage-tree";

export type CandidatesModel = ReturnType<typeof useCandidatesModel>;

export function useCandidatesModel(dash: ServedDashboard) {
  const { isLive } = useViewedDashboard();
  const unit = dash.measured_unit;
  const { viewed, pick, pickCandidate, navigate, setViewKeys } = useWorkspace();
  const campaignId = viewed?.root.campaignId ?? null;
  const cycleId = viewed?.root.cycleId ?? null;
  const viewedPath = viewed?.path ?? null;
  const { sampleSet } = useSelection();
  const comparing = useCompareSelection();

  const { showOverlap: overlapPicked, showCache } = useCandidatesState();
  const displayMetric = dash.display_metric;
  const metrics = useMetrics(cycleId, displayMetric);
  const overlay = useViewedLineage();
  const { lens, setLens, maskActive, readUnder, scoringMaskActive } = overlay;
  const { history, overlap, coverage, sampleUniverse, viewedNode, areCycles, views } =
    useCandidateBars(overlay.index);

  const { open: maskOpen, mask } = useMaskState();
  const served = useServedCriterion();
  const cellTerms = useCellTerms();
  const activeLens = maskOpen ? lensOf(mask, cellTerms) : null;

  const compareKey =
    pick && viewed
      ? withMask(candidateSubject(pickedAddressOf(encodeCyclePath(viewed.path), pick)), {
          lens: activeLens, samples: sampleSet?.length ? sampleSet.join(",") : null,
        })
      : null;

  const { metric, forkedFrom, revealLane, treeFreed, setTreeFreed, candidates } =
    useCampaignForest({
    campaignId,
    cycleId,
    path: viewedPath,
    displayMetric,
  });

  const [plot, setPlot] = useState<PlotGeometry | null>(null);
  const onGeometry = useCallback((g: PlotGeometry) => {
    setPlot((prev) => (geomEqual(prev, g) ? prev : g));
  }, []);

  const onSelect = useCallback(
    (v: CandidateBar | null) => {
      // A cycle bar is no arm: there is nothing to inspect. An arm is picked on the cycle that ran
      // it: a fork's bars lead with its parent's rounds below the cut.
      if (!v?.reading) pickCandidate(null);
      else pickCandidate({ round: barRound(v), arm: v.reading.arm.key }, pathOfAddress(v.key));
    },
    [pickCandidate],
  );

  const onFreeHierarchy = useCallback(
    (cycle: HierarchyCycle) => {
      revealLane(cycle.address);
      navigate({ path: pathOfAddress(cycle.address) });
    },
    [revealLane, navigate],
  );

  const pickedAddress = pick?.address ?? null;
  const selectedKey = useMemo(
    () => (views.some((v) => v.key === pickedAddress) ? pickedAddress : null),
    [views, pickedAddress],
  );
  const drilled = viewedNode?.entry_kind === "candidate";

  const lensed = cycleAt(overlay.index, viewedPath)?.facts.deep;
  const lensCriterion = lensed?.lens_criterion ?? null;
  // served: where a fork carrying the lens cuts; a drilled card's bars are runs, cut nowhere.
  const lensFork = drilled ? null : (lensed?.lens_fork ?? null);

  const divergenceBoundary = useMemo(() => {
    if (!lensFork?.parts) return null;
    const idx = views.findIndex((v) => barRound(v) >= lensFork.round);
    return idx >= 0 ? idx : null;
  }, [lensFork, views]);

  // Each arm with a cell out, as its own line row says: arms racing abreast pulse together.
  const inFlightIndices = useMemo(
    () => views.flatMap((v, i) => (v.reading && v.inFlight ? [i] : [])),
    [views],
  );

  const lensActive = lens !== "" && !scoringMaskActive;

  // Off the served reading, not the views, which null `overlap` for everyone off the set.
  const hasOverlap = overlap != null && !areCycles;

  const showOverlap = showOverlapOf(overlapPicked, cycleId, overlap != null);
  const setShowOverlap = (on: boolean) =>
    cycleId !== null && setCandidatesState({ showOverlap: { cycleId, value: on } });

  const pickedSet = sampleSet != null && !areCycles;
  const rung = pickedSet ? 2 : showOverlap && hasOverlap ? 1 : 0;
  const overlapBasis = sampleSet != null ? sampleSet.length : overlap == null ? null : overlap.positions.length;
  const overlapDisabled = areCycles || (!hasOverlap && sampleUniverse.length === 0);
  const stepOverlap = () => {
    if (rung === 2) {
      setViewKeys({ samples: null });
      setShowOverlap(false);
    } else if (rung === 1 || !hasOverlap) {
      setViewKeys({ samples: overlap?.positions ?? sampleUniverse });
      setShowOverlap(true);
    } else {
      setShowOverlap(true);
    }
  };

  const seriesCtx = useMemo<SeriesCtx>(
    () => ({
      metrics,
      showMask: maskOpen,
      showCache,
      showOverlap: rung > 0,
      views,
      overlapBasis,
      benchBasis: dash.bench_line_n,
      displayMetric,
    }),
    [metrics, maskOpen, showCache, rung, views, overlapBasis, dash.bench_line_n, displayMetric],
  );
  const legend = useMemo(
    () => activeSeries(seriesCtx).filter((s) => s.metric == null),
    [seriesCtx],
  );

  const compareOn = !!compareKey && comparing.hasSubject(compareKey);
  const toggleCompare = () => {
    if (!compareKey) return;
    if (comparing.hasSubject(compareKey)) comparing.remove(compareKey);
    else comparing.addSubject(compareKey);
  };

  return {
    isLive,
    unit,
    viewedPath,
    drilled,
    viewedLabel: viewedNode?.label ?? "runs",
    navigate,
    pickCandidate,
    history,
    coverage,
    displayMetric,
    views,
    areCycles,
    metrics,
    toggleMetric: (m: DisplayMetric) => toggleMetric(m, cycleId, metrics),
    showCache,
    // served: the line's replayed arms, worded beside its CANDIDATES figure.
    replayed: dash.line_replayed,
    treeFreed,
    setTreeFreed,
    candidates,
    metric,
    forkedFrom,
    plot,
    onGeometry,
    onSelect,
    onFreeHierarchy,
    selectedKey,
    maskOpen,
    mask,
    anchors: served.anchors,
    criterionActive: activeLens != null,
    lens,
    setLens,
    lensActive,
    lensCriterion,
    lensShift: viewedNode?.entry_kind === "cycle" ? (viewedNode.facts.deep?.lens_shift ?? null) : null,
    maskActive,
    readUnder,
    scoringMaskActive,
    lensFork,
    divergenceBoundary,
    inFlightIndices,
    overlap,
    hasOverlap,
    pickedSet,
    rung,
    overlapDisabled,
    stepOverlap,
    seriesCtx,
    legend,
    hasCompareKey: compareKey != null,
    compareOn,
    compareDisabled: !compareKey || !campaignId,
    toggleCompare,
  };
}
