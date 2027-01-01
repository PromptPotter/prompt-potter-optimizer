import {
  type CellRow,
  type CellsResponse,
  type DatasetItem,
  type HardSampleOrder,
  HARD_SAMPLE_ORDER_LABELS,
  HIT_SPREAD_LABELS,
  SAMPLE_STATUS_LABELS,
  THETA_CAVEAT_INFO,
} from "@/lib/api/types";
import { fitnessInk, fitnessStyle } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { DataTable, Strip, stripWidth, type Column } from "@/components/ui";
import { Verdict } from "./OpenedCell";

// A sample and its answers, one place per candidate, null where that candidate was not asked it. A run's walk may name
// a sample the read lists nothing of.
export interface SampleRow {
  key: string;
  position: number;
  item: DatasetItem | undefined;
  cells: readonly (CellRow | null)[];
}

export type SampleColumn = "rank" | "id" | "history" | "fitness" | "gain" | "hardness" | "spread" | "question" | "answer" | "said";

export function sampleRows({ samples, candidates, cells }: CellsResponse): SampleRow[] {
  const placeOf = new Map(candidates.map((c, i) => [c.key, i]));
  const own = new Map(samples.map((it) => [it.position, candidates.map((): CellRow | null => null)]));
  for (const cell of cells) {
    const row = own.get(cell.position);
    const place = placeOf.get(cell.candidate);
    if (row && place !== undefined) row[place] = cell;
  }
  return samples.map((item) => ({ key: String(item.position), position: item.position, item, cells: own.get(item.position) ?? [] }));
}

// The answer a press on a row opens: the one *at* the place being read, else its newest.
export const answerOf = ({ cells }: SampleRow, at: number | null): CellRow | null =>
  (at === null ? null : cells[at]) ?? cells.findLast((c) => c !== null) ?? null;

const inkOf = ({ fitness, status }: CellRow) =>
  fitness !== null ? fitnessInk(fitness) : status === "ERR" ? "var(--color-warn)" : "var(--color-text-tertiary)";

// Every list of samples a run answered: a line each, its history one strip, so the strips read down as candidate by
// sample. `show` names the columns; `lead` are a host's own, drawn after the sample's number.
export function SamplesTable({
  body,
  rows,
  show,
  lead = [],
  at = null,
  open,
  reorder,
  ...table
}: {
  body: CellsResponse;
  rows: readonly SampleRow[];
  show: readonly SampleColumn[];
  lead?: readonly Column<SampleRow>[];
  // The candidate being read, by its place.
  at?: number | null;
  open: (cell: CellRow | null) => void;
  reorder?: (order: HardSampleOrder) => void;
} & Pick<Parameters<typeof DataTable<SampleRow>>[0], "ariaLabel" | "activeRowId" | "maxHeight" | "folds" | "empty">) {
  const { candidates, frontier_caveat: doubt } = body;
  const lone = candidates.length === 1;
  const ranked = (order: HardSampleOrder) => ({
    label: HARD_SAMPLE_ORDER_LABELS[order],
    align: "end" as const,
    ...(reorder && { sort: { on: body.order === order, press: () => reorder(order) } }),
  });
  const columns: Record<SampleColumn, Omit<Column<SampleRow>, "id">> = {
    rank: { label: "#", width: "4ch", align: "end", cell: ({ item }) => item?.hard_sample_rank ?? PLACEHOLDER },
    id: { label: "ID", width: "5ch", align: "end", cell: ({ position }) => position },
    history: {
      label: "History",
      hint: "Every candidate's answer, oldest first: green is right, red is wrong, bare was not asked",
      width: `${Math.max(stripWidth(candidates.length), 60)}px`,
      cell: ({ cells, item }) => (
        <Strip
          marks={cells.map((c, i) => c && { ink: inkOf(c), label: `${candidates[i]!.label} · ${SAMPLE_STATUS_LABELS[c.status]}` })}
          at={at}
          label={item ? HIT_SPREAD_LABELS[item.hit_spread] : PLACEHOLDER}
          onPick={(i) => open(cells[i] ?? null)}
        />
      ),
    },
    fitness: {
      label: "Fitness",
      width: lone ? "9ch" : "10ch",
      align: "end",
      shade: ({ item }) => (item?.mean_fitness == null ? undefined : fitnessStyle(item.mean_fitness)),
      cell: ({ item, cells }) =>
        item?.mean_fitness_text != null ? (lone ? item.mean_fitness_text : `${item.mean_fitness_text}/${item.n_measured}`) : lone && cells[0] ? <Verdict cell={cells[0]} /> : PLACEHOLDER,
    },
    gain: {
      ...ranked("info_gain"),
      hint: `How much one more answer to this sample would tell two candidates apart${doubt ? `. An estimate: ${THETA_CAVEAT_INFO[doubt].detail}` : ""}`,
      width: "11ch",
      cell: ({ item }) => item?.pick_score?.toFixed(3) ?? PLACEHOLDER,
    },
    hardness: {
      ...ranked("difficulty"),
      hint: "How hard the sample is for an average candidate, in logits",
      width: "11ch",
      cell: ({ item }) => <span title={item?.delta_label ?? undefined}>{item?.delta?.toFixed(2) ?? PLACEHOLDER}</span>,
    },
    spread: {
      label: "±",
      hint: "How sure the hardness is",
      width: "6ch",
      align: "end",
      cell: ({ item }) => item?.delta_se?.toFixed(2) ?? PLACEHOLDER,
    },
    question: { label: "Input", width: "minmax(28ch, 1fr)", cell: ({ item }) => <span title={item?.query}>{item?.query ?? PLACEHOLDER}</span> },
    answer: { label: "Output", width: "minmax(8ch, 18ch)", cell: ({ item }) => <span title={item?.ground_truth ?? undefined}>{item?.ground_truth ?? PLACEHOLDER}</span> },
    said: { label: "Predicted", width: "minmax(8ch, 18ch)", cell: (row) => <span title={answerOf(row, at)?.predicted}>{answerOf(row, at)?.predicted || PLACEHOLDER}</span> },
  };
  const drawn = show.filter((id) => !(lone && id === "history")).map((id) => ({ id, ...columns[id] }));
  const head = drawn.findIndex((c) => c.id === "id") + 1;
  return (
    <DataTable
      dense
      columns={[...drawn.slice(0, head), ...lead, ...drawn.slice(head)]}
      rows={rows}
      getRowId={(row) => row.key}
      onRowClick={(row) => open(answerOf(row, at))}
      {...table}
    />
  );
}
