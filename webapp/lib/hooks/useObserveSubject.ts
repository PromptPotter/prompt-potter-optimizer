import { useMemo } from "react";
import { resolveObserveSubject, type ObserveSubject } from "@/lib/derivations";
import { useViewedDashboard, useViewedRound } from "@/lib/state/dashboard";
import { useKeys } from "@/lib/state/workspace";

export function useObserveSubject(): ObserveSubject {
  const { dash } = useViewedDashboard();
  const round = useViewedRound();
  const { observe } = useKeys();
  return useMemo(() => resolveObserveSubject(dash, round, observe), [dash, round, observe]);
}
