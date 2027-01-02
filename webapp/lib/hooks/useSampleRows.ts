import { useMemo } from "react";
import type { CellRow, CellsResponse, DatasetItem } from "@/lib/api/types";
import { setViewState, useViewState, type SubjectView } from "@/lib/state/view-state";
import { useCells, useCellsSubject, type CellsPreset } from "./useCells";
import { shownData } from "./useRead";

// A sample and its answers, one place per candidate, null where that candidate was not asked it.
export interface SampleRow {
  key: string;
  position: number;
  item: DatasetItem;
  cells: readonly (CellRow | null)[];
}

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

const NO_ROWS: SampleRow[] = [];

// A list of samples as a reader of it left it: all of them, and those its filters let through.
export function useSampleRows(preset: CellsPreset) {
  const subject = useCellsSubject(preset);
  const shown = useViewState(subject, "samples");
  const show = (patch: Partial<SubjectView["samples"]>) => setViewState(subject, { samples: { ...shown, ...patch } });
  const cells = useCells(preset);
  const body = shownData(cells.read);
  const all = useMemo(() => (body ? sampleRows(body) : NO_ROWS), [body]);
  const rows = all.filter(({ item }) => (shown.spread === null ? !shown.hideUnmeasured || item.n_asked > 0 : item.hit_spread === shown.spread));
  return { ...cells, body, all, rows, shown, show };
}
