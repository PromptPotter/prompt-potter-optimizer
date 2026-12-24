import { SpendPane } from "@/components/dashboard/scoring/SpendPane";
import { WinHead } from "@/components/desk/WinHead";
import { RunLimitsControl } from "@/components/shell/remote/RunLimitsControl";
import { SpendBuckets } from "@/components/shell/SpendBuckets";
import { Empty, ReadState } from "@/components/ui";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";

// The bill: what it came to by kind, where it went round by round, and when the run must stop.
export function MoneyWindow() {
  const viewed = useViewed();
  const { dash, read } = useViewedDashboard();
  if (viewed === null) return <Empty>No run is open.</Empty>;
  return (
    <ReadState read={read} subject="the bill">
      {() =>
        dash && (
          <div className="money">
            <WinHead><span className="head-result">{dash.spend_metered.billed_usd_text}</span></WinHead>
            <p className="hero-line">{dash.spend_metered.billed_usd_text} <span className="quiet">so far</span></p>
            <section aria-label="When it must stop">
              <h3>When it must stop</h3>
              <p className="quiet">Whichever comes first.</p>
              <RunLimitsControl caps={dash.caps.caps} overshoot={dash.run_limits.overshoot} overshot={dash.overshot} />
            </section>
            <section aria-label="Where it went">
              <h3>Where it went</h3>
              <SpendBuckets metered={dash.spend_metered} meterLines={dash} />
            </section>
            <SpendPane />
          </div>
        )
      }
    </ReadState>
  );
}
