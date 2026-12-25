import { useEffect, useState } from "react";
import { FailureLine, HoverCard } from "@/components/ui";
import { hopAddress } from "@/lib/address";
import { commands } from "@/lib/api";
import { cx } from "@/lib/cx";
import { useCommand } from "@/lib/hooks/useCommand";
import { useShellHeight } from "@/lib/hooks/useShellHeight";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { setViewState } from "@/lib/state/view-state";
import { navigate, useViewed } from "@/lib/state/workspace";
import { RunControlButton } from "@/components/shell/remote/RunControlButton";
import { RemotePanel } from "./RemotePanel";
import type { RemoteCommand } from "./SamplesInFlight";

const SKIP_ICON = (
  <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor" aria-hidden="true">
    <path d="M4 3.2v9.6l6-4.8z" />
    <rect x="10.5" y="3.2" width="2.2" height="9.6" rx="1" />
  </svg>
);

// Draws only the verbs the server admits now; connection state is the shell banner's alone.
export function RemoteControl() {
  const viewed = useViewed();
  const leaf = viewed?.address ?? null;
  const { dash, isLive } = useViewedDashboard();
  const cmd: RemoteCommand = useCommand("remote-control", leaf);
  const [open, setOpen] = useState(false);
  const publish = useShellHeight("--remote-dock-h");
  // Max speed off returns to the last served look-ahead short of it, whichever door set Max, the panel open or not.
  const served = dash?.lookahead;
  const servedMax = served?.max_speed ?? true;
  const servedCells = served?.pressed;
  const servedAbreast = served?.abreast;
  useEffect(() => {
    if (servedMax || servedCells === undefined || servedAbreast === undefined) return;
    setViewState(leaf, { beforeMaxSpeed: { cells: servedCells, abreast: servedAbreast } });
  }, [leaf, servedMax, servedCells, servedAbreast]);

  // No `settled` gate: a verb is still offered there, and this gates `RunControlButton`'s only mount.
  if (!viewed || !leaf || !dash) return null;
  const { root } = viewed;
  const innerHop = isLive ? dash.current_round.inner : null;
  // The arm the page follows, and the one the press names.
  const skipping = dash.observed;

  return (
    <div
      ref={publish}
      className={cx("remote-control", open && "remote-control-open")}
      role="group"
      aria-label="Campaign remote control"
    >
      {open && <RemotePanel cmd={cmd} />}
      {root !== null && root !== leaf ? (
        <button
          type="button"
          className="remote-btn remote-drill"
          onClick={() => navigate({ cycle: root })}
          aria-label="Return to the outer campaign"
          title="Return to the outer campaign"
        >
          <span aria-hidden="true">↑</span>
          <span className="remote-btn-label">outer</span>
        </button>
      ) : innerHop ? (
        <HoverCard content={`An inner run is live — ${innerHop.campaign_id}.`}>
          <button
            type="button"
            className="remote-btn remote-drill"
            onClick={() => navigate({ cycle: hopAddress(innerHop, leaf) })}
            aria-label="Open the running inner cycle's dashboard"
          >
            <span aria-hidden="true">⤷</span>
            <span className="remote-btn-label">inner</span>
          </button>
        </HoverCard>
      ) : null}
      <RunControlButton />
      {dash.skip_refusal === "" && skipping && (
        <button
          type="button"
          className="remote-btn remote-skip"
          onClick={() =>
            void cmd.run("skip", () =>
              commands["skip-searchpoint"]({ address: leaf, candidate_id: skipping.key }),
            )
          }
          disabled={cmd.pending !== null}
          aria-label={`Skip the rest of ${skipping.label}`}
          title="Accept the partial score, keep running; marks it babysat"
        >
          {SKIP_ICON}
          <span className="remote-btn-label">Skip {skipping.label}</span>
        </button>
      )}
      <button
        type="button"
        className={cx("remote-readout", open && "remote-readout-on")}
        aria-expanded={open}
        aria-label="Job status and configuration"
        onClick={() => setOpen((v) => !v)}
      >
        <svg className="chev" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="m3 4.5 3 3 3-3" />
        </svg>
      </button>
      <FailureLine failure={cmd.failure} className="remote-err" />
    </div>
  );
}
