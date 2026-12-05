import { useMemo } from "react";
import { subtreeRead, type SubtreeMask, type SubtreeMoment } from "@/lib/api/reads";
import type { Said, HierarchyCampaign, HierarchyCycle } from "@/lib/api/types";
import {
  campaignCandidates,
  cycleAt,
  indexLineage,
  tagValue,
  type LineageIndex,
} from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import type { CyclePath } from "@/lib/ids";
import { useAt, useKeys, useViewed } from "@/lib/state/workspace";

type CampaignTree = ReadResult<HierarchyCampaign>;

interface TreeKey {
  address: string | null;
  mask: SubtreeMask | null;
  moment: SubtreeMoment | null;
}

// The viewed tree's key off the address alone, which no dashboard landing moves. Keyed on the
// campaign, not the cycle: a same-campaign cycle switch keeps one read.
function useViewedTreeKey(): TreeKey {
  const viewed = useViewed();
  const at = useAt();
  const keys = useKeys();
  const samples = keys.samples && keys.samples.length > 0 ? keys.samples : null;
  return {
    address: viewed?.root.campaignId ?? null,
    mask: keys.lens || samples ? { lens: keys.lens, samples } : null,
    // The offset is the viewed LEAF's, which the campaign-keyed subtree is not addressed by.
    moment: at !== null && viewed !== null ? { at, cycle: viewed.path } : null,
  };
}

// No `onGone`: the dashboard read owns that verdict, and this reader may be another campaign's row.
function useTree(key: TreeKey | null): CampaignTree {
  const address = key?.address ?? null;
  return useRead(key && address ? subtreeRead(address, key.mask, key.moment) : null);
}

interface ViewedLineage {
  // The viewed leaf's own campaign in the read; null until its cycle resolves there.
  tree: HierarchyCampaign | null;
  // The top-level campaign's read the leaf's campaign sits in.
  treeRead: CampaignTree;
  // Every address of the read; the candidates of `tree` alone.
  index: LineageIndex;
  // The served line naming what re-read this tree's stats; null on the realized record.
  readUnder: Said | null;
}

export function useViewedLineage(): ViewedLineage {
  const viewed = useViewed();
  const leafPath = viewed?.path ?? null;
  const treeRead = useTree(useViewedTreeKey());
  const whole = indexLineage(shownData(treeRead));
  const cycle = cycleAt(whole, leafPath);
  // A cycle's `parent` is its campaign's address.
  const owner = cycle?.parent ? whole.byAddress.get(cycle.parent) : undefined;
  const tree = owner?.entry_kind === "campaign" ? owner : null;
  const index = useMemo<LineageIndex>(
    () => ({ ...whole, candidates: tree ? campaignCandidates(tree) : [] }),
    [whole, tree],
  );
  return useMemo(
    () => ({
      tree,
      treeRead,
      index,
      readUnder: cycle?.lines.find((l) => l.key === "read_under") ?? null,
    }),
    [tree, treeRead, index, cycle],
  );
}

// The viewed leaf's cycle entry: its `state` is the one word and next step every surface reads.
export function useViewedCycle(): HierarchyCycle | null {
  const { index } = useViewedLineage();
  const path = useViewed()?.path ?? null;
  return useMemo(() => cycleAt(index, path), [index, path]);
}

// The cycle at *path* off its own campaign's tree: an act filed on it reads the read its path came
// from, never the viewed cycle's (a compare channel's may be another campaign's, the exhibit's).
export function useCycleAt(path: CyclePath | null): HierarchyCycle | null {
  const campaignId = path?.[0]?.campaignId ?? null;
  const tree = shownData(useLineageTree(campaignId ?? "", campaignId !== null));
  return useMemo(() => cycleAt(indexLineage(tree), path), [tree, path]);
}

// The viewed LEAF's dataset, its served subtree tag: a drilled-in inner run names its own.
export function useViewedDatasetName(): string | null {
  return tagValue(useViewedCycle(), "dataset");
}

// A campaign's tree by its address: the viewed campaign's under the viewed lens and moment.
export function useLineageTree(address: string, enabled: boolean): CampaignTree {
  const viewed = useViewed();
  const viewedKey = useViewedTreeKey();
  const key = !enabled
    ? null
    : viewed?.root.campaignId === address
      ? viewedKey
      : { address, mask: null, moment: null };
  return useTree(key);
}
