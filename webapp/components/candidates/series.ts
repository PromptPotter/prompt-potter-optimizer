import {
  CANDIDATE_SERIES_WORDS,
  BENCH_COLUMN_INFO,
  type CandidateSeries,
  type CandidateSeriesWords,
  type BenchColumn,
  type GradedParts,
  type MeasurandUnit,
  type ServedDashboard,
  type VerificationMark,
} from "@/lib/api/types";
import type { PlotSeries } from "@/components/ui";
import { barLevel, type PlotAxis } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { seriesVar } from "@/lib/theme";
import type { CandidateBar } from "@/lib/types";

type SeriesKey = BenchColumn | CandidateSeries;

export interface SeriesCtx {
  metrics: ReadonlySet<BenchColumn>;
  showMask: boolean;
  showCache: boolean;
  showOverlap: boolean;
  views: readonly CandidateBar[];
  overlapBasis: number | null;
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
  words?: CandidateSeriesWords;
  // The count its legend carries beside its words: the cells an overlap bar was read on, the rows a bench pass sent.
  count?: (ctx: SeriesCtx) => number | null;
  // A `--token` name: the Plot inks with its `var()`, never a resolved colour.
  ink: (ctx: SeriesCtx) => string;
  grain: "slot" | "round";
  // The value axis it is read on: every level here is a share of 1, on the fitness axis.
  unit: MeasurandUnit;
  // A point is a diamond at its candidate's slot: a check on the bar, never a second bar.
  mark: PlotSeries["mark"];
  check?: { of: (v: CandidateBar) => VerificationMark | null; filled: boolean };
  valueOf: (v: CandidateBar) => number | null;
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
const verifyOf = (v: CandidateBar) => (v.reading ? v.verify : null);
const benchOf = (v: CandidateBar) => (v.reading ? v.bench : null);

const markLevel = (m: VerificationMark | null): number | null => m?.level?.value ?? null;

// Array order is draw order.
export const CANDIDATE_SERIES: readonly SeriesSpec[] = [
  {
    key: "fitness",
    metric: "fitness",
    ink: metricInk("fitness"),
    grain: "slot",
    unit: BENCH_COLUMN_INFO.fitness.unit,
    mark: "bar",
    valueOf: (v) => barLevel("fitness", v),
    applies: (c) => c.metrics.has("fitness"),
  },
  {
    key: "composite",
    metric: "composite",
    ink: metricInk("composite"),
    grain: "slot",
    unit: BENCH_COLUMN_INFO.composite.unit,
    mark: "bar",
    valueOf: (v) => barLevel("composite", v),
    applies: (c) => c.metrics.has("composite"),
  },
  {
    key: "mask",
    words: CANDIDATE_SERIES_WORDS.mask,
    ink: () => "--series-counterfactual",
    grain: "slot",
    unit: "score",
    mark: "bar",
    valueOf: (v) => (v.reading ? v.node.facts.lens_value : null),
    applies: (c) => c.showMask,
  },
  {
    key: "overlap",
    words: CANDIDATE_SERIES_WORDS.overlap,
    count: (c) => c.overlapBasis,
    ink: () => "--color-overlap",
    grain: "slot",
    unit: "score",
    mark: "bar",
    valueOf: (v) => (v.reading ? (v.overlap?.rate ?? null) : null),
    applies: (c) =>
      c.showOverlap && c.views.some((v) => v.reading !== null && v.overlap?.rate != null),
  },
  {
    key: "verify",
    words: CANDIDATE_SERIES_WORDS.verify,
    ink: () => "--color-accent",
    grain: "slot",
    unit: "score",
    mark: "point",
    check: { of: verifyOf, filled: false },
    valueOf: (v) => markLevel(verifyOf(v)),
    applies: (c) => c.views.some((v) => markLevel(verifyOf(v)) != null),
  },
  {
    key: "bench",
    words: CANDIDATE_SERIES_WORDS.bench,
    count: (c) => c.benchBasis,
    ink: () => "--color-accent",
    grain: "slot",
    unit: "score",
    mark: "point",
    check: { of: benchOf, filled: true },
    valueOf: (v) => markLevel(benchOf(v)),
    applies: (c) => c.views.some((v) => markLevel(benchOf(v)) != null),
  },
  {
    key: "cached",
    words: CANDIDATE_SERIES_WORDS.cached,
    ink: () => "--color-cache",
    grain: "slot",
    unit: "score",
    mark: "line",
    valueOf: (v) => v.reading?.samples.cached_share ?? null,
    applies: (c) => c.showCache,
  },
];

export function activeSeries(ctx: SeriesCtx): SeriesSpec[] {
  return CANDIDATE_SERIES.filter((s) => s.applies(ctx));
}

// What the Plot draws of the registry under `ctx`: each applying series' column in served order, its
// 95% band where one is served (the fitness bar's own interval, a check's), a short panel's bar hollow.
export function plotSeries(ctx: SeriesCtx): PlotSeries<MeasurandUnit>[] {
  const { views } = ctx;
  const hollow = views.map((v) => v.reading?.partial_panel === true);
  return activeSeries(ctx).map((spec) => {
    const { check } = spec;
    const band = check
      ? (v: CandidateBar) => (v.withdrawn ? null : (check.of(v)?.level ?? null))
      : spec.key === "fitness"
        ? (v: CandidateBar) => (v.withdrawn ? null : (v.reading?.own?.fitness ?? null))
        : null;
    const count = spec.count?.(ctx);
    return {
      key: spec.key,
      label: `${spec.words?.legend ?? (spec.metric && ctx.parts?.[spec.metric]) ?? PLACEHOLDER}${count == null ? "" : ` · ${count}`}`,
      // A metric's bar is named by its toggle in the toolbar.
      named: spec.metric == null,
      hint: spec.words?.hint,
      ink: `var(${spec.ink(ctx)})`,
      grain: spec.grain,
      unit: spec.unit,
      mark: spec.mark,
      // A null level draws blank, never 0: no reading is not a reading of nothing.
      values: views.map((v) => (v.withdrawn ? null : spec.valueOf(v))),
      ...(band && { lo: views.map((v) => band(v)?.ci_lo ?? null), hi: views.map((v) => band(v)?.ci_hi ?? null) }),
      filled: check?.filled,
      dashed: spec.mark === "line",
      hollow: spec.mark === "bar" ? hollow : undefined,
    };
  });
}

// A slot of the cost lane as its bill is addressed: the round it ran in and its arm's key
// (`reading.arm.key`); a slot of no arm (a run's bar, a round no arm is served of) holds no bill.
export interface CostSlot {
  round: number | null;
  arm: string | null;
}

export type CostBill = { spend: ServedDashboard["rounds"][number]["candidates"][number]["reading"]["spend"] };

// Each served arm's own bill by `round/arm`: a filed round's, and the live round's so far.
export function costBills(dash: ServedDashboard): Map<string, CostBill> {
  const rows = [...dash.rounds.flatMap((r) => r.candidates), ...dash.current_round.candidates];
  return new Map(rows.map(({ reading }) => [`${reading.arm.round}/${reading.arm.key}`, { spend: reading.spend }]));
}

export const COST_REMAINDER_KEY = "cost-remainder";

// The cost rows, one per served kind in served order, its ink its place. Per round: the round's
// bill, a stacked band across its candidates. Per candidate: each arm's own bill as served (none
// filed is unknown, never $0; a served 0 is a measured zero), and beside them the round's remainder
// as its own outlined mark: the calls its arms share are the round's, split nowhere.
export function costSeries(
  dash: ServedDashboard,
  axis: PlotAxis,
  slots: readonly CostSlot[],
  perCandidate: boolean,
): PlotSeries<MeasurandUnit>[] {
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
  const own = slots.map((slot) => (slot.arm === null ? null : (bills.get(`${slot.round}/${slot.arm}`) ?? null)));
  const rest = axis.rounds.map(({ round }) => dash.rounds.find((r) => r.round === round)?.remainder ?? null);
  return [
    ...series.map((sr, k) => ({
      ...kind(k, sr.label),
      grain: "slot" as const,
      values: own.map((bill) => bill?.spend?.billed_usd[k] ?? null),
      unknown: own.map((bill, i) => slots[i]?.arm != null && !bill?.spend),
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
