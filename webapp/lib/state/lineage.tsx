import { useMemo } from "react";
import { entryRead, subtreeRead, type SubtreeMask, type SubtreeMoment } from "@/lib/api/reads";
import type { Said, HierarchyCampaign, HierarchyCycle } from "@/lib/api/types";
import {
  cycleAt,
  indexLineage,
  campaignOf,
  tagValue,
  type LineageIndex,
} from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewState } from "@/lib/state/view-state";
import { useAt, useKeys, useViewed } from "@/lib/state/workspace";

type CampaignTree = ReadResult<HierarchyCampaign>;

interface TreeKey {
  address: string | null;
  mask: SubtreeMask | null;
  moment: SubtreeMoment | null;
}

// The viewed tree's key off the address alone, which no dashboard landing moves. Keyed on the
// leaf's own campaign, not the cycle: a same-campaign cycle switch keeps one read.
function useViewedTreeKey(): TreeKey {
  const viewed = useViewed();
  const at = useAt();
  const keys = useKeys();
  const samples = keys.samples && keys.samples.length > 0 ? keys.samples : null;
  return {
    address: viewed?.campaign ?? null,
    mask: keys.lens || samples ? { lens: keys.lens, samples } : null,
    // The offset is the viewed LEAF's, which the campaign-keyed subtree is not addressed by.
    moment: at !== null && viewed !== null ? { at, cycle: viewed.address } : null,
  };
}

// No `onGone`: the dashboard read owns that verdict, and this reader may be another campaign's row.
function useTree(key: TreeKey | null): CampaignTree {
  const address = key?.address ?? null;
  return useRead(key && address ? subtreeRead(address, key.mask, key.moment) : null);
}

// A read standing without the cycle asked of it: transient, as the feed re-asks once it moves.
export const LINEAGE_WARMING = "This run is not in the lineage read yet; it is re-read as it lands.";

interface ViewedLineage {
  // The viewed leaf's own campaign (`campaignOf`), the read's root. Null while `treeRead` holds no
  // data (not read yet), or while it stands without the leaf's cycle (a fork whose dashboard landed first).
  tree: HierarchyCampaign | null;
  // The read of the leaf's own campaign, at any depth.
  treeRead: CampaignTree;
  // Whether the tree answers the mask on screen. Under one just asked, or refused, it is the last one's, and
  // so are its lens facts: a surface draws none of them.
  answered: boolean;
  // Every address of the read, at any depth.
  index: LineageIndex;
  // The served line naming what re-read this tree's stats; null on the realized record.
  readUnder: Said | null;
}

export function useViewedLineage(): ViewedLineage {
  const viewed = useViewed();
  const leaf = viewed?.address ?? null;
  const treeRead = useTree(useViewedTreeKey());
  const index = indexLineage(shownData(treeRead));
  const cycle = cycleAt(index, leaf);
  const tree = campaignOf(index, leaf);
  return useMemo(
    () => ({
      tree,
      treeRead,
      answered: treeRead.status === "ready",
      index,
      readUnder: cycle?.lines.find((l) => l.key === "read_under") ?? null,
    }),
    [tree, treeRead, index, cycle],
  );
}

const NOBODY: ReadonlySet<string> = new Set();

// The entries an open Steer & fork draft withdrew from the viewed tree, by address: nothing ran at the
// setup it edited, so every number resting on that point (`rests_on`, served) reads `?` until the fork
// runs it; an unknown producer (`null`) reads `?` under any draft.
export function useWithdrawn(): ReadonlySet<string> {
  const { index } = useViewedLineage();
  const edited = useViewState(useViewed()?.rootCampaign ?? null, "steerEdited")?.candidate ?? null;
  return useMemo(() => {
    if (edited === null) return NOBODY;
    const rests = (on: string[] | null) => on === null || on.includes(edited);
    const out = new Set<string>();
    for (const [address, e] of index.byAddress) {
      if (e.entry_kind === "candidate") {
        if (rests(e.facts.rests_on)) out.add(address);
      } else if (e.entry_kind === "cycle" || e.entry_kind === "inner_cycle") {
        // A cycle whose deep facts are unread rests on an unknown producer.
        if (rests(e.facts.deep?.rests_on ?? null)) out.add(address);
      }
    }
    return out;
  }, [index, edited]);
}

// The viewed leaf's cycle entry: its `state` is the one word and next step every surface reads.
export function useViewedCycle(): HierarchyCycle | null {
  const { index } = useViewedLineage();
  const address = useViewed()?.address ?? null;
  return useMemo(() => cycleAt(index, address), [index, address]);
}

// Where the cycle at *address* sits, at any depth: its campaign, and the top-level cycle it ran under, as its
// entry says them: the listing's, or its own where no listing holds it (an inner run's, the exhibit's). Null
// until one does.
export function usePlaceAt(address: string | null): { campaign: string | null; root: string | null } {
  const listed = useEntry(address);
  const own = shownData(useRead(address !== null && listed === null ? entryRead(address) : null));
  const entry = listed ?? own;
  return { campaign: entry?.parent ?? null, root: entry?.entry_kind === "cycle" ? entry.owner : null };
}

// The cycle at *address* off its own campaign's tree: an act filed on it reads the read its address came
// from, never the viewed cycle's (a pin's may be another campaign's, the exhibit's).
export function useCycleAt(address: string | null): HierarchyCycle | null {
  const { campaign } = usePlaceAt(address);
  const tree = shownData(useLineageTree(campaign ?? "", campaign !== null));
  return useMemo(() => cycleAt(indexLineage(tree), address), [tree, address]);
}

// The viewed LEAF's dataset, its served subtree tag: a drilled-in inner run names its own.
export function useViewedDatasetName(): string | null {
  return tagValue(useViewedCycle(), "dataset");
}

// A campaign's tree by its address at any depth: the viewed leaf's campaign's under the viewed lens and moment.
export function useLineageTree(address: string, enabled: boolean): CampaignTree {
  const viewedKey = useViewedTreeKey();
  const key = !enabled ? null : viewedKey.address === address ? viewedKey : { address, mask: null, moment: null };
  return useTree(key);
}
