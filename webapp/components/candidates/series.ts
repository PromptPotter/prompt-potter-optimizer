import {
  CANDIDATE_SERIES_WORDS,
  type Candidate,
  type CandidateSeries,
  type BenchColumn,
  type GradedParts,
  type MeasurandUnit,
  type ServedDashboard,
  type Wording,
} from "@/lib/api/types";
import type { PlotSeries } from "@/components/ui";
import { barLevel, type BarLevel, type PlotAxis } from "@/lib/derivations";
import { fmtPlotted, PLACEHOLDER } from "@/lib/format";
import { seriesVar } from "@/lib/theme";
import type { CandidateBar } from "@/lib/types";

type SeriesKey = BenchColumn | CandidateSeries;

export interface SeriesCtx {
  metrics: ReadonlySet<BenchColumn>;
  showMask: boolean;
  showCache: boolean;
  showOverlap: boolean;
  // Samples are picked: only the overlap bars stand on them.
  picked: boolean;
  views: readonly CandidateBar[];
  overlapBasis: string;
  // served: `bench_line_n`, the rows the line's bench passes send.
  benchBasis: number | null;
  // `headline-stats.ts::electedColumns`: empty where no column holds the elected part.
  elected: ReadonlySet<BenchColumn>;
  // served: the part each metric reads, which names its bar.
  parts: GradedParts | null;
}

interface SeriesSpec {
  key: SeriesKey;
  metric?: BenchColumn;
  // served: `CANDIDATE_SERIES_WORDS`, a metric's bar named by its part instead.
  words?: Wording;
  // The count its legend carries beside its words: the cells an overlap bar was read on, the rows a bench pass sent.
  count?: (ctx: SeriesCtx) => number | string | null;
  // A `--token` name: the Plot inks with its `var()`, never a resolved colour.
  ink: (ctx: SeriesCtx) => string;
  grain: "slot" | "round";
  // A point is a diamond at its candidate's slot: a check on the bar, never a second bar.
  mark: PlotSeries["mark"];
  filled?: boolean;
  levelOf: (v: CandidateBar) => BarLevel | null;
  applies: (ctx: SeriesCtx) => boolean;
}

export function metricInkToken(m: BenchColumn, elected: ReadonlySet<BenchColumn>): string {
  return elected.has(m) ? "--series-elected" : "--series-reading";
}

const metricInk =
  (m: BenchColumn) =>
  (ctx: SeriesCtx): string =>
    metricInkToken(m, ctx.elected);

// A cycle bar carries no arm, so no pass of this cycle reads it.
const verifyOf = (v: CandidateBar) => (v.reading && v.verify?.level) ?? null;
const benchOf = (v: CandidateBar) => (v.reading && v.bench?.level) ?? null;
export const overlapOf = (v: CandidateBar) => (v.reading && v.overlap?.level) ?? null;

// Array order is draw order.
export const CANDIDATE_SERIES: readonly SeriesSpec[] = [
  {
    key: "fitness",
    metric: "fitness",
    ink: metricInk("fitness"),
    grain: "slot",
    mark: "bar",
    levelOf: (v) => barLevel("fitness", v),
    applies: (c) => c.metrics.has("fitness"),
  },
  {
    key: "composite",
    metric: "composite",
    ink: metricInk("composite"),
    grain: "slot",
    mark: "bar",
    levelOf: (v) => barLevel("composite", v),
    applies: (c) => c.metrics.has("composite"),
  },
  {
    key: "mask",
    words: CANDIDATE_SERIES_WORDS.mask,
    ink: () => "--series-counterfactual",
    grain: "slot",
    mark: "bar",
    levelOf: (v) => (v.reading ? v.node.facts.lens_value : null),
    applies: (c) => c.showMask,
  },
  {
    key: "overlap",
    words: CANDIDATE_SERIES_WORDS.overlap,
    count: (c) => c.overlapBasis,
    ink: () => "--color-overlap",
    grain: "slot",
    mark: "bar",
    levelOf: overlapOf,
    applies: (c) => c.showOverlap && c.views.some(overlapOf),
  },
  {
    key: "verify",
    words: CANDIDATE_SERIES_WORDS.verify,
    ink: () => "--color-accent",
    grain: "slot",
    mark: "point",
    filled: false,
    levelOf: verifyOf,
    applies: (c) => c.views.some(verifyOf),
  },
  {
    key: "bench",
    words: CANDIDATE_SERIES_WORDS.bench,
    count: (c) => c.benchBasis,
    ink: () => "--color-accent",
    grain: "slot",
    mark: "point",
    filled: true,
    levelOf: benchOf,
    applies: (c) => c.views.some(benchOf),
  },
  {
    key: "cached",
    words: CANDIDATE_SERIES_WORDS.cached,
    ink: () => "--color-cache",
    grain: "slot",
    mark: "line",
    levelOf: (v) => {
      const share = v.reading?.samples.cached_share;
      return share == null ? null : { value: share, point: fmtPlotted("rate", share) };
    },
    applies: (c) => c.showCache,
  },
];

export function activeSeries(ctx: SeriesCtx): SeriesSpec[] {
  return CANDIDATE_SERIES.filter((s) => (!ctx.picked || s.key === "overlap") && s.applies(ctx));
}

// What the Plot draws of the registry under `ctx`: each applying series' column in served order, its
// 95% band where one is served (the fitness bar's own interval, a check's), a short panel's bar hollow.
// `points` are its served readings: the one value axis is a share of 1 whatever unit a part is said in.
export function plotSeries(ctx: SeriesCtx): (PlotSeries<MeasurandUnit> & { points: (string | null)[] })[] {
  const { views } = ctx;
  const hollow = views.map((v) => !ctx.picked && v.reading?.partial_panel === true);
  return activeSeries(ctx).map((spec) => {
    // A null level draws blank, never 0: no reading is not a reading of nothing.
    const levels = views.map((v) => (v.withdrawn ? null : spec.levelOf(v)));
    const banded = spec.key === "fitness" || spec.mark === "point";
    const count = spec.count?.(ctx);
    return {
      key: spec.key,
      label: `${spec.words?.label ?? (spec.metric && ctx.parts?.[spec.metric]) ?? PLACEHOLDER}${count == null ? "" : ` · ${count}`}`,
      // A metric's bar is named by its toggle in the toolbar.
      named: spec.metric == null,
      hint: spec.words?.sentence,
      ink: `var(${spec.ink(ctx)})`,
      grain: spec.grain,
      unit: "score",
      mark: spec.mark,
      values: levels.map((l) => l?.value ?? null),
      points: levels.map((l) => l?.point ?? null),
      ...(banded && { lo: levels.map((l) => l?.ci_lo ?? null), hi: levels.map((l) => l?.ci_hi ?? null) }),
      filled: spec.filled,
      dashed: spec.mark === "line",
      hollow: spec.mark === "bar" ? hollow : undefined,
    };
  });
}

// Each served arm by its address, its own bill on it: a filed round's, and the live round's so far.
export function costBills(dash: ServedDashboard): Map<string, Candidate> {
  return new Map(dash.line.map((c) => [c.address, c]));
}

export const COST_REMAINDER_KEY = "cost-remainder";

// The cost rows, one per served kind in served order, its ink its place. Per round: the round's
// bill, a stacked band across its candidates. Per candidate: each arm's own bill as served (none
// filed is unknown, never $0; a served 0 is a measured zero), and beside them the round's remainder
// as its own outlined mark: the calls its arms share are the round's, split nowhere. A slot of no
// arm, or ahead of the viewed moment, holds no bill, so none is unknown there.
export function costSeries(dash: ServedDashboard, axis: PlotAxis, perCandidate: boolean): PlotSeries<MeasurandUnit>[] {
  const { rounds, series } = dash.spend_by_round;
  const kind = (k: number, label: string) => ({ key: `cost-${k}`, label, ink: seriesVar(k), unit: "usd" as const, mark: "stack" as const });
  if (!perCandidate) {
    return series.map((sr, k) => ({
      ...kind(k, sr.label),
      grain: "round",
      values: axis.rounds.map(({ round }) => sr.billed_usd[rounds.indexOf(round)] ?? null),
    }));
  }
  const bills = costBills(dash);
  const own = axis.slots.map(({ key }) => bills.get(key) ?? null);
  const rest = axis.rounds.map(({ round }) => dash.rounds.find((r) => r.round === round)?.remainder ?? null);
  return [
    ...series.map((sr, k) => ({
      ...kind(k, sr.label),
      grain: "slot" as const,
      values: own.map((bill) => bill?.spend?.billed_usd[k] ?? null),
      unknown: own.map((bill) => bill !== null && !bill.spend),
    })),
    {
      key: COST_REMAINDER_KEY,
      label: "beyond its arms",
      hint: "What a round billed beyond its arms' own: the calls they share, and every pass on no arm of it. It is the round's, never split among them.",
      ink: "var(--color-text-secondary)",
      unit: "usd",
      grain: "round",
      mark: "bar",
      outline: true,
      // The served bill's kinds, stacked into the one mark the round draws.
      values: rest.map((r) => (r ? r.billed_usd.reduce((a, b) => a + b, 0) : null)),
    },
  ];
}
