import type {
  HierarchyCandidate,
  LineageNode,
  HierarchyCampaign,
  HierarchyCycle,
  HierarchyEntry,
  InnerCycleOutline,
  SubjectReading,
  DisplayMetric,
} from "@/lib/api/types";
import { readingPath } from "@/lib/api/reads";
import { selectedCandidateOf, type SelectedCandidate } from "@/lib/types";
import { pickedAddressOf, type CandidatePick } from "@/lib/address";
import { tagValue } from "./hierarchy";
import { cycleAddressOf, encodeCyclePath, type CyclePath } from "@/lib/ids";
import { metricLevel } from "./headline-stats";

export interface RetiredGroup {
  // The address of the cycle that took the tail's place.
  branch: string;
  candidates: HierarchyCandidate[];
}

// Grouped by BRANCH: two cuts retire two different tails.
export function splitRetired<N extends LineageNode>(
  rows: readonly N[],
): { live: N[]; retired: RetiredGroup[] } {
  const byBranch = new Map<string, HierarchyCandidate[]>();
  const live: N[] = [];
  for (const node of rows) {
    const branch = node.entry_kind === "candidate" ? tagValue(node, "superseded") : null;
    if (node.entry_kind === "candidate" && branch) {
      byBranch.set(branch, [...(byBranch.get(branch) ?? []), node]);
    } else live.push(node);
  }
  return { live, retired: [...byBranch].map(([branch, candidates]) => ({ branch, candidates })) };
}

// A cycle's own candidates, round by round in slot order, then the outlined cycles of the inner
// campaigns it holds unplaced; a candidate's, the outlined cycles of the inner campaigns it hosts.
export function childNodes(node: LineageNode): LineageNode[] {
  if (node.entry_kind === "candidate") return node.children.flatMap((c) => c.children);
  return node.children.flatMap<LineageNode>((c) => c.children);
}

// A candidate entry as the workspace's pick (`workspace.tsx::pickCandidate`).
export function pickOf(node: HierarchyCandidate): CandidatePick {
  const { round, key } = node.facts.reading.arm;
  return { round, arm: key };
}

export function selectedNodeOf(node: HierarchyCandidate, cycleId: string): SelectedCandidate {
  const { round, key, label } = node.facts.reading.arm;
  return selectedCandidateOf(cycleId, round, key, label);
}

export interface LineageIndex {
  // Every entry but a round, an inner run's outline included.
  byAddress: ReadonlyMap<string, HierarchyEntry>;
  // Every cycle at any depth, a campaign's root first.
  cycles: readonly HierarchyCycle[];
}

export const EMPTY_LINEAGE: LineageIndex = { byAddress: new Map(), cycles: [] };

// Keyed on the body it read: every reader of one tree shares one index.
const indexed = new WeakMap<HierarchyCampaign, LineageIndex>();

export function indexLineage(root: HierarchyCampaign | null): LineageIndex {
  if (!root) return EMPTY_LINEAGE;
  const known = indexed.get(root);
  if (known) return known;
  const byAddress = new Map<string, HierarchyEntry>();
  const cycles: HierarchyCycle[] = [];
  const visit = (entry: HierarchyEntry): void => {
    if (entry.entry_kind !== "round") byAddress.set(entry.address, entry);
    if (entry.entry_kind === "cycle") cycles.push(entry);
    entry.children.forEach(visit);
  };
  visit(root);
  const index = { byAddress, cycles };
  indexed.set(root, index);
  return index;
}

// A campaign's own candidates, cycle by cycle: a campaign nested under one is its host's measurement,
// never a row of this lineage.
export function campaignCandidates(campaign: HierarchyCampaign): HierarchyCandidate[] {
  return campaign.children.flatMap(candidatesOf);
}

// The campaign the cycle at *path* sits in, its own at any depth (a cycle's `parent` is its
// campaign's address); null where the read holds no cycle there.
export function pathCampaign(index: LineageIndex, path: CyclePath | null): HierarchyCampaign | null {
  const owner = cycleAt(index, path)?.parent;
  const entry = owner ? index.byAddress.get(owner) : undefined;
  return entry?.entry_kind === "campaign" ? entry : null;
}

export function cycleAt(index: LineageIndex, path: CyclePath | null): HierarchyCycle | null {
  const entry = path ? index.byAddress.get(encodeCyclePath(path)) : undefined;
  return entry?.entry_kind === "cycle" ? entry : null;
}

function cycleOf(index: LineageIndex, node: LineageNode): HierarchyCycle | InnerCycleOutline | null {
  if (node.entry_kind !== "candidate") return node;
  const entry = index.byAddress.get(cycleAddressOf(node.address));
  return entry?.entry_kind === "cycle" || entry?.entry_kind === "inner_cycle" ? entry : null;
}

export function candidateAt(index: LineageIndex, address: string | null): HierarchyCandidate | null {
  const entry = address ? index.byAddress.get(address) : undefined;
  return entry?.entry_kind === "candidate" ? entry : null;
}

// The address of the candidate a reading resolved to: its cycle, its round, its arm.
export function readingAddress(reading: SubjectReading): string {
  const cycle = encodeCyclePath(readingPath(reading));
  return pickedAddressOf(cycle, { round: reading.round, arm: reading.candidate_id });
}

// A channel's arms on its reading's cycle: its own, the one standing, and the newest; `seed` is
// what its pick reads until picked.
export function channelArms(index: LineageIndex, reading: SubjectReading | null, headline: boolean) {
  const candidates = candidatesAtPath(index, reading && readingPath(reading));
  const own = reading ? candidateAt(index, readingAddress(reading)) : null;
  const winner = candidates.find((c) => c.facts.stands) ?? own;
  const latest = candidates.find((c) => c.facts.cycle_latest) ?? null;
  return { own, winner, latest, seed: headline ? winner : own };
}

export function candidatesAtPath(index: LineageIndex, path: CyclePath | null): HierarchyCandidate[] {
  const cycle = cycleAt(index, path);
  return cycle ? candidatesOf(cycle) : [];
}

// A cycle's candidates, round by round in slot order; not the inner campaigns it holds unplaced.
export function candidatesOf(cycle: HierarchyCycle): HierarchyCandidate[] {
  return cycle.children.flatMap((c) => (c.entry_kind === "round" ? c.children : []));
}

// By its hierarchy address on the cycle of *path*'s line that walked its round: a round below a
// fork's cut is its parent line's (`CycleSpawn.cut_round`), so an arm a fork inherited resolves
// where it ran. One arm re-measured in two rounds is two candidates.
export function armAt(
  index: LineageIndex,
  path: CyclePath | null,
  pick: CandidatePick,
): HierarchyCandidate | null {
  let cycle = cycleAt(index, path);
  while (cycle?.facts.spawn && pick.round < cycle.facts.spawn.cut_round) {
    const parent = index.byAddress.get(cycle.facts.spawn.parent);
    cycle = parent?.entry_kind === "cycle" ? parent : null;
  }
  const entry = cycle && index.byAddress.get(pickedAddressOf(cycle.address, pick));
  return entry?.entry_kind === "candidate" ? entry : null;
}

// Every candidate *edited* holds and each descending from one along the served descent
// (`descends_from`, `donor`), by address at any depth: an edit withdraws every measurement under it.
export function withdrawnUnder(
  index: LineageIndex,
  edited: (c: HierarchyCandidate) => boolean,
): ReadonlySet<string> {
  const settled = new Map<string, boolean>();
  const walk = (address: string | null): boolean => {
    const c = candidateAt(index, address);
    if (c === null) return false;
    const held = settled.get(c.address);
    if (held !== undefined) return held;
    // Settled false first, so a cycle in the served edges terminates instead of hanging the tab.
    settled.set(c.address, false);
    const out = edited(c) || walk(c.facts.descends_from) || walk(c.facts.donor);
    settled.set(c.address, out);
    return out;
  };
  return new Set([...index.byAddress.keys()].filter(walk));
}

export type LineStep =
  | { kind: "step"; node: HierarchyCandidate }
  | { kind: "held"; round: number }
  | { kind: "at_host"; round: number; address: string };

// A step this read does not hold (a line that began in its host's campaign) continues at its host.
export function mainLineOf(index: LineageIndex, head: HierarchyCandidate): LineStep[] {
  return head.facts.main_line.flatMap<LineStep>((step) => {
    if (step.candidates.length === 0) return [{ kind: "held", round: step.round }];
    return step.candidates.map<LineStep>((address) => {
      const node = candidateAt(index, address);
      return node ? { kind: "step", node } : { kind: "at_host", round: step.round, address };
    });
  });
}

// As the cycle names it (`facts.deep.origin`): never a walk up `parent_ids`, never a round-0 label.
export function originOf(index: LineageIndex, node: LineageNode | null): HierarchyCandidate | null {
  const cycle = node ? cycleOf(index, node) : null;
  return candidateAt(index, cycle?.facts.deep?.origin ?? null);
}

export function originAt(index: LineageIndex, path: CyclePath | null): HierarchyCandidate | null {
  return originOf(index, cycleAt(index, path));
}

interface NodeOverlays {
  valueByKey: ReadonlyMap<string, number | null>;
}

export function nodeOverlays(campaign: HierarchyCampaign | null, metric: DisplayMetric): NodeOverlays {
  const valueByKey = new Map<string, number | null>();
  for (const arm of campaign ? campaignCandidates(campaign) : []) {
    valueByKey.set(arm.address, metricLevel(metric, arm.facts.reading));
  }
  return { valueByKey };
}
