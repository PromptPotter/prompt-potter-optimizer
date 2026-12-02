import { describe, expect, it } from "vitest";
import {
  CANDIDATE_SERIES,
  activeSeries,
  partialPanel,
  seriesColumn,
  whiskerBands,
  type SeriesCtx,
} from "../series";
import type { ArmReading, VerificationMark } from "@/lib/api/types";
import type { ArmBar, CandidateBar } from "@/lib/types";
import { SERVED, fixture } from "@/lib/test-fixtures";

// A bar not yet scored: no level and no cache share served.
const unscored = {
  own: null,
  samples: { ...SERVED.ArmReading.samples, cached_share: null },
};
const own = (fitness: number) =>
  fixture("OwnLevel", { fitness: fixture("Estimate", { value: fitness }) });

function bar(
  reading: Partial<ArmReading> = {},
  over: Partial<ArmBar> = {},
): CandidateBar {
  const node = fixture("HierarchyCandidate");
  node.facts.reading = fixture("ArmReading", { ...unscored, ...reading });
  return {
    key: "k",
    idx: 0,
    label: node.label,
    node,
    reading: node.facts.reading,
    openCells: [],
    overlap: null,
    shortPanel: null,
    verify: null,
    bench: null,
    ...over,
  };
}

const ctx = (over: Partial<SeriesCtx> = {}): SeriesCtx => ({
  metrics: new Set(["fitness", "composite"]),
  showMask: false,
  showCache: false,
  showOverlap: false,
  views: [],
  overlapBasis: null,
  displayMetric: "fitness",
  ...over,
});

const spec = (key: string) => CANDIDATE_SERIES.find((s) => s.key === key)!;

describe("a missing value draws blank, never as a measurement", () => {
  const started = [bar({ own: { ...own(0.5), composite: null } })];

  it("draws a null level blank, never 0 — not even on a bar whose scoring has begun", () => {
    for (const key of ["composite", "mask", "overlap", "verify"]) {
      expect(seriesColumn(spec(key), started)).toEqual([null]);
    }
  });

  it("marks a panel partial by its served walk, never by counting its cells", () => {
    const counted = { ...SERVED.ArmReading.samples, scored: 2, expected: 8 };
    const walk = (
      state: "measuring" | "measured" | "cut",
      walked_short: boolean,
      short_of: number | null,
    ) => partialPanel(bar({ state, walked_short, samples: { ...counted, short_of } }));
    expect([
      walk("measuring", false, 8),
      walk("measured", true, 8),
      // Stopped past its draw's end: short of nothing it was asked, and stopped all the same.
      walk("cut", true, null),
      walk("measured", false, null),
    ]).toEqual([true, true, true, false]);
  });

  it("reads its own served number and nothing else", () => {
    const v = bar(
      {
        own: own(0.7),
        samples: {
          ...SERVED.ArmReading.samples,
          cached: 3,
          scored: 6,
          cached_share: 0.25,
        },
      },
      { overlap: OVERLAP },
    );
    expect(seriesColumn(spec("fitness"), [v])).toEqual([0.7]);
    expect(seriesColumn(spec("overlap"), [v])).toEqual([0.5]);
    // 0.25, not 3/6: the served share, never the two counts beside it divided here.
    expect(seriesColumn(spec("cached"), [v])).toEqual([0.25]);
    expect(seriesColumn(spec("cached"), [bar()])).toEqual([null]);
  });
});

const OVERLAP = { arm: { round: 1, label: "C1.1", key: "a" }, rate: 0.5, unit: "score", n: 4 } as const;

describe("the series facts the chart cannot re-derive", () => {
  it("keeps provenance a line, drawn last", () => {
    const lines = CANDIDATE_SERIES.filter((s) => s.kind === "line");
    expect(lines.map((s) => s.key)).toEqual(["cached"]);
    expect(CANDIDATE_SERIES.at(-1)?.key).toBe("cached");
  });

  it("gives a chip only to the metric channels", () => {
    expect(CANDIDATE_SERIES.filter((s) => s.metric).map((s) => s.key)).toEqual([
      "fitness",
      "composite",
    ]);
    for (const s of CANDIDATE_SERIES) {
      if (!s.metric) expect(s.words?.legend).toBeTypeOf("string");
    }
  });
});

describe("what is on screen", () => {
  it("shows the overlap bars at BOTH on-rungs, and only when a reading exists", () => {
    const withReading = [bar({}, { overlap: OVERLAP })];
    const on = (c: Partial<SeriesCtx>) =>
      activeSeries(ctx(c)).map((s) => s.key);
    expect(on({ showOverlap: true, views: withReading })).toContain("overlap");
    expect(on({ showOverlap: true, views: [bar()] })).not.toContain("overlap");
    expect(on({ showOverlap: false, views: withReading })).not.toContain(
      "overlap",
    );
  });
});

describe("the confidence band", () => {
  it("draws the served band only on the bar that produced it", () => {
    const anchors = (c: Partial<SeriesCtx>) =>
      whiskerBands(ctx(c)).map((b) => b.anchor);
    expect(anchors({})).toEqual(["fitness"]);
    const both: Partial<SeriesCtx> = {
      displayMetric: "composite",
      metrics: new Set(["fitness", "composite"]),
    };
    expect(anchors(both)).toEqual(["fitness"]);
    expect(
      anchors({ displayMetric: "composite", metrics: new Set(["composite"]) }),
    ).toEqual([]);
  });

  it("puts a verify on its fresh cells alone, under the band those cells produced", () => {
    const verify: VerificationMark = {
      kind: "verify",
      arm: { key: "a", round: 1, label: "C1.1" },
      state: "done",
      rows: 6,
      scored: 6,
      level: fixture("Estimate", { value: 0.5, ci_lo: 0.2, ci_hi: 0.8 }),
      failed_as: null,
    };
    const running: VerificationMark = {
      ...verify,
      kind: "bench",
      state: "running",
      scored: 3,
      level: fixture("Estimate", { value: 0.4, ci_lo: null, ci_hi: null }),
    };
    const views = [
      bar({ own: own(0.75) }, { verify, bench: running }),
      bar({ own: own(0.6) }),
    ];
    expect(seriesColumn(spec("verify"), views)).toEqual([0.5, null]);
    expect(seriesColumn(spec("bench"), views)).toEqual([0.4, null]);
    const bands = whiskerBands(ctx({ metrics: new Set(), views }));
    expect(bands).toEqual([
      { anchor: "verify", lo: [0.2, null], hi: [0.8, null] },
      // A pass in flight has a running level and no band yet.
      { anchor: "bench", lo: [null, null], hi: [null, null] },
    ]);
  });
});
