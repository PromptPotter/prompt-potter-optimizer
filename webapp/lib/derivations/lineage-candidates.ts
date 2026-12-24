import type {
  HierarchyCandidate,
  LineageNode,
  HierarchyCampaign,
  HierarchyCycle,
  HierarchyEntry,
  InnerCycleOutline,
} from "@/lib/api/types";
import { type CandidatePick } from "@/lib/address";

// A candidate entry as the workspace's pick (`workspace.tsx::pickCandidate`).
export function pickOf(node: HierarchyCandidate): CandidatePick {
  const { round, key } = node.facts.reading.arm;
  return { round, arm: key };
}

export interface LineageIndex {
  // Every entry but a round, an inner run's outline included.
  byAddress: ReadonlyMap<string, HierarchyEntry>;
  // Every cycle at any depth, a campaign's root first.
  cycles: readonly HierarchyCycle[];
  // The address of the cycle each candidate ran on, by the candidate's.
  ranOn: ReadonlyMap<string, string>;
}

export const EMPTY_LINEAGE: LineageIndex = { byAddress: new Map(), cycles: [], ranOn: new Map() };

// Keyed on the body it read: every reader of one tree shares one index.
const indexed = new WeakMap<HierarchyCampaign, LineageIndex>();

export function indexLineage(root: HierarchyCampaign | null): LineageIndex {
  if (!root) return EMPTY_LINEAGE;
  const known = indexed.get(root);
  if (known) return known;
  const byAddress = new Map<string, HierarchyEntry>();
  const cycles: HierarchyCycle[] = [];
  const ranOn = new Map<string, string>();
  const visit = (entry: HierarchyEntry, cycle: string | null): void => {
    if (entry.entry_kind !== "round") byAddress.set(entry.address, entry);
    if (entry.entry_kind === "cycle") cycles.push(entry);
    if (entry.entry_kind === "candidate" && cycle !== null) ranOn.set(entry.address, cycle);
    const under = entry.entry_kind === "cycle" || entry.entry_kind === "inner_cycle" ? entry.address : cycle;
    entry.children.forEach((child) => visit(child, under));
  };
  visit(root, null);
  const index = { byAddress, cycles, ranOn };
  indexed.set(root, index);
  return index;
}

// The campaign the cycle at *address* sits in, its own at any depth (a cycle's `parent` is its
// campaign's address); null where the read holds no cycle there.
export function campaignOf(index: LineageIndex, address: string | null): HierarchyCampaign | null {
  const owner = cycleAt(index, address)?.parent;
  const entry = owner ? index.byAddress.get(owner) : undefined;
  return entry?.entry_kind === "campaign" ? entry : null;
}

export function cycleAt(index: LineageIndex, address: string | null): HierarchyCycle | null {
  const entry = address ? index.byAddress.get(address) : undefined;
  return entry?.entry_kind === "cycle" ? entry : null;
}

function cycleOf(index: LineageIndex, node: LineageNode): HierarchyCycle | InnerCycleOutline | null {
  if (node.entry_kind !== "candidate") return node;
  const entry = index.byAddress.get(index.ranOn.get(node.address) ?? "");
  return entry?.entry_kind === "cycle" || entry?.entry_kind === "inner_cycle" ? entry : null;
}

export function candidateAt(index: LineageIndex, address: string | null): HierarchyCandidate | null {
  const entry = address ? index.byAddress.get(address) : undefined;
  return entry?.entry_kind === "candidate" ? entry : null;
}

// A cycle's candidates, round by round in slot order; not the inner campaigns it holds unplaced.
export function candidatesOf(cycle: HierarchyCycle): HierarchyCandidate[] {
  return cycle.children.flatMap((c) => (c.entry_kind === "round" ? c.children : []));
}

// As the cycle names it (`facts.deep.origin`): never a walk up `parent_ids`, never a round-0 label.
export function originOf(index: LineageIndex, node: LineageNode | null): HierarchyCandidate | null {
  const cycle = node ? cycleOf(index, node) : null;
  return candidateAt(index, cycle?.facts.deep?.origin ?? null);
}

export function originAt(index: LineageIndex, address: string | null): HierarchyCandidate | null {
  return originOf(index, cycleAt(index, address));
}
