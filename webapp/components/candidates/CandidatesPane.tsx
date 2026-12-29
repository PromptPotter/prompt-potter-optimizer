import { memo, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { CANDIDATES_EMPTY_WORDS, HEALTH_GRADE_INFO, type ServedDashboard } from "@/lib/api/types";
import { MASK_LENS_DEBOUNCE_MS } from "@/lib/cadence";
import { DendrogramStrip, usePairedTree } from "./DendrogramStrip";
import { overlapOf, plotSeries } from "./series";
import { CandidatesToolbar } from "./CandidatesToolbar";
import { FreedForest } from "./FreedForest";
import { useCandidateBars } from "./useCandidateBars";
import { Empty, Loading, Pane, Plot, ReadState, Said, SideDock } from "@/components/ui";
import { barLevel, candidatesAt, CROWN, cycleAt, electedColumns, overlapRung, primaryMetric, roundLabel, shownMetrics } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { plotAxis } from "@/lib/plot-axis";
import { LensEditor } from "@/components/criterion/Criterion";
import { ApplyScenarioPanel } from "@/components/candidates/ApplyScenarioPanel";
import { TopStrip } from "@/components/dashboard/layout/TopStrip";
import { usePickedDetail } from "@/components/dashboard/scoring/ScoringInspector";
import { lensOf } from "@/lib/state/scoring-mask";
import { useDevice, useViewState } from "@/lib/state/view-state";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import type { CandidateBar } from "@/lib/types";
import type { HierarchyCycle, LensFork, LensShift } from "@/lib/api/types";
import { failureOf } from "@/lib/hooks/useRead";
import { FitnessRankSummary } from "./FitnessRankSummary";
import { OverlapTriggers } from "./OverlapTriggers";
import { SampleSetControl } from "./SampleSetControl";
import { cx } from "@/lib/cx";
import { LINEAGE_WARMING, useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { navigate, NONE_VIEWED, pickCandidate, setViewKeys, useKeys, usePick, useViewed } from "@/lib/state/workspace";
import { costLane } from "./CostLane";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";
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
    <ul className="stack-3 box-full" aria-label="Degraded rounds">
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

// Where a fork's own evaluator parts the bars' one series, as its round says.
const RegradedRounds = memo(function RegradedRounds({ dash }: { dash: ServedDashboard }) {
  const parted = dash.rounds.filter((r) => r.regraded !== null);
  if (parted.length === 0) return null;
  return (
    <ul className="stack-3 box-full" aria-label="Rounds graded under another evaluator">
      {parted.map(({ round, regraded }) => (
        <li key={round}>
          <Said tone="warn" label="Two evaluators in one series" detail={regraded} />
        </li>
      ))}
    </ul>
  );
});

// The run's health, which needs only its dashboard: it stands round the bars, and without them.
function Health({ dash, children }: { dash: ServedDashboard | null; children: ReactNode }) {
  return (
    <>
      <TopStrip />
      {children}
      {dash && <RegradedRounds dash={dash} />}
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
    <Pane read={read} subject={CANDIDATES} unasked={NONE_VIEWED}>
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
  const { isLive } = useViewedDashboard();
  const viewed = useViewed();
  const address = viewed?.address ?? null;
  const keys = useKeys();
  const overlay = useViewedLineage();
  const bars = useCandidateBars(overlay.index);
  const { views, areCycles, viewedNode, overlap, picked } = bars;
  // The drawn campaign's own (`campaignOf`), as its lanes are: an inner run's panel is not its outer's.
  const maskOpen = useViewState(overlay.tree?.address ?? null, "maskOpen");
  const showCache = useDevice("showCache");
  const drilled = viewedNode?.entry_kind === "candidate";
  const displayMetric = dash.display_metric;
  const metrics = useMemo(() => shownMetrics(keys.metrics, displayMetric), [keys.metrics, displayMetric]);
  const facts = useViewedCycle()?.facts;
  const parts = facts?.graded_parts ?? null;
  const elected = useMemo(() => electedColumns(facts), [facts]);
  const metric = picked ? "fitness" : primaryMetric(metrics, elected);
  const { treeFreed } = keys;
  const { revealLane } = useCampaignForest();
  // The forks cut from each of the viewed cycle's candidates, by candidate address.
  const forkedFrom = useMemo<ReadonlyMap<string, HierarchyCycle>>(() => {
    const own = new Set(candidatesAt(overlay.index, address).map((c) => c.address));
    return new Map(
      overlay.index.cycles.flatMap((cycle): [string, HierarchyCycle][] => {
        const from = cycle.facts.deep?.from_candidate ?? null;
        return from && own.has(from) ? [[from, cycle]] : [];
      }),
    );
  }, [overlay.index, address]);
  const onSelect = useCallback((v: CandidateBar | null) => {
    // A cycle bar is no arm: there is nothing to inspect.
    pickCandidate(v?.reading ? v.key : null);
  }, []);
  const onFreeHierarchy = useCallback(
    (cycle: { address: string }) => {
      revealLane(cycle.address);
      navigate({ cycle: cycle.address });
    },
    [revealLane],
  );
  const pickedAddress = usePick();
  const selectedKey = views.some((v) => v.key === pickedAddress) ? pickedAddress : null;
  const { answered } = overlay;
  const lensed = answered ? cycleAt(overlay.index, address)?.facts.deep : null;
  // served: where a fork carrying the lens cuts; a drilled card's bars are runs, cut nowhere.
  const lensFork = drilled ? null : (lensed?.lens_fork ?? null);
  const divergenceBoundary = useMemo(() => {
    if (!lensFork?.parts) return null;
    const idx = views.findIndex(({ round }) => round !== null && round >= lensFork.round);
    return idx >= 0 ? idx : null;
  }, [lensFork, views]);
  // Each arm with a cell out, as its own line row says: arms racing abreast pulse together.
  const inFlight = useMemo(() => views.flatMap((v, i) => (v.reading && v.open_cells.length > 0 ? [i] : [])), [views]);
  const rung = overlapRung(keys, bars);
  const { compared } = dash;
  const shared = compared.positions.length;
  const overlapBasis = compared.left_out.length ? `${shared} of ${shared + compared.left_out.length}` : `${shared}`;
  const seriesCtx = useMemo(
    () => ({
      metrics,
      // `lens_value` is served under a lens alone.
      showMask: maskOpen && keys.lens !== null && answered,
      showCache,
      showOverlap: rung > 0,
      picked,
      views,
      overlapBasis,
      benchBasis: dash.bench_line_n,
      elected,
      parts,
    }),
    [metrics, maskOpen, keys.lens, answered, showCache, rung, picked, views, overlapBasis, dash.bench_line_n, elected, parts],
  );
  // The one x-axis, a slot a bar: the cycle's line, then the inner runs it holds, which hold no round,
  // so a round's band stays one.
  const axis = useMemo(
    () => plotAxis(views.map(({ key, round, reading, label }) => ({ key, band: round, arm: reading?.arm.key ?? null, label })), roundLabel),
    [views],
  );
  const lane = useTimeLane(axis);
  const tree = usePairedTree(views, axis);
  const pinMarks = usePinMarks();
  const series = useMemo(() => {
    const drawn = plotSeries(seriesCtx);
    const fitness = drawn[0];
    return [
      ...drawn,
      // Each pin a point in its Leader ink, on its bar's own fitness: a mark, never a second value.
      ...pinMarks.flatMap(({ address, ink }) => {
        const at = views.findIndex((v) => v.key === address);
        if (at < 0 || !fitness) return [];
        const own = <T,>(xs: readonly (T | null)[]) => xs.map((x, i) => (i === at ? x : null));
        return [
          {
            key: `pin:${address}`,
            label: `pinned ${views[at]?.label ?? address}`,
            ink,
            unit: fitness.unit,
            grain: "slot" as const,
            mark: "point" as const,
            values: own(fitness.values),
            points: own(fitness.points),
          },
        ];
      }),
    ];
  }, [seriesCtx, pinMarks, views]);
  // Docked, the cost lane reads on the bars' own axis.
  const cost = useMemo(() => (keys.costDocked && !areCycles ? [costLane(dash, axis, keys)] : []), [dash, axis, keys, areCycles]);
  const detail = usePickedDetail();
  const shellDraws = useContext(SideDock) !== undefined;
  const pickedSlot = views.findIndex((v) => v.key === selectedKey);
  const standing = views.findIndex((v) => v.reading !== null && v.node.facts.stands);
  // One pick for the bars and the tree under them, by the lane's one hit test.
  const pick = {
    current: pickedSlot < 0 ? null : pickedSlot,
    onPick: (i: number) => onSelect(i === pickedSlot ? null : (views[i] ?? null)),
    said: (i: number) => {
      const v = views[i];
      return v ? `${v.label} — ${(picked ? overlapOf(v) : barLevel(metric, v))?.point ?? PLACEHOLDER}` : "";
    },
  };

  return (
    <Pane
      toolbar={<CandidatesToolbar dash={dash} bars={bars} drilled={drilled} />}
      detail={shellDraws ? null : detail}
    >
      <Health dash={dash}>
      {/* Freed, the tree leaves the bars a row of their own: they take the row's width. */}
      <div className={cx("fitness-body", (treeFreed || maskOpen) && "box-full", maskOpen && "mask-open")}>
        {keys.samples != null && !areCycles && (
          <SampleSetControl rounds={bars.history} universe={bars.sampleUniverse} leftOut={compared.left_out} overlap={overlap} unit={dash.measured_unit} />
        )}
        {overlap != null && !areCycles && !picked && <OverlapTriggers overlap={overlap} />}
        {picked && compared.said && <Said {...compared.said} />}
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
                label: parts?.[metric] ?? PLACEHOLDER,
                sub: "per candidate",
                series,
                axisLabels: true,
                // served: each arm's `samples.count` caption; a run's bar holds none.
                captions: views.map((v) => (picked ? null : (v.reading?.samples.count?.value ?? null))),
                // The crown alone: a lift names its floor (I8), which the reading below the lanes does.
                badge: standing < 0 ? null : { slot: standing, text: CROWN },
                pulse: inFlight,
                rule: divergenceBoundary,
                ...pick,
                reading: (i) =>
                  [views[i]?.label, ...series.flatMap((sr) => (sr.points[i] == null ? [] : [`${sr.label} ${sr.points[i]}`]))].join(" · "),
              },
              ...cost,
              {
                key: "lineage",
                label: "Lineage",
                sub: treeFreed ? "freed below" : "what each continues",
                control: <TreePairing />,
                height: tree.height,
                ...(drilled || treeFreed
                  ? { current: null, said: () => "" }
                  : {
                      ...pick,
                      reading: (i: number) => {
                        const n = tree.nodes[i];
                        return n?.retiredBy ?? n?.verdict;
                      },
                      body: (
                        <DendrogramStrip
                          geo={tree}
                          pickedAddress={selectedKey}
                          forkedFrom={forkedFrom}
                          onFreeHierarchy={onFreeHierarchy}
                        />
                      ),
                    }),
              },
              stepsLane(lane),
            ]}
          />
        </div>
        {maskOpen && !drilled && (
          <LensCriterion
            address={address}
            campaign={viewed?.rootCampaign ?? null}
            lensCriterion={lensed?.lens_criterion ?? null}
            views={views.filter((v) => v.node !== null)}
            lensShift={viewedNode?.entry_kind === "cycle" ? (viewedNode.facts.deep?.lens_shift ?? null) : null}
            isLive={isLive}
            fork={lensFork}
          />
        )}
      </div>
      </Health>
      {treeFreed && <FreedForest dash={dash} />}
    </Pane>
  );
}

// The panel's edit is a draft, committed to the address's lens once it rests. It re-seeds from the
// lens, else the served criterion; a pending edit rides a move within its campaign, as the key does.
// What the lens moved and the fork it offers are the answer to the text on screen, or not drawn.
function LensCriterion({
  address,
  campaign,
  lensCriterion,
  views,
  lensShift,
  isLive,
  fork,
}: {
  address: string | null;
  campaign: string | null;
  lensCriterion: string | null;
  views: CandidateBar[];
  lensShift: LensShift | null;
  isLive: boolean;
  fork: LensFork | null;
}) {
  const served = useServedCriterion();
  const { lens } = useKeys();
  const { treeRead, answered } = useViewedLineage();
  const seed = { address, campaign, lens, text: lens ?? "", edited: false };
  const [draft, setDraft] = useState(seed);
  const own = lensOf(draft.text, served);
  const moved = draft.address !== address;
  if (moved && draft.edited && draft.campaign === campaign && lens === draft.lens) {
    setDraft({ ...draft, address });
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

  const failure = lens === null || draft.edited ? null : failureOf(treeRead);
  const answers = !draft.edited && (lens === null || answered);
  return (
    <>
      <LensEditor
        className="fitness-mask"
        lens={draft.text}
        onLens={(text) => setDraft((d) => ({ ...d, text, edited: true }))}
        own={served.formula ?? ""}
        parts={served}
        formula={lensCriterion}
        failure={failure}
        note="Read this branch under a criterion it was not scored on. Every cell the run recorded is re-graded and folded, as a run under it would — the elections are re-decided, never re-run."
        summary={
          answers ? (
            <FitnessRankSummary part={served.composite} views={views} shift={lensShift} laid={lens !== null} criterion={lensCriterion} />
          ) : failure === null ? (
            <Loading>Reading this criterion…</Loading>
          ) : null
        }
      />
      <ApplyScenarioPanel isLive={isLive} fork={answers ? fork : null} />
    </>
  );
}
