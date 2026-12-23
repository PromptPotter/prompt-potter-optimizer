import { useCallback } from "react";
import { navigate, pickCandidate, usePick } from "@/lib/state/workspace";
import { pickOf } from "@/lib/derivations";
import type { HierarchyCandidate } from "@/lib/api/types";

interface SelectNode {
  isPicked: (node: HierarchyCandidate) => boolean;
  // *cycle* is the one the candidate ran on: a deselect returns to it.
  pick: (node: HierarchyCandidate, cycle: string) => void;
}

// `resume` is the campaign LIST's: a deselect landing on another campaign's root resumes it.
export function useSelectNode(opts: { resume?: boolean } = {}): SelectNode {
  const { resume = false } = opts;
  const pickedAddress = usePick()?.address ?? null;

  const isPicked = useCallback(
    (node: HierarchyCandidate) => node.address === pickedAddress,
    [pickedAddress],
  );

  const pick = useCallback(
    (node: HierarchyCandidate, cycle: string) => {
      if (node.address === pickedAddress) navigate({ cycle }, { resume });
      else pickCandidate(pickOf(node), cycle);
    },
    [pickedAddress, resume],
  );

  return { isPicked, pick };
}
