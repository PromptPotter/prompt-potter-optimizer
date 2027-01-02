import { useConnector } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import { PipelineFlow } from "./PipelineFlow";

// The viewed campaign's own pipeline, as a layer to draw.
export function useTarget() {
  const read = useConnector();
  const pipeline = shownData(read);
  return { pipeline, read, connector: null, scope: "target" as const, nestsNode: pipeline?.nests[0]?.node ?? null };
}

// It in a line of text, its nodes pressed as in the whole drawing.
export const PipelineSmall = () => <PipelineFlow small ends layer={useTarget()} />;
