import { useMemo } from "react";
import { useViewedDashboard } from "@/lib/state/dashboard";
import type { Candidate, ServedRound } from "@/lib/api/types";
import {
  barsAreCycles,
  candidateBars,
  candidatesAt,
  cycleAt,
  type LineageIndex,
} from "@/lib/derivations";
import { useWithdrawn } from "@/lib/state/lineage";
import { useKeys, usePick, useViewed } from "@/lib/state/workspace";
import { useDevice } from "@/lib/state/view-state";
import { sampleSet } from "@/lib/address";
import type { CandidateBar } from "@/lib/types";

const NO_LINE: Candidate[] = [];

export function useCandidateBars(index: LineageIndex) {
  const { dash } = useViewedDashboard();
  const viewed = useViewed()?.address ?? null;
  const pickedAddress = usePick()?.address ?? null;
  const withdrawn = useWithdrawn();

  const history: ServedRound[] = useMemo(() => dash?.rounds ?? [], [dash?.rounds]);

  const overlap = history.at(-1)?.origin_panel ?? null;

  const sampleUniverse = useMemo(() => sampleSet(history.flatMap((r) => r.measured)), [history]);

  // A pick holding inner cycles is drilled into: its bars are those cycles.
  const viewedNode = useMemo(() => {
    if (!viewed) return undefined;
    const picked = candidatesAt(index, viewed).find((c) => c.address === pickedAddress);
    return picked && barsAreCycles(picked) ? picked : (cycleAt(index, viewed) ?? undefined);
  }, [index, viewed, pickedAddress]);

  const line = dash?.line ?? NO_LINE;
  const areCycles = useMemo(() => barsAreCycles(viewedNode), [viewedNode]);

  const picked = !!useKeys().samples?.length && !areCycles;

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
    sampleUniverse,
    viewedNode,
    areCycles,
    // Every bar reads on the picked samples' shared ones (`ServedDashboard.compared`), and no other bar is drawn.
    picked,
    views,
  };
}
