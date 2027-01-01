import { useMemo } from "react";
import { type CellsResponse, HIT_SPREAD_LABELS, WALK_PLACE_LABELS, type WalkPlace } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { fitnessStyle } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { openView } from "@/lib/state/workspace";
import { SamplesTable, sampleRows, type SampleColumn, type SampleRow } from "@/components/measurements/SamplesTable";
import { Said, type Column } from "@/components/ui";

const SHOWN: readonly SampleColumn[] = ["id", "history", "fitness", "gain", "question", "answer"];

// Each served place's mark: layout, never a word.
const MARKS: Record<WalkPlace, { glyph: string; cls: string }> = {
  measured: { glyph: "✓", cls: "is-done" },
  just_measured: { glyph: "✓", cls: "is-done" },
  now: { glyph: "▶", cls: "is-now" },
  next: { glyph: "·", cls: "is-next" },
  queued: { glyph: "·", cls: "is-next" },
};

// As many as the badge holds: three lines of ten.
const TILES = 30;

// The samples table in the chat: while a run scores, in the order it walks them, the one being scored kept in view;
// at rest, most telling first. A press opens Samples.
export function WalkedSamples({ roster }: { roster: CellsResponse }) {
  const { dash } = useViewedDashboard();
  const walk = dash?.walk ?? null;
  const held = walk ? (dash?.held_call ?? null) : null;
  const rows = useMemo(() => sampleRows(roster), [roster]);
  const rowOf = new Map(rows.map((row) => [row.position, row]));
  const bare = roster.candidates.map(() => null);
  const walked: readonly SampleRow[] = walk
    ? walk.ids.map((position, at) => ({
        ...(rowOf.get(position) ?? { position, item: undefined, cells: bare }),
        key: `${at}:${position}`,
      }))
    : rows;
  const now = walk ? (walked[walk.cursor]?.key ?? null) : null;
  const placeOf = new Map(walked.map((row, at) => [row.key, walk?.places[at] ?? null]));
  const place: Column<SampleRow> = {
    id: "place",
    label: "Walk",
    width: "16ch",
    cell: ({ key }) => {
      const at = placeOf.get(key) ?? null;
      if (at === null) return null;
      return (
        <span className={cx("walk-place", MARKS[at].cls)}>
          <span aria-hidden="true">{MARKS[at].glyph}</span>{" "}
          {key === now && held !== null ? <Said tone={held.tone} label={held.label} detail={held.detail} /> : WALK_PLACE_LABELS[at]}
        </span>
      );
    },
  };

  return (
    <>
      <SamplesTable
        ariaLabel={walk ? "The samples this run walks" : "The samples, most telling first"}
        body={roster}
        rows={walked}
        show={SHOWN}
        lead={walk ? [place] : []}
        activeRowId={now}
        open={(cell) => openView("samples", cell?.answer ?? null)}
        maxHeight="calc(5.5 * var(--rows-row))"
      />
      <button type="button" className="samples-door" onClick={() => openView("samples")}>
        <span className="sample-tiles" aria-hidden="true">
          {rows.slice(0, TILES).map(({ key, item }) => (
            <i key={key} style={item?.mean_fitness == null ? undefined : fitnessStyle(item.mean_fitness)} />
          ))}
        </span>
        {roster.measured_samples > 0
          ? roster.hit_spreads.map(({ spread, n }) => `${n} ${HIT_SPREAD_LABELS[spread]}`).join(" · ")
          : `${rows.length} samples, none measured here yet`}
      </button>
    </>
  );
}
