import { AuthorMark } from "@/components/setting/AuthorMark";
import { Said } from "@/components/ui";
import { RunLimitsControl } from "@/components/shell/remote/RunLimitsControl";
import type { CapDrafts } from "@/lib/hooks/useCapDrafts";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";
import { SamplesInFlight, type RemoteCommand } from "./SamplesInFlight";

export function RemotePanel({ cmd, boxes }: { cmd: RemoteCommand; boxes: CapDrafts }) {
  const entry = useEntry(useViewed()?.address ?? null);
  const { dash } = useViewedDashboard();
  if (!dash) return null;
  const byHand = entry?.entry_kind === "cycle" ? entry.state.by_hand : [];
  return (
    <div className="remote-panel" role="region" aria-label="Job status and configuration">
      {byHand.length > 0 && (
        <div className="remote-panel-section">
          <div className="section-title">By hand</div>
          {byHand.map(({ key, ...said }) => (
            <div key={key} className="row">
              {key === "hands_on" ? <Said {...said} /> : <AuthorMark expanded by={{ kind: "person", said: [said.label, said.sub].filter(Boolean).join(" ") }} />}
            </div>
          ))}
        </div>
      )}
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
