import {
  type CellRow,
  type CellsResponse,
  type HardSampleOrder,
  HARD_SAMPLE_ORDER_LABELS,
  HIT_SPREAD_LABELS,
  SAMPLE_STATUS_LABELS,
  THETA_CAVEAT_INFO,
} from "@/lib/api/types";
import { fitnessInk, fitnessStyle } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import type { SampleRow } from "@/lib/hooks/useSampleRows";
import { DataTable, Strip, stripWidth, type Column } from "@/components/ui";
import { Verdict } from "./OpenedCell";

export type SampleColumn = "rank" | "id" | "history" | "fitness" | "gain" | "hardness" | "spread" | "question" | "answer" | "said";

// The answer a press on a row opens: the one *at* the place being read, else its newest.
export const answerOf = ({ cells }: SampleRow, at: number | null): CellRow | null =>
  (at === null ? null : cells[at]) ?? cells.findLast((c) => c !== null) ?? null;

const inkOf = ({ fitness, status }: CellRow) =>
  fitness !== null ? fitnessInk(fitness) : status === "ERR" ? "var(--color-warn)" : "var(--color-text-secondary)";

// Every list of samples a run answered: a line each, its history one strip, so the strips read down as candidate by
// sample. `show` names the columns.
export function SamplesTable({
  body,
  rows,
  show,
  open,
  reorder,
  ...table
}: {
  body: CellsResponse;
  rows: readonly SampleRow[];
  show: readonly SampleColumn[];
  open: (cell: CellRow | null) => void;
  reorder: (order: HardSampleOrder) => void;
} & Pick<Parameters<typeof DataTable<SampleRow>>[0], "ariaLabel" | "activeRowId" | "folds" | "empty">) {
  const { candidates, frontier_caveat: doubt } = body;
  const lone = candidates.length === 1;
  const ranked = (order: HardSampleOrder) => ({
    label: HARD_SAMPLE_ORDER_LABELS[order],
    align: "end" as const,
    sort: { on: body.order === order, press: () => reorder(order) },
  });
  const columns: Record<SampleColumn, Omit<Column<SampleRow>, "id">> = {
    rank: { label: "#", width: "4ch", align: "end", cell: ({ item }) => item.hard_sample_rank },
    id: { label: "ID", width: "5ch", align: "end", cell: ({ position }) => position },
    history: {
      label: "History",
      hint: "Every candidate's answer, oldest first: green is right, red is wrong, bare was not asked",
      width: `${Math.max(stripWidth(candidates.length), 60)}px`,
      cell: ({ cells, item }) => (
        <Strip
          marks={cells.map((c, i) => c && { ink: inkOf(c), label: `${candidates[i]!.label} · ${SAMPLE_STATUS_LABELS[c.status]}` })}
          label={HIT_SPREAD_LABELS[item.hit_spread]}
          onPick={(i) => open(cells[i] ?? null)}
        />
      ),
    },
    fitness: {
      label: "Fitness",
      width: lone ? "9ch" : "10ch",
      align: "end",
      shade: ({ item }) => (item.mean_fitness === null ? undefined : fitnessStyle(item.mean_fitness)),
      cell: ({ item, cells }) =>
        item.mean_fitness_text !== null ? (lone ? item.mean_fitness_text : `${item.mean_fitness_text}/${item.n_measured}`) : lone && cells[0] ? <Verdict cell={cells[0]} /> : PLACEHOLDER,
    },
    gain: {
      ...ranked("info_gain"),
      hint: `How much one more answer to this sample would tell two candidates apart${doubt ? `. An estimate: ${THETA_CAVEAT_INFO[doubt].detail}` : ""}`,
      width: "11ch",
      cell: ({ item }) => item.pick_score?.toFixed(3) ?? PLACEHOLDER,
    },
    hardness: {
      ...ranked("difficulty"),
      hint: "How hard the sample is for an average candidate, in logits",
      width: "11ch",
      cell: ({ item }) => <span title={item.delta_label ?? undefined}>{item.delta?.toFixed(2) ?? PLACEHOLDER}</span>,
    },
    spread: {
      label: "±",
      hint: "How sure the hardness is",
      width: "6ch",
      align: "end",
      cell: ({ item }) => item.delta_se?.toFixed(2) ?? PLACEHOLDER,
    },
    question: { label: "Input", width: "minmax(28ch, 1fr)", cell: ({ item }) => <span title={item.query}>{item.query}</span> },
    answer: { label: "Output", width: "minmax(8ch, 18ch)", cell: ({ item }) => <span title={item.ground_truth ?? undefined}>{item.ground_truth ?? PLACEHOLDER}</span> },
    said: { label: "Predicted", width: "minmax(8ch, 18ch)", cell: (row) => <span title={answerOf(row, null)?.predicted}>{answerOf(row, null)?.predicted || PLACEHOLDER}</span> },
  };
  const drawn = show.filter((id) => !(lone && id === "history")).map((id) => ({ id, ...columns[id] }));
  return (
    <DataTable
      dense
      columns={drawn}
      rows={rows}
      getRowId={(row) => row.key}
      onRowClick={(row) => open(answerOf(row, null))}
      {...table}
    />
  );
}
