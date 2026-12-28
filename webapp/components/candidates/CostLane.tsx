import { Button, type PlotLane } from "@/components/ui";
import type { ViewKeys } from "@/lib/address";
import { ARM_BILL_UNKNOWN, type ServedDashboard } from "@/lib/api/types";
import { roundLabel, type PlotAxis } from "@/lib/derivations";
import { setViewKeys } from "@/lib/state/workspace";
import { costBills, costSeries } from "./series";

// The cost lane on *axis*: the served bill at the address's grain, every word of its reading the
// server's (`SpendByRound.readings`, `BilledSpend.reading`).
export function costLane(dash: ServedDashboard, axis: PlotAxis, { costPerCandidate, costDocked }: ViewKeys): PlotLane {
  const spend = dash.spend_by_round;
  const bills = costBills(dash);
  const said = (i: number): string => {
    const slot = axis.slots[i];
    if (!slot || slot.round === null) return slot?.label ?? "";
    const round = dash.rounds.find((r) => r.round === slot.round);
    if (!costPerCandidate) {
      const billed = spend.readings[spend.rounds.indexOf(slot.round)];
      return `${roundLabel(slot.round)} · ${billed ?? "no call filed"}`;
    }
    const rest = round?.remainder;
    const own = slot.arm == null ? null : (bills.get(`${slot.round}/${slot.arm}`)?.spend ?? null);
    return [
      `${slot.label} · ${own?.reading ?? ARM_BILL_UNKNOWN}`,
      ...(rest ? [`${roundLabel(slot.round)} beyond its arms ${rest.reading}`] : []),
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
