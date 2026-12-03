import { memo, useMemo } from "react";
import { cx } from "@/lib/cx";
import { barValueLabel } from "@/lib/derivations";
import type { DisplayMetric, HierarchyCycle } from "@/lib/api/types";
import { cssPct, PLACEHOLDER } from "@/lib/format";
import { useStableContent } from "@/lib/stable";
import { pressable } from "@/components/ui";
import type { CandidateBar } from "@/lib/types";
import { layout, pairedRow, type PairedRow } from "./lineage-tree";
import type { PlotGeometry } from "./FitnessChart";

interface Props {
  views: CandidateBar[];
  plot: PlotGeometry | null;
  metric: DisplayMetric;
  // The pick's address (`workspace.tsx::pick`): the one pick the freed tree lights too.
  pickedAddress: string | null;
  onSelect: (view: CandidateBar | null) => void;
  forkedFrom: ReadonlyMap<string, HierarchyCycle>;
  onFreeHierarchy: (cycle: HierarchyCycle) => void;
}

export const DendrogramStrip = memo(function DendrogramStrip({
  views,
  plot,
  metric,
  pickedAddress,
  onSelect,
  forkedFrom,
  onFreeHierarchy,
}: Props) {
  const rows = useStableContent(useMemo<PairedRow[]>(() => views.map(pairedRow), [views]));
  const geo = useMemo(() => layout({ paired: rows, centers: plot?.centers ?? [] }), [rows, plot]);
  const byKey = useMemo(() => new Map(views.map((v) => [v.key, v])), [views]);

  if (!plot) return null;

  return (
    <div
      className="cand-dendro"
      style={{ paddingLeft: plot.left, paddingRight: plot.rightGutter, height: geo.height }}
    >
      <svg
        width="100%"
        height={geo.height}
        className="cand-dendro-svg"
        role="group"
        aria-label="Candidate genealogy — each candidate hangs from the main it continues; a dashed link reaches the donor that gave it parts, a dotted one where another part may have come from"
      >
        {geo.beams.map((b) => (
          <line
            key={b.key}
            className={cx("family-cladogram-branch", b.variant !== "chain" && b.variant)}
            x1={cssPct(b.x1f)}
            y1={b.y}
            x2={cssPct(b.x2f)}
            y2={b.y}
          />
        ))}
        {geo.stubs.map((s, i) => (
          <line
            key={`s${i}`}
            className={cx("family-cladogram-branch", s.variant !== "chain" && s.variant)}
            x1={cssPct(s.xf)}
            y1={s.y1}
            x2={cssPct(s.xf)}
            y2={s.y2}
          />
        ))}
        {/* Index in the key: a repair re-measures without re-minting, so two bars can share an address. */}
        {geo.nodes.map((n, i) => {
          const view = byKey.get(n.key);
          const selected = n.address === pickedAddress;
          const forkCycle = forkedFrom.get(n.address);
          const value = view ? barValueLabel(metric, view) : PLACEHOLDER;
          return (
            <g key={`${n.key}|${i}`} className="cand-dendro-node">
              <g
                {...pressable(() => onSelect(selected ? null : (view ?? null)))}
                aria-pressed={selected}
                aria-label={`Candidate ${n.label}${n.crown === "elected" ? ", round winner" : ""} — ${value}`}
                className={cx("cand-dendro-hit", selected && "selected")}
              >
                <title>
                  {n.label}
                  {n.crown === "elected"
                    ? " · round winner (the parent this round elected)"
                    : n.crown === "uncontested"
                      ? " · the round's only arm — it advances without an election"
                      : n.is_selected
                        ? " · selected — its round has not closed yet"
                        : n.fate && ` · ${n.fate}`}
                </title>
                {/* Centred on the dot: a full-height stub would take the hit test off every node it crosses. */}
                <circle cx={cssPct(n.xf)} cy={n.y} r={8} className="cand-dendro-hitarea" />
                <circle
                  className={cx("cand-dendro-dot", n.is_selected ? "winner" : "unselected")}
                  cx={cssPct(n.xf)}
                  cy={n.y}
                  r={3}
                />
              </g>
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
      </svg>
    </div>
  );
});
