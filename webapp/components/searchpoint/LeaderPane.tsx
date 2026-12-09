import { Pane } from "@/components/ui";
import { hasTag } from "@/lib/derivations";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedDashboard } from "@/lib/state/poll";
import { useViewed } from "@/lib/state/workspace";
import { OuterSignalPanel } from "@/components/dashboard/scoring/OuterSignalPanel";
import { BenchGradeAction } from "./BenchGradeAction";
import { SubjectBox } from "./SubjectBox";

// The viewed run's leader; at an L4 root, its outer signal under it. I1: until the viewed cycle's
// dashboard lands, the pane says why it shows no leader.
export function LeaderPane() {
  const { read } = useViewedDashboard();
  const viewed = useViewed();
  const rootSelfOpt = hasTag(useEntry(viewed?.root.campaignId ?? null), "self_optimization");
  return (
    <Pane toolbar={<BenchGradeAction />} read={read} subject="the viewed run's leader">
      <SubjectBox />
      {viewed?.path.length === 1 && rootSelfOpt && <OuterSignalPanel />}
    </Pane>
  );
}
