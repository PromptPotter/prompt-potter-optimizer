import { Button, type PlotLane } from "@/components/ui";
import type { ViewKeys } from "@/lib/address";
import { ARM_BILL_UNKNOWN, type ServedDashboard } from "@/lib/api/types";
import { roundLabel, type PlotAxis } from "@/lib/derivations";
import { setViewKeys } from "@/lib/state/workspace";
import { costBills, costSeries, type CostSlot } from "./series";

// The cost lane on *axis*, whose i-th slot is `slots[i]`: the served bill at the address's grain,
// every word of its reading the server's (`SpendByRound.readings`, `BilledSpend.reading`,
// `RoundRemainder.unknown`).
export function costLane(
  dash: ServedDashboard,
  axis: PlotAxis,
  slots: readonly CostSlot[],
  { costPerCandidate, costDocked }: ViewKeys,
): PlotLane {
  const spend = dash.spend_by_round;
  const bills = costBills(dash);
  const said = (i: number): string => {
    const slot = slots[i];
    const label = axis.slots[i]?.label ?? "";
    if (!slot || slot.round === null) return label;
    const round = dash.rounds.find((r) => r.round === slot.round);
    if (!costPerCandidate) {
      const billed = spend.readings[spend.rounds.indexOf(slot.round)];
      return `${roundLabel(slot.round)} · ${billed ?? "no call filed"}`;
    }
    const rest = round?.remainder;
    const own = slot.arm === null ? null : (bills.get(`${slot.round}/${slot.arm}`)?.spend ?? null);
    return [
      `${label} · ${own?.reading ?? rest?.unknown ?? ARM_BILL_UNKNOWN}`,
      ...(rest?.spend ? [`${roundLabel(slot.round)} beyond its arms ${rest.spend.reading}`] : []),
    ].join(" · ");
  };
  return {
    key: "cost",
    label: "Spend",
    sub: costPerCandidate ? "per candidate" : "per round",
    control: (
      <>
        {costDocked && (
          <Button variant="ghost" onClick={() => setViewKeys({ costPerCandidate: !costPerCandidate })}>
            {costPerCandidate ? "Per round" : "Per candidate"}
          </Button>
        )}
        <Button variant="ghost" onClick={() => setViewKeys({ costDocked: !costDocked })}>
          {costDocked ? "Split out" : "Dock under the bars"}
        </Button>
      </>
    ),
    series: costSeries(dash, axis, slots, costPerCandidate),
    axisLabels: true,
    current: null,
    said,
    reading: said,
  };
}
