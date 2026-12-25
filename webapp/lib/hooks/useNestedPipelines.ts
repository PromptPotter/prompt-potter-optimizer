// Starts BELOW the dataset `useConnector` already reads; each named dataset's read serves its whole nest.

import { nestedPipelinesRead, unread, type NestedPipelines } from "@/lib/api";
import { useRead } from "./useRead";
import type { NestedPipelineRef } from "@/lib/api/types";

const EMPTY: NestedPipelines = { layers: [], unread: null };

export function useNestedPipelines(roots: NestedPipelineRef[], enabled: boolean): NestedPipelines {
  const read = useRead(enabled && roots.length > 0 ? nestedPipelinesRead(roots) : null);

  if (!enabled || roots.length === 0) return EMPTY;
  if (read.status === "ready") return read.data;
  // Each named level stands, waiting or failed as its read is: zero layers would make the caller's innermost.
  return { layers: roots.map((ref) => unread(ref, read)), unread: null };
}
