import { OptimizerPane } from "@/components/pipeline/OptimizerPane";
import { PipelineStack } from "@/components/pipeline/PipelineStack";
import { Empty } from "@/components/ui";
import { useViewedDatasetName } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";

// Your pipeline from question to answer, then the loop that improves it, each step a door to its own window.
export function PipelineWindow() {
  const viewed = useViewed();
  const dataset = useViewedDatasetName();
  if (viewed === null) return <Empty>No run is open.</Empty>;
  return (
    <div className="nodes">
      <section aria-label="Your pipeline">
        <h3>Your pipeline</h3>
        <PipelineStack datasetName={dataset} />
      </section>
      <section aria-label="The optimizer">
        <h3>The optimizer that improves it</h3>
        <OptimizerPane />
      </section>
    </div>
  );
}
