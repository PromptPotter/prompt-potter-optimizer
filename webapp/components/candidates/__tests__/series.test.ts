import { describe, expect, it } from "vitest";
import { CANDIDATE_SERIES, costSeries } from "../series";
import { barPaths, type PlotSeries } from "@/components/ui";
import type { ArmReading, BilledSpend, ServedDashboard } from "@/lib/api/types";
import { plotAxis } from "@/lib/derivations";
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
    withdrawn: false,
    node,
    reading: node.facts.reading,
    inFlight: false,
    overlap: null,
    verify: null,
    bench: null,
    ...over,
  };
}

const column = (key: string, views: CandidateBar[]) => views.map(CANDIDATE_SERIES.find((s) => s.key === key)!.valueOf);

// The Spend lane's bills: round 0's one arm filed no call; round 1's first arm was replayed whole (a served $0), its second billed.
const bill = (billed_usd: number[], reading: string): BilledSpend => ({ billed_usd, rate_priced_usd: 0, reading });
const arm = (round: number, key: string, spend: BilledSpend | null) => ({
  reading: fixture("ArmReading", { arm: { round, key, label: key.toUpperCase() }, spend }),
});
const SPEND: ServedDashboard = {
  ...SERVED.ServedDashboard,
  spend_by_round: { rounds: [0, 1], series: [{ label: "Connector", billed_usd: [0.1, 0.3] }], readings: [], empty: null },
  rounds: [
    fixture("ServedRound", { round: 0, candidates: [arm(0, "c0", null)] }),
    fixture("ServedRound", { round: 1, candidates: [arm(1, "c1a", bill([0], "$0.00")), arm(1, "c1b", bill([0.2], "$0.20"))] }),
  ],
};
const SLOTS = SPEND.rounds.flatMap((r) => r.candidates.map((c) => ({ round: r.round, arm: c.reading.arm.key, label: c.reading.arm.label })));
const AXIS = plotAxis(SLOTS.map((s) => ({ key: `r${s.round}/${s.arm}`, round: s.round, label: s.label, ahead: false })));

describe("a missing value draws blank, never as a measurement", () => {
  const started = [bar({ own: { ...own(0.5), composite: null } })];

  it("draws a null level blank, never 0 — not even on a bar whose scoring has begun", () => {
    for (const key of ["composite", "mask", "overlap", "verify"]) {
      expect(column(key, started)).toEqual([null]);
    }
    // An arm no call was filed on reads unknown, never $0; a served $0 is a measured zero.
    expect(costSeries(SPEND, AXIS, SLOTS, true)[0]).toMatchObject({ values: [null, 0, 0.2], unknown: [true, false, false] });
    // The renderer: one bar per measured value, a null none, a served 0 its own.
    const bars = (key: string, values: (number | null)[]): PlotSeries => ({ key, label: key, ink: "", unit: "score", grain: "slot", mark: "bar", values });
    const drawn = barPaths({ axis: AXIS, domain: [0, 1], widthPx: 320 }, [bars("fitness", [0.5, null, 0.7]), bars("zero", [0, null, null])]);
    expect([drawn.get("fitness")?.match(/M/g), drawn.get("zero")?.match(/M/g)].map((m) => m?.length)).toEqual([2, 1]);
  });
});
