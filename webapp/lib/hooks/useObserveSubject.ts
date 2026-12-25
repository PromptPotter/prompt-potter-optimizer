import { useMemo } from "react";
import { resolveObserveSubject, type ObserveSubject } from "@/lib/derivations";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useKeys, useRound } from "@/lib/state/workspace";

export function useObserveSubject(): ObserveSubject {
  const { dash } = useViewedDashboard();
  const standing = useViewedCycle()?.facts.standing ?? null;
  const round = useRound();
  const { observe } = useKeys();
  return useMemo(
    () => resolveObserveSubject(dash, standing, { round, observe }),
    [dash, standing, round, observe],
  );
}
