import type { CSSProperties } from "react";
import { CANDIDATES_EMPTY_WORDS, type ServedDashboard } from "@/lib/api/types";
import { FitnessChart } from "./FitnessChart";
import { DendrogramStrip } from "./DendrogramStrip";
import { CandidatesToolbar } from "./CandidatesToolbar";
import { useCandidatesModel, type CandidatesModel } from "./useCandidatesModel";
import { CardFrame, Empty, HoverCard, Lanes, Loading, ReadState } from "@/components/ui";
import { Criterion } from "@/components/criterion/Criterion";
import { ApplyScenarioPanel } from "@/components/candidates/ApplyScenarioPanel";
import { setScoringMask } from "@/lib/state/scoring-mask";
import { FitnessRankSummary } from "./FitnessRankSummary";
import { SampleSetControl } from "./SampleSetControl";
import { cx } from "@/lib/cx";
import { useViewedLineage } from "@/lib/state/lineage";
import { DASHBOARD_PENDING, useViewedDashboard } from "@/lib/state/poll";
import { TreePairing } from "./TreePairing";
import { TimeLane, useTimeLane } from "./TimeLane";

function FitnessLegend({ model: m }: { model: CandidatesModel }) {
  const { legend, seriesCtx } = m;
  if (legend.length === 0) return null;
  return (
    <div className="fitness-legend">
      {legend.map((s) => {
        const hint = s.words?.hint;
        const count = s.count?.(seriesCtx);
        const item = (
          <>
            <span
              className={cx(
                "swatch",
                s.kind === "line" && "line",
                s.kind === "mark" && "mark",
                s.mark?.filled && "filled",
              )}
              style={{ "--ink": `var(${s.ink(seriesCtx)})` } as CSSProperties}
            />
            {s.words?.legend}
            {count == null ? "" : ` · ${count}`}
          </>
        );
        return hint ? (
          <HoverCard key={s.key} content={hint} focusable>
            {item}
          </HoverCard>
        ) : (
          <span key={s.key}>{item}</span>
        );
      })}
    </div>
  );
}

// The bars are the lineage tree's rows, so the card waits on that read as well as the dashboard.
export function CandidatesCard() {
  const { dash } = useViewedDashboard();
  const { tree, treeRead } = useViewedLineage();
  if (dash && tree !== null) return <ReadCandidatesCard dash={dash} />;
  return (
    <CardFrame className="cand-card" title={<span className="cand-title">Candidates</span>}>
      {dash ? (
        <ReadState
          read={treeRead}
          subject={CANDIDATES}
          idle={<Loading className="lineage-empty">Reading {CANDIDATES}…</Loading>}
          className="lineage-empty"
        >
          {() => null}
        </ReadState>
      ) : (
        <Loading className="lineage-empty">{DASHBOARD_PENDING}</Loading>
      )}
    </CardFrame>
  );
}

const CANDIDATES = "this run’s candidates";

function ReadCandidatesCard({ dash }: { dash: ServedDashboard }) {
  const m = useCandidatesModel(dash);
  const { views, maskOpen, drilled } = m;
  const lane = useTimeLane(views, m.plot);

  return (
    <CardFrame
      className={cx(
        "cand-card",
        maskOpen && "mask-open",
      )}
      // Freed, the tree leaves the card a row of its own: it takes the row's width.
      span={m.treeFreed ? "full" : "column"}
      title={<CandidatesToolbar model={m} />}
    >
      <div className="fitness-body">
        {m.pickedSet && <SampleSetControl rounds={m.history} coverage={m.coverage} overlap={m.overlap} unit={m.unit} />}
        <div className="fitness-chart-wrap">
          {/* A canvas with no reading to draw says so, never paints blank (I1). */}
          {views.every((v) => v.reading === null) && (
            <Empty className="lineage-empty">
              {CANDIDATES_EMPTY_WORDS[views.length === 0 ? "no_candidates" : "no_reading"]}
            </Empty>
          )}
          {/* One x-axis: the canvas's bar centers place the tree's nodes and the steps alike. */}
          <Lanes
            plot={m.plot}
            playhead={lane.placed[lane.k]?.x ?? null}
            lanes={[
              {
                key: "fitness",
                label: "Fitness",
                sub: "per candidate",
                control: <FitnessLegend model={m} />,
                bleed: true,
                body: (
                  <FitnessChart
                    ctx={m.seriesCtx}
                    divergenceBoundary={m.divergenceBoundary}
                    inFlightIndices={m.inFlightIndices}
                    selectedKey={m.selectedKey}
                    onSelect={m.onSelect}
                    onGeometry={m.onGeometry}
                  />
                ),
              },
              {
                key: "lineage",
                label: "Lineage",
                sub: m.treeFreed ? "freed below" : "what each continues",
                control: <TreePairing freed={m.treeFreed} setFreed={m.setTreeFreed} candidates={m.candidates} />,
                body: !drilled && !m.treeFreed && (
                  <DendrogramStrip
                    views={views}
                    plot={m.plot}
                    metric={m.metric}
                    pickedAddress={m.selectedKey}
                    onSelect={m.onSelect}
                    forkedFrom={m.forkedFrom}
                    onFreeHierarchy={m.onFreeHierarchy}
                  />
                ),
              },
              { key: "timeline", label: "Timeline", sub: "every step", body: <TimeLane lane={lane} /> },
            ]}
          />
        </div>
        {maskOpen && !drilled && (
          <Criterion
            className="fitness-mask"
            startRung={1}
            mask={m.mask}
            onMask={(next) => setScoringMask({ mask: next })}
            anchors={m.anchors}
            formula={m.lensCriterion}
            note="Read this branch under a criterion it was not scored on. Every cell the run recorded is re-graded and folded, as a run under it would — the elections are re-decided, never re-run."
            summary={
              <FitnessRankSummary
                views={views}
                shift={m.lensShift}
                criterion={m.criterionActive}
              />
            }
          />
        )}
        {maskOpen && !drilled && (
          <ApplyScenarioPanel
            path={m.viewedPath}
            isLive={m.isLive}
            criterion={m.lensCriterion}
            fork={m.lensFork}
          />
        )}
      </div>
    </CardFrame>
  );
}
