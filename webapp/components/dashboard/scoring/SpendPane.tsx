import { memo, useMemo } from "react";
import { Button, Empty, Pane, Plot, ReadState, SegmentedControl, type PlotLane } from "@/components/ui";
import type { ViewKeys } from "@/lib/address";
import { ARM_BILL_UNKNOWN, type ServedDashboard } from "@/lib/api/types";
import { costBills, costSeries, type CostSlot } from "@/components/candidates/series";
import { plotAxis, type AxisSlot, type PlotAxis } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/poll";
import { setViewKeys, useKeys } from "@/lib/state/workspace";

const GRAINS = [
  { value: "round", label: "Per round", hint: "A round's bill, stacked by kind across its candidates." },
  { value: "candidate", label: "Per candidate", hint: "Each candidate's own bill, and what its round billed beyond its arms." },
] as const;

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
      return `R${slot.round} · ${billed ?? "no call filed"}`;
    }
    const rest = round?.remainder;
    const own = slot.arm === null ? null : (bills.get(`${slot.round}/${slot.arm}`)?.spend ?? null);
    return [
      `${label} · ${own?.reading ?? rest?.unknown ?? ARM_BILL_UNKNOWN}`,
      ...(rest?.spend ? [`R${slot.round} beyond its arms ${rest.spend.reading}`] : []),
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

// The served rounds as the cost lane's own axis: each round's arms in served order, a round no arm
// is served of one slot of its own, so a bill is never dropped for want of a bar; then, at a past
// moment, a slot per candidate ahead of it (`dash.ahead`), which holds no bill.
function costAxis(dash: ServedDashboard): { axis: PlotAxis; slots: CostSlot[] } {
  const arms = new Map(dash.rounds.map((r) => [r.round, r.candidates.map((c) => c.reading.arm)]));
  const live = dash.current_round;
  if (!arms.has(live.round) && live.candidates.length > 0) arms.set(live.round, live.candidates.map((c) => c.reading.arm));
  const rounds = [...new Set([...dash.spend_by_round.rounds, ...arms.keys()])].sort((a, b) => a - b);
  const laid = [
    ...rounds.flatMap((round): (AxisSlot & CostSlot)[] => {
      const own = arms.get(round) ?? [];
      return own.length > 0
        ? own.map((arm) => ({ key: `r${round}/${arm.key}`, round, label: arm.label, arm: arm.key, ahead: false }))
        : [{ key: `r${round}`, round, label: `R${round}`, arm: null, ahead: false }];
    }),
    ...dash.ahead.map(({ address, arm }): AxisSlot & CostSlot => ({ key: address, round: arm.round, label: arm.label, arm: null, ahead: true })),
  ];
  return { axis: plotAxis(laid), slots: laid };
}

// How the bill splits, as served (`SpendByRound`, each arm's `ArmReading.spend`); the bill itself is
// the masthead's SPEND. The same lane docks under the candidates' bars (`;spend=docked`).
export const SpendPane = memo(function SpendPane() {
  const { dash, read } = useViewedDashboard();
  const keys = useKeys();
  const laid = useMemo(() => (dash ? costAxis(dash) : null), [dash]);
  return (
    <Pane
      toolbar={
        <SegmentedControl
          ariaLabel="Spend grain"
          options={GRAINS}
          value={keys.costPerCandidate ? "candidate" : "round"}
          onChange={(grain) => setViewKeys({ costPerCandidate: grain === "candidate" })}
        />
      }
    >
      <ReadState
        read={read}
        subject="this run’s spend"
        empty={({ spend_by_round: { empty } }) => (empty === null ? null : <Empty>{empty}</Empty>)}
      >
        {(served) =>
          laid && (
            <Plot
              axis={laid.axis}
              hint="Hover, press or ← → the lane to read a bill."
              lanes={[costLane(served, laid.axis, laid.slots, keys)]}
            />
          )
        }
      </ReadState>
    </Pane>
  );
});
