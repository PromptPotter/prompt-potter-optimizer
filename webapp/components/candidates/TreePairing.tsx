import { Chip, IconTree } from "@/components/ui";
import { useViewedLineage } from "@/lib/state/lineage";
import { setViewKeys, useKeys } from "@/lib/state/workspace";

// The one button between the tree's two layouts: paired under the bars, or freed into a box below.
export function TreePairing() {
  const freed = useKeys().treeFreed;
  // served: what the tree draws, its campaign's own; null until the subtree is read.
  const candidates = useViewedLineage().tree?.facts.deep?.candidates ?? null;
  const counted = candidates !== null && candidates > 0;
  return (
    <Chip
      icon={!counted}
      on={freed}
      ariaLabel={
        freed
          ? "Pair the lineage tree under the bars"
          : counted
            ? `Free the lineage tree from the bars — the full campaign tree, ${candidates} candidate${candidates === 1 ? "" : "s"}`
            : "Free the lineage tree from the bars — the full campaign tree"
      }
      title={freed ? "Pair the tree under the bars" : "Free the tree from the bars"}
      onClick={() => setViewKeys({ treeFreed: !freed })}
    >
      <span className="cand-forest-toggle">
        <IconTree />
        {counted && <span className="cand-view-count">{candidates}</span>}
      </span>
    </Chip>
  );
}
