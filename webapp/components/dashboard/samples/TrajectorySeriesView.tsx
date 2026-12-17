import { useMemo } from "react";
import { HoverCard, Plot, PlotCell, pressable, type PlotLane } from "@/components/ui";
import { setViewKeys, useKeys } from "@/lib/state/workspace";
import {
  orderAtStep,
  plotAxis,
  roundLabel,
  sameSampleSet,
  seedFromOrder,
  type SelectMode,
  type SortedRounds,
} from "@/lib/derivations";
import { fmtSampleTag } from "@/lib/format";
import { SAMPLE_MOVEMENT_LABELS, SAMPLE_MOVEMENT_TONE } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";

interface Step {
  round: number;
  selection: number[];
  sampleId: number;
  position: number; // 1-indexed
  selectMode: SelectMode;
}

const TILE_PX = 29;

// Each round a cell lane on the samples' axis: a tile is the sample's place in that round's order,
// toned by how it moved since the round before (served: `SAMPLE_MOVEMENT_TONE`).
export function SeriesView({
  sorted,
  selectMode = "measured",
  maxHeight,
}: {
  sorted: SortedRounds;
  selectMode?: SelectMode;
  maxHeight?: number;
}) {
  const { columns } = sorted;
  const axis = useMemo(() => plotAxis(columns.map((sid) => ({ key: String(sid), round: null, label: String(sid), ahead: false }))), [columns]);
  const ids: PlotLane = {
    key: "id",
    label: "id",
    cell: (c) => <PlotCell bare>{columns[c]}</PlotCell>,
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
        const step: Step = { round: r.round, selection: r.selection, sampleId: sid, position: p, selectMode };
        return (
          <HoverCard className="st-hover" content={<StepOrderCard step={step} />}>
            <PlotCell
              tone={SAMPLE_MOVEMENT_TONE[kind]}
              aria-label={`Sample ${sid}, round ${r.round}, position ${p} of ${total}. ${moved}. Hover for the sample order at this step; click to compare fitness on the samples up to here.`}
              {...pressable(() => setViewKeys({ samples: seedFromOrder(orderAtStep(r.selection, sid, p), selectMode) }))}
            >
              {p}
            </PlotCell>
          </HoverCard>
        );
      },
    };
  });

  return (
    // Tiles keep their size: a wide matrix scrolls, never squeezes.
    <div style={{ overflow: "auto", ...(maxHeight != null && { maxHeight }) }}>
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

// The sample order at one step, read only while its card is open.
function StepOrderCard({ step }: { step: Step }) {
  const sampleSet = useKeys().samples;
  const order = orderAtStep(step.selection, step.sampleId, step.position);
  const seedSet = seedFromOrder(order, step.selectMode);
  const isLoaded = sameSampleSet(sampleSet, seedSet);
  return (
    <>
      <div className="st-hover-head">
        {roundLabel(step.round)} · order at sample {fmtSampleTag(step.sampleId)} (step {step.position}/
        {step.selection.length})
      </div>
      <div className="st-hover-chips">
        {order.computed.map((sid) => (
          <span key={`c-${sid}`} className="st-chip computed" title={`${fmtSampleTag(sid)} — already computed`}>
            {sid}
          </span>
        ))}
        <span className="st-chip current" title={`${fmtSampleTag(order.current)} — measuring now`}>
          ▶{order.current}
        </span>
        {order.planned.map((sid) => (
          <span key={`p-${sid}`} className="st-chip planned" title={`${fmtSampleTag(sid)} — planned`}>
            {sid}
          </span>
        ))}
      </div>
      <div className="st-hover-foot">
        {order.computed.length} computed · {order.planned.length} planned —{" "}
        {isLoaded ? "loaded in fitness ✓" : `click to compare fitness on ${seedSet.length} samples`}
      </div>
    </>
  );
}
