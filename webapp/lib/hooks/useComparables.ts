import { useMemo } from "react";
import { cycleIn } from "@/lib/address";
import { servedSubject } from "@/lib/api/campaign-reads";
import type { Change, HierarchyCycle, ServedArm, StartedCampaign } from "@/lib/api/types";
import { candidateName, changesBetween, CROWN, figureOf, heldBy, tagValue, type HeldElement } from "@/lib/derivations";
import { useDashboard } from "@/lib/state/dashboard";
import { usePlaceAt } from "@/lib/state/lineage";
import { useElements } from "./useElements";
import { useLeaderRoster } from "./useLeaderEvidence";
import { useRegistry } from "./useRegistry";

interface Comparables {
  group: string;
  // They answer the same questions, so their texts can be read side by side.
  alike: boolean;
  of: readonly { address: string; label: string }[];
}

// THE list of what a candidate of the run *cycle* is compared with, wherever one is picked: the run's own candidates, the
// best of each other run on the same questions and of any other campaign, then each pin none of them names.
export function useComparables(cycle: string | null): readonly Comparables[] {
  const { dash } = useDashboard(cycle);
  const { campaign, dataset } = usePlaceAt(cycle);
  const { entries } = useRegistry();
  const { roster } = useLeaderRoster();
  return useMemo(() => {
    const own = (dash?.line ?? []).map(({ address, reading }) => ({
      address,
      label: candidateName({ ...reading.arm, address }) + (address === dash?.selected?.address ? ` ${CROWN}` : ""),
    }));
    const active = entries.filter((e): e is StartedCampaign => e.entry_kind === "campaign" && e.facts.lifecycle === "active");
    const best = (alike: boolean) =>
      active
        .filter((e) => (tagValue(e, "dataset") === dataset) === alike)
        // Of its own campaign, the other runs.
        .flatMap((e): (StartedCampaign | HierarchyCycle)[] => (cycle?.startsWith(`${e.address}::`) ? e.children.filter((c) => e.address === campaign && c.address !== cycle) : [e]))
        .map((e) => ({ address: e.address, label: [e.label, figureOf(e, "result")?.value].filter(Boolean).join(" · ") }));
    const listed: Comparables[] = [
      { group: "In this run", alike: true, of: own },
      { group: "The best of another run on these questions", alike: true, of: best(true) },
      { group: "The best of another campaign", alike: false, of: best(false) },
    ];
    const named = new Set(listed.flatMap(({ of }) => of.map((one) => one.address)));
    const pinned = roster.flatMap(({ pinned, pin: { address }, label }) => (pinned && label !== null && !named.has(address) ? [{ address, label }] : []));
    return [...listed, { group: "Compared now", alike: true, of: pinned }].filter(({ of }) => of.length > 0);
  }, [dash, campaign, dataset, entries, roster, cycle]);
}

// What a candidate is held against, and what it then has otherwise: null where those texts cannot be read.
export interface Against {
  said: string;
  changes: readonly Change[] | null;
}

// A setting stands among a run's elements only where a candidate of that run moved it: two runs are held by their texts.
const texts = (held: readonly HeldElement[]) => held.filter(({ element }) => element.kind !== "config");

// The candidate *arm* of *cycle* held against the one at the address *asked*, none for "": as its round filed it, with who
// wrote each line, where that is its parent or the start, else by their texts.
export function useAgainst(cycle: string | null, arm: ServedArm | null, asked: string): Against | null {
  const { dash } = useDashboard(cycle);
  const { byAddress } = useRegistry();
  const own = dash?.line.find((c) => c.address === asked);
  // Its run, where that is another: a campaign stands for its latest.
  const other = asked === "" || own ? null : cycleIn(servedSubject(byAddress.get(asked)) ?? asked);
  const mine = useElements(cycle === null ? [] : [cycle]).get(cycle ?? "");
  const read = useElements(other === null ? [] : [other]);
  return useMemo(() => {
    if (arm === null || asked === "") return null;
    const held = heldBy(mine, arm.address);
    if (own) {
      const filed = arm.changed_from.find((f) => f.arm === own.reading.arm.key)?.changes;
      return { said: candidateName({ ...own.reading.arm, address: asked }), changes: filed ?? changesBetween(heldBy(mine, asked), held) };
    }
    const theirs = read.get(other!);
    if (theirs === undefined) return null;
    const best = theirs?.candidates.find((c) => c.address === asked) ?? theirs?.candidates.filter((c) => c.kept).at(-1);
    return { said: best ? `the other run's ${best.label}` : "the other run", changes: best ? changesBetween(texts(heldBy(theirs, best.address)), texts(held)) : null };
  }, [arm, asked, mine, own, other, read]);
}
