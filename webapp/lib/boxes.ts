// The boxes of a campaign's page as a tree, and every move of one: pure, each answering the next tree. What a box
// draws is its kind's (`components/shell/box-kinds.tsx`); how the page draws the tree, `components/ui/BoxPage.tsx`'s.

import type { BoxLeaf, BoxSplit } from "@/lib/api/types";

export type BoxTree = BoxLeaf | BoxSplit;
export type BoxKind = BoxLeaf["kind"];
// What a box holds, and what a press opens in the panel: a kind, and which one of it.
export type Thing = Pick<BoxLeaf, "kind" | "of">;
// The kinds the page bar opens, in its order: each is one reading of the whole run.
export const WORD_KINDS = ["questions", "evidence", "files"] as const satisfies readonly BoxKind[];
export type Side = "left" | "right" | "top" | "bottom";
// Where a box is let go: beside another, merged into its middle, or along an edge of the whole page.
export type Aim = { at: string; side: Side | "in" } | { at: null; side: Side };

const split = (n: BoxTree): n is BoxSplit => "kids" in n;
const sum = (ns: readonly { size: number }[]): number => ns.reduce((n, { size }) => n + size, 0);

// A box by its text: its kind, and which one where several stand.
export const boxId = ({ kind, of }: Thing): string => (of ? `${kind}:${of}` : kind);
const leaf = (kind: BoxKind, of = ""): BoxLeaf => ({ kind, of, size: 1 });
export const chartLeaf = (id: number): BoxLeaf => leaf("chart", String(id));

// What everybody's page opens with, in one frame: left the run, its figures over its chart; right its best prompt.
export const FIRST_CHART = 1;
export const FIRST_TREE: BoxTree = {
  dir: "row",
  tied: true,
  size: 1,
  kids: [{ dir: "column", tied: true, size: 0.38, kids: [leaf("figures"), chartLeaf(FIRST_CHART)] }, { ...leaf("candidate"), size: 0.62 }],
};
// Over a chart the figures are as tall as what they hold (`Length.tops`), and the boxes under them share the rest.
const asTall = (n: BoxTree): boolean => !split(n) && n.kind === "figures";

// The boxes stand as they first did, however wide each is.
const shapeOf = (n: BoxTree): string => (split(n) ? `${n.dir}${n.tied}(${n.kids.map(shapeOf).join()})` : boxId(n));
export const standsFirst = (tree: BoxTree): boolean => shapeOf(tree) === shapeOf(FIRST_TREE);

// How much of the page's width its first column takes: all of it where the boxes stand in one.
export function leftShare(n: BoxTree): number {
  if (!split(n)) return 1;
  const first = leftShare(n.kids[0]!);
  return n.dir === "row" ? (first * n.kids[0]!.size) / sum(n.kids) : first;
}

export const leavesOf = (n: BoxTree): BoxLeaf[] => (split(n) ? n.kids.flatMap(leavesOf) : [n]);
export const stands = (tree: BoxTree, id: string): boolean => leavesOf(tree).some((l) => boxId(l) === id);

const holds = (n: BoxTree, id: string): boolean => (split(n) ? n.kids.some((kid) => holds(kid, id)) : boxId(n) === id);

// The whole frame a box stands in: the outermost tied split over it, else the box itself.
function frameOf(n: BoxTree, id: string): BoxTree | null {
  if (!holds(n, id)) return null;
  if (!split(n) || n.tied) return n;
  return n.kids.map((kid) => frameOf(kid, id)).find((f) => f !== null) ?? null;
}

// A box shares its frame with another.
export const isTied = (tree: BoxTree, id: string): boolean => {
  const frame = frameOf(tree, id);
  return frame !== null && split(frame);
};

// The least px it reads at, across or down: no page draws it smaller, and no drag leaves it so. The figures over other
// boxes are `tall`, as high as they stand.
const LOWEST = 200;
function needs(n: BoxTree, dir: BoxSplit["dir"], tall = LOWEST): number {
  if (!split(n)) return dir === "row" ? 312 : n.kind === "chart" ? 300 : LOWEST;
  const each = n.kids.map((kid) => (n.dir === "column" && dir === "column" && asTall(kid) ? tall : needs(kid, dir, tall)));
  return n.dir === dir ? each.reduce((a, b) => a + b, 0) : Math.max(...each);
}

// *room* parted as the kids of a split ask, each given what it needs first.
function parted(kids: readonly { size: number; needs: number }[], room: number): number[] {
  const held = new Set<number>();
  for (;;) {
    const free = kids.filter((_, i) => !held.has(i));
    const each = (room - sum(kids.filter((_, i) => held.has(i)).map(({ needs }) => ({ size: needs })))) / sum(free);
    const short = kids.findIndex(({ size, needs }, i) => !held.has(i) && size * each < needs - 0.5);
    if (short < 0) return kids.map(({ size, needs }, i) => (held.has(i) ? needs : size * each));
    held.add(short);
  }
}

// The tree as a page *room* px wide holds it: where the boxes of a row do not fit beside each other, the last ones go
// below the others.
function folded(n: BoxTree, room: number): BoxTree {
  if (!split(n)) return n;
  if (n.dir === "column") return { ...n, kids: n.kids.map((kid) => folded(kid, room)) };
  const lines: BoxTree[][] = [];
  let left = 0;
  for (const kid of n.kids) {
    left -= needs(kid, "row");
    if (left >= 0) lines.at(-1)!.push(kid);
    else {
      lines.push([kid]);
      left = room - needs(kid, "row");
    }
  }
  if (lines.length > 1) {
    return folded({ ...n, dir: "column", kids: lines.map((kids) => (kids.length > 1 ? { ...n, size: 1, kids } : { ...kids[0]!, size: 1 })) }, room);
  }
  const widths = parted(n.kids.map((kid) => ({ size: kid.size, needs: needs(kid, "row") })), room);
  return { ...n, kids: n.kids.map((kid, i) => ({ ...folded(kid, widths[i]!), size: widths[i]! / room })) };
}

// The window the page stands in, and how high the figures over other boxes stand, in px.
export interface Room {
  width: number;
  height: number;
  tall: number | undefined;
}

// The tree as that window holds it. The whole tree's own size is how many windows high the page is, one at least and
// whatever its boxes need; a box of a column has its height in the same measure.
export function fitted(tree: BoxTree, { width, height, tall = LOWEST }: Room): BoxTree {
  const wide = folded(tree, width);
  const high = (n: BoxTree, room: number): BoxTree => {
    if (!split(n)) return n;
    if (n.dir === "row") return { ...n, kids: n.kids.map((kid) => ({ ...high(kid, room), size: kid.size })) };
    const shared = n.kids.filter((kid) => !asTall(kid));
    const heights = parted(shared.map((kid) => ({ size: kid.size, needs: needs(kid, "column", tall) })), room - tall * (n.kids.length - shared.length));
    return { ...n, kids: n.kids.map((kid) => (asTall(kid) ? kid : { ...high(kid, heights[shared.indexOf(kid)]!), size: heights[shared.indexOf(kid)]! / height })) };
  };
  const room = Math.max(height * Math.max(1, wide.size), needs(wide, "column", tall));
  return { ...high(wide, room), size: room / height };
}

// The tree without a box; null where it was the last. A split left with one kid is that kid.
function without(n: BoxTree, id: string): BoxTree | null {
  if (!split(n)) return boxId(n) === id ? null : n;
  const kids = n.kids.flatMap((kid) => without(kid, id) ?? []);
  if (kids.length > 1) return kids.length === n.kids.length && kids.every((kid, i) => kid === n.kids[i]) ? n : { ...n, kids };
  return kids[0] ? { ...kids[0], size: n.size } : null;
}

// The tree once a person closed a box: the page is a window high again, or what the others need.
export function closed(tree: BoxTree, id: string): BoxTree | null {
  const rest = without(tree, id);
  return rest && { ...rest, size: 1 };
}

type How = { dir: BoxSplit["dir"]; before: boolean; tied: boolean };
const SIDES: Record<Side, Pick<How, "dir" | "before">> = {
  left: { dir: "row", before: true },
  right: { dir: "row", before: false },
  top: { dir: "column", before: true },
  bottom: { dir: "column", before: false },
};

// *box* beside the part *by*: one more of the split that already runs that way in that frame, else the two share
// its place.
function put(n: BoxTree, by: BoxTree, how: How, box: BoxLeaf): BoxTree {
  const runs = split(n) && n.dir === how.dir && n.tied === how.tied;
  const at = n === by ? (how.before ? 0 : Infinity) : split(n) ? n.kids.indexOf(by) + (how.before ? 0 : 1) : 0;
  if (runs && (n === by || n.kids.includes(by))) {
    return { ...n, kids: n.kids.toSpliced(at, 0, { ...box, size: sum(n.kids) / n.kids.length }) };
  }
  if (n === by) {
    const two: [BoxTree, BoxTree] = [{ ...n, size: needs(n, how.dir) }, { ...box, size: needs(box, how.dir) }];
    return { dir: how.dir, tied: how.tied, size: n.size, kids: how.before ? two.toReversed() : two };
  }
  return split(n) ? { ...n, kids: n.kids.map((kid) => put(kid, by, how, box)) } : n;
}

// A box let go at *aim*; `wide` says its target is wider than high, which way a merge parts it. Null moves nothing.
export function moved(tree: BoxTree, id: string, aim: Aim, wide: boolean): BoxTree | null {
  const box = leavesOf(tree).find((l) => boxId(l) === id);
  const rest = without(tree, id);
  if (!box || !rest || aim.at === id) return null;
  if (aim.at === null) return put(rest, rest, { ...SIDES[aim.side], tied: false }, box);
  const by = leavesOf(rest).find((l) => boxId(l) === aim.at);
  if (!by) return null;
  const how = aim.side === "in" ? { dir: wide ? "row" : "column", before: false, tied: true } as const : { ...SIDES[aim.side], tied: isTied(rest, aim.at) };
  return put(rest, by, how, box);
}

// The split at *path* (kid by kid from the root) with its kid *i* holding *share* of what it and the next one take, and
// the page with every column over them *by* windows higher (`fitted`).
export function resized(tree: BoxTree, path: readonly number[], i: number, share: number, by: number): BoxTree {
  const within = (n: BoxTree, [step, ...rest]: readonly number[]): BoxTree => {
    if (!split(n)) return n;
    const more = n.dir === "column" ? by : 0;
    if (step !== undefined) return { ...n, kids: n.kids.map((kid, k) => (k === step ? { ...within(kid, rest), size: kid.size + more } : kid)) };
    const both = sum(n.kids.slice(i, i + 2)) + more;
    return { ...n, kids: n.kids.map((kid, k) => (k === i ? { ...kid, size: both * share } : k === i + 1 ? { ...kid, size: both * (1 - share) } : kid)) };
  };
  return { ...within(tree, path), size: tree.size + by };
}

// Where a box stands that nobody placed: in a frame of its own under the last one beside the figures', else right of it.
export function takenOut(tree: BoxTree, box: BoxLeaf): BoxTree {
  const rest = without(tree, boxId(box)) ?? tree;
  const home = frameOf(rest, "figures");
  const last = leavesOf(rest).findLast((l) => home === null || !holds(home, boxId(l)));
  const by = (last && frameOf(rest, boxId(last))) ?? home ?? rest;
  return put(rest, by, { ...SIDES[last ? "bottom" : "right"], tied: false }, box);
}

// The tree with the run's figures and exactly the address's charts in it: a chart nobody placed stands beside the last one
// where that is a low wide box, else under it, or under the figures.
export function withCharts(tree: BoxTree, ids: readonly number[]): BoxTree {
  let next = stands(tree, "figures") ? tree : FIRST_TREE;
  for (const box of leavesOf(next)) if (box.kind === "chart" && !ids.includes(Number(box.of))) next = closed(next, boxId(box)) ?? next;
  for (const id of ids) {
    if (stands(next, boxId(chartLeaf(id)))) continue;
    const { boxes } = laid(next);
    const { box, place } = boxes.findLast((b) => b.box.kind === "chart") ?? boxes.find((b) => b.box.kind === "figures")!;
    const beside = box.kind === "chart" && place.w.share > place.h.share;
    next = put(next, box, { ...SIDES[beside ? "right" : "bottom"], tied: true }, chartLeaf(id));
  }
  return next;
}

// A length along the page: a share of it, less its part of the gaps between frames and of the figures' own height.
export interface Length {
  share: number;
  gaps: number;
  tops: number;
}
export interface Place {
  x: Length;
  y: Length;
  w: Length;
  h: Length;
}

// A tree laid on the page: each box and each frame in its place, and between two kids of a split their gap, with the
// share of both the first one has.
export interface Laid {
  boxes: { box: BoxLeaf; place: Place }[];
  frames: { key: string; place: Place }[];
  gaps: { path: readonly number[]; i: number; dir: BoxSplit["dir"]; tied: boolean; before: string[]; after: string[]; least: readonly [number, number]; share: number; place: Place }[];
}

const length = (share: number, gaps = 0, tops = 0): Length => ({ share, gaps, tops });
const plus = (a: Length, b: Length): Length => length(a.share + b.share, a.gaps + b.gaps, a.tops + b.tops);
const times = (a: Length, by: number): Length => length(a.share * by, a.gaps * by, a.tops * by);
const WHOLE: Place = { x: length(0), y: length(0), w: length(1), h: length(1) };

export function laid(n: BoxTree, place: Place = WHOLE, path: readonly number[] = [], framed = false): Laid {
  const ids = (part: BoxTree) => leavesOf(part).map(boxId);
  const frame = framed || (split(n) && !n.tied) ? [] : [{ key: ids(n).join("+"), place }];
  if (!split(n)) return { boxes: [{ box: n, place }], frames: frame, gaps: [] };
  const [from, size] = n.dir === "row" ? (["x", "w"] as const) : (["y", "h"] as const);
  const gap = length(0, n.tied ? 0 : 1);
  const own = (kid: BoxTree) => n.dir === "column" && asTall(kid);
  const shared = n.kids.filter((kid) => !own(kid));
  const room = plus(place[size], plus(times(gap, -(n.kids.length - 1)), length(0, 0, shared.length - n.kids.length)));
  const out: Laid = { boxes: [], frames: frame, gaps: [] };
  let start = place[from];
  n.kids.forEach((kid, i) => {
    const long = own(kid) ? length(0, 0, 1) : times(room, kid.size / sum(shared));
    const inner = laid(kid, { ...place, [from]: start, [size]: long }, [...path, i], framed || n.tied);
    out.boxes.push(...inner.boxes);
    out.frames.push(...inner.frames);
    out.gaps.push(...inner.gaps);
    start = plus(start, long);
    const next = n.kids[i + 1];
    if (!next) return;
    if (!own(kid) && !own(next)) out.gaps.push({ path, i, dir: n.dir, tied: n.tied, before: ids(kid), after: ids(next), least: [needs(kid, n.dir), needs(next, n.dir)], share: kid.size / (kid.size + next.size), place: { ...place, [from]: start, [size]: gap } });
    start = plus(start, gap);
  });
  return out;
}
