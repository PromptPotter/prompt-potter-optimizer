import { useState } from "react";
import { Button, Details, ReadState } from "@/components/ui";
import { OuterSignalPanel } from "@/components/dashboard/scoring/OuterSignalPanel";
import { EvidenceDetail } from "@/components/searchpoint/EvidenceDetail";
import type { EvidenceView } from "@/components/searchpoint/EvidenceCharts";
import { LeaderRoster } from "@/components/searchpoint/LeaderRoster";
import { WinnerStanding } from "@/components/searchpoint/WinnerStanding";
import { hasTag } from "@/lib/derivations";
import type { EvidenceAsk } from "@/lib/hooks/useEvidence";
import { useLeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedCycle } from "@/lib/state/lineage";
import { openWindow, useViewed } from "@/lib/state/workspace";

const FIRST_ASK: EvidenceAsk = { config: true };

// The start, the best and everything held beside them: who won and whether it is fair, then the table, then
// what the evidence says at any depth. One read serves all of it.
export function CompareWindow() {
  const { read } = useViewedDashboard();
  const viewed = useViewed();
  const selfOpt = hasTag(useEntry(viewed?.rootCampaign ?? null), "self_optimization");
  const standing = useViewedCycle()?.facts.standing ?? null;
  const subject = useObserveSubject();
  const [ask, setAsk] = useState<EvidenceAsk>(FIRST_ASK);
  const [view, setView] = useState<EvidenceView>("grouped");
  const leader = useLeaderEvidence(subject.point, ask);
  // A new roster drops what the last one asked for: a metric another campaign lacks refuses the read.
  const rosterKey = leader.roster.map((r) => r.pin.address).join("~");
  const [seen, setSeen] = useState(rosterKey);
  if (rosterKey !== seen) {
    setSeen(rosterKey);
    setAsk(FIRST_ASK);
  }
  return (
    <ReadState read={read} subject="the comparison">
      {() => (
        <div className="compare">
          {leader.roster.every((r) => !r.pinned) && (
            <p className="lead">
              Hold a run or a candidate and it stands here beside the start and the best one.{" "}
              <Button variant="ghost" onClick={() => openWindow("runs")}>Choose from the runs</Button>
            </p>
          )}
          <LeaderRoster leader={leader} />
          {standing && <WinnerStanding standing={standing} />}
          <EvidenceDetail leader={leader} controls={{ ask, onAsk: (patch) => setAsk((a) => ({ ...a, ...patch })), view, onView: setView }} />
          {viewed !== null && viewed.root === viewed.address && selfOpt && <Details summary="How noisy the reading is" lazy={() => <OuterSignalPanel />} open />}
        </div>
      )}
    </ReadState>
  );
}
