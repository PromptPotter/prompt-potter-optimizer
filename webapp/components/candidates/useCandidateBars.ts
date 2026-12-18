import { useMemo } from "react";
import { useViewedDashboard } from "@/lib/state/poll";
import type { LineArm, ServedRound } from "@/lib/api/types";
import {
  barsAreCycles,
  candidateBars,
  candidatesAtPath,
  cycleAt,
  type LineageIndex,
} from "@/lib/derivations";
import { useWithdrawn } from "@/lib/state/lineage";
import { usePick, useViewed } from "@/lib/state/workspace";
import { useDevice } from "@/lib/state/view-state";
import type { CandidateBar } from "@/lib/types";

const NO_LINE: LineArm[] = [];

export function useCandidateBars(index: LineageIndex) {
  const { dash } = useViewedDashboard();
  const viewedPath = useViewed()?.path ?? null;
  const pickedAddress = usePick()?.address ?? null;
  const withdrawn = useWithdrawn();

  const history: ServedRound[] = useMemo(() => dash?.rounds ?? [], [dash?.rounds]);

  // served whole: `rounds` is elided while the asker holds the series.
  const overlap = dash?.newest_origin_panel ?? null;

  const coverage = dash?.sample_coverage ?? null;
  const sampleUniverse = useMemo(() => coverage?.samples.map((s) => s.sample_id) ?? [], [coverage]);

  // A pick holding inner cycles is drilled into: its bars are those cycles.
  const viewedNode = useMemo(() => {
    if (!viewedPath) return undefined;
    const picked = candidatesAtPath(index, viewedPath).find((c) => c.address === pickedAddress);
    return picked && barsAreCycles(picked) ? picked : (cycleAt(index, viewedPath) ?? undefined);
  }, [index, viewedPath, pickedAddress]);

  const line = dash?.line ?? NO_LINE;
  const areCycles = useMemo(() => barsAreCycles(viewedNode), [viewedNode]);

  const every = useDevice("everyCandidate");
  const views = useMemo<CandidateBar[]>(
    () =>
      candidateBars({
        index,
        viewedNode,
        line,
        every,
        withdrawn,
      }),
    [index, viewedNode, line, every, withdrawn],
  );

  return {
    history,
    overlap,
    coverage,
    sampleUniverse,
    viewedNode,
    areCycles,
    views,
  };
}
