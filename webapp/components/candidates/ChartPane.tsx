import { memo, useState } from "react";
import { Loading, Pane, ReadState, Said } from "@/components/ui";
import type { Chart } from "@/lib/address";
import { HEALTH_GRADE_INFO, type ServedDashboard } from "@/lib/api/types";
import { sameSampleSet } from "@/lib/derivations";
import { useChart } from "@/lib/state/chart";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { LINEAGE_WARMING, useViewedLineage } from "@/lib/state/lineage";
import { letGo, NONE_VIEWED } from "@/lib/state/workspace";
import { ChartMask, type MaskPanel } from "./ChartMask";
import { ChartMenu } from "./ChartMenu";
import { ChartPlot } from "./ChartPlot";
import { FreedForest } from "./FreedForest";
import { useCandidateBars } from "./useCandidateBars";

const CANDIDATES = "this run’s candidates";

// What a chart reads otherwise than the run does, in a few words its head always says.
const saidOf = ({ samples, lens, leaders }: Chart, { shared }: ServedDashboard): string =>
  [
    samples !== null && (sameSampleSet(samples, shared) ? `on the same ${shared.length} questions` : `on ${samples.length} picked questions`),
    lens !== null && "under another formula",
    leaders && "leaders alone",
  ]
    .filter(Boolean)
    .join(", ");

// One chart of the page, by the `ChartId` it stands in: its rows on one axis, a slot a candidate, read on the questions
// and under the formula its own settings name. Two charts share nothing.
export function ChartPane() {
  const { dash, read } = useViewedDashboard();
  const { tree, treeRead } = useViewedLineage();
  const chart = useChart();
  const bars = useCandidateBars();
  const [open, setOpen] = useState<MaskPanel>(null);
  return (
    <Pane
      read={read}
      subject={CANDIDATES}
      unasked={NONE_VIEWED}
      name={
        <>
          {dash?.level_label ?? "Score"} {dash && <span className="text-dim-sm">{saidOf(chart, dash)}</span>}
        </>
      }
      toolbar={
        bars.drilled && (
          <button type="button" className="quiet-btn" title="Back to this run’s candidates" onClick={letGo}>
            ‹ {bars.drilled} · its runs
          </button>
        )
      }
      menu={dash && <ChartMenu dash={dash} open={open} onOpen={setOpen} />}
    >
      {dash && tree ? (
        <div className="stack-10">
          {/* A candidate's own runs are bars of no question and no formula of this cycle. */}
          {bars.drilled === null && <ChartMask dash={dash} views={bars.views} open={open} onOpen={setOpen} />}
          <ChartPlot dash={dash} bars={bars} />
          {chart.freed && <FreedForest dash={dash} />}
        </div>
      ) : (
        <ReadState read={treeRead} subject={CANDIDATES} idle={<Loading>Reading {CANDIDATES}…</Loading>}>
          {() => <Loading>{LINEAGE_WARMING}</Loading>}
        </ReadState>
      )}
      {dash && <RoundNotes dash={dash} />}
    </Pane>
  );
}

// What its rounds warn of how far the bars can be read: a start under its constant-answer floor, where a fork's own
// evaluator parts the one series, and each degraded round. A critical one is the run's pinned line (`dash.said`).
const RoundNotes = memo(function RoundNotes({ dash }: { dash: ServedDashboard }) {
  const notes = dash.rounds.flatMap(({ round, regraded, health: { origin, grade, reading } }) => [
    ...(regraded === null ? [] : [<Said key={`${round}g`} tone="warn" label="Two evaluators in one series" detail={regraded} />]),
    ...(round > 0 || origin === null || origin.tone === "quiet" ? [] : [<Said {...origin} key="origin" />]),
    ...(grade !== "degraded" || reading === null
      ? []
      : [<Said key={`${round}d`} tone={HEALTH_GRADE_INFO[grade].tone} label={reading.title} detail={reading.advice} />]),
  ]);
  if (notes.length === 0) return null;
  return (
    <ul className="stack-3" aria-label="What the rounds say of these bars">
      {notes.map((note) => (
        <li key={note.key}>{note}</li>
      ))}
    </ul>
  );
});
