import type { NodeOutputSchema, NodeConfigParam, NodeReach } from "@/lib/api/types";
import type { ReadResult } from "@/lib/read-cache";

export interface NodeSchemaReading {
  // Never infer the read's state from a null map: an in-flight read and an empty node both hold no rows.
  read: ReadResult<unknown>;
  config: Record<string, NodeConfigParam[]> | null;
  output: Record<string, NodeOutputSchema | null> | null;
  // Served per node: its params lock and how many descriptions the search may tune.
  reach: Record<string, NodeReach> | null;
  // Served (`is_single_node`), never counted off the rows: they cover every DECLARED node.
  isSingleNode: boolean;
}
