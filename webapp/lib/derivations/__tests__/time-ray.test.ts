import { describe, expect, it } from "vitest";
import { fmtGap } from "@/lib/format";
import { placeSteps, raySteps } from "@/lib/derivations";
import type { HierarchyStep, StepFacts } from "@/lib/api/types";
import { fixture } from "@/lib/test-fixtures";

const ROOT = "camp::cycle_root";
const INNER = "camp::cycle_root~inner::cycle_in";

const T0 = Date.parse("2026-01-01T00:00:00Z");
const at = (sec: number): string => new Date(T0 + sec * 1000).toISOString();

function item(
  over: {
    ts: string;
    offset?: number;
    gap?: number;
    label?: string;
  } & Partial<StepFacts>,
  cycle = ROOT,
): HierarchyStep {
  const offset = over.offset ?? 0;
  return fixture("HierarchyStep", {
    address: `${cycle}/@${offset}`,
    parent: cycle,
    facts: {
      offset,
      ts: over.ts,
      gap_before_s: over.gap ?? 0,
      activity: {
        key: "x",
        tone: "success",
        label: over.label ?? "Round 1",
        value: null,
        sub: null,
        detail: null,
      },
      round: over.round === undefined ? 1 : over.round,
      arm: over.arm ?? null,
    },
  });
}

function round(sec: number, n: number, offset: number, gap = 0): HierarchyStep {
  return item({ ts: at(sec), offset, gap, label: `Round ${n}`, round: n });
}

function innerRound(
  sec: number,
  n: number,
  offset: number,
  gap = 0,
): HierarchyStep {
  return item(
    { ts: at(sec), offset, gap, label: `Round ${n}`, round: n },
    INNER,
  );
}

describe("raySteps", () => {
  it("reads each step's served gap, never a sum of its own", () => {
    // The server measures a gap from the record before it, heartbeats included, and serves no heartbeat.
    const steps = raySteps([round(0, 1, 0), round(120, 2, 3, 10)], ROOT);
    expect(steps).toHaveLength(2);
    expect(steps[1]?.gapBeforeS).toBe(10);
    expect(fmtGap(steps[1]!.gapBeforeS)).toBe("");
  });

  it("marks a real silence when nothing at all was recorded", () => {
    const steps = raySteps([round(0, 1, 0), round(600, 2, 1, 600)], ROOT);
    expect(steps[1]?.gapBeforeS).toBe(600);
    expect(fmtGap(steps[1]!.gapBeforeS)).toBe("10m");
  });

  it("clusters consecutive inner-cycle steps and leaves the root's own alone", () => {
    const steps = raySteps(
      [
        round(0, 1, 0),
        innerRound(1, 1, 0, 1),
        innerRound(2, 2, 1, 1),
        innerRound(3, 3, 2, 1),
        round(4, 2, 1, 1),
      ],
      ROOT,
    );
    expect(steps.map((s) => s.pathKey)).toEqual([ROOT, INNER, ROOT]);
    expect(steps[1]?.cluster).toBe(3);
    // The cluster's gap is the one before the run began; interior silences are no pause.
    expect(steps[1]?.gapBeforeS).toBe(1);
    // Consecutive ROOT steps never cluster: they are the story, not a digression.
    expect(steps[0]?.cluster).toBe(1);
    expect(steps[2]?.cluster).toBe(1);
  });

  it("carries the round and the arm key a click needs", () => {
    const minted = item({ ts: at(0), label: "C2.1", round: 2, arm: "c2a" });
    const steps = raySteps([minted, round(1, 3, 1)], ROOT);
    expect(steps[0]?.arm).toBe("c2a");
    expect(steps[0]?.round).toBe(2);
    expect(steps[1]?.arm).toBeNull();
    expect(steps[1]?.round).toBe(3);
  });
});

describe("placeSteps — a step under the bar or the round it is served on", () => {
  const BARS = [
    { key: `${ROOT}/r0/a0`, round: 0, arm: "a0" },
    { key: `${ROOT}/r1/a1`, round: 1, arm: "a1" },
    { key: `${ROOT}/r1/a2`, round: 1, arm: "a2" },
  ];
  const CENTERS = [1 / 6, 3 / 6, 5 / 6];
  // An inner run's cycle hangs from its campaign, which hangs from the candidate it measures.
  const PARENTS: Record<string, string> = { [INNER]: "camp::cycle_root~inner", "camp::cycle_root~inner": BARS[2]!.key };
  const place = (items: HierarchyStep[], centers = CENTERS) =>
    placeSteps(raySteps(items, ROOT), BARS, centers, ROOT, (a) => PARENTS[a] ?? null);
  const where = (items: HierarchyStep[]) => place(items).map(({ step, band, x }) => [step.activity.label, band, x]);

  it("puts an arm's step under its bar, and a round's own steps across its band", () => {
    const placed = where([
      item({ ts: at(0), offset: 0, label: "C0", round: 0, arm: "a0" }),
      item({ ts: at(1), offset: 1, label: "holds", round: 1 }),
      item({ ts: at(2), offset: 2, label: "C1.1", round: 1, arm: "a1" }),
      item({ ts: at(3), offset: 3, label: "parent", round: 1, arm: "a0" }),
    ]);
    expect(placed).toEqual([
      ["C0", false, 1 / 6],
      ["holds", true, expect.closeTo(1 / 3 + 1 / 6)],
      ["C1.1", false, 3 / 6],
      ["parent", true, expect.closeTo(1 / 3 + 3 / 6)],
    ]);
  });

  it("hangs an inner run's steps under its host, and a bench pass under the arm it names", () => {
    const placed = where([
      innerRound(0, 2, 0),
      item({ ts: at(1), offset: 4, label: "bench", round: null, arm: "a0" }),
    ]);
    expect(placed).toEqual([
      ["Round 2", false, 5 / 6],
      ["bench", false, 1 / 6],
    ]);
  });

  it("files a step of no round, or of a round with no bar yet, in the round running at its time", () => {
    const placed = where([
      item({ ts: at(0), offset: 0, label: "C0", round: 0, arm: "a0" }),
      item({ ts: at(5), offset: 1, label: "C1.1", round: 1, arm: "a1" }),
      item({ ts: at(3), offset: 2, label: "Paused", round: null }),
      item({ ts: at(9), offset: 3, label: "Round 3 holds", round: 3 }),
    ]);
    expect(placed.map(([label, band]) => [label, band])).toEqual([
      ["C0", false],
      ["C1.1", false],
      ["Paused", true],
      ["Round 3 holds", true],
    ]);
  });

  it("places a step past the viewed moment on the bar ahead of it, never trimmed off the axis", () => {
    // The moment holds rounds 0 and 1; the head's round 2 arm rides the axis as a bar ahead.
    const bars = [...BARS, { key: `${ROOT}/r2/a3`, round: 2, arm: "a3" }];
    const centers = [1 / 8, 3 / 8, 5 / 8, 7 / 8];
    const placed = placeSteps(
      raySteps([item({ ts: at(0), offset: 0, label: "C1.1", round: 1, arm: "a1" }), item({ ts: at(9), offset: 9, label: "C2.1", round: 2, arm: "a3" })], ROOT),
      bars,
      centers,
      ROOT,
      () => null,
    );
    expect(placed.map(({ step, x }) => [step.offset, x])).toEqual([[0, 3 / 8], [9, 7 / 8]]);
  });
});

describe("fmtGap", () => {
  it("renders nothing below six missed heartbeats", () => {
    expect(fmtGap(0)).toBe("");
    expect(fmtGap(89)).toBe("");
  });

  it("steps through minutes, hours, then days", () => {
    expect(fmtGap(90)).toBe("2m");
    expect(fmtGap(600)).toBe("10m");
    expect(fmtGap(3 * 3600)).toBe("3h");
    expect(fmtGap(14 * 3600)).toBe("14h");
    expect(fmtGap(3 * 86_400)).toBe("3d");
  });
});
