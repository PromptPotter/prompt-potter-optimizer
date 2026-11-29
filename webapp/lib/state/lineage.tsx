import { useMemo } from "react";
import { subtreeRead, type SubtreeMask, type SubtreeMoment } from "@/lib/api/reads";
import type { Said, HierarchyCampaign, HierarchyCycle } from "@/lib/api/types";
import { MASK_LENS_DEBOUNCE_MS } from "@/lib/cadence";
import { cycleAt, indexLineage, tagValue, type LineageIndex } from "@/lib/derivations";
import { lensOf, useMaskState, type MaskState } from "@/lib/state/scoring-mask";
import { useCellTerms } from "@/lib/hooks/useConnector";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useSelection } from "@/lib/state/selection";
import { createModuleStore } from "@/lib/state/module-store";
import type { CyclePath } from "@/lib/ids";
import { useWorkspace } from "@/lib/state/workspace";

type CampaignTree = ReadResult<HierarchyCampaign>;

// Keyed on the body it read: every reader of one tree shares one index.
const indexed = new WeakMap<HierarchyCampaign, LineageIndex>();
const NO_TREE = indexLineage(null);

export function lineageIndexOf(tree: HierarchyCampaign | null): LineageIndex {
  if (tree === null) return NO_TREE;
  let index = indexed.get(tree);
  if (!index) {
    index = indexLineage(tree);
    indexed.set(tree, index);
  }
  return index;
}

// "" (off), "score:<formula>", or "abort:<variant>", for the campaign it was picked on: a pick
// never leaks across campaigns. The open scoring-mask panel overrides it.
const lensStore = createModuleStore<{ campaignId: string | null; lens: string }>({
  campaignId: null,
  lens: "",
});

function useLens(campaignId: string | null): string {
  const { campaignId: pickedOn, lens } = lensStore.useStore();
  return pickedOn === campaignId ? lens : "";
}

// An operator's mask edit goes out once it rests; a cycle's seed goes out at once. The settle
// restarts on the SEED (`seededFor`), never the address: an address switch first shows the last
// address's mask unseeded, and resetting there would debounce the new seed like an edit.
const settling = createModuleStore<{ seed: string | null; live: string | null; settled: string | null }>(
  { seed: null, live: null, settled: null },
);
let settleTimer: ReturnType<typeof setTimeout> | undefined;

function useSettledLens(seed: string | null, live: string | null): string | null {
  const shown = settling.useStore();
  const now = settling.get();
  if (now.seed !== seed) {
    clearTimeout(settleTimer);
    settling.set({ seed, live, settled: live });
    return live;
  }
  if (now.live !== live) {
    settling.set({ live });
    clearTimeout(settleTimer);
    settleTimer = setTimeout(() => settling.set({ settled: live }), MASK_LENS_DEBOUNCE_MS);
  }
  return shown.seed === seed ? shown.settled : live;
}

interface TreeKey {
  address: string | null;
  mask: SubtreeMask | "seeding" | null;
  moment: SubtreeMoment | null;
}

// The tree's mask: `seeding` while the open mask panel's seed for the viewed address is not known,
// so an address's first tree goes out under its own seed and the campaign's last tree stands meanwhile.
export function treeMaskOf(
  { open, seededFor }: MaskState,
  address: string | null,
  lens: string | null,
  samples: readonly number[] | null,
): SubtreeMask | "seeding" | null {
  if (open && seededFor !== address) return "seeding";
  return lens || samples ? { lens, samples } : null;
}

// The viewed tree's key off the mask store, which no dashboard landing moves. Keyed on the
// campaign, not the cycle: a same-campaign cycle switch keeps one read.
function useViewedTreeKey(maskState: MaskState): TreeKey {
  const { open: maskOpen, mask, seededFor } = maskState;
  const { viewed, at } = useWorkspace();
  const viewedAddress = viewed?.address ?? null;
  const { sampleSet } = useSelection();
  const lens = useLens(viewed?.root.campaignId ?? null);
  // Every reader names the same seed, seeding or not: the viewed address once seeded, else null.
  const seed = seededFor === viewedAddress ? viewedAddress : null;
  const cellTerms = useCellTerms();
  const maskLens = useSettledLens(seed, maskOpen ? lensOf(mask, cellTerms) : null);
  const lensParam = maskOpen ? maskLens : lens || null;
  const samples = sampleSet && sampleSet.length > 0 ? sampleSet : null;
  return {
    address: viewed?.root.campaignId ?? null,
    mask: treeMaskOf(maskState, viewedAddress, lensParam, samples),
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
  tree: HierarchyCampaign | null;
  treeRead: CampaignTree;
  index: LineageIndex;
  lens: string;
  setLens: (lens: string) => void;
  maskActive: boolean;
  // The served line naming what re-read this tree's stats; null on the realized record.
  readUnder: Said | null;
  scoringMaskActive: boolean;
}

const masked = new WeakMap<LineageIndex, boolean>();

function maskActiveOf(index: LineageIndex): boolean {
  let active = masked.get(index);
  if (active === undefined) {
    active = index.candidates.some((c) => c.facts.divergence !== null || c.facts.divergent);
    masked.set(index, active);
  }
  return active;
}

export function useViewedLineage(): ViewedLineage {
  const { viewed } = useWorkspace();
  const campaignId = viewed?.root.campaignId ?? null;
  const leafPath = viewed?.path ?? null;
  const mask = useMaskState();
  const maskOpen = mask.open;
  const treeRead = useTree(useViewedTreeKey(mask));
  const tree = shownData(treeRead);
  const index = lineageIndexOf(tree);
  const lens = useLens(campaignId);
  return useMemo(
    () => ({
      tree,
      treeRead,
      index,
      lens,
      setLens: (next: string) => lensStore.set({ campaignId, lens: next }),
      maskActive: maskActiveOf(index),
      readUnder: cycleAt(index, leafPath)?.lines.find((l) => l.key === "read_under") ?? null,
      scoringMaskActive: maskOpen,
    }),
    [tree, treeRead, index, lens, campaignId, leafPath, maskOpen],
  );
}

// The viewed leaf's cycle entry: its `state` is the one word and next step every surface reads.
export function useViewedCycle(): HierarchyCycle | null {
  const { index } = useViewedLineage();
  const path = useWorkspace().viewed?.path ?? null;
  return useMemo(() => cycleAt(index, path), [index, path]);
}

// The cycle at *path* off its own campaign's tree: an act filed on it reads the read its path came
// from, never the viewed cycle's (a compare channel's may be another campaign's, the exhibit's).
export function useCycleAt(path: CyclePath | null): HierarchyCycle | null {
  const campaignId = path?.[0]?.campaignId ?? null;
  const tree = shownData(useLineageTree(campaignId ?? "", campaignId !== null));
  return useMemo(() => cycleAt(lineageIndexOf(tree), path), [tree, path]);
}

// The viewed LEAF's dataset, its served subtree tag: a drilled-in inner run names its own.
export function useViewedDatasetName(): string | null {
  return tagValue(useViewedCycle(), "dataset");
}

// A campaign's tree by its address: the viewed campaign's under the viewed mask and moment.
export function useLineageTree(address: string, enabled: boolean): CampaignTree {
  const { viewed } = useWorkspace();
  const viewedKey = useViewedTreeKey(useMaskState());
  const key = !enabled
    ? null
    : viewed?.root.campaignId === address
      ? viewedKey
      : { address, mask: null, moment: null };
  return useTree(key);
}
