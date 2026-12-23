import { useMemo } from "react";
import type { SelectedCandidate } from "@/lib/types";
import { usePick, useViewed } from "@/lib/state/workspace";
import { useRound } from "./useRound";

// The hash's pick as its round serves it: null until that round's reading of the arm lands, so a
// reload resolves it with no second copy kept anywhere.
export function usePickedCandidate(): SelectedCandidate | null {
  const viewed = useViewed()?.address ?? null;
  const pick = usePick();
  const round = useRound(pick ? viewed : null, pick?.round ?? null);
  const arm = pick ? (round.reading(pick.arm)?.arm ?? null) : null;
  return useMemo(() => arm && { round: arm.round, arm: arm.key, label: arm.label }, [arm]);
}
