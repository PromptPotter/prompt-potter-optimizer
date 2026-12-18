import { describe, expect, it } from "vitest";
import { costSeries } from "../series";
import { barPaths, type PlotSeries } from "@/components/ui";
import type { BilledSpend, ServedDashboard } from "@/lib/api/types";
import { plotAxis } from "@/lib/derivations";
import { SERVED, fixture } from "@/lib/test-fixtures";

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
  it("draws an unfiled cost unknown and a measured zero its own bar", () => {
    // An arm no call was filed on reads unknown, never $0; a served $0 is a measured zero.
    expect(costSeries(SPEND, AXIS, SLOTS, true)[0]).toMatchObject({ values: [null, 0, 0.2], unknown: [true, false, false] });
    // The renderer: one bar per measured value, a null none, a served 0 its own.
    const bars = (key: string, values: (number | null)[]): PlotSeries => ({ key, label: key, ink: "", unit: "score", grain: "slot", mark: "bar", values });
    const drawn = barPaths({ axis: AXIS, domain: [0, 1], widthPx: 320 }, [bars("fitness", [0.5, null, 0.7]), bars("zero", [0, null, null])]);
    expect([drawn.get("fitness")?.match(/M/g), drawn.get("zero")?.match(/M/g)].map((m) => m?.length)).toEqual([2, 1]);
  });
});
