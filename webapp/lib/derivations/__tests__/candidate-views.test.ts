import { describe, expect, it } from "vitest";
import { barLevel, barsAreCycles, candidateBars } from "../candidate-views";
import { EMPTY_LINEAGE, indexLineage } from "../lineage-candidates";
import type {
  ArmReading,
  CycleEntryFacts,
  LineArm,
  HierarchyCandidate,
  HierarchyCycle,
  VerificationMark,
} from "@/lib/api/types";
import { encodeCyclePath } from "@/lib/ids";
import { SERVED, fixture } from "@/lib/test-fixtures";

// A run whose selection reads *rate* on the cells it shares with its origin.
const standsAt = (rate: number) =>
  fixture("RunStanding", {
    vs_origin: fixture("ReadPair", {
      headline: { ...SERVED.ReadPair.headline, rate_a: 0.5, rate_b: rate },
    }),
  });
const own = (fitness: number, n = 0) =>
  fixture("OwnLevel", { fitness: fixture("Estimate", { value: fitness }), n });
// An arm its round held, neither leading nor selected.
const HELD = { held: true, selected: false, leading: false, crown: null };

const EMPTY = {
  index: EMPTY_LINEAGE,
  line: [] as LineArm[],
  sampleSet: null,
  every: true,
};

const OUTER = [{ campaignId: "camp__aaaaaa", cycleId: "cycle_root" }];
const C = encodeCyclePath(OUTER);

const arm = (
  id: string,
  label: string,
  reading: Partial<ArmReading> = {},
  facts: Partial<HierarchyCandidate["facts"]> = {},
  over: Partial<HierarchyCandidate> = {},
  at = C,
  round = 1,
) => {
  const c = fixture("HierarchyCandidate", {
    address: `${at}/r${round}/${id}`,
    parent: `${at}/r${round}`,
    label,
    ...over,
  });
  const armed = {
    own: null,
    state: "measuring" as const,
    election: HELD,
    on_origin_panel: null,
    ...reading,
  };
  c.facts = {
    ...c.facts,
    individual: id,
    ...facts,
    reading: fixture("ArmReading", {
      ...armed,
      arm: { round, label, key: id },
    }),
  };
  return c;
};

const cycleAt = (
  address: string,
  label: string,
  kids: HierarchyCandidate[],
) => {
  const round = kids[0]!.facts.reading.arm.round;
  const held = fixture("HierarchyRound", {
    address: `${address}/r${round}`,
    parent: address,
    children: kids,
    facts: { round, elects_on: "fitness" },
  });
  return fixture("HierarchyCycle", {
    address,
    parent: "camp__aaaaaa",
    label,
    children: [held],
  });
};
const cycle = (kids: HierarchyCandidate[]) => cycleAt(C, "root", kids);
const lineOf = (kids: HierarchyCandidate[]): LineArm[] =>
  kids.map((k) => ({
    address: k.address,
    reading: k.facts.reading,
    open_cells: [],
    verify: null,
    bench: null,
    overlap: null,
    short_panel: null,
  }));
// A cycle viewed as served: the tree lists its candidates, its dashboard serves their line.
const viewed = (kids: HierarchyCandidate[], line: LineArm[] = lineOf(kids)) => {
  const viewedNode = cycle(kids);
  const index = indexLineage(
    fixture("HierarchyCampaign", {
      address: "camp__aaaaaa",
      children: [viewedNode],
    }),
  );
  return { ...EMPTY, index, viewedNode, line };
};
const runsUnder = (runs: HierarchyCycle[]) =>
  arm(
    "a",
    "C1.1",
    {},
    {},
    {
      children: [
        fixture("HierarchyCampaign", {
          address: `${C}~inner__1`,
          children: runs,
        }),
      ],
    },
  );
// `label` as the server words a cycle measuring a task: the task's own name.
const run = (id: string, facts: Partial<CycleEntryFacts>, label?: string) => {
  const c = fixture("HierarchyCycle", {
    address: encodeCyclePath([
      ...OUTER,
      { campaignId: "inner__1", cycleId: id },
    ]),
    parent: `${C}~inner__1`,
    tags: [fixture("HierarchyTag", { kind: "mint", value: "inner", label: "inner" })],
    ...(label === undefined ? {} : { label }),
  });
  c.facts = { ...c.facts, mint: "inner", ...facts };
  return c;
};

describe("a bar is its line row, keyed into the tree by address", () => {
  it("draws the row's WHOLE reading, a live one included — never the tree's field by field", () => {
    const tree = arm("a", "C1.1", { own: own(0.7) });
    const live = fixture("ArmReading", {
      own: own(0.4, 8),
      arm: { round: 1, label: "C1.1", key: "a" },
    });
    const bars = candidateBars(
      viewed(
        [tree],
        [{ ...lineOf([tree])[0]!, reading: live, open_cells: [3, 4] }],
      ),
    );
    expect(bars[0]?.reading).toBe(live);
    expect(barLevel("fitness", bars[0]!)).toBe(0.4);
    expect(bars[0]).toMatchObject({ openCells: [3, 4] });
  });

  it("draws nothing for a row the tree does not list, never a placeholder bar", () => {
    const kids = [arm("a", "C1.1")];
    const gone = { ...lineOf(kids)[0]!, address: `${C}/r1/gone`, reading: fixture("ArmReading") };
    expect(
      candidateBars(viewed(kids, [...lineOf(kids), gone])).map((b) => b.key),
    ).toEqual([kids[0]!.address]);
  });
});

describe("cycle bars carry no verdict", () => {
  const runs = runsUnder([
    run("r1", { standing: standsAt(0.6) }, "justlogic"),
    run("r2", { task: "justlogic/seed-2", standing: standsAt(0.3) }, "seed-2"),
    run("r3", {
      standing: fixture("RunStanding", {
        vs_origin: SERVED.OverlapReading.lead,
      }),
    }, "inner ·r3"),
  ]);

  it("draws a run at its selection's served rate against its origin, blank where no pair was read", () => {
    const bars = candidateBars({ ...EMPTY, viewedNode: runs });
    expect(bars.map((b) => barLevel("fitness", b))).toEqual([0.6, 0.3, null]);
    expect(bars.map((b) => barLevel("composite", b))).toEqual([
      null,
      null,
      null,
    ]);
    // served: `label`, the one name every surface reads; the bar derives none.
    expect(bars.map((b) => b.label)).toEqual(["justlogic", "seed-2", "inner ·r3"]);
  });

  it("holds no reading and no basis — a run is not a scored row", () => {
    const bars = candidateBars({ ...EMPTY, viewedNode: runs });
    expect(bars[0]).toMatchObject({
      reading: null,
      node: { entry_kind: "cycle" },
    });
    expect(bars[0] && "overlap" in bars[0]).toBe(false);
  });

  it("is what barsAreCycles reports; a cycle's own arms are not runs", () => {
    expect(barsAreCycles(runs)).toBe(true);
    expect(barsAreCycles(cycle([arm("a", "C1.1")]))).toBe(false);
    expect(barsAreCycles(arm("a", "C1.1"))).toBe(false);
  });
});

describe("the overlap channel — drawn only on the WHOLE basis", () => {
  // served: `LineArm.overlap`, the subset's rate under `samples=`, else the origin-panel rate.
  const rate = { arm: { round: 1, label: "C1.1", key: "a" }, rate: 0.55, unit: "score", n: 20 } as const;
  const onBasis = (overlap: typeof rate | null) => {
    const kids = [arm("a", "C1.1", { own: own(0.7, 12) })];
    return viewed(kids, [{ ...lineOf(kids)[0]!, overlap }]);
  };

  it("draws the served overlap as it came and leaves the level alone", () => {
    const bars = candidateBars(onBasis(rate));
    expect(bars[0]).toMatchObject({ overlap: rate });
    expect(barLevel("fitness", bars[0]!)).toBe(0.7);
  });

  it("blanks a candidate the read served no overlap", () => {
    expect(candidateBars(onBasis(null))[0]).toMatchObject({ overlap: null });
  });
});

it("draws the served line whole: the tail a supersede cut retired is off it, never filtered here", () => {
  const retired = {
    tags: [
      fixture("HierarchyTag", {
        kind: "superseded",
        value: `${C}_fork`,
        label: "retired",
      }),
    ],
  };
  const tail = [arm("old1", "C10.1", { own: own(0.29) }, {}, retired), arm("old2", "C10.2")];
  const live = [arm("new1", "C10.1", { own: own(0.26) }), arm("new2", "C10.2")];
  // served: the line holds the live arms alone; the tree still lists the tail.
  const bars = candidateBars(viewed([...tail, ...live], lineOf(live)));
  expect(bars.map((b) => b.key)).toEqual(live.map((c) => c.address));
  // `idx` numbers the bars actually drawn — it is the join to the dendrogram beneath them.
  expect(bars.map((b) => b.idx)).toEqual([0, 1]);
});

it("leads a fork's bars with its line below the cut, the parent's candidates by address", () => {
  const below = [arm("c0", "C0"), arm("p1", "C1.1")];
  const forkAt = encodeCyclePath([
    { campaignId: "camp__aaaaaa", cycleId: "cycle_root_fork_1" },
  ]);
  const own = arm("f2", "C2.1", {}, {}, {}, forkAt, 2);
  const fork = cycleAt(forkAt, "fork", [own]);
  const index = indexLineage(
    fixture("HierarchyCampaign", {
      address: "camp__aaaaaa",
      children: [cycle(below), fork],
    }),
  );
  // served: the fork's dashboard folds its chain, so its line leads with its parent's rounds.
  const bars = candidateBars({
    ...EMPTY,
    index,
    viewedNode: fork,
    line: lineOf([...below, own]),
  });
  expect(bars.map((b) => b.key)).toEqual([...below, own].map((c) => c.address));
  expect(bars.map((b) => b.idx)).toEqual([0, 1, 2]);
});

it("reads a held round as its leading arm alone, and a round not yet held whole", () => {
  const led = arm("lead", "C1.2", { election: { ...HELD, leading: true } });
  const racing = [
    arm("r1", "C2.1", { election: { ...HELD, held: false } }),
    arm("r2", "C2.2", { election: { ...HELD, held: false } }),
  ];
  const shown = viewed([
    arm("lost", "C1.1"),
    led,
    arm("lost2", "C1.3"),
    ...racing,
  ]);
  const bars = candidateBars({ ...shown, every: false });
  expect(bars.map((b) => b.key)).toEqual(
    [led, ...racing].map((c) => c.address),
  );
  expect(bars.map((b) => b.idx)).toEqual([0, 1, 2]);
  expect(candidateBars(shown)).toHaveLength(5);
});

it("draws each pass its line row serves, by kind, and on no other", () => {
  const mark = (
    kind: VerificationMark["kind"],
    key: string,
  ): VerificationMark => ({
    kind,
    arm: { key, round: 1, label: "C1.2" },
    state: "running",
    rows: 10,
    scored: 0,
    level: null,
    failed_as: null,
  });
  const bench = mark("bench", "b");
  const verify = mark("verify", "a");
  const kids = [arm("a", "C1.1"), arm("b", "C1.2")];
  const [a, b] = lineOf(kids);
  const bars = candidateBars(viewed(kids, [{ ...a!, verify }, { ...b!, bench }]));
  expect(bars.map((b) => b.reading && [b.verify, b.bench])).toEqual([
    [verify, null],
    [null, bench],
  ]);
});
