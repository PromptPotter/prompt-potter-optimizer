import { describe, expect, it } from "vitest";
import type {
  CycleMint,
  CycleSpawn,
  HierarchyCampaign,
  HierarchyCandidate,
  MainLineStep,
  HierarchyCycle,
} from "@/lib/api/types";
import {
  DENSE,
  ROOMY,
  LANE_H,
  TOP_PAD,
  extentKeys,
  expandedLaneSpan,
  layout,
  pairedRow,
  BOTTOM_PAD,
  FIRST_ROW_Y,
  NODE_ROW_Y,
  ROW_H,
  type PairedRow,
} from "../lineage-tree";
import { candidatesOf } from "@/lib/derivations";
import { decodeCyclePath, encodeCyclePath } from "@/lib/ids";
import { fixture } from "@/lib/test-fixtures";

type Rounds = (number | { n: number; held?: boolean })[];

const A = encodeCyclePath([{ campaignId: "camp", cycleId: "cycle_a" }]);
const B = encodeCyclePath([{ campaignId: "camp", cycleId: "cycle_a_fork_b" }]);

// Round `first + i` holds `rounds[i]` candidates; the last of each is crowned unless it held, and
// each descends from the newest crown before it, as a mutation of the line serves. Each serves its
// main line: `above` (the line its cycle hangs from), each round's crown before it, then itself.
function cands(
  cycle: string,
  rounds: Rounds,
  first = 1,
  above: readonly MainLineStep[] = [],
): HierarchyCandidate[][] {
  let crown: string | null = null;
  const line = [...above];
  return rounds.map((spec, ri) => {
    const r = typeof spec === "number" ? { n: spec } : spec;
    const round = first + ri;
    const from = crown;
    const made = Array.from({ length: r.n }, (_, i) => {
      const id = `c${round}_${i}`;
      const label = `C${round}.${i + 1}`;
      const cand = fixture("HierarchyCandidate", {
        address: `${cycle}/r${round}/${id}`,
        parent: `${cycle}/r${round}`,
        label,
      });
      cand.facts.individual = id;
      cand.facts.descends_from = from;
      cand.facts.reading.arm = { round, label, key: id };
      const selected = !r.held && i === r.n - 1;
      cand.facts.reading.election = { held: true, selected, leading: false, crown: null };
      cand.facts.selected = selected;
      cand.facts.crown = null;
      cand.facts.main_line = [...line, { round, candidates: [cand.address] }];
      return cand;
    });
    if (!r.held) crown = made.at(-1)?.address ?? crown;
    line.push({ round, candidates: r.held || crown === null ? [] : [crown] });
    return made;
  });
}

function cycle(
  address: string,
  rounds: Rounds,
  mint: CycleMint = "root",
  spawn: CycleSpawn | null = null,
  first = 1,
  above: readonly MainLineStep[] = [],
): HierarchyCycle {
  const children = cands(address, rounds, first, above).map((candidates, ri) =>
    fixture("HierarchyRound", {
      address: `${address}/r${first + ri}`,
      parent: address,
      children: candidates,
      facts: { round: first + ri, elects_on: "fitness" },
    }),
  );
  const c = fixture("HierarchyCycle", { address, parent: "camp", children });
  c.facts.mint = mint;
  c.facts.spawn = spawn;
  return c;
}

// The candidate `c{round}_{i}` of *cycle*, by its address.
const anchor = (cycle: string, id: string) => ({
  address: `${cycle}/r${/^c(\d+)_/.exec(id)![1]}/${id}`,
});

const campaign = (
  address: string,
  cycles: HierarchyCycle[],
): HierarchyCampaign =>
  fixture("HierarchyCampaign", { address, children: cycles });

const winnerAt = (c: HierarchyCycle, round: number): HierarchyCandidate =>
  candidatesOf(c).find(
    (n) =>
      n.facts.reading.arm.round === round && n.facts.reading.election.selected,
  )!;

// A rewind of `parent` lifting its rounds through the round-`round` winner, numbering on from there.
function forkAt(
  parent: HierarchyCycle,
  round: number,
  rounds: Rounds,
): HierarchyCycle {
  const spawn: CycleSpawn = {
    parent: parent.address,
    cut_round: round + 1,
    said: { key: "spawn", tone: "quiet", label: "↳", value: null, sub: null, detail: "↳ this branch is the line — the parent keeps what it was cut from" },
  };
  const from = winnerAt(parent, round);
  const fork = cycle(B, rounds, "fork", spawn, round + 1, from.facts.main_line);
  return { ...fork, facts: { ...fork.facts, deep: { ...fork.facts.deep!, from_candidate: from.address } } };
}

// An inner campaign of one cycle, measuring for `host`, a candidate of `outer` (none: unplaced).
function inner(
  outer: string,
  campaignId: string,
  cycleId: string,
  rounds: Rounds,
  host: HierarchyCandidate | null = null,
) {
  const address = encodeCyclePath([
    ...decodeCyclePath(outer)!,
    { campaignId, cycleId },
  ]);
  const run = cycle(
    address,
    rounds,
    "inner",
    null,
    1,
    host?.facts.main_line ?? [],
  );
  return { run, campaign: campaign(`${outer}~${campaignId}`, [run]) };
}

function hangOffWinner(
  parent: HierarchyCycle,
  round: number,
  child: HierarchyCampaign,
): HierarchyCycle {
  const children = parent.children.map((rnd) =>
    rnd.entry_kind === "round" && rnd.facts.round === round
      ? {
          ...rnd,
          children: rnd.children.map((c) =>
            c.facts.reading.election.selected
              ? { ...c, children: [...c.children, child] }
              : c,
          ),
        }
      : rnd,
  );
  return { ...parent, children };
}

const ids = (cs: readonly HierarchyCandidate[]) =>
  cs.map((c) => c.facts.individual);

// An unbounded box: the labelled (ROOMY) drawing always fits.
const freed = (
  tree: HierarchyCampaign,
  expanded: ReadonlySet<string>,
  keep: ReadonlySet<string> | null = null,
) => layout({ freed: tree, expanded, keep, boxW: Infinity });

describe("layout, freed: density", () => {
  it("labels the drawing where it fits the box with its lane names, else drops the labels", () => {
    const tree = campaign("camp", [cycle(A, [1, 1, 1])]);
    const roomy = freed(tree, new Set());
    const [end] = roomy.ends;
    // The drawing is as wide as its rightmost lane name runs.
    expect(roomy.width).toBeGreaterThan(end!.x + end!.name.length * 6);
    const at = (boxW: number | null) =>
      layout({ freed: tree, expanded: new Set(), keep: null, boxW });
    expect(at(roomy.width).d).toBe(ROOMY);
    expect(at(roomy.width - 1).d).toBe(DENSE);
    expect(at(roomy.width - 1).ends).toEqual([]);
    expect(at(null).d).toBe(DENSE);
  });
});

describe("expandedLaneSpan", () => {
  it("is the widest round's candidate count, floored at 1", () => {
    expect(expandedLaneSpan(cands(A, [3, 2, 4]).flat())).toBe(4);
    expect(expandedLaneSpan(cands(A, [1, 1]).flat())).toBe(1);
    expect(expandedLaneSpan([])).toBe(1);
  });
});

describe("layout, freed: lanes", () => {
  it("collapsed: one row per cycle", () => {
    const a = cycle(A, [2, 2]);
    const { totalLaneRows, laneByKey } = freed(
      campaign("camp", [a, forkAt(a, 1, [1])]),
      new Set(),
    );
    expect(totalLaneRows).toBe(2);
    expect(laneByKey.get(A)!.laneSpan).toBe(1);
    expect(laneByKey.get(A)!.laneOffset).toBe(0);
    expect(laneByKey.get(B)!.laneOffset).toBe(1);
  });

  it("two sandboxes' identically-named inner runs get their own lanes", () => {
    const inA = inner(A, "inner_camp", "cycle_inner", [1]);
    const inB = inner(B, "inner_camp", "cycle_inner", [1]);
    const a = cycle(A, [1, 1]);
    const tree = campaign("camp", [
      hangOffWinner(a, 1, inA.campaign),
      hangOffWinner(forkAt(a, 1, [1]), 2, inB.campaign),
    ]);
    const { totalLaneRows, laneByKey } = freed(tree, new Set());
    expect(totalLaneRows).toBe(4);
    expect(laneByKey.size).toBe(4);
    expect(inA.run.address).not.toBe(inB.run.address);
    expect(laneByKey.get(inA.run.address)!.laneOffset).not.toBe(
      laneByKey.get(inB.run.address)!.laneOffset,
    );
  });

  it("expanded cycle reserves its span and pushes lanes below it down", () => {
    const a = cycle(A, [3, 2, 4]);
    const tree = campaign("camp", [a, forkAt(a, 1, [1])]);
    const { totalLaneRows, laneByKey } = freed(tree, new Set([A]));
    expect(laneByKey.get(A)!.laneSpan).toBe(4);
    expect(laneByKey.get(A)!.laneOffset).toBe(0);
    expect(laneByKey.get(B)!.laneOffset).toBe(4);
    expect(totalLaneRows).toBe(5);
  });

  it("an inner run starts one column right of its spawner; a fork shares its parent's axis", () => {
    const seed = inner(A, "inner_camp", "cycle_seed", [1]);
    const a = hangOffWinner(cycle(A, [2, 2]), 2, seed.campaign);
    const { laneByKey } = freed(
      campaign("camp", [a, forkAt(a, 2, [1])]),
      new Set(),
    );
    expect(laneByKey.get(A)!.baseCol).toBe(0);
    // Hung off round 2 (column 2) ⇒ the run's round 0 is column 3.
    expect(laneByKey.get(seed.run.address)!.baseCol).toBe(3);
    expect(laneByKey.get(B)!.baseCol).toBe(0);
  });

  it("cut at a candidate: its served line; later rounds and the cycles cut after it take no row", () => {
    const a = cycle(A, [2, 2, 2]);
    const tree = campaign("camp", [a, forkAt(a, 3, [1])]);
    const keep = extentKeys(tree, anchor(A, "c2_0"))!;
    const cut = freed(tree, new Set([A]), keep);
    expect(cut.laneByKey.size).toBe(1);
    expect(cut.maxCol).toBe(2);
    expect(ids(cut.laneByKey.get(A)!.candidates)).toEqual(["c1_1", "c2_0"]);
    expect(freed(tree, new Set()).laneByKey.size).toBe(2);
  });

  it("a fork keeps its parent's line up to the candidate it hangs from", () => {
    const a = cycle(A, [2, 2, 2]);
    const tree = campaign("camp", [a, forkAt(a, 2, [1, 1])]);
    const keep = extentKeys(tree, anchor(B, "c3_0"))!;
    const { laneByKey } = freed(tree, new Set([A]), keep);
    expect(ids(laneByKey.get(A)!.candidates)).toEqual(["c1_1", "c2_1"]);
    expect(ids(laneByKey.get(B)!.candidates)).toEqual(["c3_0"]);
  });

  it("a fork lifting no round keeps its from-candidate's line, never its parent's", () => {
    const C = encodeCyclePath([
      { campaignId: "camp", cycleId: "cycle_a_fork_c" },
    ]);
    const a = cycle(A, [2, 2, 2]);
    const spawn: CycleSpawn = {
      parent: B,
      cut_round: 0,
      said: { key: "spawn", tone: "quiet", label: "✎", value: "steered", sub: null, detail: null },
    };
    const from = winnerAt(a, 1);
    // An offshoot numbers from its own origin, its line continuing its from-candidate's.
    const steered = cycle(C, [1], "fork", spawn, 0, from.facts.main_line);
    const tree = campaign("camp", [
      a,
      forkAt(a, 2, [1]),
      { ...steered, facts: { ...steered.facts, deep: { ...steered.facts.deep!, from_candidate: from.address } } },
    ]);
    const keep = extentKeys(tree, anchor(C, "c0_0"))!;
    const { laneByKey } = freed(tree, new Set([A]), keep);
    expect(ids(laneByKey.get(A)!.candidates)).toEqual(["c1_1"]);
    expect(laneByKey.has(B)).toBe(false);
  });

  it("the seed runs that measured the point stay whole; a fork beside it goes", () => {
    const measured = inner(A, "inner_camp", "cycle_seed", [1, 1]);
    const a = hangOffWinner(cycle(A, [1, 1]), 1, measured.campaign);
    const tree = campaign("camp", [a, forkAt(a, 1, [1])]);
    const keep = extentKeys(tree, anchor(A, "c1_0"))!;
    const { laneByKey } = freed(tree, new Set(), keep);
    const seedLane = laneByKey.get(measured.run.address)!;
    expect(seedLane.candidates.length).toBe(2);
    expect(seedLane.baseCol).toBeGreaterThan(laneByKey.get(A)!.baseCol);
    expect(laneByKey.has(B)).toBe(false);
  });

  it("a point inside a seed cuts within it, and the sibling seeds are out", () => {
    const host = cycle(A, [1]);
    const mine = inner(A, "seed0", "cycle_seed", [1, 1, 1], winnerAt(host, 1));
    const sibling = inner(
      A,
      "seed1",
      "cycle_seed",
      [1, 1, 1],
      winnerAt(host, 1),
    );
    const a = hangOffWinner(
      hangOffWinner(host, 1, mine.campaign),
      1,
      sibling.campaign,
    );
    const tree = campaign("camp", [a]);
    const keep = extentKeys(tree, anchor(mine.run.address, "c2_0"))!;
    const { laneByKey } = freed(tree, new Set(), keep);
    expect(ids(laneByKey.get(mine.run.address)!.candidates)).toEqual([
      "c1_0",
      "c2_0",
    ]);
    expect(laneByKey.has(sibling.run.address)).toBe(false);
    expect(ids(laneByKey.get(A)!.candidates)).toEqual(["c1_0"]);
  });

  it("a point inside an inner run no candidate claims keeps its host's lane, and no round of it", () => {
    const loose = inner(A, "seed0", "cycle_seed", [1, 1, 1]);
    const host = cycle(A, [1, 1]);
    const tree = campaign("camp", [
      { ...host, children: [...host.children, loose.campaign] },
    ]);
    const keep = extentKeys(tree, anchor(loose.run.address, "c2_0"))!;
    const { laneByKey } = freed(tree, new Set(), keep);
    expect(ids(laneByKey.get(loose.run.address)!.candidates)).toEqual([
      "c1_0",
      "c2_0",
    ]);
    expect(ids(laneByKey.get(A)!.candidates)).toEqual([]);
  });

  it("an anchor this tree does not hold has no extent", () => {
    const tree = campaign("camp", [cycle(A, [2])]);
    expect(extentKeys(tree, anchor(A, "c9_0"))).toBeNull();
    expect(extentKeys(tree, anchor("other::cycle_z", "c1_0"))).toBeNull();
  });
});

describe("layout, freed: placed", () => {
  const one = (rounds: Rounds) => campaign("camp", [cycle(A, rounds)]);

  it("collapsed: one summary node per round, chained", () => {
    const { nodes, ends } = freed(one([2, 3]), new Set());
    const summary = nodes.filter((n) => !n.isExpanded);
    expect(summary).toHaveLength(2);
    expect(summary.map((n) => n.round)).toEqual([1, 2]);
    // The lane's name sits past its last column, never over the last node's own label.
    expect(ends.map((e) => e.x)).toEqual([
      summary.find((n) => n.round === 2)!.x + 40,
    ]);
  });

  it("expanded: one node per candidate per round + winner→child chain segs", () => {
    const { nodes, segs, spineByKeyRound } = freed(one([3, 2]), new Set([A]));
    const placed = nodes.filter((n) => n.isExpanded && n.round > 0);
    expect(placed).toHaveLength(5);
    expect(placed.filter((n) => n.round === 1 && n.isWinner)).toHaveLength(1);
    const r1winner = spineByKeyRound.get(`${A}::r1`)!;
    for (const child of placed.filter((n) => n.round === 2)) {
      const seg = segs.find(
        (s) =>
          s.variant === "chain" &&
          s.x1 === r1winner.x &&
          s.y1 === r1winner.y &&
          s.y2 === child.y,
      );
      expect(seg).toBeTruthy();
    }
  });

  it("expanded: a child hangs from its served main; donor and gene links reach their sources", () => {
    const base = one([1, 2, 1]);
    const ran = (round: number) =>
      candidatesOf(base.children[0]!).filter(
        (c) => c.facts.reading.arm.round === round,
      );
    const [early] = ran(1);
    const [loser, winner] = ran(2);
    const lane = base.children[0]!;
    const tree = campaign("camp", [
      {
        ...lane,
        children: lane.children.map((rnd) =>
          rnd.entry_kind === "round" && rnd.facts.round === 3
            ? {
                ...rnd,
                children: rnd.children.map((c) => ({
                  ...c,
                  facts: {
                    ...c.facts,
                    descends_from: loser!.address,
                    donor: early!.address,
                    donated_loci: ["n.persona"],
                    gene_sources: [
                      {
                        locus: "n.instruction",
                        source: winner!.address,
                        similarity: 0.9,
                      },
                      {
                        locus: "n.instruction",
                        source: loser!.address,
                        similarity: 0.4,
                      },
                    ],
                  },
                })),
              }
            : rnd,
        ),
      },
    ]);
    const { nodes, segs } = freed(tree, new Set([A]));
    const at = (address: string) => nodes.find((n) => n.candKey === address)!;
    const child = nodes.find((n) => n.round === 3)!;
    const into = segs.filter(
      (s) => s.y2 === child.y && s.x2 === child.x - ROOMY.candStub,
    );
    const from = (variant: string) =>
      into.filter((s) => s.variant === variant).map((s) => [s.x1, s.y1]);

    expect(from("chain")).toEqual([
      [at(loser!.address).x, at(loser!.address).y],
    ]);
    expect(from("donor")).toEqual([
      [at(early!.address).x, at(early!.address).y],
    ]);
    expect(from("gene")).toEqual([
      [at(winner!.address).x, at(winner!.address).y],
    ]);
  });

  it("a fork's stem anchors to the exact candidate it was cut from", () => {
    const a = cycle(A, [2, 3]);
    const { segs, spineByKeyRound } = freed(
      campaign("camp", [a, forkAt(a, 2, [1])]),
      new Set([A]),
    );
    const parentR2Winner = spineByKeyRound.get(`${A}::r2`)!;
    const forkStem = segs.find(
      (s) =>
        s.variant === "fork" &&
        s.x1 === parentR2Winner.x &&
        s.y1 === parentR2Winner.y,
    );
    expect(forkStem).toBeTruthy();
  });

  it("expanded: a held round advances nothing; the next round chains from the last winner", () => {
    const { nodes, segs, spineByKeyRound } = freed(
      one([{ n: 2 }, { n: 2, held: true }, { n: 2 }]),
      new Set([A]),
    );

    const r1winner = spineByKeyRound.get(`${A}::r1`)!;
    // A held round's spine entry is the retained parent, so a cycle cut there still anchors.
    expect(spineByKeyRound.get(`${A}::r2`)).toBe(r1winner);
    expect(nodes.filter((n) => n.round === 2 && n.isWinner)).toHaveLength(0);

    const r2xs = new Set(nodes.filter((n) => n.round === 2).map((n) => n.x));
    for (const child of nodes.filter((n) => n.round === 3)) {
      const fromWinner = segs.find(
        (s) =>
          s.variant === "chain" &&
          s.x1 === r1winner.x &&
          s.y1 === r1winner.y &&
          s.y2 === child.y,
      );
      expect(fromWinner).toBeTruthy();
      const fromHeld = segs.find(
        (s) => s.variant === "chain" && r2xs.has(s.x1) && s.y2 === child.y,
      );
      expect(fromHeld).toBeFalsy();
    }
  });

  it("collapsed: a held round's summary node is marked not-won", () => {
    const { nodes } = freed(one([{ n: 2 }, { n: 2, held: true }]), new Set());
    const summary = nodes.filter((n) => !n.isExpanded);
    expect(summary.find((n) => n.round === 1)!.isWinner).toBe(true);
    expect(summary.find((n) => n.round === 2)!.isWinner).toBe(false);
  });

  it("a lone candidate in a round that crowned nobody is not promoted", () => {
    const { nodes } = freed(
      one([{ n: 1 }, { n: 1, held: true }]),
      new Set([A]),
    );
    expect(nodes.find((n) => n.round === 2)!.isWinner).toBe(false);
    expect(nodes.find((n) => n.round === 1)!.isWinner).toBe(true);
  });

  it("a candidate its served facts no longer select wears no crown, whatever its election recorded", () => {
    const tree = one([2]);
    const won = candidatesOf(tree.children[0]!).find((c) => c.facts.selected)!;
    won.facts.selected = false;
    won.facts.reading.election.crown = "elected";
    const { nodes } = freed(tree, new Set([A]));
    const at = nodes.find((n) => n.candKey === won.address)!;
    expect([at.isWinner, at.crown]).toEqual([false, null]);
  });

  it("single expanded cycle reproduces the intraloop spine (the 'cool one')", () => {
    const { maxCol, nodes, spineByKeyRound } = freed(
      one([2, 2, 1]),
      new Set([A]),
    );
    expect(nodes).toHaveLength(5);
    expect(spineByKeyRound.get(`${A}::r1`)!.x).toBe(
      ROOMY.leftPad + 1 * ROOMY.colW,
    );
    expect(spineByKeyRound.get(`${A}::r3`)!.x).toBe(
      ROOMY.leftPad + 3 * ROOMY.colW,
    );
    expect(maxCol).toBe(3);
    const r1 = nodes.filter((n) => n.round === 1).sort((a, b) => a.y - b.y);
    expect(r1[1]!.y - r1[0]!.y).toBe(LANE_H);
    expect(TOP_PAD).toBeGreaterThan(0);
  });
});

// ---- PAIRED

const NO_DESCENT = {
  descends_from: null,
  donor: null,
  donated_loci: [],
  gene_sources: [],
};
const gene = (source: string) => ({
  locus: `n.${source}`,
  source,
  similarity: 0.5,
});

// Each candidate is served as descending from the newest crown before it, as a mutation of the line.
function spine(
  rounds: { round: number; n: number; winner: number | null }[],
): PairedRow[] {
  const rows: PairedRow[] = [];
  let crown: string | null = null;
  for (const r of rounds) {
    const from = crown;
    for (let i = 0; i < r.n; i++) {
      const address = `r${r.round}_${i}`;
      rows.push({
        key: `R${r.round}.${i}`,
        round: r.round,
        label: r.round === 0 ? "C0" : `C${r.round}.${i + 1}`,
        address,
        is_selected: r.winner === i,
        crown: r.winner !== i ? null : r.n > 1 ? "elected" : "uncontested",
        fate: null,
        descent: { ...NO_DESCENT, descends_from: from },
      });
      if (r.winner === i) crown = address;
    }
  }
  return rows;
}

// As chart.js's `offset:true` category scale produces them.
const centers = (n: number): number[] =>
  Array.from({ length: n }, (_, i) => (i + 0.5) / n);
const paired = (rows: readonly PairedRow[], cs = centers(rows.length)) =>
  layout({ paired: rows, centers: cs });
const depthRows = (ys: number[]) => new Set(ys).size;

describe("layout, paired under the bars", () => {
  it("packs into exactly two depth rows while every round advances", () => {
    // Beam r overlaps beam r+1 but never r+2, so greedy packing alternates two rows.
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 1 },
      { round: 2, n: 2, winner: 0 },
      { round: 3, n: 2, winner: 1 },
      { round: 4, n: 2, winner: 0 },
      { round: 5, n: 2, winner: 1 },
    ]);
    const g = paired(rows);

    expect(g.beams).toHaveLength(5);
    expect(depthRows(g.beams.map((b) => b.y))).toBe(2);
    expect(g.height).toBe(FIRST_ROW_Y + ROW_H + BOTTOM_PAD);
  });

  it("hangs every kid of one parent from one beam, whatever round bred it", () => {
    // Round 1 elects no one, so C0 breeds again in round 2.
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: null },
      { round: 2, n: 2, winner: 0 },
    ]);
    const g = paired(rows);

    expect(g.beams.map((b) => [b.x1f, b.x2f])).toEqual([
      [g.nodes[0]!.xf, g.nodes.at(-1)!.xf],
    ]);
    expect(g.height).toBe(FIRST_ROW_Y + BOTTOM_PAD);
  });

  it("lays the main line nearest the nodes, a gene guess below it", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 1 },
      { round: 2, n: 1, winner: 0 },
    ]);
    const child = rows.find((r) => r.address === "r2_0")!;
    child.descent = { ...child.descent!, gene_sources: [gene("r1_0")] };
    const ys = (variant: string) =>
      paired(rows)
        .beams.filter((b) => b.variant === variant)
        .map((b) => b.y);

    expect(Math.min(...ys("gene"))).toBeGreaterThan(Math.max(...ys("chain")));
  });

  it("hangs each candidate from the parent it is served as descending from, one beam per parent", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 1 },
    ]);
    // A loser of round 1 is the measured parent of a crossover child in round 2.
    const kid = (address: string, parent: string): PairedRow => ({
      ...rows[2]!,
      key: address.toUpperCase(),
      round: 2,
      address,
      descent: { ...NO_DESCENT, descends_from: parent },
    });
    rows.push(kid("r2_0", "r1_0"), kid("r2_1", "r1_1"));
    const g = paired(rows);
    const chains = g.beams.filter((b) => b.variant === "chain");

    expect(chains).toHaveLength(3);
    const xOf = (address: string) =>
      g.nodes.find((n) => n.address === address)!.xf;
    for (const k of ["r2_0", "r2_1"]) {
      const parent = rows.find((r) => r.address === k)!.descent!.descends_from!;
      const [lo, hi] = [xOf(parent), xOf(k)].sort((a, b) => a - b);
      expect(chains.some((b) => b.x1f === lo && b.x2f === hi)).toBe(true);
    }
  });

  it("links a gene source to its child, dotted, never twice over the parent edge", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 1 },
      { round: 2, n: 1, winner: 0 },
    ]);
    const child = rows.find((r) => r.address === "r2_0")!;
    child.descent = {
      ...child.descent!,
      gene_sources: [gene("r1_0"), gene("r1_1")],
    };
    const g = paired(rows);
    const genes = g.beams.filter((b) => b.variant === "gene");

    expect(genes).toHaveLength(1);
    const xOf = (address: string) =>
      g.nodes.find((n) => n.address === address)!.xf;
    expect([genes[0]!.x1f, genes[0]!.x2f]).toEqual([xOf("r1_0"), xOf("r2_0")]);
  });

  it("links the served donor from any earlier round, apart from the main and any gene guess", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 1 },
      { round: 2, n: 1, winner: 0 },
      { round: 3, n: 1, winner: 0 },
    ]);
    const child = rows.find((r) => r.address === "r3_0")!;
    child.descent = {
      ...child.descent!,
      donor: "r0_0",
      gene_sources: [gene("r0_0"), gene("r1_0")],
    };
    const g = paired(rows);
    const xOf = (address: string) =>
      g.nodes.find((n) => n.address === address)!.xf;
    const span = (variant: string) =>
      g.beams.filter((b) => b.variant === variant).map((b) => [b.x1f, b.x2f]);

    expect(span("donor")).toEqual([[xOf("r0_0"), xOf("r3_0")]]);
    expect(span("gene")).toEqual([[xOf("r1_0"), xOf("r3_0")]]);
  });

  it("anchors every node on its own bar's category center", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 3, winner: 2 },
    ]);
    const cs = centers(rows.length);
    const g = paired(rows, cs);

    expect(g.nodes.map((n) => n.key)).toEqual(rows.map((r) => r.key));
    expect(g.nodes.map((n) => n.xf)).toEqual(cs);
  });

  it("refuses to draw when the rows and the bar categories disagree", () => {
    const rows = spine([
      { round: 0, n: 1, winner: 0 },
      { round: 1, n: 2, winner: 0 },
    ]);
    const g = paired(rows, centers(rows.length - 1));

    expect(g.nodes).toEqual([]);
    expect(g.beams).toEqual([]);
    expect(g.stubs).toEqual([]);
    expect(g.height).toBe(NODE_ROW_Y + 3 + BOTTOM_PAD);
  });

  it("draws no edge from a parent the strip does not hold", () => {
    const rows = spine([{ round: 1, n: 2, winner: 0 }]).map((r) => ({
      ...r,
      descent: { ...NO_DESCENT, descends_from: "elsewhere" },
    }));
    expect(paired(rows).beams).toEqual([]);
  });
});

describe("pairedRow", () => {
  it("words an arm by how its walk ended where it ended short, else by its served verdict", () => {
    const cand = cands(A, [1])[0]![0]!;
    const bar = (lines: HierarchyCandidate["lines"], verdict: string) => {
      const node = { ...cand, lines, tags: [{ kind: "verdict" as const, value: "x", label: verdict }] };
      return { key: node.address, idx: 0, label: node.label, node, reading: node.facts.reading,
        inFlight: false, overlap: null, verify: null, bench: null };
    };
    const refused = { key: "end", tone: "warn" as const, label: "refused", value: null, sub: null, detail: null };
    expect(pairedRow(bar([refused], "not elected")).fate).toBe("refused");
    expect(pairedRow(bar([], "not elected")).fate).toBe("not elected");
  });
});

describe("layout, one tree two ways", () => {
  it("links each kid to the same served parent, paired and freed", () => {
    const tree = campaign("camp", [cycle(A, [2, 2, 2])]);
    const cands = candidatesOf(tree.children[0]!);
    const rows: PairedRow[] = cands.map((c) => ({
      key: c.address,
      round: c.facts.reading.arm.round,
      label: c.label,
      address: c.address,
      is_selected: c.facts.selected,
      crown: c.facts.crown,
      fate: null,
      descent: { ...NO_DESCENT, descends_from: c.facts.descends_from },
    }));
    const p = paired(rows);
    const f = freed(tree, new Set([A]));
    const xf = new Map(p.nodes.map((n) => [n.xf, n.address]));
    const pairedEdges = p.beams
      .filter((b) => b.variant === "chain")
      .flatMap((b) => {
        const from = b.key.split("|").at(-1)!;
        const kids = p.stubs.filter(
          (s) => s.y1 === b.y && s.variant === "chain" && xf.get(s.xf) !== from,
        );
        return kids.map((s) => `${from}>${xf.get(s.xf)}`);
      });
    const at = new Map(f.nodes.map((n) => [`${n.x},${n.y}`, n.candKey]));
    const freedEdges = f.segs
      .filter((s) => s.variant === "chain")
      .flatMap((s) => {
        const kid = f.nodes.find(
          (n) => n.y === s.y2 && n.x - ROOMY.candStub === s.x2,
        );
        const from = at.get(`${s.x1},${s.y1}`);
        return kid && from ? [`${from}>${kid.candKey}`] : [];
      });
    expect(pairedEdges.length).toBeGreaterThan(0);
    expect([...pairedEdges].sort()).toEqual([...freedEdges].sort());
  });
});
