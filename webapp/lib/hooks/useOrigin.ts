// served: the cycle's `facts.deep.origin`; null until the subtree places it.

import { useMemo } from "react";
import { originAt, originPoint, type ObservePoint } from "@/lib/derivations";
import { useViewedLineage } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";

export function useOrigin(): ObservePoint | null {
  const viewed = useViewed()?.address ?? null;
  const { index } = useViewedLineage();
  return useMemo(() => originPoint(originAt(index, viewed)), [index, viewed]);
}
