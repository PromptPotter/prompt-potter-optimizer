import { useEffect, useState } from "react";
import { FailureLine, HoverCard, Icon } from "@/components/ui";
import { hopAddress } from "@/lib/address";
import { cx } from "@/lib/cx";
import { candidateOn } from "@/lib/derivations";
import { useCapDrafts } from "@/lib/hooks/useCapDrafts";
import { useCommand } from "@/lib/hooks/useCommand";
import { useShellHeight } from "@/lib/hooks/useShellHeight";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { setViewState } from "@/lib/state/view-state";
import { navigate, useViewed } from "@/lib/state/workspace";
import { ActButton } from "@/components/act/ActMenu";
import { RunControlButton } from "@/components/shell/remote/RunControlButton";
import { RemotePanel } from "./RemotePanel";
import type { RemoteCommand } from "./SamplesInFlight";

const SKIP_ICON = (
  <Icon size={13} viewBox="0 0 16 16">
    <path d="M4 3.2v9.6l6-4.8z" />
    <rect x="10.5" y="3.2" width="2.2" height="9.6" rx="1" />
  </Icon>
);

// Draws only the verbs the server admits now; connection state is the shell banner's alone.
export function RemoteControl() {
  const viewed = useViewed();
  const leaf = viewed?.address ?? null;
  const { dash, isLive } = useViewedDashboard();
  const cmd: RemoteCommand = useCommand("remote-control", leaf);
  const [open, setOpen] = useState(false);
  const boxes = useCapDrafts(leaf, dash?.caps.caps ?? []);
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

  return (
    <div
      ref={publish}
      className="remote-control"
      role="group"
      aria-label="Campaign remote control"
    >
      {open && <RemotePanel cmd={cmd} boxes={boxes} />}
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
      <RunControlButton boxes={boxes} />
      <ActButton
        act={candidateOn(dash, dash.observed?.address ?? null)?.acts.find((act) => act.kind === "skip-searchpoint")}
        subject={leaf}
        look={(press, text) => (
          <button type="button" className="remote-btn remote-skip" aria-label={text} {...press}>
            {SKIP_ICON}
            <span className="remote-btn-label">{text}</span>
          </button>
        )}
      />
      <button
        type="button"
        className={cx("remote-readout", open && "remote-readout-on")}
        aria-expanded={open}
        aria-label="Job status and configuration"
        onClick={() => {
          // A press sends what a box shows, so none is kept unseen.
          boxes.setTyped({});
          setOpen((v) => !v);
        }}
      >
        <Icon className="chev" size={12} viewBox="0 0 12 12" strokeWidth={1.6}>
          <path d="m3 4.5 3 3 3-3" />
        </Icon>
      </button>
      <FailureLine failure={cmd.failure} />
    </div>
  );
}
