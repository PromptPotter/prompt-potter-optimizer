import { type CellsResponse, DELTA_STATE_LABEL, HEATMAP_SCOPE_LABELS, HIT_SPREAD_LABELS, type HitSpread } from "@/lib/api/types";
import type { CellsPreset } from "@/lib/hooks/useCells";
import { useSampleRows } from "@/lib/hooks/useSampleRows";
import { setDevice, useDevice } from "@/lib/state/view-state";
import { choose, NONE_VIEWED } from "@/lib/state/workspace";
import { Button, Pane, SegmentedControl, Switch, ToolbarSpacer } from "@/components/ui";
import { chartSamples } from "@/lib/state/arrangement";
import { SamplesTable, type SampleColumn } from "./SamplesTable";

// The pickable scopes: the viewed cycle's own cells, named as every other pane of it names them, or every campaign's.
const SCOPES = (["cycle", "dataset"] as const).map((value) => ({ value, label: HEATMAP_SCOPE_LABELS[value] }));

const ROSTER: readonly SampleColumn[] = ["rank", "id", "history", "fitness", "gain", "hardness", "spread", "question", "answer"];
const ONE_CANDIDATES: readonly SampleColumn[] = ["rank", "id", "fitness", "question", "answer", "said"];

// What the rows are of, and whatever keeps some of them out.
const factsOf = (body: CellsResponse) =>
  [
    `${body.measured_samples} measured`,
    `${body.total_measurements} answers`,
    body.unmeasured_samples > 0 && `${body.unmeasured_samples} not yet`,
    body.mean_fitness_text !== null && `${body.mean_fitness_text} mean fitness`,
    body.ruler.state !== "fitted" && DELTA_STATE_LABEL[body.ruler.state],
    // Cells no campaign's criterion grades: served counted, never graded here.
    body.ungraded_measurements > 0 && `${body.ungraded_measurements} ungraded answers`,
    // A campaign whose records could not be read: its cells are among the ungraded.
    ...Object.entries(body.unreadable_campaigns).map(([id, why]) => `${id} unreadable (${why})`),
  ]
    .filter(Boolean)
    .join(" · ");

// A list of questions: the whole run's, or a round's or a candidate's own (`preset`). A press on an answer opens it.
export function SamplesPane({ preset = {} }: { preset?: CellsPreset }) {
  const { read, view, setView, body, rows, shown, show } = useSampleRows(preset);
  const folded = useDevice("foldedColumns");
  const whole = preset.scope === undefined;
  const spreads = [
    { value: "all" as const, label: "All" },
    ...(body?.hit_spreads ?? []).map(({ spread, n }) => ({ value: spread, label: `${n} ${HIT_SPREAD_LABELS[spread]}` })),
  ];
  return (
    <Pane
      read={read}
      subject="the samples"
      unasked={NONE_VIEWED}
      toolbar={
        <>
          <SegmentedControl<HitSpread | "all">
            ariaLabel="Which samples"
            className="samples-which"
            value={shown.spread ?? "all"}
            onChange={(v) => show({ spread: v === "all" ? null : v })}
            options={spreads}
          />
          <ToolbarSpacer />
          {/* A chart reads the viewed cycle's own questions, as the run's list does. */}
          {whole && view.scope === "cycle" && (
            <Button
              variant="ghost"
              title="Read the chart on the samples listed here"
              disabled={rows.every(({ item }) => item.n_asked === 0)}
              onClick={() => chartSamples(rows.filter(({ item }) => item.n_asked > 0).map((row) => row.position))}
            >
              Chart these
            </Button>
          )}
        </>
      }
    >
      {body && (
        <div className="samples">
          <SamplesTable
            ariaLabel="Samples, by candidate"
            body={body}
            rows={rows}
            show={body.candidates.length === 1 ? ONE_CANDIDATES : ROSTER}
            activeRowId={shown.last === null ? null : String(shown.last)}
            open={(cell) => {
              if (!cell) return;
              show({ last: cell.position });
              choose({ kind: "question", of: cell.answer });
            }}
            reorder={(rankedBy) => setView({ ...view, rankedBy })}
            folds={{
              flipped: folded,
              flip: (id) => setDevice({ foldedColumns: folded.includes(id) ? folded.filter((f) => f !== id) : [...folded, id] }),
            }}
            empty="No samples here yet."
          />
          <footer className="samples-foot">
            {whole && <SegmentedControl ariaLabel="Whose answers" value={view.scope} onChange={(scope) => setView({ ...view, scope })} options={SCOPES} />}
            <span className="samples-hide">
              <Switch checked={shown.hideUnmeasured} label="Hide unmeasured" onChange={() => show({ hideUnmeasured: !shown.hideUnmeasured })} />
              Hide unmeasured
            </span>
            <span className="samples-facts">{factsOf(body)}</span>
          </footer>
        </div>
      )}
    </Pane>
  );
}
