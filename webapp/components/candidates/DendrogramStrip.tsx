import { memo, useMemo } from "react";
import { cx } from "@/lib/cx";
import type { HierarchyCycle } from "@/lib/api/types";
import { cssPct } from "@/lib/format";
import type { PlotAxis } from "@/lib/plot-axis";
import { useStableContent } from "@/lib/stable";
import { pressable } from "@/components/ui";
import type { CandidateBar } from "@/lib/types";
import { paired, pairedRow, type PairedRow } from "./lineage-tree";

// The paired tree, laid on the bars' own axis.
export function usePairedTree(views: readonly CandidateBar[], axis: PlotAxis) {
  const rows = useStableContent(useMemo<PairedRow[]>(() => views.map(pairedRow), [views]));
  return useMemo(() => paired(rows, axis.centers), [rows, axis]);
}

interface Props {
  geo: ReturnType<typeof usePairedTree>;
  // The pick's address (`workspace.tsx::usePick`): the one pick the freed tree lights too.
  pickedAddress: string | null;
  forkedFrom: ReadonlyMap<string, HierarchyCycle>;
  onFreeHierarchy: (cycle: HierarchyCycle) => void;
}

// The lineage lane's marks: each candidate hangs from the main it continues; a dashed link reaches
// the donor that gave it parts, a dotted one where another part may have come from. A press on a dot
// is the lane's, whose hit test takes the nearest candidate; the fork glyph alone is a control.
export const DendrogramStrip = memo(function DendrogramStrip({
  geo,
  pickedAddress,
  forkedFrom,
  onFreeHierarchy,
}: Props) {
  return (
    <>
      {/* Each link a beam at its row and the stubs that reach it. */}
      {geo.beams.map((b) => (
        <line key={b.key} className={cx("cand-dendro-link", b.variant)} x1={cssPct(b.x1f)} y1={b.y} x2={cssPct(b.x2f)} y2={b.y} />
      ))}
      {geo.stubs.map((t, i) => (
        <line key={i} className={cx("cand-dendro-link", t.variant)} x1={cssPct(t.xf)} y1={t.y1} x2={cssPct(t.xf)} y2={t.y2} />
      ))}
      {/* Index in the key: a repair re-measures without re-minting, so two bars can share an address. */}
      {geo.nodes.map((n, i) => {
        if (n.address === null) return null;
        const forkCycle = forkedFrom.get(n.address);
        const tone = cx(n.is_selected ? "winner" : "unselected", n.address === pickedAddress && "selected");
        return (
          <g key={`${n.key}|${i}`}>
            <circle className={cx("cand-dendro-dot", tone, n.retiredBy && "retired")} cx={cssPct(n.xf)} cy={n.y} r={3} />
            {forkCycle && (
              <g
                {...pressable(() => onFreeHierarchy(forkCycle))}
                aria-label={`A sibling cycle was forked from ${n.label} — free the lineage tree on it`}
                className="cand-dendro-fork"
              >
                <title>Forked here — free the lineage tree on the sibling cycle</title>
                <text className="cand-dendro-fork-glyph" x={cssPct(n.xf)} y={n.y - 6}>
                  ⑂
                </text>
              </g>
            )}
          </g>
        );
      })}
    </>
  );
});
