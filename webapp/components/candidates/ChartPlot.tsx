import { memo, useMemo, useRef, type CSSProperties } from "react";
import { Plot, type PlotLane } from "@/components/ui";
import type { Chart } from "@/lib/address";
import { ARM_BILL_UNKNOWN, CANDIDATES_EMPTY_WORDS, type ServedDashboard } from "@/lib/api/types";
import { isPoint } from "@/lib/address";
import { CROWN, cycleAt, roundLabel, stepsOf, stepStands } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";
import { usePoint } from "@/lib/hooks/usePoint";
import { useSteps } from "@/lib/hooks/useSteps";
import { plotAxis, type PlotAxis } from "@/lib/plot-axis";
import { useChart } from "@/lib/state/chart";
import { useViewedLineage } from "@/lib/state/lineage";
import { CHART_HEIGHT, setDevice, useDevice } from "@/lib/state/view-state";
import { navigate, press, useChosen, useViewed } from "@/lib/state/workspace";
import { DendrogramStrip, usePairedTree } from "./DendrogramStrip";
import { costSeries, scoreSeries, timeSeries } from "./series";
import type { Bars } from "./useCandidateBars";

// Its runs are bars of their own pages: none of their figures is this cycle's.
const RUNS_ELSEWHERE = "Press a run to open it.";
const NONE_PICKED_ANSWERED = "No candidate answered a picked question.";

// The rows a chart switched on, one lane each on one axis: a slot a candidate, in served order, or a slot a run of the
// candidate drilled into, which holds no round. One choice stands in every lane.
export const ChartPlot = memo(function ChartPlot({ dash, bars: { views, drilled } }: { dash: ServedDashboard; bars: Bars }) {
  const chart = useChart();
  const { index, answered } = useViewedLineage();
  const address = useViewed()?.address ?? null;
  const { arm, round } = usePoint();
  const followed = !isPoint(useChosen());
  const pins = usePinMarks();
  const steps = useSteps();
  const height = useDevice("chartHeight");
  const axis = useMemo(() => plotAxis(views.map(({ key, round: band, label }) => ({ key, band, label })), roundLabel), [views]);
  const descent = usePairedTree(views, axis);
  const series = useMemo(() => scoreSeries({ dash, views, chart, answered, pins }), [dash, views, chart, answered, pins]);

  const at = followed ? -1 : views.findIndex((v) => v.key === arm?.address);
  const best = views.findIndex((v) => v.key === dash.selected?.address);
  // served: where the formula asked decides a round otherwise than the run did, after the start.
  const fork = answered && chart.lens !== null && drilled === null ? cycleAt(index, address)?.facts.deep?.lens_fork : null;
  const parts = fork?.parts && fork.round > 0 ? views.findIndex((v) => v.round !== null && v.round >= fork.round) : -1;

  const pick = {
    current: at < 0 ? null : at,
    onPick: (i: number) => {
      const view = views[i];
      if (view?.reading) press({ kind: "candidate", of: view.key });
      else if (view?.node) navigate({ cycle: view.key });
    },
  };
  const scored = (i: number) => [views[i]?.label, ...series.flatMap((sr) => (sr.said[i] ? [`${sr.label} ${sr.said[i]}`] : []))].join(" · ");
  const timed = (i: number): string => {
    const band = axis.slots[i]?.band ?? null;
    return band === null ? "" : stepsOf(dash, band).map((st) => `${steps.nameOf(st.node)} ${stepStands(st)}`).join(" · ");
  };
  const lanes: Record<Chart["rows"][number], PlotLane> = {
    score: {
      key: "score",
      label: dash.level_label ?? "Score",
      named: false,
      series,
      share: 1,
      empty: drilled !== null ? RUNS_ELSEWHERE : chart.samples ? NONE_PICKED_ANSWERED : CANDIDATES_EMPTY_WORDS[views.length === 0 ? "no_candidates" : "no_reading"],
      // What a bar read fewer questions than it was asked, or than are picked.
      captions: views.map((v) => {
        const picked = chart.samples?.length;
        const read = v.reading && v.overlap?.n;
        if (picked !== undefined) return read && read < picked ? { text: `${read}/${picked}`, hint: `It answered ${read} of the ${picked} picked questions.` } : null;
        const count = v.reading?.samples.count;
        return count?.value ? { text: count.value, hint: count.detail } : null;
      }),
      badge: best < 0 ? null : { slot: best, text: CROWN, hint: "The best so far." },
      // Each candidate with a question out: those racing abreast pulse together.
      pulse: views.flatMap((v, i) => (v.reading && v.open_cells.length > 0 ? [i] : [])),
      rule: parts < 0 ? null : { slot: parts, label: "from here the run goes another way" },
      ...pick,
      said: scored,
      reading: scored,
    },
    spend: {
      ...spendLane(dash, axis, chart, drilled !== null),
      ...(drilled !== null && { onPick: pick.onPick }),
    },
    time: {
      key: "time",
      label: "Time",
      series: drilled !== null ? [] : timeSeries(dash, axis, steps),
      share: 0.4,
      empty: drilled !== null ? RUNS_ELSEWHERE : PLACEHOLDER,
      current: null,
      said: timed,
      reading: timed,
    },
    descent: {
      key: "descent",
      label: "Descent",
      named: false,
      ...(drilled !== null || chart.freed
        ? { current: null, said: () => "" }
        : {
            ...pick,
            height: descent.height,
            said: (i) => views[i]?.label ?? "",
            reading: (i) => descent.nodes[i]?.retiredBy ?? descent.nodes[i]?.verdict,
            body: <DendrogramStrip geo={descent} pickedAddress={views[at]?.key ?? null} />,
          }),
    },
  };
  const drawn = chart.rows.map((row, i) => ({ ...lanes[row], axisLabels: i === 0 }));
  return (
    <div style={height === null ? undefined : ({ "--chart-h": `${height}px` } as CSSProperties)}>
      <Plot axis={axis} shade={followed ? null : round} lanes={drawn} />
      <LowerEdge shares={drawn.flatMap((lane) => lane.share ?? [])} height={height} />
    </div>
  );
});

// Dragged, or stepped by ↑ ↓, the rows that hold series (`shares` of the height) grow to it, and that is kept.
function LowerEdge({ shares, height }: { shares: readonly number[]; height: number | null }) {
  const held = useRef({ y: 0, from: 0 });
  const [first] = shares;
  if (first === undefined) return null;
  const hold = (edge: HTMLElement, y: number) => {
    held.current = { y, from: edge.parentElement!.querySelector("[data-unit]")!.clientHeight / first };
  };
  const to = (y: number) => {
    const asked = held.current.from + (y - held.current.y) / shares.reduce((a, b) => a + b, 0);
    setDevice({ chartHeight: Math.round(Math.min(CHART_HEIGHT.max, Math.max(CHART_HEIGHT.min, asked))) });
  };
  return (
    // eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions -- a focusable separator is the ARIA window-splitter widget
    <div
      className="chart-edge"
      role="separator"
      aria-orientation="horizontal"
      aria-label="How tall the chart is"
      aria-valuenow={height ?? undefined}
      tabIndex={0}
      onPointerDown={(e) => {
        e.preventDefault();
        e.currentTarget.setPointerCapture(e.pointerId);
        hold(e.currentTarget, e.clientY);
      }}
      onPointerMove={(e) => e.currentTarget.hasPointerCapture(e.pointerId) && to(e.clientY)}
      onKeyDown={(e) => {
        const way = e.key === "ArrowUp" ? -1 : e.key === "ArrowDown" ? 1 : 0;
        if (way === 0) return;
        e.preventDefault();
        hold(e.currentTarget, 0);
        to(way * 24);
      }}
    />
  );
}

// The served bill at the chart's grain, every word of its reading the server's (`SpendByRound.readings`,
// `BilledSpend.reading`).
function spendLane(dash: ServedDashboard, axis: PlotAxis, { perCandidate }: Chart, ofRuns: boolean): PlotLane {
  const { rounds, readings, empty } = dash.spend_by_round;
  const said = (i: number): string => {
    const slot = axis.slots[i];
    if (slot?.band == null) return slot?.label ?? "";
    const { band } = slot;
    if (!perCandidate) return readings[rounds.indexOf(band)] ?? `round ${band} · no call filed`;
    const rest = dash.rounds.find((r) => r.round === band)?.remainder;
    const arm = dash.line.find((c) => c.address === slot.key);
    return [
      slot.label,
      ...(arm ? [arm.spend?.reading ?? ARM_BILL_UNKNOWN] : []),
      ...(rest ? [`${roundLabel(band)} for the whole round ${rest.reading}`] : []),
    ].join(" · ");
  };
  return {
    key: "spend",
    label: "Spend",
    series: ofRuns ? [] : costSeries(dash, axis, perCandidate),
    share: 0.4,
    empty: ofRuns ? RUNS_ELSEWHERE : (empty ?? PLACEHOLDER),
    current: null,
    said,
    reading: said,
  };
}
