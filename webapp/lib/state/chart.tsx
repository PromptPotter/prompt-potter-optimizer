import { createContext, useContext, useMemo } from "react";
import { chartOf, type Chart } from "@/lib/address";
import { dashboardRead } from "@/lib/api/campaign-reads";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { spellsServed } from "./scoring-mask";
import { useCharts, useViewed } from "./workspace";

// The chart a surface stands in, by its id. Outside one a read is the run's own, under no mask.
export const ChartId = createContext<number | null>(null);
const UNMASKED = chartOf(0);

// The chart as its address says it.
export function useAskedChart(): Chart {
  const id = useContext(ChartId);
  return useCharts().find((c) => c.id === id) ?? UNMASKED;
}

// The chart a surface draws, written by `arrangement.ts::setChart`. A lens the viewed cycle's served criterion
// already is asks nothing: sent, it re-scores the tree.
export function useChart(): Chart {
  const chart = useAskedChart();
  const viewed = useViewed();
  const dash = shownData(useRead(viewed && chart.lens !== null ? dashboardRead(viewed.address, chart.samples) : null));
  const served = { fitness: dash?.graded_parts?.fitness ?? null, formula: dash?.fitness_formula ?? null };
  const own = chart.lens !== null && spellsServed(chart.lens, served);
  return useMemo(() => (own ? { ...chart, lens: null } : chart), [chart, own]);
}
