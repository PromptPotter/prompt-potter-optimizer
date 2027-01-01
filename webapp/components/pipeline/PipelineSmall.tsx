import { useConnector } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import { PipelineFlow } from "./PipelineFlow";

// The viewed pipeline as one line, its nodes pressed as in the whole drawing.
export function PipelineSmall() {
  const read = useConnector();
  const pipeline = shownData(read);
  return (
    <PipelineFlow
      small
      tone="accent"
      layer={{ pipeline, read, connector: null, scope: "target", nestsNode: pipeline?.nests[0]?.node ?? null }}
    />
  );
}
