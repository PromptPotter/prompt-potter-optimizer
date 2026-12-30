import { Button, type PlotLane } from "@/components/ui";
import type { ViewKeys } from "@/lib/address";
import { ARM_BILL_UNKNOWN, type ServedDashboard } from "@/lib/api/types";
import { roundLabel } from "@/lib/derivations";
import type { PlotAxis } from "@/lib/plot-axis";
import { setViewKeys } from "@/lib/state/workspace";
import { costBills, costSeries } from "./series";

// The cost lane on *axis*: the served bill at the address's grain, every word of its reading the
// server's (`SpendByRound.readings`, `BilledSpend.reading`).
export function costLane(dash: ServedDashboard, axis: PlotAxis, { costPerCandidate, costDocked }: ViewKeys): PlotLane {
  const spend = dash.spend_by_round;
  const bills = costBills(dash);
  const said = (i: number): string => {
    const slot = axis.slots[i];
    if (slot?.band == null) return slot?.label ?? "";
    const { band } = slot;
    if (!costPerCandidate) {
      const billed = spend.readings[spend.rounds.indexOf(band)];
      return `${roundLabel(band)} · ${billed ?? "no call filed"}`;
    }
    const rest = dash.rounds.find((r) => r.round === band)?.remainder;
    const own = bills.get(slot.key)?.spend;
    return [
      `${slot.label} · ${own?.reading ?? ARM_BILL_UNKNOWN}`,
      ...(rest ? [`${roundLabel(band)} beyond its arms ${rest.reading}`] : []),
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
    series: costSeries(dash, axis, costPerCandidate),
    axisLabels: true,
    current: null,
    said,
    reading: said,
  };
}
