import { describe, expect, it } from "vitest";
import { indexLineage, withdrawnUnder } from "../lineage-candidates";
import type {
  CandidateFacts,
  CycleMint,
  HierarchyCandidate,
  HierarchyCycle,
} from "@/lib/api/types";
import { fixture } from "@/lib/test-fixtures";

const C = "camp__aaaaaa::cyc_root";
const INNER = `${C}~inner__1::cyc_inner`;

// Candidate *id* of *cycle*'s round *round*, keyed *key*, its served edges laid in *facts*.
function cand(
  cycle: string,
  id: string,
  {
    round = 0,
    key = id,
    label = id,
    ...facts
  }: Partial<CandidateFacts> & {
    round?: number;
    key?: string;
    label?: string;
  } = {},
  over: Partial<HierarchyCandidate> = {},
): HierarchyCandidate {
  const c = fixture("HierarchyCandidate", {
    address: `${cycle}/r${round}/${key}`,
    parent: `${cycle}/r${round}`,
    label,
    ...over,
  });
  c.facts = {
    ...c.facts,
    individual: id,
    main_line: [],
    descends_from: null,
    donor: null,
    ...facts,
  };
  c.facts.reading.arm = { round, key, label };
  return c;
}

const cycle = (
  address: string,
  cands: HierarchyCandidate[],
  mint: CycleMint = "root",
) => {
  const rounds = [...new Set(cands.map((c) => c.facts.reading.arm.round))].sort(
    (x, y) => x - y,
  );
  const children = rounds.map((round) =>
    fixture("HierarchyRound", {
      address: `${address}/r${round}`,
      parent: address,
      children: cands.filter((c) => c.facts.reading.arm.round === round),
      facts: { round, elects_on: "fitness" },
    }),
  );
  const c = fixture("HierarchyCycle", { address, children });
  c.facts.mint = mint;
  return c;
};
const campaign = (address: string, cycles: HierarchyCycle[]) =>
  fixture("HierarchyCampaign", { address, children: cycles });

const at = (cycle: string, round: number, key: string) =>
  `${cycle}/r${round}/${key}`;
const C0 = at(C, 0, "C0");
const R11 = at(C, 1, "R1.1");
const F11 = at(INNER, 0, "F1.1");

// A missed descendant fails SILENTLY: a channel keeps rendering a measurement an edit invalidated.
// The one individual repeats across cycles (`F1.1` re-proposes `R1.1`'s id), so only an address keys.
function familyTree() {
  const own = `${C}~inner__1`;
  const run = cycle(
    INNER,
    [cand(INNER, "R1.1", { key: "F1.1", descends_from: R11 })],
    "inner",
  );
  run.parent = own;
  const outline = fixture("InnerCampaignOutline", {
    address: own,
    children: [fixture("InnerCycleOutline", { address: INNER, parent: own, children: run.children })],
  });
  const top = campaign("camp__aaaaaa", [
    cycle(C, [
      cand(C, "C0"),
      cand(C, "R1.1", { round: 1, descends_from: C0 }, { children: [outline] }),
      cand(C, "R1.2", { round: 1, descends_from: C0 }),
      cand(C, "R2.1", { round: 2, descends_from: R11 }),
      cand(C, "X2.2", { round: 2, descends_from: C0, donor: F11 }),
    ]),
  ]);
  top.children.forEach((c) => (c.parent = top.address));
  return top;
}

const under = (edited: string[]) =>
  [...withdrawnUnder(indexLineage(familyTree()), (c) => edited.includes(c.address))].sort();

describe("withdrawnUnder", () => {
  it("takes the whole line under an edited point, across cycles and through a donor", () => {
    expect(under([R11])).toEqual(
      [at(C, 2, "R2.1"), at(C, 2, "X2.2"), R11, F11].sort(),
    );
    // The family under the origin.
    expect(under([C0])).toHaveLength(6);
  });
});
