import { useMemo } from "react";
import { pointAt, type Point } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useChosen, useViewed } from "@/lib/state/workspace";

export function usePoint(): Point {
  const { dash } = useViewedDashboard();
  const viewed = useViewed()?.address ?? null;
  const chosen = useChosen();
  return useMemo(() => pointAt(dash, viewed, chosen), [dash, viewed, chosen]);
}
