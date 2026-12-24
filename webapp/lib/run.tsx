// One run as the thread reads it. A box asks these for the run it stands in (`RunProvider`), so the same box
// draws the open conversation's run or an inner one; each hook is one served read.

import { createContext, useContext, useMemo, type ReactNode } from "react";
import {
  campaignPipelineRead,
  cellsRead,
  dashboardRead,
  entryRead,
  evidenceRead,
  meRead,
  roundRead,
  subtreeRead,
} from "@/lib/api/reads";
import type {
  ArmName,
  CellStatus,
  Evidence,
  Filable,
  HardSampleOrder,
  HardSamplesScope,
  HierarchyCampaign,
  HierarchyCandidate,
  HierarchyCycle,
  HierarchyEntry,
  HierarchyRound,
  InnerCycleOutline,
  Said,
  ServedArm,
  ServedDashboard,
  WarmingDashboard,
} from "@/lib/api/types";
import { nodeSchemaReading, tagValue } from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { useEntry } from "@/lib/hooks/useRegistry";
import type { ReadResult } from "@/lib/read-cache";
import { createModuleStore } from "@/lib/state/module-store";
import { usePlace } from "@/lib/thread";

interface Run {
  address: string;
  campaign: string;
  // The thread's own run carries the thread's look; an inner one is read plainly.
  at: number | null;
  samples: readonly number[] | null;
  lens: string | null;
}

const RunContext = createContext<Run | null>(null);

export function useRun(): Run {
  const run = useContext(RunContext);
  if (run === null) throw new Error("useRun must be used inside <RunProvider>");
  return run;
}

// Where an address leads: a cycle is itself, a campaign its line's cycle, so a fork is followed. The read is the
// entry's own where no list of the reader's holds it.
export function useSubject(subject: string | null): { read: ReadResult<HierarchyEntry> | null; address: string | null; campaign: string | null } {
  const listed = useEntry(subject);
  const own = useRead(subject !== null && listed === null ? entryRead(subject) : null);
  const entry = listed ?? shownData(own);
  return {
    read: listed === null ? own : null,
    address: entry === null ? null : entry.entry_kind === "campaign" ? entry.facts.live_cycle : entry.address,
    campaign: entry === null ? null : entry.entry_kind === "campaign" ? entry.address : entry.parent,
  };
}

export function RunProvider({ address, campaign, inner = false, children }: { address: string; campaign: string; inner?: boolean; children: ReactNode }) {
  const { at, samples, lens } = usePlace();
  const run = useMemo(
    () => (inner ? { address, campaign, at: null, samples: null, lens: null } : { address, campaign, at, samples, lens }),
    [address, campaign, inner, at, samples, lens],
  );
  return <RunContext.Provider value={run}>{children}</RunContext.Provider>;
}

export function useDash(): { read: ReadResult<ServedDashboard>; dash: ServedDashboard | null } {
  const { address, at, samples } = useRun();
  const read = useRead<ServedDashboard, ServedDashboard | WarmingDashboard>(dashboardRead(address, at, samples));
  return { read, dash: shownData(read) };
}

export interface Tree {
  read: ReadResult<HierarchyCampaign>;
  campaign: HierarchyCampaign | null;
  cycle: HierarchyCycle | null;
  // The cycle's own candidates, round by round in slot order; round 0's is the start.
  rounds: readonly HierarchyRound[];
  candidates: readonly HierarchyCandidate[];
  // Every candidate of the campaign, by address.
  byAddress: ReadonlyMap<string, HierarchyCandidate>;
  origin: HierarchyCandidate | null;
}

export const roundsOf = (cycle: HierarchyCycle | null): HierarchyRound[] =>
  cycle?.children.filter((c): c is HierarchyRound => c.entry_kind === "round") ?? [];
export const candidatesOf = (cycle: HierarchyCycle | null): HierarchyCandidate[] => roundsOf(cycle).flatMap((r) => r.children);

export function useTree(): Tree {
  const { address, campaign, at, samples, lens } = useRun();
  const mask = lens !== null || samples !== null ? { lens, samples } : null;
  const read = useRead(subtreeRead(campaign, mask, at === null ? null : { at, cycle: address }));
  const tree = shownData(read);
  return useMemo(() => {
    const cycle = tree?.children.find((c) => c.address === address) ?? null;
    const byAddress = new Map((tree?.children ?? []).flatMap(candidatesOf).map((c) => [c.address, c]));
    const origin = byAddress.get(cycle?.facts.deep?.origin ?? "") ?? null;
    return { read, campaign: tree, cycle, rounds: roundsOf(cycle), candidates: candidatesOf(cycle), byAddress, origin };
  }, [read, tree, address]);
}

// The inner runs a candidate's cells were, of a run that optimizes the optimizer.
export const innerRunsOf = (candidate: HierarchyCandidate | null): InnerCycleOutline[] =>
  candidate?.children.flatMap((c) => c.children) ?? [];

export function useRound(round: number | null) {
  const { address, at } = useRun();
  const read = useRead(round === null ? null : roundRead(address, round, at));
  const view = shownData(read);
  const arm = (key: string): ServedArm | null => view?.candidates.find((a) => a.reading.arm.key === key) ?? null;
  return { read, view, arm };
}

// A candidate as a box is keyed: `r<round>/<arm>`, its served address's own tail.
export const armKey = ({ round, key }: Pick<ArmName, "round" | "key">): string => `r${round}/${key}`;
export function parseArm(key: string | null): { round: number; arm: string } | null {
  const m = /^r(\d+)\/(.+)$/.exec(key ?? "");
  return m ? { round: Number(m[1]), arm: m[2]! } : null;
}

export function useDataset(): string | null {
  return tagValue(useTree().cycle, "dataset");
}

export interface CellsAsk {
  arm?: string | undefined;
  round?: number | undefined;
  status?: CellStatus | undefined;
  scope?: HardSamplesScope;
  order?: HardSampleOrder | null;
}
export function useCells({ arm, round, status, scope = "cycle", order = null }: CellsAsk, on = true) {
  const { address, at } = useRun();
  const name = useDataset();
  return useRead(on && name !== null ? cellsRead(name, address, scope, order, { candidateId: arm, round, status }, at) : null);
}

// The pipeline this run's cells went through, as it runs, or the one a candidate runs.
export function usePipeline(at: string | null = null) {
  const { campaign, address } = useRun();
  const read = useRead(campaignPipelineRead(campaign, at ?? address));
  const served = shownData(read);
  return useMemo(
    () => ({ read, served, target: nodeSchemaReading(served, "target"), optimizer: nodeSchemaReading(served, "optimizer") }),
    [read, served],
  );
}

type Files = ((kind: Filable) => boolean) & { refusal: (kind: Filable) => Said | null };
const filesOf = (served: { filable: Filable[]; filable_refusals: { kinds: Filable[]; said: Said }[] } | null | undefined): Files =>
  Object.assign((kind: Filable) => served?.filable.includes(kind) ?? false, {
    refusal: (kind: Filable) => served?.filable_refusals.find((g) => g.kinds.includes(kind))?.said ?? null,
  });

// Whether this reader may file a kind on this run, as the server says; and the same on their account.
export const useFiles = (): Files => filesOf(useTree().campaign?.facts.deep);
export const useAccountFiles = (): Files => filesOf(shownData(useRead(meRead())));

export function useEvidence(subjects: readonly string[], live: boolean, ask: Parameters<typeof evidenceRead>[1]): ReadResult<Evidence> {
  return useRead(subjects.length > 0 ? evidenceRead(subjects, ask, live) : null);
}

// The candidate a hand is changing in an open `steer` box: nothing ran at that setup, so every number that rests
// on it is withdrawn until the fork has run it.
const changed = createModuleStore<{ at: string | null }>({ at: null });
export const setChanged = (at: string | null): void => changed.set({ at });
export function useWithdrawn(candidate: HierarchyCandidate | null): boolean {
  const at = changed.useStore((s) => s.at);
  if (at === null || candidate === null) return false;
  const on = candidate.facts.rests_on;
  return candidate.address === at || on === null || on.includes(at);
}
