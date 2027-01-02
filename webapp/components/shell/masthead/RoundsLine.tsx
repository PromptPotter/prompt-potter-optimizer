import { useEffect, useRef } from "react";
import { isPoint, roundThing } from "@/lib/address";
import type { ServedDashboard } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { roundsOf } from "@/lib/derivations";
import { usePoint } from "@/lib/hooks/usePoint";
import { press, useChosen, useViewed } from "@/lib/state/workspace";

// The run's rounds, a circle each, the one of what is being read filled; a press reads that round.
export function RoundsLine({ dash }: { dash: ServedDashboard }) {
  const cycle = useViewed()?.address;
  const chosen = useChosen();
  const { round: at } = usePoint();
  const line = useRef<HTMLDivElement>(null);
  // More rounds than fit scroll, the one being read in sight.
  useEffect(() => {
    const on = line.current?.querySelector<HTMLElement>(".round.on");
    if (line.current && on) line.current.scrollTo({ left: on.offsetLeft - (line.current.clientWidth - on.offsetWidth) / 2 });
  }, [at]);
  if (cycle === undefined) return null;
  return (
    <div className="rounds" ref={line}>
      {roundsOf(dash).map((round) => {
        const on = isPoint(chosen) && round === at;
        const unfiled = round === dash.unfiled_round;
        const best = round === dash.selected?.round;
        return (
          <button
            key={round}
            type="button"
            className={cx("round", on && "on", unfiled && "is-unfiled", best && "is-best")}
            aria-label={[`Round ${round}`, unfiled && (dash.live ? "running" : "cut short"), best && "holds the best"].filter(Boolean).join(", ")}
            aria-pressed={on && chosen.kind === "round"}
            onClick={() => press(roundThing(cycle, round))}
          >
            <span className="round-dot">{round}</span>
          </button>
        );
      })}
    </div>
  );
}
