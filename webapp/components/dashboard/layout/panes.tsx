// The dashboard's view families: each a run of `.box-grid` boxes, read top-down in the preset's order.
import { CardFrame } from "@/components/ui";
import { useConnector } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import { hasTag } from "@/lib/derivations";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewed } from "@/lib/state/workspace";
import { BackendRetries } from "@/components/pipeline/BackendRetries";
import { BackendRevisionDrift } from "@/components/pipeline/BackendRevisionDrift";
import { OptimizerCard } from "@/components/pipeline/OptimizerCard";
import { HardSamplesHeatmap } from "@/components/dashboard/samples/HardSamplesHeatmap";
import { OuterSignalPanel } from "@/components/dashboard/scoring/OuterSignalPanel";
import { BenchGradeAction } from "@/components/searchpoint/BenchGradeAction";
import { SubjectBox } from "@/components/searchpoint/SubjectBox";

export function LeaderPane() {
  const viewed = useViewed();
  const viewedPath = viewed?.path ?? null;
  const campaignId = viewed?.root.campaignId ?? null;
  const rootSelfOpt = hasTag(useEntry(campaignId), "self_optimization");
  return (
    <>
      <CardFrame title="Leader" headingTag="h2" actions={<BenchGradeAction />}>
        <SubjectBox />
      </CardFrame>
      {viewedPath?.length === 1 && rootSelfOpt && <OuterSignalPanel />}
    </>
  );
}

// An L4 unit has no sample roster — its samples ARE the inner campaigns.
export function HeatmapPane() {
  if (shownData(useConnector())?.self_optimization) return null;
  return (
    <CardFrame title="Heatmap" headingTag="h2" span="full">
      <HardSamplesHeatmap />
    </CardFrame>
  );
}

export function OptimizerPane() {
  return (
    <>
      <BackendRevisionDrift />
      <BackendRetries />
      <OptimizerCard />
    </>
  );
}
