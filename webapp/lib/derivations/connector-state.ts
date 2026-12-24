import type { CampaignPipelineResponse } from "@/lib/api/types";
import type { NodeSchemaReading } from "@/lib/types";

// The node rows a pipeline's body serves for one scope; no body yet holds none.
export function nodeSchemaReading(
  served: CampaignPipelineResponse | null,
  scope: "target" | "optimizer",
): Omit<NodeSchemaReading, "read"> {
  const rows = scope === "optimizer" ? served?.optimizer_setup : served;
  return {
    config: rows?.node_config_schema ?? null,
    output: rows?.node_output_schema ?? null,
    reach: rows?.reach ?? null,
    isSingleNode: scope === "target" && !!served?.is_single_node,
  };
}
