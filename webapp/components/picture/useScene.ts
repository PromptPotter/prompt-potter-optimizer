import { useMemo } from "react";
import type { CellsResponse, HierarchyCycle, ServedDashboard } from "@/lib/api/types";
import { useCells } from "@/lib/hooks/useCells";
import { shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewState } from "@/lib/state/view-state";
import { useOpenDoc, usePick, useRound, useViewed } from "@/lib/state/workspace";
import { cellsByColumn, columnsOf, fieldOf, type Column, type Field, type Focus } from "./columns";

export interface Scene {
  address: string;
  dash: ServedDashboard | null;
  dashRead: ReadResult<ServedDashboard>;
  cycle: HierarchyCycle | null;
  columns: Column[];
  picked: Column | null;
  // The one the picked one was made from.
  parent: Column | null;
  lead: Column | null;
  round: number | null;
  focus: Focus;
  cells: CellsResponse | null;
  cellsRead: ReadResult<CellsResponse | null>;
  field: Field | null;
}

const ALL = {};

// The run on screen, read once for the picture, its sentence and its document.
export function useScene(): Scene | null {
  const viewed = useViewed();
  const { dash, read: dashRead } = useViewedDashboard();
  const cycle = useViewedCycle();
  const pick = usePick();
  const round = useRound();
  const open = useOpenDoc();
  const { read: cellsRead } = useCells(viewed ? ALL : null);
  const cells = shownData(cellsRead);
  const order = useViewState(viewed?.address ?? null, "rowOrder");

  const columns = useMemo(() => columnsOf(cycle, dash), [cycle, dash]);
  const picked = columns.find((c) => c.arm === pick?.arm && c.round === pick.round) ?? null;
  const parent = picked?.parent ? (columns.find((c) => c.address === picked.parent) ?? null) : null;
  const byColumn = useMemo(() => cellsByColumn(cells?.cells ?? []), [cells]);
  const own = picked ? byColumn.get(picked.arm) : undefined;
  const before = parent ? byColumn.get(parent.arm) : undefined;
  const field = useMemo(
    () => (cells ? fieldOf(cells, byColumn, order === "moved" && !own ? "served" : order, own, before) : null),
    [cells, byColumn, order, own, before],
  );
  const gap = open?.kind === "steps" || (open?.kind === "node" && open.key?.startsWith("optimizer.") === true);
  const arm = pick?.arm ?? null;
  const focus = useMemo(
    (): Focus => (round === null ? null : gap ? { round, arm: null, gap: true } : { round, arm, gap: false }),
    [round, gap, arm],
  );
  const lead = columns.find((c) => c.lead) ?? null;
  return useMemo(
    () =>
      viewed === null
        ? null
        : { address: viewed.address, dash, dashRead, cycle, columns, picked, parent, lead, round, focus, cells, cellsRead, field },
    [viewed, dash, dashRead, cycle, columns, picked, parent, lead, round, focus, cells, cellsRead, field],
  );
}
