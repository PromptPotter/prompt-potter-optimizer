import { type CellsResponse, type DatasetItem, HIT_SPREAD_LABELS } from "@/lib/api/types";
import { useViewedDashboard } from "@/lib/state/poll";
import { openView } from "@/lib/state/workspace";
import { measured } from "@/components/measurements/columns";
import { Roster } from "@/components/measurements/Roster";
import { DataTable, Said, type Column } from "@/components/ui";
import { fmtUnit, PLACEHOLDER } from "@/lib/format";
import { cx } from "@/lib/cx";

type SampleBucket = Exclude<DatasetItem["hit_spread"], "unmeasured">;

// A place in the walk (or, at rest, in the served ranking) and the roster's sample there, if it lists one.
type Place = { at: number; id: number; item: DatasetItem | undefined };

const placeId = (p: Place) => `${p.at}:${p.id}`;

// The roster as the run walks it: the sample being scored stays in view, and a press opens Samples.
function Walk({ roster }: { roster: CellsResponse }) {
  const { dash } = useViewedDashboard();
  const walk = dash?.walk ?? null;
  const cursor = walk?.cursor ?? -1;
  const held = walk ? (dash?.held_call ?? null) : null;
  const byId = new Map(roster.samples.map((it) => [it.position, it]));
  const places: Place[] = (walk?.ids ?? roster.samples.map((it) => it.position)).map((id, at) => ({ at, id, item: byId.get(id) }));
  const measuredSamples = roster.measured_samples;

  const columns: Column<Place>[] = [
    {
      id: "mark",
      label: "",
      width: "1.5em",
      cell: (p) => (
        <span className={cx("hsp-mark", `is-${toneAt(p.at, cursor)}`)} aria-hidden="true">
          {MARKS[toneAt(p.at, cursor)]}
        </span>
      ),
    },
    measured("sample", (p: Place) => p.id),
    measured("fitness", (p: Place) =>
      p.item ? { mean: p.item.mean_fitness, graded: p.item.n_measured, unit: roster.fitness_unit } : { estimate: null },
    ),
    {
      id: "place",
      label: walk ? "Walk" : "Rank",
      width: "minmax(8ch, 1fr)",
      cell: (p) => (
        <span className="hsp-tag" title={p.item?.query}>
          {p.at === cursor && held !== null ? (
            <Said tone={held.tone} label={held.label} detail={held.detail} />
          ) : (
            labelAt(p.at, cursor, p.item)
          )}
        </span>
      ),
    },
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

type Tone = "done" | "now" | "next" | "rank";

const MARKS: Record<Tone, string> = { done: "✓", now: "▶", next: "·", rank: "·" };

function toneAt(at: number, cursor: number): Tone {
  if (cursor < 0) return "rank";
  return at < cursor ? "done" : at === cursor ? "now" : "next";
}

// A paged, filtered roster parts position from rank, so a row the roster lacks has none to show.
function labelAt(at: number, cursor: number, item: DatasetItem | undefined): string {
  if (cursor < 0) return item === undefined ? PLACEHOLDER : `rank ${item.hard_sample_rank}`;
  if (at === cursor) return "scoring now";
  if (at === cursor - 1) return "just measured";
  if (at < cursor) return "measured";
  if (at === cursor + 1) return "next in line";
  return "queued";
}

function SpreadLine({ bucket, n }: { bucket: SampleBucket; n: number }) {
  return (
    <span className={cx("hsp-b", `is-${bucket}`)}>
      <span className="hsp-dot" aria-hidden="true" />
      <strong>{n}</strong> {HIT_SPREAD_LABELS[bucket]}
    </span>
  );
}
