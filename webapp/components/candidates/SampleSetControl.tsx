import { useState } from "react";
import type { MeasuredUnit, OverlapReading, ServedRound } from "@/lib/api/types";
import { fmtSampleTag, unitCount } from "@/lib/format";
import { cx } from "@/lib/cx";
import { setViewKeys, useKeys } from "@/lib/state/workspace";
import { overlapReads, roundLabel, sameSampleSet, toggleInSet } from "@/lib/derivations";
import { Button, Chip, ChipGroup, HoverCard, SegmentedControl, type Segment } from "@/components/ui";
import { SampleTrajectorySeries } from "@/components/dashboard/samples/SampleTrajectory";
import type { LoadMode } from "@/components/dashboard/samples/TrajectorySeriesView";

const LOAD_MODES: readonly Segment<LoadMode>[] = [
  { value: "measured", label: "measured only" },
  { value: "planned", label: "+ planned" },
];

export function SampleSetControl({
  rounds,
  universe,
  leftOut,
  overlap,
  unit,
}: {
  rounds: ServedRound[];
  universe: number[];
  leftOut: number[];
  overlap: OverlapReading | null;
  unit: MeasuredUnit;
}) {
  const sampleSet = useKeys().samples;
  const [detailOpen, setDetailOpen] = useState(false);
  const [load, setLoad] = useState<LoadMode>("measured");

  if (sampleSet == null) return null;

  const read = overlapReads(overlap) ? overlap : null;
  const draws = rounds
    .filter((r) => r.measured.length > 0)
    .map(({ round, measured }) => ({ round, measured, on: measured.every((id) => sampleSet.includes(id)) }));

  return (
    <div className="ss-control">
      <div className="ss-strip">
        {universe.map((sid) => {
          const on = sampleSet.includes(sid);
          const out = on && leftOut.includes(sid);
          const said = `Sample ${fmtSampleTag(sid)} — ${out ? "picked, left out: not every winner answered it" : on ? "picked" : "not picked"}`;
          return (
            <HoverCard key={sid} content={said}>
              <button
                type="button"
                className={cx("ss-cell", on && "on", out && "left-out")}
                aria-pressed={on}
                aria-label={said}
                onClick={() => setViewKeys({ samples: toggleInSet(sampleSet, [sid]) })}
              >
                {sid}
              </button>
            </HoverCard>
          );
        })}
      </div>

      <div className="ss-row">
        <Button className="ss-action" onClick={() => setViewKeys({ samples: universe })}>
          All measured
        </Button>
        <HoverCard content="Deselect every sample and build the set up one at a time. Press ∩ above to close the picker.">
          <Button className="ss-action" onClick={() => setViewKeys({ samples: [] })}>
            Off
          </Button>
        </HoverCard>
        {read != null && (
          <HoverCard
            content={`The ${unitCount(read.positions.length, unit)} C0 and each new best since have all answered — the one basis they can be differenced on, and what the overlap bars sit on until you replace it.`}
          >
            <Chip
              on={sameSampleSet(sampleSet, read.positions)}
              onClick={() => setViewKeys({ samples: read.positions })}
            >
              overlap · {read.positions.length}
            </Chip>
          </HoverCard>
        )}
        <ChipGroup label="round" showLabel>
          {draws.map(({ round, measured, on }) => (
            <Chip
              key={round}
              on={on}
              ariaLabel={`Round ${round} — ${unitCount(measured.length, unit)}`}
              title={`${unitCount(measured.length, unit)} measured in round ${round}`}
              onClick={() => {
                // A round picks its draw and the origin's panel, which every winner answers, and leaves with both.
                const picks = (draw: number[]) => [...draw, ...(overlap?.positions ?? [])];
                const others = draws.flatMap((d) => (d.on && d.round !== round ? picks(d.measured) : []));
                const ids = picks(measured).filter((id) => !on || sampleSet.includes(id));
                setViewKeys({ samples: toggleInSet(sampleSet, ids, others) });
              }}
            >
              {roundLabel(round)}
            </Chip>
          ))}
        </ChipGroup>
        <span className="ss-count">
          {sampleSet.length}/{universe.length}
        </span>
      </div>

      <button
        type="button"
        className="ss-detail-toggle"
        aria-expanded={detailOpen}
        onClick={() => setDetailOpen((v) => !v)}
      >
        {detailOpen ? "hide detail" : "pick a state in detail…"}
      </button>
      {detailOpen && (
        <div className="stack-6">
          <div className="ss-row">
            <span className="text-mono-xs">a square loads:</span>
            <SegmentedControl
              options={LOAD_MODES}
              value={load}
              onChange={setLoad}
              ariaLabel="What a square in the grid below stands for"
            />
          </div>
          <SampleTrajectorySeries
            rounds={rounds}
            load={load}
            maxHeight={200}
          />
        </div>
      )}
    </div>
  );
}
