import { describe, expect, it } from "vitest";
import type {
  HierarchyCampaign,
  HierarchyCandidate,
  HierarchyCycle,
  InnerCampaignOutline,
} from "@/lib/api/types";
import { armAt, indexLineage } from "@/lib/derivations";
import { encodeCyclePath, type CyclePath } from "@/lib/ids";
import { fixture } from "@/lib/test-fixtures";

const ROOT: CyclePath = [{ campaignId: "demo__aaaaaa", cycleId: "cycle_root" }];
const FORK: CyclePath = [
  { campaignId: "demo__aaaaaa", cycleId: "cycle_root_fork_beef" },
];
const R = encodeCyclePath(ROOT);
const F = encodeCyclePath(FORK);

const innerRun = (outer: CyclePath, cycleId: string): InnerCampaignOutline => {
  const campaignId = `inner__${cycleId}`;
  const address = `${encodeCyclePath(outer)}~${campaignId}`;
  const inner = fixture("InnerCycleOutline", {
    address: encodeCyclePath([...outer, { campaignId, cycleId }]),
    parent: address,
  });
  return fixture("InnerCampaignOutline", { address, children: [inner] });
};

// Candidate *id* of *cycle*'s round *round*, holding *runs*.
function cand(
  cycle: string,
  id: string,
  round: number,
  label: string,
  runs: InnerCampaignOutline[],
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
function tree(): HierarchyCampaign {
  const root = cycleOf(R, [
    [cand(R, "root-c0", 0, "C0", [innerRun(ROOT, "inner_a")])],
    [cand(R, "root-c1", 1, "C1.1", [innerRun(ROOT, "inner_b")])],
  ]);
  const fork = cycleOf(F, [
    [cand(F, "fork-c1", 1, "C1.1", [innerRun(FORK, "inner_c")])],
  ]);
  fork.facts.mint = "fork";
  return fixture("HierarchyCampaign", {
    address: "demo__aaaaaa",
    children: [root, fork],
  });
}

const index = () => indexLineage(tree());

describe("armAt", () => {
  it("meets a document's arm at that document's own address", () => {
    expect(
      armAt(index(), ROOT, { round: 1, arm: "root-c1" })?.facts.individual,
    ).toBe("root-c1");
    expect(
      armAt(index(), FORK, { round: 1, arm: "fork-c1" })?.facts.individual,
    ).toBe("fork-c1");
  });
});
