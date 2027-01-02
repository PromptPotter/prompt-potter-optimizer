import { useMemo } from "react";
import { HoverCard, Plot, PlotCell, pressable, type PlotLane } from "@/components/ui";
import { setChart } from "@/lib/state/arrangement";
import { useChart } from "@/lib/state/chart";
import { buildSorted, roundLabel, sameSampleSet } from "@/lib/derivations";
import { fmtSampleTag } from "@/lib/format";
import { plotAxis } from "@/lib/plot-axis";
import { ROWS_RAN_LABELS, SAMPLE_MOVEMENT_LABELS, SAMPLE_MOVEMENT_TONE, type ServedRound } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

const TILE_PX = 29;

// Each round a cell lane on the samples' axis: a tile is the sample's place in that round's order,
// toned by how it moved since the round before (served: `SAMPLE_MOVEMENT_TONE`). Pressed, the chart reads the samples up
// to it.
export function SampleTrajectory({ rounds }: { rounds: ServedRound[] }) {
  const sorted = useMemo(() => buildSorted(rounds), [rounds]);
  const { columns } = sorted;
  const { id, samples: picked } = useChart();
  const axis = useMemo(() => plotAxis(columns.map((sid) => ({ key: String(sid), label: String(sid) }))), [columns]);
  const ids: PlotLane = {
    key: "id",
    label: "id",
    cell: (c) => {
      const sid = columns[c]!;
      const on = picked?.includes(sid) === true;
      return <PlotCell tone={on ? "attention" : undefined} bare={!on}>{sid}</PlotCell>;
    },
    current: null,
    said: () => "",
  };
  const lanes = sorted.rounds.map((r, i): PlotLane => {
    const pos = sorted.positions[i]!;
    const prev = i > 0 ? sorted.positions[i - 1]! : null;
    const movements = sorted.movements[i]!;
    const total = r.selection.length;
    return {
      key: String(r.round),
      label: roundLabel(r.round),
      current: null,
      said: () => "",
      cell: (c) => {
        const sid = columns[c];
        const kind = sid === undefined ? undefined : movements.get(sid);
        const p = sid === undefined ? undefined : pos.get(sid);
        if (sid === undefined || kind === undefined || p === undefined) return <PlotCell absent>·</PlotCell>;
        const pp = prev?.get(sid);
        const moved = pp !== undefined && pp !== p ? `${SAMPLE_MOVEMENT_LABELS[kind]}: pos ${pp} → ${p}` : SAMPLE_MOVEMENT_LABELS[kind];
        const samples = r.selection.slice(0, p);
        return (
          <HoverCard className="st-hover" content={<StepOrderCard round={r} p={p} samples={samples} />}>
            <PlotCell
              tone={SAMPLE_MOVEMENT_TONE[kind]}
              aria-label={`Sample ${sid}, round ${r.round}, position ${p} of ${total}. ${moved}. Hover for the sample order at this step; press to read the chart on the samples up to here.`}
              {...pressable(() => setChart(id, { samples }))}
            >
              {p}
            </PlotCell>
          </HoverCard>
        );
      },
    };
  });

  if (sorted.rounds.length === 0) return null;
  return (
    // Tiles keep their size: a wide matrix scrolls, never squeezes.
    <div style={{ overflow: "auto", maxHeight: 200 }}>
      <div style={{ minWidth: columns.length * TILE_PX + 44 }}>
        <Plot
          compact
          axis={axis}
          hint=""
          lanes={[ids, ...lanes]}
          keys={[
            ...wordKeys(SAMPLE_MOVEMENT_LABELS).map((kind) => ({
              key: kind,
              mark: <PlotCell tone={SAMPLE_MOVEMENT_TONE[kind]} />,
              label: SAMPLE_MOVEMENT_LABELS[kind],
            })),
            { key: "absent", mark: <PlotCell absent />, label: "not in bank" },
          ]}
        />
      </div>
    </div>
  );
}

// The round's sample order at its *p*th sample, 1-indexed: *samples* is what a press there loads.
function StepOrderCard({ round: { round, selection, rows_ran: ran }, p, samples }: { round: ServedRound; p: number; samples: number[] }) {
  const isLoaded = sameSampleSet(useChart().samples, samples);
  const current = selection[p - 1]!;
  return (
    <>
      <div className="st-hover-head">
        {roundLabel(round)} · {ran && `${ROWS_RAN_LABELS[ran]}, `}at sample {fmtSampleTag(current)} (step {p}/{selection.length})
      </div>
      <div className="st-hover-chips">
        {selection.slice(0, p - 1).map((sid) => (
          <span key={`c-${sid}`} className="st-chip computed" title={`${fmtSampleTag(sid)} — already computed`}>
            {sid}
          </span>
        ))}
        <span className="st-chip current" title={`${fmtSampleTag(current)} — measuring now`}>
          ▶{current}
        </span>
        {selection.slice(p).map((sid) => (
          <span key={`p-${sid}`} className="st-chip planned" title={`${fmtSampleTag(sid)} — planned`}>
            {sid}
          </span>
        ))}
      </div>
      <div className="st-hover-foot">
        {p - 1} computed · {selection.length - p} planned —{" "}
        {isLoaded ? "the chart reads these ✓" : `press to read the chart on these ${samples.length}`}
      </div>
    </>
  );
}
