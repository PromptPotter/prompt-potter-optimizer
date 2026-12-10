import { describe, expect, it } from "vitest";
import {
  EMPTY_LINEAGE,
  campaignCandidates,
  indexLineage,
  mainLineOf,
  pathCampaign,
  withdrawnUnder,
} from "../lineage-candidates";
import type {
  CandidateFacts,
  CycleMint,
  HierarchyCandidate,
  HierarchyCycle,
} from "@/lib/api/types";
import { fixture } from "@/lib/test-fixtures";

const C = "camp__aaaaaa::cyc_root";
const FORK = "camp__aaaaaa::cyc_root_fork";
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
  const inner = campaign(own, [run]);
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
  return { top, inner };
}
const family = () => indexLineage(familyTree().top);

const under = (edited: string[], index = family()) =>
  [...withdrawnUnder(index, (c) => edited.includes(c.address))].sort();

describe("campaignCandidates", () => {
  it("lists the campaign's own candidates: a host's nested campaign adds none, yet its addresses resolve", () => {
    const { top } = familyTree();
    expect(campaignCandidates(top).map((c) => c.address)).toEqual([
      C0,
      R11,
      at(C, 1, "R1.2"),
      at(C, 2, "R2.1"),
      at(C, 2, "X2.2"),
    ]);
    expect(indexLineage(top).byAddress.get(F11)?.entry_kind).toBe("candidate");
  });
});

describe("pathCampaign", () => {
  it("resolves a path to the campaign its cycle sits in, an inner one on its own read alone, and an unread path to none", () => {
    const { top, inner } = familyTree();
    const index = indexLineage(top);
    const hop = (campaignId: string, cycleId: string) => ({ campaignId, cycleId });
    const nested = [hop("camp__aaaaaa", "cyc_root"), hop("inner__1", "cyc_inner")];
    const rows: [string, ReturnType<typeof hop>[] | null, string | null][] = [
      ["top-level", [hop("camp__aaaaaa", "cyc_root")], top.address],
      ["inner, on its outer's read", nested, null],
      ["absent", [hop("camp__aaaaaa", "cyc_gone")], null],
      ["no path", null, null],
    ];
    for (const [, path, owner] of rows) {
      expect(pathCampaign(index, path)?.address ?? null).toBe(owner);
    }
    expect(pathCampaign(indexLineage(inner), nested)?.address).toBe(inner.address);
  });
});

describe("withdrawnUnder", () => {
  it("takes the whole line under an edited point, across cycles and through a donor", () => {
    expect(under([R11])).toEqual(
      [at(C, 2, "R2.1"), at(C, 2, "X2.2"), R11, F11].sort(),
    );
  });

  it("takes only itself under a losing arm", () => {
    // A round's losers are not parents; over-reaching would blank a channel the edit cost nothing.
    expect(under([at(C, 1, "R1.2")])).toEqual([at(C, 1, "R1.2")]);
  });

  it("takes the family under the origin", () => {
    expect(under([C0])).toHaveLength(6);
  });

  it("is empty with nothing edited, and with no tree", () => {
    expect(under([])).toEqual([]);
    expect(under([R11], EMPTY_LINEAGE)).toEqual([]);
  });

  it("terminates on served edges that cycle", () => {
    const a = at(C, 0, "A");
    const b = at(C, 0, "B");
    const cyclic = indexLineage(
      campaign("c", [
        cycle(C, [
          cand(C, "A", { descends_from: b }),
          cand(C, "B", { descends_from: a }),
        ]),
      ]),
    );
    expect(under([a], cyclic)).toEqual([a, b]);
  });
});

describe("mainLineOf", () => {
  const origin = cand(C, "C0");
  // A supersede left one individual on two candidates: the line names the address, so the id decides nothing.
  const retired = cand(
    C,
    "R1.1",
    { round: 1, label: "retired" },
    {
      tags: [
        fixture("HierarchyTag", {
          kind: "superseded",
          value: FORK,
          label: "retired",
        }),
      ],
    },
  );
  const live = cand(FORK, "R1.1", { round: 1, label: "live" });
  const head = cand(C, "R3.1", { round: 3 });
  // A step its host's campaign holds, not this read.
  const hosted = "camp__hhhhhh::cycle_h::r0~arm_h";
  head.facts.main_line = [
    { round: 0, candidates: [hosted] },
    { round: 0, candidates: [origin.address] },
    { round: 1, candidates: [live.address] },
    { round: 2, candidates: [] },
    { round: 3, candidates: [head.address] },
    { round: 4, candidates: [] },
  ];
  const index = indexLineage(
    campaign("camp__aaaaaa", [
      cycle(C, [origin, retired, cand(C, "R1.2", { round: 1 }), head]),
      cycle(FORK, [live], "fork"),
    ]),
  );
  const line = mainLineOf(index, head).map((s) =>
    s.kind === "held" ? `held@${s.round}` : s.kind === "at_host" ? `host@${s.round}` : s.node.label,
  );

  it("reads the served crowns from the origin, names every held round and a step at its host", () => {
    expect(line).toEqual(["host@0", "C0", "live", "held@2", "R3.1", "held@4"]);
  });
});
