import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { NO_KEYS } from "@/lib/address";
import type { BilledSpend, ServedDashboard } from "@/lib/api/types";
import { plotAxis } from "@/lib/derivations";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { Plot } from "@/components/ui";
import { costLane } from "@/components/candidates/CostLane";

beforeEach(() => {
  vi.stubGlobal("ResizeObserver", class { observe() {} disconnect() {} });
});

const bill = (billed_usd: number[], reading: string): BilledSpend => ({ billed_usd, rate_priced_usd: 0, reading });

const arm = (round: number, key: string, spend: BilledSpend | null) => ({
  reading: fixture("ArmReading", { arm: { round, key, label: key.toUpperCase() }, spend }),
});

// Round 0's one arm filed no call; round 1's first arm was replayed whole (a served $0), its second billed.
const DASH: ServedDashboard = {
  ...SERVED.ServedDashboard,
  spend_by_round: {
    rounds: [0, 1],
    series: [{ label: "Connector", billed_usd: [0.1, 0.3] }, { label: "Optimizer", billed_usd: [0, 0.05] }],
    readings: ["$0.10 · connector $0.10", "$0.35 · connector $0.30 · optimizer $0.05"],
    empty: null,
  },
  rounds: [
    fixture("ServedRound", { round: 0, candidates: [arm(0, "c0", null)], remainder: { spend: bill([0.1, 0], "$0.10 · connector $0.10"), unknown: null } }),
    fixture("ServedRound", {
      round: 1,
      candidates: [arm(1, "c1a", bill([0, 0], "$0.00 · connector $0.00")), arm(1, "c1b", bill([0.2, 0], "$0.20 · connector $0.20"))],
      remainder: { spend: bill([0.1, 0.05], "$0.15 · connector $0.10 · optimizer $0.05"), unknown: null },
    }),
  ],
};

const SLOTS = DASH.rounds.flatMap((r) => r.candidates.map((c) => ({ round: r.round, arm: c.reading.arm.key, label: c.reading.arm.label })));
const AXIS = plotAxis(SLOTS.map((s) => ({ key: `r${s.round}/${s.arm}`, round: s.round, label: s.label, ahead: false })));

const draw = (perCandidate: boolean) =>
  render(<Plot axis={AXIS} hint="" lanes={[costLane(DASH, AXIS, SLOTS, { ...NO_KEYS, costPerCandidate: perCandidate })]} />);

describe("the Spend lane", () => {
  it("names each ink: every served kind stands in the legend beside its own", () => {
    const { container } = draw(false);
    const swatches = [...container.querySelectorAll<HTMLElement>("span[style*='--ink']")];
    expect(swatches.map((sw) => sw.parentElement?.textContent)).toEqual(["Connector", "Optimizer"]);
    expect(new Set(swatches.map((sw) => sw.style.getPropertyValue("--ink"))).size).toBe(2);
    // Per round, a kind's bill is one band a round: two of the connector's, one of the optimizer's.
    expect(container.querySelector('[data-series="cost-0"] path')?.getAttribute("d")?.match(/M/g)).toHaveLength(2);
    expect(container.querySelector('[data-series="cost-1"] path')?.getAttribute("d")?.match(/M/g)).toHaveLength(1);
    expect(screen.getByRole("slider", { name: "Spend" })).toBeTruthy();
  });

  it("an arm no call was filed on reads unknown, never $0; a served $0 draws the zero mark", () => {
    const { container } = draw(true);
    const unknown = [...container.querySelectorAll('[data-mark="unknown"]')];
    expect(unknown.map((u) => [u.textContent, u.getAttribute("x")])).toEqual([["?", expect.stringMatching(/^16\.6/)]]);
    // A served $0 draws the zero mark, and the round's remainder its own, split nowhere.
    // One zero: the replayed arm's. The unfiled arm is no zero, the billed one a bar.
    expect(container.querySelector('[data-mark="zero"]')?.getAttribute("d")?.match(/M/g)).toHaveLength(1);
    expect(container.querySelector('[data-series="cost-0"] path')?.getAttribute("d")?.match(/M/g)).toHaveLength(1);
    expect(container.querySelector('[data-series="cost-remainder"] path')?.getAttribute("d")?.match(/M/g)).toHaveLength(2);
  });
});
