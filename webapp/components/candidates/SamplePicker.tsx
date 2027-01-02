import { useState } from "react";
import { SampleTrajectory } from "@/components/dashboard/samples/SampleTrajectory";
import { Chip, ChipGroup } from "@/components/ui";
import { sampleSet } from "@/lib/address";
import { HIT_SPREAD_LABELS, type ServedDashboard } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { roundLabel, toggleInSet } from "@/lib/derivations";
import { fmtSampleTag } from "@/lib/format";
import { useCells } from "@/lib/hooks/useCells";
import { shownData } from "@/lib/hooks/useRead";
import { setChart } from "@/lib/state/arrangement";
import { useChart } from "@/lib/state/chart";

const OWN = { scope: "cycle" } as const;

// A chart's questions, picked by number or by a set of them: how often they were hit, or the round that asked them.
export function SamplePicker({ dash: { rounds } }: { dash: ServedDashboard }) {
  const { id, samples } = useChart();
  const [ordered, setOrdered] = useState(false);
  const cells = shownData(useCells(OWN).read);
  const picked = samples ?? [];
  const pick = (next: readonly number[]) => setChart(id, { samples: next.length === 0 ? null : sampleSet(next) });
  const universe = sampleSet(rounds.flatMap((r) => r.measured));

  const hit = (cells?.hit_spreads ?? []).map(({ spread }) => ({
    label: HIT_SPREAD_LABELS[spread],
    ids: (cells?.samples ?? []).filter((s) => s.hit_spread === spread && universe.includes(s.position)).map((s) => s.position),
  }));
  const sets = [...hit, ...rounds.map(({ round, measured }) => ({ label: roundLabel(round), ids: measured }))]
    .filter(({ ids }) => ids.length > 0)
    .map((set) => ({ ...set, on: set.ids.every((s) => picked.includes(s)) }));

  return (
    <div className="sample-picker">
      <div className="sample-strip">
        {universe.map((sample) => {
          const on = picked.includes(sample);
          return (
            <button
              key={sample}
              type="button"
              className={cx("sample-pick", on && "on")}
              aria-pressed={on}
              aria-label={`Sample ${fmtSampleTag(sample)}`}
              onClick={() => pick(toggleInSet(picked, [sample]))}
            >
              {sample}
            </button>
          );
        })}
      </div>
      <ChipGroup label="Sets of questions">
        <Chip onClick={() => pick(universe)}>All</Chip>
        <Chip onClick={() => pick([])}>None</Chip>
        {sets.map(({ label, ids, on }) => (
          <Chip
            key={label}
            on={on}
            title={`${ids.length} questions`}
            onClick={() => pick(toggleInSet(picked, ids, sets.flatMap((s) => (s.on && s.label !== label ? s.ids : []))))}
          >
            {label}
          </Chip>
        ))}
        <Chip on={ordered} onClick={() => setOrdered(!ordered)}>
          in the order asked
        </Chip>
        <span className="text-mono-xs">
          {picked.length} of {universe.length}
        </span>
      </ChipGroup>
      {ordered && <SampleTrajectory rounds={rounds} />}
    </div>
  );
}
