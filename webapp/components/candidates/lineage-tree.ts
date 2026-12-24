import type { ArmElection, HierarchyCandidate } from "@/lib/api/types";
import { tagLabel } from "@/lib/derivations";
import type { CandidateBar } from "@/lib/types";

// The lineage tree under the candidates' bars, x-aligned on the bars whose order it is: what each drawn
// individual descends from, among the drawn.

// `chain`: a main to what descends from it. `donor`: a declared donor to the child it gave loci.
// `gene`: a source to the child whose locus, which no declared parent explains, resembles it.
type DescentVariant = "chain" | "donor" | "gene";
const RANK: Record<DescentVariant, number> = { chain: 0, donor: 1, gene: 2 };

interface DescentLink<N> {
  from: N;
  variant: DescentVariant;
}

// The served descent of a candidate (one gene source per locus); a run drawn as a bar has none.
type Descent = Pick<HierarchyCandidate["facts"], "descends_from" | "donor" | "gene_sources"> | null;

// Which links draw is the tree's (a giver that is not the parent, a source the tree lists).
function descentLinks<N>(descent: Descent, nodeAt: (address: string) => N | undefined): DescentLink<N>[] {
  if (descent === null) return [];
  const { descends_from: parent, donor, gene_sources: genes } = descent;
  const from = parent === null ? undefined : nodeAt(parent);
  const links: DescentLink<N>[] = from ? [{ from, variant: "chain" }] : [];
  const giver = donor === null ? undefined : nodeAt(donor);
  if (giver && giver !== from) links.push({ from: giver, variant: "donor" });
  // Unread sources (an arm whose proposal filed none) draw no gene link, as a source the tree lists no node for.
  for (const gene of genes ?? []) {
    const source = gene.source === null ? undefined : nodeAt(gene.source);
    if (source && source !== from && source !== giver) links.push({ from: source, variant: "gene" });
  }
  return links;
}

// One node per bar, on its category center (a fraction of the plot's width).

// Half a 24px target, the least a finger hits: a node's is a circle of it, and the lane holds it whole.
export const NODE_ROW_Y = 12;
export const FIRST_ROW_Y = 21;
export const ROW_H = 9;
// A donor or gene link annotates the tree, it is not its shape: its rows pack under the main line's, tighter.
export const CROSS_ROW_H = 4;
export const BOTTOM_PAD = 4;
const FLOOR_H = 2 * NODE_ROW_Y;

// No live value here: the caller content-stabilizes it so a per-sample tick does not re-run packing.
export interface PairedRow {
  key: string;
  // null on a run bar, which holds no round.
  round: number | null;
  label: string;
  address: string;
  is_selected: boolean;
  crown: ArmElection["crown"];
  // served: its `verdict` tag's label; null on a run bar.
  verdict: string | null;
  descent: Descent;
}

export function barRound(bar: CandidateBar): number | null {
  return bar.reading?.arm.round ?? null;
}

// served: `facts.selected` / `facts.crown`, a retired arm's already cleared; a run drawn as a bar wears none.
export function pairedRow(bar: CandidateBar): PairedRow {
  const { selected, crown } =
    bar.reading === null ? { selected: false, crown: null } : bar.node.facts;
  return {
    key: bar.key,
    round: barRound(bar),
    label: bar.label,
    address: bar.node.address,
    is_selected: selected,
    crown,
    verdict: bar.reading === null ? null : tagLabel(bar.node, "verdict"),
    descent: bar.node.entry_kind === "candidate" ? bar.node.facts : null,
  };
}

interface PairedNode extends PairedRow {
  xf: number;
  y: number;
}

interface PairedStub {
  xf: number;
  y1: number;
  y2: number;
  variant: DescentVariant;
}

interface PairedBeam {
  key: string;
  x1f: number;
  x2f: number;
  y: number;
  variant: DescentVariant;
}

interface PairedLayout {
  nodes: PairedNode[];
  stubs: PairedStub[];
  beams: PairedBeam[];
  height: number;
}

export function pairedTree(rows: readonly PairedRow[], centers: readonly number[]): PairedLayout {
  const nodes: PairedNode[] = [];
  const stubs: PairedStub[] = [];
  const beams: PairedBeam[] = [];

  rows.forEach((r, i) => nodes.push({ ...r, xf: centers[i]!, y: NODE_ROW_Y }));

  // A repair re-measures without re-minting, so an address may repeat: the first bar draws it.
  const byAddress = new Map<string, PairedNode>();
  for (const n of nodes) if (!byAddress.has(n.address)) byAddress.set(n.address, n);

  // The first row of its pool clear of the beam. Strict `<`: a beam touching the row's right edge
  // would render as one merged beam.
  const main: number[] = [];
  const cross: number[] = [];
  const place = (pool: number[], x1f: number, x2f: number): number => {
    for (let d = 0; d < pool.length; d++) {
      if (pool[d]! < x1f) {
        pool[d] = x2f;
        return d;
      }
    }
    pool.push(x2f);
    return pool.length - 1;
  };

  // One beam per link and source, over every kid served as descending from it: its bar says the round.
  const families = new Map<string, { from: PairedNode; kids: PairedNode[]; variant: DescentVariant }>();
  for (const kid of nodes) {
    for (const { from, variant } of descentLinks(kid.descent, (a) => byAddress.get(a))) {
      const key = `${variant}|${from.key}`;
      const family = families.get(key);
      if (family) family.kids.push(kid);
      else families.set(key, { from, kids: [kid], variant });
    }
  }
  // The main line first, so the crossover rows start under its last; each left to right, so each
  // pool takes the fewest rows it can.
  const spans = [...families].map(([key, { from, kids, variant }]) => {
    const xs = [from.xf, ...kids.map((k) => k.xf)];
    return { key, from, kids, variant, x1f: Math.min(...xs), x2f: Math.max(...xs) };
  });
  spans.sort((a, b) => RANK[a.variant] - RANK[b.variant] || a.x1f - b.x1f || a.x2f - b.x2f);
  for (const { key, from, kids, variant, x1f, x2f } of spans) {
    const y =
      variant === "chain"
        ? FIRST_ROW_Y + place(main, x1f, x2f) * ROW_H
        : FIRST_ROW_Y + main.length * ROW_H + place(cross, x1f, x2f) * CROSS_ROW_H;
    beams.push({ key, x1f, x2f, y, variant });
    stubs.push({ xf: from.xf, y1: NODE_ROW_Y, y2: y, variant });
    for (const k of kids) stubs.push({ xf: k.xf, y1: y, y2: NODE_ROW_Y, variant });
  }

  const deepest = Math.max(...beams.map((b) => b.y));
  return { nodes, stubs, beams, height: beams.length === 0 ? FLOOR_H : deepest + BOTTOM_PAD };
}
