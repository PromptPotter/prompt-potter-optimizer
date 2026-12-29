import { useEffect, useRef } from "react";
import { setViewKeys } from "@/lib/state/workspace";
import { useViewedDashboard, useViewedRound } from "@/lib/state/dashboard";
import { cx } from "@/lib/cx";
import { roundLabel } from "@/lib/derivations";

export function RoundAxis() {
  const { dash } = useViewedDashboard();
  const selectedRound = useViewedRound();
  const setSelectionForRound = (round: number | null) => setViewKeys({ round, observe: null });
  const closed = dash?.rounds ?? [];
  const liveRound = dash?.live_round ?? null;
  const liveActive = liveRound != null;
  const followingLive =
    liveActive && (selectedRound == null || selectedRound === liveRound);

  // The strip draws no scrollbar, so the viewed round is brought into it; none viewed → the newest.
  const scrollRef = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    const strip = scrollRef.current;
    if (!strip) return;
    const tab = strip.querySelector<HTMLElement>(".round-tab.active");
    strip.scrollLeft = tab
      ? tab.offsetLeft - strip.offsetLeft - (strip.clientWidth - tab.offsetWidth) / 2
      : strip.scrollWidth;
  }, [selectedRound, liveRound, closed.length]);

  if (closed.length === 0 && !liveActive) return null;

  return (
    <div className="round-axis" role="tablist" aria-label="Rounds">
      <span className="round-axis-label">Round</span>
      <div className="round-axis-scroll" ref={scrollRef}>
        {closed.map(({ round: r }) => {
          const active = selectedRound === r;
          return (
            <button
              key={r}
              type="button"
              role="tab"
              aria-selected={active}
              className={cx("round-tab", active && "active")}
              onClick={() => setSelectionForRound(r)}
              title={`Show round ${r}`}
            >
              {r}
            </button>
          );
        })}
        {liveActive && (
          <button
            type="button"
            role="tab"
            aria-selected={followingLive}
            className={cx("round-tab", "round-tab-live", followingLive && "active")}
            onClick={() => setSelectionForRound(null)}
            title="Follow the in-flight round"
          >
            <span className="round-tab-live-dot" aria-hidden />
            {roundLabel(liveRound)} · live
          </button>
        )}
      </div>
    </div>
  );
}
