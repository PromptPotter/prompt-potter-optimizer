import { useMemo } from "react";
import type { DocumentAt } from "@/lib/types";
import { servedArm } from "@/lib/derivations";
import { usePick, useViewed } from "@/lib/state/workspace";
import { useRound } from "./useRound";

// The hash's pick as its round serves it: null until that round's reading of the arm lands, so a
// reload resolves it with no second copy kept anywhere.
export function usePickedCandidate(): DocumentAt | null {
  const address = useViewed()?.address ?? null;
  const pick = usePick();
  const { arms } = useRound(pick ? address : null, pick?.round ?? null);
  const arm = servedArm(arms, pick?.arm ?? null)?.reading.arm;
  return useMemo(
    () => (address !== null && arm ? { address, round: arm.round, arm: arm.key, label: arm.label } : null),
    [address, arm],
  );
}
