import { memo, useMemo } from "react";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { candidatesAt } from "@/lib/derivations";
import { useViewedLineage } from "@/lib/state/lineage";
import { navigate, useViewed } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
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
}

// The cycle forked from each candidate of the viewed one, by its address.
function useForks(): ReadonlyMap<string, string> {
  const { index } = useViewedLineage();
  const viewed = useViewed()?.address ?? null;
  return useMemo(() => {
    const own = new Set<string>(candidatesAt(index, viewed).map((c) => c.address));
    return new Map(
      index.cycles.flatMap(({ address, facts }): [string, string][] => {
        const from = facts.deep?.from_candidate ?? null;
        return from && own.has(from) ? [[from, address]] : [];
      }),
    );
  }, [index, viewed]);
}

// The lineage lane's marks: each candidate hangs from the main it continues; a dashed link reaches
// the donor that gave it parts, a dotted one where another part may have come from. A press on a dot
// is the lane's, whose hit test takes the nearest candidate; the fork glyph alone is a control.
export const DendrogramStrip = memo(function DendrogramStrip({
  geo,
  pickedAddress,
}: Props) {
  const forks = useForks();
  const { revealLane } = useCampaignForest();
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
        const fork = forks.get(n.address);
        const tone = cx(n.is_selected ? "winner" : "unselected", n.address === pickedAddress && "selected");
        return (
          <g key={`${n.key}|${i}`}>
            <circle className={cx("cand-dendro-dot", tone, n.retiredBy && "retired")} cx={cssPct(n.xf)} cy={n.y} r={3} />
            {fork && (
              <g
                {...pressable(() => {
                  revealLane(fork);
                  navigate({ cycle: fork });
                })}
                aria-label={`A sibling cycle was forked from ${n.label}: open it`}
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
