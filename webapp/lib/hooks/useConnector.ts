// The viewed pipeline: each caller its own `useRead` subscription, the cache's one flight per id.

import { useMemo } from "react";
import { backendHealthRead, backendsRead, campaignPipelineRead } from "@/lib/api";
import type {
  BackendHealthResponse,
  BackendResponse,
  CampaignPipelineResponse,
} from "@/lib/api/types";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useCheckinDraft } from "@/lib/state/ingest-flow";
import { usePlaceAt } from "@/lib/state/lineage";
import { heldRead, type ReadResult } from "@/lib/read-cache";
import { useViewed } from "@/lib/state/workspace";
import type { NodeScope } from "@/lib/address";
import { nodeSchemaReading, weighables, type Weighable } from "@/lib/derivations";
import type { NodeSchemaReading } from "@/lib/types";

// The registered backends beside the one the viewed pipeline runs on.
interface BackendReading {
  active: BackendResponse | null;
  others: BackendResponse[];
  // Real reachability, distinct from the stream's `isLive` (is the optimizer scoring through it now).
  health: BackendHealthResponse | null;
}

const NO_BACKENDS: BackendResponse[] = [];

export function useCampaignPipeline(
  campaign: string | null,
  at: string | null,
): ReadResult<CampaignPipelineResponse> {
  return useRead(campaign ? campaignPipelineRead(campaign, at) : null);
}

// Read at the viewed leaf's address, so an L4 inner run resolves its OWN pipeline; or at the cycle *address*
// names (a pin's), whose campaign may be another than the viewed one.
export function useConnector(address: string | null = null): ReadResult<CampaignPipelineResponse> {
  const viewed = useViewed();
  const placed = usePlaceAt(address);
  const checkin = useCheckinDraft();
  const draft = address === null ? checkin : null;
  const { campaign } = address === null ? (viewed ?? placed) : placed;
  const served = useCampaignPipeline(draft ? null : campaign, address ?? viewed?.address ?? null);
  // A viewed check-in's draft (`resolve_pipeline_for_draft`) is a second transport of the same answer, never a second source.
  return useMemo(
    () => (draft ? heldRead(draft.pipeline) : served),
    [draft, served],
  );
}

// A pipeline's node rows for one scope, at `useConnector`'s address: the one door every node surface reads, so a
// host hands identity, never the rows. The read rides beside its rows: a pending read is never an empty node.
export function useNodeSchema(scope: NodeScope, address: string | null): NodeSchemaReading {
  const read = useConnector(address);
  return useMemo(() => ({ read, ...nodeSchemaReading(shownData(read), scope) }), [read, scope]);
}

// The names a criterion's sliders weigh: the core's, then those the connector at `useConnector`'s address binds.
export function useWeighables(address: string | null = null): readonly Weighable[] {
  const own = shownData(useConnector(address))?.cell_bindings;
  return useMemo(() => weighables(own ?? []), [own]);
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
