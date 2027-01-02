import { useCallback, useEffect, useMemo } from "react";
import { useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { useChart } from "@/lib/state/chart";
import { setChart } from "@/lib/state/arrangement";

interface CampaignForest {
  expanded: ReadonlySet<string>;
  onLaneActivate: (cycleKey: string) => void;
  revealLane: (cycleKey: string) => void;
}

// The drawn campaign's lanes, its own view state. Mounted by the bars too: the viewed lane opens
// while the tree is still paired under them.
export function useCampaignForest(): CampaignForest {
  const drawnOn = useViewedLineage().tree?.address ?? null;
  const expandedLanes = useViewState(drawnOn, "expandedLanes");
  const expandedForLane = useViewState(drawnOn, "expandedForLane");
  const { id } = useChart();
  const viewedLaneKey = useViewedCycle()?.address ?? null;
  // The viewed lane opens once per visit; the latch keeps a manual collapse from being undone.
  const opening = viewedLaneKey !== null && viewedLaneKey !== expandedForLane ? viewedLaneKey : null;
  const expanded = useMemo<ReadonlySet<string>>(
    () => new Set(opening ? [...expandedLanes, opening] : expandedLanes),
    [expandedLanes, opening],
  );
  useEffect(() => {
    if (opening) setViewState(drawnOn, { expandedLanes: [...expanded], expandedForLane: opening });
  }, [opening, expanded, drawnOn]);

  const onLaneActivate = useCallback(
    (key: string) => {
      const next = new Set(expanded);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      setViewState(drawnOn, { expandedLanes: [...next] });
    },
    [expanded, drawnOn],
  );

  // Takes a LANE KEY (a cycle address); a raw cycle id silently never matches the layout.
  const revealLane = useCallback(
    (cycleKey: string) => {
      setChart(id, { freed: true });
      setViewState(drawnOn, { expandedLanes: [...new Set(expanded).add(cycleKey)] });
    },
    [expanded, drawnOn, id],
  );

  return { expanded, onLaneActivate, revealLane };
}
