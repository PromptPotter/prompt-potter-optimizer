import { Term } from "@/components/ui";
import { RunLimitsControl } from "@/components/shell/remote/RunLimitsControl";
import type { CapDrafts } from "@/lib/hooks/useCapDrafts";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";
import { SamplesInFlight, type RemoteCommand } from "./SamplesInFlight";

// The panel says what the masthead does not: whether an operator's hand is on this cycle.
function Provenance() {
  return (
    <div className="remote-panel-section">
      <div className="section-title">Provenance</div>
      <div className="row">
        <span className="lbl">Intervened</span>
        <Term className="val remote-babysat" content="An operator manually intervened (skip) — this cycle is no longer purely reproducible.">
          <span aria-hidden="true">✎</span> babysat
        </Term>
      </div>
    </div>
  );
}

export function RemotePanel({ cmd, boxes }: { cmd: RemoteCommand; boxes: CapDrafts }) {
  const entry = useEntry(useViewed()?.address ?? null);
  const { dash } = useViewedDashboard();
  if (!dash) return null;
  return (
    <div className="remote-panel" role="region" aria-label="Job status and configuration">
      {entry?.entry_kind === "cycle" && entry.state.intervened && <Provenance />}
      <SamplesInFlight cmd={cmd} />
      <div className="remote-panel-section">
        <div className="section-title">
          Finishing criteria <span className="section-aside">whichever trips first</span>
        </div>
        <RunLimitsControl caps={dash.caps.caps} boxes={boxes} overshoot={dash.run_limits.overshoot} overshot={dash.overshot} />
      </div>
    </div>
  );
}
