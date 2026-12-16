import { useMemo } from "react";
import { activeRead, hierarchyRead } from "@/lib/api/reads";
import type {
  ActiveSessionResponse,
  CycleHop,
  HierarchyCampaign,
  HierarchyCycle,
  HierarchyResponse,
  ListedCampaign,
  RunEntry,
  UnstartedCampaign,
} from "@/lib/api/types";
import { campaignAt } from "@/lib/derivations";
import type { ReadResult } from "@/lib/read-cache";
import { shownData, useRead } from "./useRead";

interface RegistryIndex {
  // Every lifecycle, so an address resolves whatever the filter lists; the unstarted lead.
  entries: readonly ListedCampaign[];
  // `entries` with a run: the ones `byAddress` holds, with their cycles.
  started: readonly HierarchyCampaign[];
  // The open check-ins, most recently edited first; each `address` is its draft id.
  unstarted: readonly UnstartedCampaign[];
  // Campaigns whose manifest the server could not read: an id and its fault, no entry.
  unreadable: HierarchyResponse["unreadable"];
  // An unstarted campaign is reached by its check-in, never an address here.
  byAddress: ReadonlyMap<string, RunEntry>;
  running: readonly HierarchyCycle[];
}

const EMPTY: RegistryIndex = {
  entries: [],
  started: [],
  unstarted: [],
  unreadable: [],
  byAddress: new Map(),
  running: [],
};

// Keyed on the body it read: every caller of one listing shares one index.
const indexed = new WeakMap<HierarchyResponse, RegistryIndex>();

export function registryOf(body: HierarchyResponse | null): RegistryIndex {
  if (body === null) return EMPTY;
  const hit = indexed.get(body);
  if (hit) return hit;
  const entries = body.entries;
  const started = entries.filter((c): c is HierarchyCampaign => c.entry_kind === "campaign");
  const byAddress = new Map<string, RunEntry>();
  for (const campaign of started) {
    byAddress.set(campaign.address, campaign);
    for (const cycle of campaign.children) byAddress.set(cycle.address, cycle);
  }
  // The dock's order is served (`HierarchyResponse.docked`).
  const running = body.docked.flatMap((address) => {
    const cycle = byAddress.get(address);
    return cycle?.entry_kind === "cycle" ? [cycle] : [];
  });
  const index: RegistryIndex = {
    entries,
    started,
    unstarted: entries.filter((c): c is UnstartedCampaign => c.entry_kind === "unstarted"),
    unreadable: body.unreadable,
    byAddress,
    running,
  };
  indexed.set(body, index);
  return index;
}

export function useRegistry(): RegistryIndex & { read: ReadResult<HierarchyResponse> } {
  const read = useRead(hierarchyRead());
  const index = registryOf(shownData(read));
  return useMemo(() => ({ read, ...index }), [read, index]);
}

export function useEntry(address: string | null): RunEntry | null {
  const { byAddress } = useRegistry();
  return address === null ? null : (byAddress.get(address) ?? null);
}

export function useCampaign(address: string | null): HierarchyCampaign | null {
  const { byAddress } = useRegistry();
  return address === null ? null : campaignAt(byAddress, address);
}

interface ActivePointer {
  read: ReadResult<ActiveSessionResponse>;
  // Null while none is: nothing to follow is a null `hop` and its `said` on a 200
  // (`cycle_addressing.py::followed_cycle`), never a failure.
  active: CycleHop | null;
}

export function useActivePointer(): ActivePointer {
  const read = useRead(activeRead());
  const hop = shownData(read)?.hop ?? null;
  const campaignId = hop?.campaign_id ?? null;
  const cycleId = hop?.cycle_id ?? null;
  // Keyed on the ids: a re-read's fresh body is the same hop.
  const active = useMemo(
    () => (campaignId && cycleId ? { campaign_id: campaignId, cycle_id: cycleId } : null),
    [campaignId, cycleId],
  );
  return { read, active };
}
