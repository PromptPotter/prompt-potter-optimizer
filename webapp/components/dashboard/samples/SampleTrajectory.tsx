import { useMemo, useState } from "react";
import { type ServedRound, SAMPLE_MOVEMENT_LABELS, SAMPLE_MOVEMENT_TONE } from "@/lib/api/types";
import { Matrix, SegmentedControl, Toolbar, ToolbarSpacer } from "@/components/ui";
import { type SelectMode, buildSorted } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/poll";
import { SeriesView } from "./TrajectorySeriesView";

// `adaptive_queue_mechanism.py` has a single objective; a variant needs a ServedRound field.
const OBJECTIVE_LABEL = "by decision_information_gain";

const NO_ROUNDS: ServedRound[] = [];
const NO_COLUMNS: readonly number[] = [];

const VIEWS = [
  { value: "moves", label: "Moves" },
  { value: "series", label: "Series" },
] as const;

// The viewed cycle's sample sets, round by sample: how each sample moved into, within or out of the
// round's set. A sample a round did not hold draws no cell.
export function SampleTrajectory() {
  const [view, setView] = useState<(typeof VIEWS)[number]["value"]>("moves");
  const { dash } = useViewedDashboard();
  const rounds = dash?.rounds ?? NO_ROUNDS;
  // served: `SampleCoverage.first_measured`.
  const columns = dash?.sample_coverage.first_measured ?? NO_COLUMNS;
  const sorted = useMemo(() => buildSorted(rounds, columns), [rounds, columns]);
  if (sorted.rounds.length === 0) return null;
  const at = new Map(sorted.rounds.map((r, i) => [String(r.round), sorted.movements[i]!]));
  return (
    <section aria-label="Sample trajectory">
      <Toolbar>
        <span className="ms-dim">Sample trajectory {OBJECTIVE_LABEL}</span>
        <ToolbarSpacer />
        <SegmentedControl ariaLabel="Sample trajectory view" value={view} onChange={setView} options={VIEWS} />
      </Toolbar>
      {view === "series" ? (
        <SeriesView sorted={sorted} />
      ) : (
        <Matrix
          ariaLabel="Sample trajectory, round by sample"
          corner="Round"
          rows={sorted.rounds.map((r) => ({ key: String(r.round), label: `R${r.round}` }))}
          columns={columns.map((sid) => ({ key: String(sid), label: `s${sid}` }))}
          cell={(round, sid) => {
            const kind = at.get(round)?.get(Number(sid));
            if (kind === undefined) return null;
            return { label: `R${round} · s${sid} · ${SAMPLE_MOVEMENT_LABELS[kind]}`, mark: "·", tone: SAMPLE_MOVEMENT_TONE[kind] };
          }}
          maxHeight="40vh"
        />
      )}
    </section>
  );
}

export function SampleTrajectorySeries({
  rounds,
  columns,
  selectMode = "measured",
  maxHeight = 200,
}: {
  rounds: ServedRound[];
  // served: `SampleCoverage.first_measured`.
  columns: readonly number[];
  selectMode?: SelectMode;
  maxHeight?: number;
}) {
  const sorted = useMemo(() => buildSorted(rounds, columns), [rounds, columns]);
  if (sorted.rounds.length === 0) return null;
  return <SeriesView sorted={sorted} selectMode={selectMode} maxHeight={maxHeight} />;
}
