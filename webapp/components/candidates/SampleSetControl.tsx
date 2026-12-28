import { useState } from "react";
import type { MeasuredUnit, OverlapReading, SampleCoverage, ServedRound } from "@/lib/api/types";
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
  coverage,
  overlap,
  unit,
}: {
  rounds: ServedRound[];
  coverage: SampleCoverage | null;
  overlap: OverlapReading | null;
  unit: MeasuredUnit;
}) {
  const sampleSet = useKeys().samples;
  const [detailOpen, setDetailOpen] = useState(false);
  const [load, setLoad] = useState<LoadMode>("measured");

  if (sampleSet == null || coverage == null) return null;

  const universe = coverage.samples.map((s) => s.sample_id);
  const measuring = rounds.filter((r) => r.measured.length > 0);
  const inSet = new Set(sampleSet);
  const read = overlapReads(overlap) ? overlap : null;
  const shared = new Set(read?.positions ?? []);

  return (
    <div className="ss-control">
      <div className="ss-strip">
        {coverage.samples.map(({ sample_id: sid, in_every_round: inEveryRound, said }) => {
          const on = inSet.has(sid);
          // The served set is another read's fact (`overlap`): its clause joins the served sentence here.
          const note = said.label + (shared.has(sid) ? " On the served set: C0 and each new best since answered it." : "");
          return (
            // Three facts, three channels (fill, opacity, underline) — more than a `Chip` carries.
            <HoverCard
              key={sid}
              content={`Sample ${fmtSampleTag(sid)} — ${on ? "in" : "not in"} the overlap set. ${note}`}
            >
              <button
                type="button"
                className={cx("ss-cell", on && "on", inEveryRound && "in-every-round", shared.has(sid) && "shared")}
                aria-pressed={on}
                aria-label={`Sample ${sid} — ${on ? "in" : "not in"} the overlap set. ${note}`}
                onClick={() => setViewKeys({ samples: toggleInSet(sampleSet, sid) })}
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
          {measuring.map(({ round, measured }) => (
            <Chip
              key={round}
              on={sameSampleSet(sampleSet, measured)}
              ariaLabel={`Round ${round} — ${unitCount(measured.length, unit)}`}
              title={`${unitCount(measured.length, unit)} measured in round ${round}`}
              onClick={() => setViewKeys({ samples: measured })}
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
            columns={coverage.first_measured}
            load={load}
            maxHeight={200}
          />
        </div>
      )}
    </div>
  );
}
