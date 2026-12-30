import { useState } from "react";
import type { MeasuredUnit, ServedRound } from "@/lib/api/types";
import { fmtSampleTag, unitCount } from "@/lib/format";
import { cx } from "@/lib/cx";
import { setViewKeys, useKeys } from "@/lib/state/workspace";
import { roundLabel, toggleInSet } from "@/lib/derivations";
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
  unit,
}: {
  rounds: ServedRound[];
  universe: number[];
  leftOut: number[];
  unit: MeasuredUnit;
}) {
  const sampleSet = useKeys().samples;
  const [detailOpen, setDetailOpen] = useState(false);
  const [load, setLoad] = useState<LoadMode>("measured");

  if (sampleSet == null) return null;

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
        <ChipGroup label="round" showLabel>
          {draws.map(({ round, measured, on }) => (
            <Chip
              key={round}
              on={on}
              ariaLabel={`Round ${round} — ${unitCount(measured.length, unit)}`}
              title={`${unitCount(measured.length, unit)} measured in round ${round}`}
              onClick={() => {
                const others = draws.flatMap((d) => (d.on && d.round !== round ? d.measured : []));
                setViewKeys({ samples: toggleInSet(sampleSet, measured, others) });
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
