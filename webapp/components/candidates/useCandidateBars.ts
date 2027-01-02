import { useMemo } from "react";
import { barsAreCycles, candidateBars, candidateName, candidatesAt, cycleAt, roundsOf } from "@/lib/derivations";
import { useChart } from "@/lib/state/chart";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedLineage } from "@/lib/state/lineage";
import { usePick, useViewed } from "@/lib/state/workspace";
import type { CandidateBar } from "@/lib/types";

export interface Bars {
  views: CandidateBar[];
  // The candidate whose own runs the bars are, as its pick drills into it; null where they are the cycle's candidates.
  drilled: string | null;
}

const NO_BARS: Bars = { views: [], drilled: null };

export function useCandidateBars(): Bars {
  const { dash } = useViewedDashboard();
  const { index } = useViewedLineage();
  const viewed = useViewed()?.address ?? null;
  const pick = usePick();
  const { leaders } = useChart();
  return useMemo(() => {
    if (dash === null) return NO_BARS;
    const picked = candidatesAt(index, viewed).find((c) => c.address === pick);
    const drilled = barsAreCycles(picked) ? picked : undefined;
    const viewedNode = drilled ?? cycleAt(index, viewed) ?? undefined;
    const views = candidateBars({ index, viewedNode, line: dash.line, rounds: roundsOf(dash), leaders });
    return { views, drilled: drilled ? candidateName(drilled) : null };
  }, [dash, index, viewed, pick, leaders]);
}
