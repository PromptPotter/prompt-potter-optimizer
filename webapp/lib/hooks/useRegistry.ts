import { useMemo } from "react";
import { read } from "@/lib/api/reads";
import type {
  HierarchyCycle,
  HierarchyResponse,
  ListedCampaign,
  RunEntry,
  StartedCampaign,
  UnstartedCampaign,
} from "@/lib/api/types";
import type { ReadResult } from "@/lib/read-cache";
import { shownData, useRead } from "./useRead";

interface RegistryIndex {
  // Every lifecycle, so an address resolves whatever the filter lists; the unstarted lead.
  entries: readonly ListedCampaign[];
  // `entries` with a run: the ones `byAddress` holds, with their cycles.
  started: readonly StartedCampaign[];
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
  const started = entries.filter((c): c is StartedCampaign => c.entry_kind === "campaign");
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

// Every lifecycle: an address resolves whether or not the sidebar's filter lists it.
export const LISTING = read("hierarchy", { depth: 1, lifecycle: "all" });

export function useRegistry(): RegistryIndex & { read: ReadResult<HierarchyResponse> } {
  const served = useRead(LISTING);
  const index = registryOf(shownData(served));
  return useMemo(() => ({ read: served, ...index }), [served, index]);
}

export function useEntry(address: string | null): RunEntry | null {
  const { byAddress } = useRegistry();
  return address === null ? null : (byAddress.get(address) ?? null);
}
