import { useContext, useState } from "react";
import type { View } from "@/lib/address";
import {
  type CellCandidate,
  type CellRow,
  type CellStatus,
  type DatasetItem,
  type HardSamplesScope,
  DELTA_STATE_LABEL,
  HARD_SAMPLE_ORDER_LABELS,
  HEATMAP_SCOPE_LABELS,
  HIT_SPREAD_LABELS,
  SAMPLE_STATUS_LABELS,
} from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { fmtLogits, PLACEHOLDER } from "@/lib/format";
import { fitnessStyle } from "@/lib/derivations";
import { useCells, useCellsSubject, type CellsPreset } from "@/lib/hooks/useCells";
import { shownData } from "@/lib/hooks/useRead";
import { setViewState, useViewState, type SubjectView } from "@/lib/state/view-state";
import { keyView, openView } from "@/lib/state/workspace";
import {
  Chip,
  DataTable,
  IconMore,
  Matrix,
  Menu,
  MenuCheck,
  MenuRadioGroup,
  MenuSep,
  Pane,
  SegmentedControl,
  SideDock,
  ToolbarSpacer,
  tableItems,
  useRowFlips,
  type Column,
  type MatrixCell,
  type RowGroup,
} from "@/components/ui";
import { SampleTrajectory } from "@/components/dashboard/samples/SampleTrajectory";
import { measured } from "./columns";
import { Fitness, OpenedCell } from "./OpenedCell";

type By = SubjectView["samples"]["by"];

// `groupBy` fixes the arrangement: unset, it is the one the operator last chose on the cycle.
interface MeasurementsPreset extends CellsPreset {
  groupBy?: By;
}

const ARRANGED = [
  { value: "sample", label: "Sample" },
  { value: "candidate", label: "Candidate" },
  { value: "none", label: "None" },
  { value: "matrix", label: "Matrix" },
] as const;

type StatusPick = CellStatus | "all";
const STATUSES: { value: StatusPick; label: string }[] = [
  { value: "all", label: "All" },
  ...wordKeys(SAMPLE_STATUS_LABELS).map((value) => ({
    value,
    label: SAMPLE_STATUS_LABELS[value],
  })),
];

// The pickable scopes: the viewed cycle's own cells, named as every other pane of it names them, or every campaign's.
const SCOPES = (["cycle", "dataset"] as const).map((value) => ({
  value,
  label: HEATMAP_SCOPE_LABELS[value],
}));

const ORDERS = wordKeys(HARD_SAMPLE_ORDER_LABELS).map((value) => ({
  value,
  label: HARD_SAMPLE_ORDER_LABELS[value],
}));

const NO_SAMPLES: DatasetItem[] = [];
const NO_CANDIDATES: CellCandidate[] = [];
const NO_CELLS: CellRow[] = [];

const cellId = (c: CellRow) => `${c.candidate}\u001f${c.position}`;

function SampleHeader({ it }: { it: DatasetItem }) {
  return (
    <span className="ms-group-line">
      <span className="ms-rank">#{it.hard_sample_rank}</span>
      <span className="ms-sid">s{it.position}</span>
      <span className="ms-query" title={it.query}>
        {it.query}
      </span>
      <span className="ms-dim">
        {it.hit_spread === "parted" && it.n_measured === 0 ? HIT_SPREAD_LABELS.parted : `${it.n_measured}/${it.n_asked} graded`}
      </span>
      <Fitness value={it.mean_fitness} text={it.mean_fitness_text} />
      <span className="ms-dim" title="Difficulty δ on the ruler (higher = harder)">
        {it.delta == null ? it.delta_label : `δ ${fmtLogits(it.delta)}`}
      </span>
    </span>
  );
}

function CandidateHeader({ c, n }: { c: CellCandidate; n: number }) {
  return (
    <span className="ms-group-line">
      <span className="ms-rank">{c.label}</span>
      {c.round != null && <span className="ms-dim">round {c.round}</span>}
      {c.live && <span className="ms-live">live</span>}
      <span className="ms-dim">{n} cells</span>
    </span>
  );
}

// A pressed cell opens beside its own list, in the shell's side panel, kept in the key of the view *keyed* the list
// is, or here for a list inside a document. Where there is no panel every list opens it in the Samples view, and one a
// link opened in another steps and closes where it stands.
export function MeasurementsPane({ preset = {}, keyed }: { preset?: MeasurementsPreset; keyed?: View }) {
  const beside = useContext(SideDock) !== undefined;
  const subject = useCellsSubject(preset);
  // Another candidate's list opens none of this one's.
  const list = [subject, preset.round, preset.candidateId].join("/");
  const [held, hold] = useState<{ list: string; answer: string | null } | null>(null);
  const cell = keyed ? keyed.key : beside && held?.list === list ? held.answer : null;
  const open = (answer: string | null) => {
    if (!beside) openView(keyed && cell !== null ? keyed.family : "samples", answer);
    else if (keyed) keyView(keyed.family, answer);
    else hold({ list, answer });
  };
  const shown = useViewState(subject, "samples");
  const show = (patch: Partial<SubjectView["samples"]>) => setViewState(subject, { samples: { ...shown, ...patch } });
  const by = preset.groupBy ?? shown.by;
  const bySample = by === "sample" || by === "matrix";

  const { datasetName, read, view, setView } = useCells(preset, shown.status ?? undefined);
  const body = shownData(read);
  const samples = (body?.samples ?? NO_SAMPLES).filter((it) => !bySample || !shown.hideUnmeasured || it.hit_spread !== "unmeasured");
  const candidates = body?.candidates ?? NO_CANDIDATES;
  const cells = body?.cells ?? NO_CELLS;
  const unit = body?.unit ?? null;
  const candidateOf = new Map(candidates.map((c) => [c.key, c]));

  // A group's header already names what every row under it shares, so its column is not picked.
  const columns: Column<CellRow>[] = [
    ...(by === "sample" ? [] : [measured("sample", (c: CellRow) => c.position)]),
    ...(by === "candidate"
      ? []
      : [measured("candidate", (c: CellRow) => ({ label: candidateOf.get(c.candidate)?.label ?? PLACEHOLDER }))]),
    measured("fitness", (c: CellRow) => ({ cell: c, unit })),
    {
      id: "predicted",
      label: "Predicted",
      width: "minmax(0, 3fr)",
      cell: (c) => <span title={c.predicted}>{c.predicted || PLACEHOLDER}</span>,
    },
  ];

  // Served rows bucketed under their sample or candidate, each bucket in the order served.
  const under = (keyOf: (c: CellRow) => string) => {
    const by = new Map<string, CellRow[]>();
    for (const c of cells) by.set(keyOf(c), [...(by.get(keyOf(c)) ?? []), c]);
    return by;
  };
  const groups = ((): RowGroup<CellRow>[] | null => {
    if (unit === null) return null;
    if (by === "sample") {
      const rows = under((c) => String(c.position));
      return samples.map((it) => ({
        key: `sample:${it.position}`,
        header: <SampleHeader it={it} />,
        rows: rows.get(String(it.position)) ?? [],
      }));
    }
    if (by !== "candidate") return null;
    const rows = under((c) => c.candidate);
    return candidates.map((c) => {
      const own = rows.get(c.key) ?? [];
      return { key: `candidate:${c.key}`, header: <CandidateHeader c={c} n={own.length} />, rows: own };
    });
  })();

  // Prev and next step over the rows the table draws: a folded group's are not among them.
  const records = groups ? { groups } : { rows: cells };
  const expandedByDefault = by !== "sample";
  const { flipped } = useRowFlips(subject);
  const walk = tableItems(records, cellId, flipped, expandedByDefault).flatMap((it) => (it.kind === "row" ? [it.row] : []));
  const openIdx = cell === null ? -1 : walk.findIndex((c) => c.answer === cell);
  const opened = openIdx >= 0 ? walk[openIdx]! : null;

  // The scope and key the rows were read under, off the server's echo — never the pick, which moves first.
  const scope: HardSamplesScope = body?.scope ?? preset.scope ?? view.scope;
  const ranked = bySample ? (body?.order ?? null) : null;

  // Every choice that moves the numbers below is named here, so none hides behind the ⋯ menu.
  const summary = [
    datasetName,
    HEATMAP_SCOPE_LABELS[scope],
    by === "none" ? null : by === "matrix" ? "sample × candidate" : `by ${by}`,
    ranked ? `ranked by ${HARD_SAMPLE_ORDER_LABELS[ranked].toLowerCase()}` : null,
    `${samples.length} samples`,
    body ? `${body.total_measurements} graded cells` : null,
    body?.parted_measurements ? `${body.parted_measurements} graded by an earlier evaluator, in no mean` : null,
    // Cells no campaign's criterion grades: served counted, never graded here.
    body?.ungraded_measurements ? `${body.ungraded_measurements} ungraded cells` : null,
    // A campaign whose records could not be read: its cells are among the ungraded.
    ...Object.entries(body?.unreadable_campaigns ?? {}).map(([id, why]) => `${id} unreadable (${why})`),
    body ? (body.ruler.state === "fitted" ? `δ ruler ${body.ruler.calibration_model}` : DELTA_STATE_LABEL[body.ruler.state]) : null,
    body?.mean_fitness_text != null
      ? `${body.mean_fitness_text} mean fitness`
      : null,
    body ? `${body.measured_samples} measured · ${body.unmeasured_samples} unmeasured` : null,
  ]
    .filter(Boolean)
    .join(" · ");

  const detail = cell === null || !body ? null : {
    // Written anew by each press, so the same cell pressed again comes on top.
    subject: keyed ?? held,
    label: opened ? `Sample ${opened.position}` : "Sample",
    step: {
      hasPrev: openIdx > 0,
      hasNext: openIdx >= 0 && openIdx < walk.length - 1,
      onStep: (shift: -1 | 1) => {
        const next = walk[openIdx + shift];
        if (next) open(next.answer);
      },
    },
    onClose: () => open(null),
    children: <OpenedCell answer={cell} gradedAt={(opened && candidateOf.get(opened.candidate)?.graded_at) ?? null} />,
  };

  // The choices this mount offers: a preset's own are fixed, so they are not among them.
  const choices = (close: () => void) => [
    preset.groupBy === undefined && (
      <MenuRadioGroup
        key="by"
        label="Group by"
        value={by}
        options={ARRANGED}
        onChange={(v) => {
          show({ by: v });
          close();
        }}
      />
    ),
    preset.scope === undefined && (
      <MenuRadioGroup
        key="scope"
        label="Data scope"
        value={view.scope}
        options={SCOPES}
        onChange={(v) => {
          setView({ ...view, scope: v });
          close();
        }}
      />
    ),
    ranked && (
      <MenuRadioGroup
        key="order"
        label="Rank samples by"
        value={view.rankedBy ?? ranked}
        options={ORDERS}
        onChange={(v) => {
          setView({ ...view, rankedBy: v });
          close();
        }}
      />
    ),
    bySample && (
      <MenuCheck key="unmeasured" on={shown.hideUnmeasured} onClick={() => show({ hideUnmeasured: !shown.hideUnmeasured })}>
        Hide unmeasured
      </MenuCheck>
    ),
  ].filter((choice) => choice !== false && choice !== null);

  const toolbar = (
    <>
      <SegmentedControl
        ariaLabel="Cell status"
        value={shown.status ?? "all"}
        onChange={(v) => show({ status: v === "all" ? null : v })}
        options={STATUSES}
      />
      <ToolbarSpacer />
      {choices(() => {}).length > 0 && (
        <Menu
          renderTrigger={({ open, toggle }) => (
            <Chip icon on={open} expanded={open} ariaLabel="More measurement options" onClick={toggle}>
              <IconMore />
            </Chip>
          )}
        >
          {({ close }) => choices(close).flatMap((choice, i) => (i === 0 ? [choice] : [<MenuSep key={i} />, choice]))}
        </Menu>
      )}
    </>
  );

  const cellAt = new Map(by === "matrix" ? cells.map((c) => [cellId(c), c]) : []);
  // One cell of the matrix: a graded one wears `fitnessStyle`'s shade and says its grade; an errored
  // one is `x`, an unscored one `?`, and a pair nothing measured draws no cell.
  const matrixCell = (position: string, candidate: string): MatrixCell | null => {
    const c = cellAt.get(`${candidate}\u001f${position}`);
    if (c === undefined || unit === null) return null;
    const grade = c.fitness_text;
    return {
      label: [candidateOf.get(candidate)?.label, `s${position}`, SAMPLE_STATUS_LABELS[c.status], grade].filter(Boolean).join(" · "),
      mark: grade ?? (c.status === "ERR" ? "x" : "?"),
      ...(c.fitness != null && { shade: fitnessStyle(c.fitness) }),
      current: c.answer === cell,
      press: () => open(c.answer),
    };
  };

  // A 404 answers no cells yet: a landed read with none is the table's empty, never a wait.
  return (
    <Pane toolbar={toolbar} detail={detail} read={read} subject="the measurements">
      <div className="ms-body">
        <p className="ms-summary">{summary}</p>
        {by === "matrix" ? (
          <Matrix
            ariaLabel="Measured cells, sample by candidate"
            corner="Sample"
            rows={samples.map((it) => ({
              key: String(it.position),
              title: it.query,
              label: (
                <>
                  <span className="ms-rank">#{it.hard_sample_rank}</span>
                  <span className="ms-sid">s{it.position}</span>
                  {unit && <Fitness value={it.mean_fitness} text={it.mean_fitness_text} />}
                </>
              ),
            }))}
            columns={candidates.map((c) => ({ key: c.key, label: c.label, title: c.label }))}
            cell={matrixCell}
            empty="No measured cells here yet."
          />
        ) : (
          <DataTable
            ariaLabel="Measured cells"
            columns={columns}
            {...records}
            subject={subject}
            rowCount={body?.total_measurements}
            getRowId={cellId}
            activeRowId={opened && cellId(opened)}
            onRowClick={(c) => open(c.answer)}
            expandedByDefault={expandedByDefault}
            empty="No measured cells here yet."
          />
        )}
        {by === "matrix" && preset.address === undefined && <SampleTrajectory />}
      </div>
    </Pane>
  );
}
