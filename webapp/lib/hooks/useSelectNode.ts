import { useCallback } from "react";
import { navigate, pickCandidate, usePick } from "@/lib/state/workspace";
import { pickOf } from "@/lib/derivations";
import { pathOfAddress } from "@/lib/ids";
import type { HierarchyCandidate } from "@/lib/api/types";

interface SelectNode {
  isPicked: (node: HierarchyCandidate) => boolean;
  // A deselect returns to the candidate's own cycle.
  pick: (node: HierarchyCandidate) => void;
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
    (node: HierarchyCandidate) => {
      const nodePath = pathOfAddress(node.address);
      if (node.address === pickedAddress) navigate({ path: nodePath }, { resume });
      else pickCandidate(pickOf(node), nodePath);
    },
    [pickedAddress, resume],
  );

  return { isPicked, pick };
}
