import { useContext, useMemo, useState } from "react";
import type { View } from "@/lib/address";
import { type CellsResponse, DELTA_STATE_LABEL, HEATMAP_SCOPE_LABELS, HIT_SPREAD_LABELS, type HitSpread } from "@/lib/api/types";
import { useCells, useCellsSubject, type CellsPreset } from "@/lib/hooks/useCells";
import { shownData } from "@/lib/hooks/useRead";
import { setDevice, setViewState, useDevice, useViewState, type SubjectView } from "@/lib/state/view-state";
import { keyView, NONE_VIEWED, openView } from "@/lib/state/workspace";
import { Pane, SegmentedControl, SideDock, Switch, ToolbarSpacer } from "@/components/ui";
import { OpenedCell } from "./OpenedCell";
import { answerOf, SamplesTable, sampleRows, type SampleColumn, type SampleRow } from "./SamplesTable";

// The pickable scopes: the viewed cycle's own cells, named as every other pane of it names them, or every campaign's.
const SCOPES = (["cycle", "dataset"] as const).map((value) => ({ value, label: HEATMAP_SCOPE_LABELS[value] }));

const ROSTER: readonly SampleColumn[] = ["rank", "id", "history", "fitness", "gain", "hardness", "spread", "question", "answer"];
const ONE_CANDIDATES: readonly SampleColumn[] = ["rank", "id", "fitness", "question", "answer", "said"];
const NO_ROWS: SampleRow[] = [];

// What the rows are of, and whatever keeps some of them out.
const factsOf = (body: CellsResponse) =>
  [
    `${body.measured_samples} measured`,
    body.unmeasured_samples > 0 && `${body.unmeasured_samples} not yet`,
    body.mean_fitness_text !== null && `${body.mean_fitness_text} mean fitness`,
    body.ruler.state !== "fitted" && DELTA_STATE_LABEL[body.ruler.state],
    // Cells no campaign's criterion grades: served counted, never graded here.
    body.ungraded_measurements > 0 && `${body.ungraded_measurements} ungraded cells`,
    // A campaign whose records could not be read: its cells are among the ungraded.
    ...Object.entries(body.unreadable_campaigns).map(([id, why]) => `${id} unreadable (${why})`),
  ]
    .filter(Boolean)
    .join(" · ");

// A pressed answer opens beside its own list, in the shell's side panel, kept in the key of the view *keyed* the list
// is, or here for a list inside a document. Where there is no panel every list opens it in the Samples view, and one a
// link opened in another steps and closes where it stands.
export function SamplesPane({ preset = {}, keyed }: { preset?: CellsPreset; keyed?: View }) {
  const beside = useContext(SideDock) !== undefined;
  const subject = useCellsSubject(preset);
  // Another candidate's list opens none of this one's.
  const list = [subject, preset.round, preset.candidateId].join("/");
  const [held, hold] = useState<{ list: string; answer: string | null } | null>(null);
  const answer = keyed ? keyed.key : beside && held?.list === list ? held.answer : null;
  const open = (to: string | null) => {
    if (!beside) openView(keyed && answer !== null ? keyed.family : "samples", to);
    else if (keyed) keyView(keyed.family, to);
    else hold({ list, answer: to });
  };

  const shown = useViewState(subject, "samples");
  const show = (patch: Partial<SubjectView["samples"]>) => setViewState(subject, { samples: { ...shown, ...patch } });
  const folded = useDevice("foldedColumns");
  const { read, view, setView } = useCells(preset);
  const body = shownData(read);
  const all = useMemo(() => (body ? sampleRows(body) : NO_ROWS), [body]);
  const rows = all.filter(({ item }) =>
    shown.spread === null ? !shown.hideUnmeasured || item!.n_asked > 0 : item!.hit_spread === shown.spread,
  );

  const opened = rows.find((row) => row.cells.some((c) => c?.answer === answer)) ?? null;
  const at = answer === null || opened === null ? null : opened.cells.findIndex((c) => c?.answer === answer);
  // Prev and next step over the rows drawn that hold an answer, keeping to the candidate being read.
  const walk = rows.filter((row) => answerOf(row, at) !== null);
  const place = opened === null ? -1 : walk.indexOf(opened);
  const detail = answer === null || !body ? null : {
    // Written anew by each press, so the same cell pressed again comes on top.
    subject: keyed ?? held,
    label: opened ? `Sample ${opened.position}` : "Sample",
    step: {
      hasPrev: place > 0,
      hasNext: place >= 0 && place < walk.length - 1,
      onStep: (shift: -1 | 1) => {
        const next = walk[place + shift];
        if (next) open(answerOf(next, at)?.answer ?? null);
      },
    },
    onClose: () => open(null),
    children: <OpenedCell answer={answer} gradedAt={at === null ? null : (body.candidates[at]?.graded_at ?? null)} />,
  };

  const spreads = [
    { value: "all" as const, label: "All" },
    ...(body?.hit_spreads ?? []).map(({ spread, n }) => ({ value: spread, label: `${n} ${HIT_SPREAD_LABELS[spread]}` })),
  ];
  return (
    <Pane
      detail={detail}
      read={read}
      subject="the samples"
      unasked={NONE_VIEWED}
      toolbar={
        <>
          <SegmentedControl<HitSpread | "all">
            ariaLabel="Which samples"
            value={shown.spread ?? "all"}
            onChange={(v) => show({ spread: v === "all" ? null : v })}
            options={spreads}
          />
          <ToolbarSpacer />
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
            at={at}
            activeRowId={opened?.key ?? null}
            open={(cell) => cell && open(cell.answer)}
            reorder={(rankedBy) => setView({ ...view, rankedBy })}
            folds={{
              flipped: folded,
              flip: (id) => setDevice({ foldedColumns: folded.includes(id) ? folded.filter((f) => f !== id) : [...folded, id] }),
            }}
            empty="No samples here yet."
          />
          <footer className="samples-foot">
            {preset.scope === undefined && (
              <SegmentedControl ariaLabel="Whose answers" value={view.scope} onChange={(scope) => setView({ ...view, scope })} options={SCOPES} />
            )}
            <span className="samples-hide">
              <Switch
                checked={shown.hideUnmeasured}
                label="Hide unmeasured"
                onChange={() => show({ hideUnmeasured: !shown.hideUnmeasured })}
              />
              Hide unmeasured
            </span>
            <span className="samples-facts">{factsOf(body)}</span>
          </footer>
        </div>
      )}
    </Pane>
  );
}
