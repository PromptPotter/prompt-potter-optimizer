import { createContext, useContext, useMemo, type ReactNode } from "react";
import { dashboardRead, entryRead, hierarchyRead, meRead, subtreeRead } from "@/lib/api";
import type { Filable, HierarchyCampaign, HierarchyCandidate, HierarchyCycle, ReadPair, Said, ServedDashboard, UnreadPair } from "@/lib/api/types";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useAddress, type Address } from "@/lib/nav";

/** The run on the page: its campaign's served tree, its own entry in it, and its dashboard while one is served. */
export interface Run {
  address: string;
  campaign: HierarchyCampaign;
  cycle: HierarchyCycle;
  dash: ServedDashboard | null;
  /** Every version by its address below its run (`r4/<key>`) for this run's, by whole address across the family. */
  versions: ReadonlyMap<string, HierarchyCandidate>;
  dataset: string | null;
  seen: Pick<Address, "at" | "lens" | "samples">;
  /** Whether its reader may file a kind, and the server's word where not. */
  may: (kind: Filable) => boolean;
  mayNot: (kind: Filable) => Said | null;
  /** Why its figures are the last ones known and move no more; null while they do. */
  lost: string | null;
}

const RunContext = createContext<Run | null>(null);

export const candidatesOf = (cycle: HierarchyCycle): HierarchyCandidate[] =>
  cycle.children.flatMap((c) => (c.entry_kind === "round" ? c.children : []));

/** A version's address as its run's sheets spell it: `r4/<key>`. */
export const below = (address: string): string => address.split("/").slice(-2).join("/");

/** The version the run stands on: its pick, else the prompt it started from. */
export function leaderOf(run: Run): HierarchyCandidate | null {
  const pick = run.cycle.facts.standing?.selection;
  const own = candidatesOf(run.cycle);
  return (
    (pick && own.find((v) => v.facts.reading.arm.key === pick.key && v.facts.reading.arm.round === pick.round)) ??
    own.find((v) => v.facts.standing === "origin") ??
    null
  );
}

/** The reading the run's result is said by: the examples kept aside where they were asked, else those it searched on. */
export function resultOf(run: Run): { pair: ReadPair | UnreadPair | null; unseen: boolean } {
  const { bench, standing } = run.cycle.facts;
  if (bench?.vs_origin.state === "read") return { pair: bench.vs_origin, unseen: true };
  return { pair: standing?.vs_origin ?? null, unseen: false };
}

// The run an address names: its own, or the newest of the campaign it names.
function usePlace(address: string): { cycle: string | null; campaign: string | null; read: ReadResult<unknown> } {
  const list = useRead(hierarchyRead());
  const listed = shownData(list)?.entries.find(
    (e) => e.entry_kind === "campaign" && (e.address === address || e.children.some((c) => c.address === address)),
  );
  const own = useRead(listed === undefined && list.status !== "loading" ? entryRead(address) : null);
  const entry = listed?.entry_kind === "campaign" ? listed : shownData(own);
  if (entry === null) return { cycle: null, campaign: null, read: own.status === "idle" ? list : own };
  if (entry.entry_kind === "campaign")
    return { campaign: entry.address, cycle: entry.address === address ? entry.facts.live_cycle : address, read: list };
  return { campaign: entry.parent, cycle: address, read: own };
}

export function useRunAt(address: string): { run: Run | null; read: ReadResult<unknown> } {
  const { at, lens, samples } = useAddress();
  const place = usePlace(address);
  const treeRead = useRead(
    place.campaign === null || place.cycle === null
      ? null
      : subtreeRead(
          place.campaign,
          lens !== null || samples !== null ? { lens, samples } : null,
          at !== null ? { at, cycle: place.cycle } : null,
        ),
  );
  const dashRead = useRead(place.cycle === null ? null : dashboardRead(place.cycle, at, samples));
  const dash = shownData(dashRead);
  const failed = treeRead.status === "failed" ? treeRead : dashRead.status === "failed" ? dashRead : null;
  const lost = failed?.failure.message ?? null;
  const campaign = shownData(treeRead);
  const run = useMemo(() => {
    const cycle = campaign?.children.find((c) => c.address === place.cycle);
    if (!campaign || !cycle) return null;
    const versions = new Map<string, HierarchyCandidate>();
    for (const c of campaign.children) for (const v of candidatesOf(c)) versions.set(v.address, v);
    for (const v of candidatesOf(cycle)) versions.set(below(v.address), v);
    const deep = campaign.facts.deep;
    return {
      address: cycle.address,
      campaign,
      cycle,
      dash,
      versions,
      dataset: [...cycle.tags, ...campaign.tags].find((t) => t.kind === "dataset")?.value ?? null,
      seen: { at, lens, samples },
      may: (kind: Filable) => deep?.filable.includes(kind) ?? false,
      mayNot: (kind: Filable) => deep?.filable_refusals.find((g) => g.kinds.includes(kind))?.said ?? null,
      lost,
    };
  }, [campaign, place.cycle, dash, at, lens, samples, lost]);
  return { run, read: place.campaign === null ? place.read : treeRead };
}

export function RunProvider({ run, children }: { run: Run; children: ReactNode }) {
  return <RunContext.Provider value={run}>{children}</RunContext.Provider>;
}

export function useRun(): Run {
  const run = useContext(RunContext);
  if (run === null) throw new Error("useRun must be used inside <RunProvider>");
  return run;
}

/** The account's own kinds: what this reader may file on no run. */
export function useMay(): (kind: Filable) => boolean {
  const me = shownData(useRead(meRead()));
  return (kind) => me?.filable.includes(kind) ?? false;
}
