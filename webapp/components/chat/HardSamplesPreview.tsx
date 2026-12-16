import { type CellsResponse, type DatasetItem, HIT_SPREAD_LABELS, WALK_PLACE_LABELS, type WalkPlace } from "@/lib/api/types";
import { useViewedDashboard } from "@/lib/state/poll";
import { openView } from "@/lib/state/workspace";
import { measured } from "@/components/measurements/columns";
import { Roster } from "@/components/measurements/Roster";
import { DataTable, Said, type Column } from "@/components/ui";
import { fmtUnit } from "@/lib/format";
import { cx } from "@/lib/cx";

type SampleBucket = Exclude<DatasetItem["hit_spread"], "unmeasured">;

// A row of the walk (or, at rest, of the served ranking), its served place in the walk, and the
// roster's sample there, if it lists one.
type Place = { at: number; id: number; place: WalkPlace | null; item: DatasetItem | undefined };

const placeId = (p: Place) => `${p.at}:${p.id}`;

// The roster as the run walks it: the sample being scored stays in view, and a press opens Samples.
function Walk({ roster }: { roster: CellsResponse }) {
  const { dash } = useViewedDashboard();
  const walk = dash?.walk ?? null;
  const cursor = walk?.cursor ?? -1;
  const held = walk ? (dash?.held_call ?? null) : null;
  const byId = new Map(roster.samples.map((it) => [it.position, it]));
  const places: Place[] = walk
    ? walk.ids.map((id, at) => ({ at, id, place: walk.places[at] ?? null, item: byId.get(id) }))
    : roster.samples.map((item, at) => ({ at, id: item.position, place: null, item }));
  const measuredSamples = roster.measured_samples;

  const columns: Column<Place>[] = [
    {
      id: "mark",
      label: "",
      width: "1.5em",
      cell: ({ place }) =>
        place === null ? (
          <span className="hsp-mark" aria-hidden="true">·</span>
        ) : (
          <span className={cx("hsp-mark", MARKS[place].cls)} aria-hidden="true">
            {MARKS[place].glyph}
          </span>
        ),
    },
    measured("sample", (p: Place) => p.id),
    measured("fitness", (p: Place) =>
      p.item ? { mean: p.item.mean_fitness, graded: p.item.n_measured, unit: roster.fitness_unit } : { estimate: null },
    ),
    walk
      ? {
          id: "place",
          label: "Walk",
          width: "minmax(8ch, 1fr)",
          cell: (p) => (
            <span className="hsp-tag" title={p.item?.query}>
              {p.at === cursor && held !== null ? (
                <Said tone={held.tone} label={held.label} detail={held.detail} />
              ) : (
                p.place && WALK_PLACE_LABELS[p.place]
              )}
            </span>
          ),
        }
      : measured("rank", (p: Place) => p.item?.hard_sample_rank ?? null),
  ];

  return (
    <div className="hsp-walk">
      <DataTable
        className="hsp-rows"
        ariaLabel={walk ? "The samples this run walks" : "The samples, hardest first"}
        columns={columns}
        rows={places}
        getRowId={placeId}
        activeRowId={places[cursor] ? placeId(places[cursor]) : null}
        onRowClick={() => openView("samples")}
        maxHeight="calc(4 * var(--rows-row))"
      />
      <button
        type="button"
        className="hsp-spread"
        onClick={() => openView("samples")}
        title={
          measuredSamples > 0
            ? `${measuredSamples} of ${roster.samples.length} rows measured in this scope - open Samples`
            : `${roster.samples.length} rows - open Samples`
        }
      >
        {measuredSamples > 0 ? (
          <>
            <SpreadLine bucket="never" n={roster.never_hit} />
            <SpreadLine bucket="partly" n={roster.partly_hit} />
            <SpreadLine bucket="always" n={roster.always_hit} />
          </>
        ) : (
          <span className="hsp-of">
            {roster.samples.length} rows, none measured here yet
            {roster.fitness_unit && roster.mean_fitness != null ? ` · ${fmtUnit(roster.fitness_unit, roster.mean_fitness)} elsewhere` : ""}
          </span>
        )}
      </button>
    </div>
  );
}

// A preset of the viewed unit's roster: its states are `Roster`'s, a failed re-read said above the kept rows.
export function HardSamplesPreview() {
  return <Roster>{(roster) => <Walk roster={roster} />}</Roster>;
}

// Each served place's mark: layout, never a word.
const MARKS: Record<WalkPlace, { glyph: string; cls: string }> = {
  measured: { glyph: "✓", cls: "is-done" },
  just_measured: { glyph: "✓", cls: "is-done" },
  now: { glyph: "▶", cls: "is-now" },
  next: { glyph: "·", cls: "is-next" },
  queued: { glyph: "·", cls: "is-next" },
};

function SpreadLine({ bucket, n }: { bucket: SampleBucket; n: number }) {
  return (
    <span className={cx("hsp-b", `is-${bucket}`)}>
      <span className="hsp-dot" aria-hidden="true" />
      <strong>{n}</strong> {HIT_SPREAD_LABELS[bucket]}
    </span>
  );
}
