// The viewed pipeline: each caller its own `useRead` subscription, the cache's one flight per id.

import { useMemo } from "react";
import { backendHealthRead, backendsRead, campaignPipelineRead, subjectKey } from "@/lib/api";
import type {
  BackendHealthResponse,
  BackendResponse,
  CampaignPipelineResponse,
  CellBinding,
} from "@/lib/api/types";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useCheckinDraft } from "@/lib/state/ingest-flow";
import { heldRead, type ReadResult } from "@/lib/read-cache";
import { useViewed } from "@/lib/state/workspace";
import type { NodeScope } from "@/lib/address";
import { nodeSchemaReading } from "@/lib/derivations";
import type { NodeSchemaReading } from "@/lib/types";

// The registered backends beside the one the viewed pipeline runs on.
interface BackendReading {
  active: BackendResponse | null;
  others: BackendResponse[];
  // Real reachability, distinct from the stream's `isLive` (is the optimizer scoring through it now).
  health: BackendHealthResponse | null;
}

const NO_BACKENDS: BackendResponse[] = [];
const NO_BINDINGS: readonly CellBinding[] = [];

export function useCampaignPipeline(
  campaign: string | null,
  at: string | null,
): ReadResult<CampaignPipelineResponse> {
  return useRead(campaign ? campaignPipelineRead(campaign, at) : null);
}

// The viewed leaf as a cycle subject: the hops ABOVE it are its chain, so an L4 inner run
// resolves its OWN pipeline.
export function useLeafSubject(): string | null {
  const viewed = useViewed();
  return viewed && subjectKey(viewed.address);
}

export function useConnector(): ReadResult<CampaignPipelineResponse> {
  const viewed = useViewed();
  const draft = useCheckinDraft();
  const served = useCampaignPipeline(draft ? null : (viewed?.campaign ?? null), useLeafSubject());
  // A viewed check-in's draft (`resolve_pipeline_for_draft`) is a second transport of the same answer, never a second source.
  return useMemo(
    () => (draft ? heldRead(draft.pipeline) : served),
    [draft, served],
  );
}

// The viewed pipeline's node rows for one scope: the one door every node surface reads, so a host hands
// identity, never the rows. The read rides beside its rows: a pending read is never an empty node.
export function useNodeSchema(scope: NodeScope): NodeSchemaReading {
  const read = useConnector();
  return useMemo(() => ({ read, ...nodeSchemaReading(shownData(read), scope) }), [read, scope]);
}

export function useBackend(): BackendReading {
  const connector = shownData(useConnector())?.connector ?? null;
  // Gated on the session: an anon preview must never fire the protected read (I5).
  const backends = shownData(useRead(backendsRead())) ?? NO_BACKENDS;
  const active = useMemo(
    () => (connector ? (backends.find((b) => b.id === connector) ?? null) : null),
    [connector, backends],
  );
  // Our own API down is the dashboard banner's to say: a failed read is unknown, not offline.
  const health = readyData(useRead(active ? backendHealthRead(active.id) : null));
  return useMemo(
    () => ({ active, others: active ? backends.filter((b) => b !== active) : backends, health }),
    [active, backends, health],
  );
}

// served: `CampaignPipelineResponse.cell_bindings`, the bindings the connector adds (its reported keys included) to the core's;
// empty until the pipeline lands.
export function useCellBindings(): readonly CellBinding[] {
  return shownData(useConnector())?.cell_bindings ?? NO_BINDINGS;
}
