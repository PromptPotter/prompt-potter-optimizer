import { useMemo } from "react";
import { interiorNodes, isStep, stepName } from "@/lib/derivations";
import { seriesVar } from "@/lib/theme";
import type { NodeScope } from "@/lib/address";
import { useScopedPipeline } from "./useConnector";

// The steps of a pipeline as served, and the ink and the name each has wherever one is drawn: its place among them, the
// same on every round.
export function useSteps(scope: NodeScope = "optimizer", address: string | null = null): { ids: readonly string[]; inkOf: (node: string) => string; nameOf: (node: string) => string } {
  const view = useScopedPipeline(scope, address).pipeline?.view;
  return useMemo(() => {
    const ids = interiorNodes(view).flatMap((n) => (isStep(n) ? n.id : []));
    return {
      ids,
      inkOf: (node) => (ids.includes(node) ? seriesVar(ids.indexOf(node)) : "var(--color-text-secondary)"),
      nameOf: (node) => {
        const name = (view ? stepName(view, node) : node).replaceAll("_", " ");
        return name.charAt(0).toUpperCase() + name.slice(1);
      },
    };
  }, [view]);
}
