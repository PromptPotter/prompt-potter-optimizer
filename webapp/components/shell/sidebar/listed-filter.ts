import type { HierarchyCampaign, ListedCampaign } from "@/lib/api/types";
import { tagValue } from "@/lib/derivations";
import { setDevice, UNFILTERED, type DeviceView } from "@/lib/state/view-state";

// What a filter can pick is a state a campaign is in: the wire's "all" would list nothing here.
export type ListedLifecycle = HierarchyCampaign["facts"]["lifecycle"];

type ListedFilter = DeviceView["listedFilter"];

export function clearListedFilter(): void {
  setDevice({ listedFilter: UNFILTERED });
}

export function isFiltered(filter: ListedFilter): boolean {
  return filter.lifecycle !== UNFILTERED.lifecycle || filter.dataset !== UNFILTERED.dataset;
}

export function datasetOf(campaign: ListedCampaign): string {
  return tagValue(campaign, "dataset") || "(unknown)";
}

// The active list leads with the unstarted: a setup waiting for Start is never behind a filter.
export function listedUnder(lifecycle: ListedLifecycle, campaign: ListedCampaign): boolean {
  return campaign.entry_kind === "unstarted"
    ? lifecycle === "active"
    : campaign.facts.lifecycle === lifecycle;
}
