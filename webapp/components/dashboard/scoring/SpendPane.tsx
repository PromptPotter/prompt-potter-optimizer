import { memo, useMemo } from "react";
import { Empty, Pane, Plot, ReadState, SegmentedControl } from "@/components/ui";
import type { ServedDashboard } from "@/lib/api/types";
import { costLane } from "@/components/candidates/CostLane";
import { roundLabel } from "@/lib/derivations";
import { plotAxis, type PlotAxis } from "@/lib/plot-axis";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { NONE_VIEWED, setViewKeys, useKeys } from "@/lib/state/workspace";

const GRAINS = [
  { value: "round", label: "Per round", hint: "A round's bill, stacked by kind across its candidates." },
  { value: "candidate", label: "Per candidate", hint: "Each candidate's own bill, and what its round billed beyond its arms." },
] as const;

// The served rounds as the cost lane's own axis: each round's arms in served order, a round no arm
// is served of one slot of its own, so a bill is never dropped for want of a bar.
function costAxis(dash: ServedDashboard): PlotAxis {
  const arms = dash.line.map(({ address, reading: { arm } }) => ({ key: address, band: arm.round, label: arm.label }));
  const rounds = [...new Set([...dash.spend_by_round.rounds, ...dash.rounds.map((r) => r.round), ...arms.map((arm) => arm.band)])];
  return plotAxis(
    rounds.sort((a, b) => a - b).flatMap((band) => {
      const own = arms.filter((arm) => arm.band === band);
      return own.length > 0 ? own : [{ key: `r${band}`, band, label: roundLabel(band) }];
    }),
    roundLabel,
  );
}

// How the bill splits, as served (`SpendByRound`, each arm's `Candidate.spend`); the bill itself is
// the masthead's SPEND. The same lane docks under the candidates' bars (`;spend=docked`).
export const SpendPane = memo(function SpendPane() {
  const { dash, read } = useViewedDashboard();
  const keys = useKeys();
  const axis = useMemo(() => (dash ? costAxis(dash) : null), [dash]);
  return (
    <Pane
      read={read}
      subject="this run’s spend"
      unasked={NONE_VIEWED}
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
          axis && (
            <Plot
              axis={axis}
              hint="Hover, press or ← → the lane to read a bill."
              lanes={[costLane(served, axis, keys)]}
            />
          )
        }
      </ReadState>
    </Pane>
  );
});
