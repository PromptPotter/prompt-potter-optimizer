import { describe, expect, it } from "vitest";
import type {
  HierarchyCampaign,
  HierarchyCandidate,
  HierarchyCycle,
} from "@/lib/api/types";
import { armAt, candidatesAtPath, indexLineage } from "@/lib/derivations";
import { encodeCyclePath, type CyclePath } from "@/lib/ids";
import { fixture } from "@/lib/test-fixtures";

const ROOT: CyclePath = [{ campaignId: "demo__aaaaaa", cycleId: "cycle_root" }];
const FORK: CyclePath = [
  { campaignId: "demo__aaaaaa", cycleId: "cycle_root_fork_beef" },
];
const R = encodeCyclePath(ROOT);
const F = encodeCyclePath(FORK);

const innerRun = (
  outer: CyclePath,
  cycleId: string,
  task: string | null,
): HierarchyCampaign => {
  const campaignId = `inner__${cycleId}`;
  const address = `${encodeCyclePath(outer)}~${campaignId}`;
  const inner = fixture("HierarchyCycle", {
    address: encodeCyclePath([...outer, { campaignId, cycleId }]),
    parent: address,
  });
  inner.facts.mint = "inner";
  inner.facts.task = task;
  return fixture("HierarchyCampaign", { address, children: [inner] });
};

// Candidate *id* of *cycle*'s round *round*, holding *runs*.
function cand(
  cycle: string,
  id: string,
  round: number,
  label: string,
  runs: HierarchyCampaign[],
): HierarchyCandidate {
  const c = fixture("HierarchyCandidate", {
    address: `${cycle}/r${round}/${id}`,
    parent: `${cycle}/r${round}`,
    label,
    children: runs,
  });
  c.facts.individual = id;
  c.facts.reading.arm = { round, key: id, label };
  return c;
}

// *cycle* holding *rounds*, each one round's candidates.
function cycleOf(
  address: string,
  rounds: HierarchyCandidate[][],
): HierarchyCycle {
  const children = rounds.map((candidates) => {
    const round = candidates[0]!.facts.reading.arm.round;
    return fixture("HierarchyRound", {
      address: `${address}/r${round}`,
      parent: address,
      children: candidates,
      facts: { round, elects_on: "fitness" },
    });
  });
  return fixture("HierarchyCycle", {
    address,
    parent: "demo__aaaaaa",
    children,
  });
}

// Both cycles mint a C1.1: a fork's cells join on its own cycle's labels.
function tree(task = "justlogic-d234/seed-0"): HierarchyCampaign {
  const root = cycleOf(R, [
    [cand(R, "root-c0", 0, "C0", [innerRun(ROOT, "inner_a", task)])],
    [cand(R, "root-c1", 1, "C1.1", [innerRun(ROOT, "inner_b", task)])],
  ]);
  const fork = cycleOf(F, [
    [cand(F, "fork-c1", 1, "C1.1", [innerRun(FORK, "inner_c", task)])],
  ]);
  fork.facts.mint = "fork";
  return fixture("HierarchyCampaign", {
    address: "demo__aaaaaa",
    children: [root, fork],
  });
}

const index = () => indexLineage(tree());

describe("candidatesAtPath", () => {
  it("addresses a fork's own candidates", () => {
    expect(
      candidatesAtPath(index(), FORK).map((c) => c.facts.individual),
    ).toEqual(["fork-c1"]);
  });

  it("gives a cycle its OWN candidates, never a fork's", () => {
    expect(
      candidatesAtPath(index(), ROOT).map((c) => c.facts.individual),
    ).toEqual(["root-c0", "root-c1"]);
  });

  it("does not match a different campaign that reuses a cycle id", () => {
    const other: CyclePath = [
      { campaignId: "other__bbbbbb", cycleId: "cycle_root" },
    ];
    expect(candidatesAtPath(index(), other)).toEqual([]);
  });
});

describe("armAt", () => {
  it("meets a document's arm at that document's own address", () => {
    expect(
      armAt(index(), ROOT, { round: 1, arm: "root-c1" })?.facts.individual,
    ).toBe("root-c1");
    expect(
      armAt(index(), FORK, { round: 1, arm: "fork-c1" })?.facts.individual,
    ).toBe("fork-c1");
  });

  it("is null for an arm the ledger has not minted, in another round, and without an address", () => {
    expect(armAt(index(), ROOT, { round: 1, arm: "fork-c1" })).toBeNull();
    expect(armAt(index(), ROOT, { round: 2, arm: "root-c1" })).toBeNull();
    expect(armAt(index(), null, { round: 1, arm: "root-c1" })).toBeNull();
  });

  it("meets an arm a fork inherited below its cut on the parent line that walked it", () => {
    const cut = tree();
    const fork = cut.children[1]!;
    fork.facts.spawn = {
      parent: R,
      cut_round: 1,
      said: { key: "spawn", tone: "quiet", label: "✎", value: "steered by operator", sub: null, detail: null },
    };
    const lineage = indexLineage(cut);
    expect(armAt(lineage, FORK, { round: 0, arm: "root-c0" })?.address).toBe(`${R}/r0/root-c0`);
    // At and above the cut the fork's own round answers, never its parent's.
    expect(armAt(lineage, FORK, { round: 1, arm: "root-c1" })).toBeNull();
  });
});
