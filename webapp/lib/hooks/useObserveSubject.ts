import { useMemo } from "react";
import { resolveObserveSubject, type ObserveSubject } from "@/lib/derivations";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useKeys, useRound, useViewed } from "@/lib/state/workspace";

export function useObserveSubject(): ObserveSubject {
  const address = useViewed()?.address ?? null;
  const { dash } = useViewedDashboard();
  const standing = useViewedCycle()?.facts.standing ?? null;
  const round = useRound();
  const { observe } = useKeys();
  return useMemo(
    () => resolveObserveSubject(address, dash, standing, { round, observe }),
    [address, dash, standing, round, observe],
  );
}
