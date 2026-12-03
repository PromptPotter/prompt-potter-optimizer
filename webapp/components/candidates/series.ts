import {
  CANDIDATE_SERIES_WORDS,
  type CandidateSeries,
  type CandidateSeriesWords,
  type DisplayMetric,
  type VerificationMark,
} from "@/lib/api/types";
import { barLevel } from "@/lib/derivations";
import type { CandidateBar } from "@/lib/types";

type SeriesKey = DisplayMetric | CandidateSeries;

export interface SeriesCtx {
  metrics: ReadonlySet<DisplayMetric>;
  showMask: boolean;
  showCache: boolean;
  showOverlap: boolean;
  views: readonly CandidateBar[];
  overlapBasis: number | null;
  // served: `bench_line_n`, the rows the line's bench passes send.
  benchBasis: number | null;
  displayMetric: DisplayMetric;
}

interface SeriesSpec {
  key: SeriesKey;
  metric?: DisplayMetric;
  // served: `CANDIDATE_SERIES_WORDS`, a metric's bar named by its metric instead.
  words?: CandidateSeriesWords;
  // The count its legend carries beside its words: the cells an overlap bar was read on, the rows a bench pass sent.
  count?: (ctx: SeriesCtx) => number | null;
  ink: (ctx: SeriesCtx) => string;
  // A mark is a diamond at its candidate's slot: a check on the bar, never a second bar.
  kind: "bar" | "line" | "mark";
  mark?: { of: (v: CandidateBar) => VerificationMark | null; filled: boolean };
  valueOf: (v: CandidateBar) => number | null;
  applies: (ctx: SeriesCtx) => boolean;
}

export function metricInkToken(m: DisplayMetric, elected: DisplayMetric): string {
  return m === elected ? "--series-elected" : "--series-reading";
}

const metricInk =
  (m: DisplayMetric) =>
  (ctx: SeriesCtx): string =>
    metricInkToken(m, ctx.displayMetric);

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
    kind: "bar",
    valueOf: (v) => barLevel("fitness", v),
    applies: (c) => c.metrics.has("fitness"),
  },
  {
    key: "composite",
    metric: "composite",
    ink: metricInk("composite"),
    kind: "bar",
    valueOf: (v) => barLevel("composite", v),
    applies: (c) => c.metrics.has("composite"),
  },
  {
    key: "mask",
    words: CANDIDATE_SERIES_WORDS.mask,
    ink: () => "--series-counterfactual",
    kind: "bar",
    valueOf: (v) => (v.reading ? v.node.facts.lens_value : null),
    applies: (c) => c.showMask,
  },
  {
    key: "overlap",
    words: CANDIDATE_SERIES_WORDS.overlap,
    count: (c) => c.overlapBasis,
    ink: () => "--color-overlap",
    kind: "bar",
    valueOf: (v) => (v.reading ? (v.overlap?.rate ?? null) : null),
    applies: (c) =>
      c.showOverlap && c.views.some((v) => v.reading !== null && v.overlap?.rate != null),
  },
  {
    key: "verify",
    words: CANDIDATE_SERIES_WORDS.verify,
    ink: () => "--color-accent",
    kind: "mark",
    mark: { of: verifyOf, filled: false },
    valueOf: (v) => markLevel(verifyOf(v)),
    applies: (c) => c.views.some((v) => markLevel(verifyOf(v)) != null),
  },
  {
    key: "bench",
    words: CANDIDATE_SERIES_WORDS.bench,
    count: (c) => c.benchBasis,
    ink: () => "--color-accent",
    kind: "mark",
    mark: { of: benchOf, filled: true },
    valueOf: (v) => markLevel(benchOf(v)),
    applies: (c) => c.views.some((v) => markLevel(benchOf(v)) != null),
  },
  {
    key: "cached",
    words: CANDIDATE_SERIES_WORDS.cached,
    ink: () => "--color-cache",
    kind: "line",
    valueOf: (v) => v.reading?.samples.cached_share ?? null,
    applies: (c) => c.showCache,
  },
];

const BY_KEY = new Map(CANDIDATE_SERIES.map((s) => [s.key as string, s]));

export function seriesByKey(key: string): SeriesSpec | undefined {
  return BY_KEY.get(key);
}

export function activeSeries(ctx: SeriesCtx): SeriesSpec[] {
  return CANDIDATE_SERIES.filter((s) => s.applies(ctx));
}

export function seriesColumn(
  spec: SeriesSpec,
  views: readonly CandidateBar[],
): (number | null)[] {
  // A null level draws blank, never 0: no reading is not a reading of nothing.
  return views.map(spec.valueOf);
}

// served: a walk still measuring, or one stopped short of its panel, holds less than its panel.
export const partialPanel = (v: CandidateBar): boolean =>
  v.reading?.state === "measuring" || v.reading?.walked_short === true;

export interface WhiskerBand {
  anchor: SeriesKey;
  lo: (number | null)[];
  hi: (number | null)[];
}

export function whiskerBands(ctx: SeriesCtx): WhiskerBand[] {
  const bands: WhiskerBand[] = [];
  if (ctx.metrics.has("fitness")) {
    bands.push({
      anchor: "fitness",
      lo: ctx.views.map((v) => v.reading?.own?.fitness?.ci_lo ?? null),
      hi: ctx.views.map((v) => v.reading?.own?.fitness?.ci_hi ?? null),
    });
  }
  for (const spec of CANDIDATE_SERIES) {
    const mark = spec.mark;
    if (!mark || !spec.applies(ctx)) continue;
    bands.push({
      anchor: spec.key,
      lo: ctx.views.map((v) => mark.of(v)?.level?.ci_lo ?? null),
      hi: ctx.views.map((v) => mark.of(v)?.level?.ci_hi ?? null),
    });
  }
  return bands;
}
