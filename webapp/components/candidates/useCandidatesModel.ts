import { useCallback, useMemo, useState } from "react";
import { activeSeries, type SeriesCtx } from "./series";
import { type PlotGeometry, geomEqual } from "./FitnessChart";
import { useCandidateBars } from "./useCandidateBars";
import { useViewedDashboard } from "@/lib/state/poll";
import { candidateSubject, withMask } from "@/lib/api/reads";
import { useCompareSelection } from "@/lib/state/compare-selection";
import { lensOf, type ScoringMask } from "@/lib/state/scoring-mask";
import { setViewState, useDevice, useViewState } from "@/lib/state/view-state";
import { useCellTerms } from "@/lib/hooks/useConnector";
import type { HierarchyCycle, ServedDashboard, DisplayMetric } from "@/lib/api/types";
import { cycleAt, shownMetrics, toggledMetrics } from "@/lib/derivations";
import { pickedAddressOf } from "@/lib/address";
import { encodeCyclePath, pathOfAddress } from "@/lib/ids";
import { navigate, pickCandidate, setViewKeys, useKeys, usePick, useViewed } from "@/lib/state/workspace";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { useViewedLineage } from "@/lib/state/lineage";
import type { CandidateBar } from "@/lib/types";
import { barRound } from "./lineage-tree";

export type CandidatesModel = ReturnType<typeof useCandidatesModel>;

export function useCandidatesModel(dash: ServedDashboard) {
  const { isLive } = useViewedDashboard();
  const unit = dash.measured_unit;
  const viewed = useViewed();
  const pick = usePick();
  const keys = useKeys();
  const lens = keys.lens;
  const campaignId = viewed?.root.campaignId ?? null;
  const cycleId = viewed?.root.cycleId ?? null;
  const viewedPath = viewed?.path ?? null;
  const sampleSet = keys.samples;
  const comparing = useCompareSelection();

  const showCache = useDevice("showCache");
  const displayMetric = dash.display_metric;
  const keyedMetrics = keys.metrics;
  const metrics = useMemo(() => shownMetrics(keyedMetrics, displayMetric), [keyedMetrics, displayMetric]);
  const overlay = useViewedLineage();
  const { readUnder } = overlay;
  const { history, overlap, coverage, sampleUniverse, viewedNode, areCycles, views } =
    useCandidateBars(overlay.index);

  const maskOpen = useViewState(campaignId, "maskOpen");
  const served = useServedCriterion();
  const cellTerms = useCellTerms();
  // Both editors, the Lens menu and the criterion panel, write the one key.
  const setLens = (mask: ScoringMask) => setViewKeys({ lens: lensOf(mask, cellTerms, served) });

  const compareKey =
    pick && viewed
      ? withMask(candidateSubject(pickedAddressOf(encodeCyclePath(viewed.path), pick)), {
          lens, samples: sampleSet?.length ? sampleSet.join(",") : null,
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
    [],
  );

  const onFreeHierarchy = useCallback(
    (cycle: HierarchyCycle) => {
      revealLane(cycle.address);
      navigate({ path: pathOfAddress(cycle.address) });
    },
    [revealLane],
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

  // Off the served reading, not the views, which null `overlap` for everyone off the set.
  const hasOverlap = overlap != null && !areCycles;

  const pickedSet = sampleSet != null && !areCycles;
  const rung = pickedSet ? 2 : !keys.overlapHidden && hasOverlap ? 1 : 0;
  const overlapBasis = sampleSet != null ? sampleSet.length : overlap == null ? null : overlap.positions.length;
  const overlapDisabled = areCycles || (!hasOverlap && sampleUniverse.length === 0);
  const stepOverlap = () => {
    if (rung === 2) setViewKeys({ samples: null, overlapHidden: true });
    else if (rung === 1 || !hasOverlap) {
      setViewKeys({ samples: overlap?.positions ?? sampleUniverse, overlapHidden: false });
    } else setViewKeys({ overlapHidden: false });
  };

  const seriesCtx = useMemo<SeriesCtx>(
    () => ({
      metrics,
      // `lens_value` is served under a lens alone.
      showMask: maskOpen && lens !== null,
      showCache,
      showOverlap: rung > 0,
      views,
      overlapBasis,
      benchBasis: dash.bench_line_n,
      displayMetric,
    }),
    [metrics, maskOpen, lens, showCache, rung, views, overlapBasis, dash.bench_line_n, displayMetric],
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
    toggleMetric: (m: DisplayMetric) => setViewKeys({ metrics: toggledMetrics(m, metrics, displayMetric) }),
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
    viewedAddress: viewed?.address ?? null,
    maskOpen,
    setMaskOpen: (open: boolean) => setViewState(campaignId, { maskOpen: open }),
    served,
    lens,
    setLens,
    lensCriterion,
    lensShift: viewedNode?.entry_kind === "cycle" ? (viewedNode.facts.deep?.lens_shift ?? null) : null,
    readUnder,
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
