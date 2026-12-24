import { FilesPane } from "@/components/files/FilesPane";
import { BackendRetries } from "@/components/pipeline/BackendRetries";
import { BackendRevisionDrift } from "@/components/pipeline/BackendRevisionDrift";
import { Empty } from "@/components/ui";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";
import { About } from "./About";
import { LiveSegment } from "./Live";

// What the run said as it went, then the files it wrote.
export function LogWindow() {
  const viewed = useViewed();
  const attached = useViewedCycle()?.state.attached ?? false;
  const live = useCycleEvents(viewed?.address ?? null);
  if (viewed === null) return <Empty>No run is open.</Empty>;
  return (
    <div className="log">
      <LiveSegment notices={live.notices} status={live.status} listening={attached && live.connected} decision={null} />
      <BackendRevisionDrift />
      <BackendRetries />
      <About />
      <h3>Files it wrote</h3>
      <FilesPane />
    </div>
  );
}
