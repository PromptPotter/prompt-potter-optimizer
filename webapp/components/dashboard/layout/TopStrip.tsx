import { memo } from "react";
import { LIVES_WORDS } from "@/lib/api/types";
import { useViewedCycle } from "@/lib/state/lineage";
import { figureOf } from "@/lib/derivations";

const WIDTH = 11;

function HeartIcon({ filled }: { filled: boolean }) {
  return (
    <svg
      width={WIDTH}
      height={(WIDTH / 7) * 6}
      viewBox="0 0 7 6"
      shapeRendering="crispEdges"
      fill="currentColor"
      fillOpacity={filled ? 1 : 0.18}
      aria-hidden="true"
      focusable="false"
    >
      <rect x="1" y="0" width="2" height="1" />
      <rect x="4" y="0" width="2" height="1" />
      <rect x="0" y="1" width="7" height="1" />
      <rect x="0" y="2" width="7" height="1" />
      <rect x="1" y="3" width="5" height="1" />
      <rect x="2" y="4" width="3" height="1" />
      <rect x="3" y="5" width="1" height="1" />
    </svg>
  );
}

// A grid box of its own: with no hearts it renders nothing, and leaves no gap. The served `lives` row's pips are
// drawn as hearts, an empty bank its skull, never an empty row, which reads as "no lives mode".
export const TopStrip = memo(function TopStrip() {
  const lives = figureOf(useViewedCycle(), "lives");
  if (!lives) return null;
  const label = lives.sub ?? lives.label;
  return (
    <div className="topstrip box-full">
      <span className="topstrip-hearts" title={label} aria-label={label} role="img">
        {lives.value === LIVES_WORDS.empty ? (
          <span className="hearts-dead" aria-hidden="true">
            {LIVES_WORDS.empty}
          </span>
        ) : (
          Array.from(lives.value ?? "", (pip, i) => <HeartIcon key={i} filled={pip === LIVES_WORDS.banked} />)
        )}
      </span>
    </div>
  );
});
