// The picture's columns: every candidate in the order it was born, off the tree and the dashboard's line, and
// where each stands on the screen. Layout and grouping only: no number is made here.

import type {
  ArmReading,
  CellRow,
  CellsResponse,
  Estimate,
  HierarchyCandidate,
  HierarchyCycle,
  InnerCampaignOutline,
  ServedDashboard,
} from "@/lib/api/types";

export interface Column {
  address: string;
  // The arm's key, unique in its cycle, and the join to a cell's candidate.
  arm: string;
  round: number;
  label: string;
  reading: ArmReading;
  // The elected column's own level, as served.
  level: Estimate | null;
  // The held-out level, where a pass read one.
  bench: Estimate | null;
  // Served descent; null is the start.
  parent: string | null;
  // The run's pick stands on it.
  lead: boolean;
  spine: boolean;
  live: boolean;
  inner: readonly InnerCampaignOutline[];
}

export interface Group {
  round: number;
  from: number;
  to: number;
}

type Level = "fitness" | "composite";

const armColumn = (reading: ArmReading, address: string, by: Level, node: HierarchyCandidate | undefined, live: boolean): Column => ({
  address,
  arm: reading.arm.key,
  round: reading.arm.round,
  label: reading.arm.label,
  reading,
  level: reading.own?.[by] ?? null,
  bench: reading.bench?.[reading.bench.headline] ?? null,
  parent: node?.facts.descends_from ?? null,
  lead: false,
  spine: false,
  live,
  inner: node?.children ?? [],
});

const candidatesOf = (cycle: HierarchyCycle | null): HierarchyCandidate[] =>
  (cycle?.children ?? []).flatMap((c) => (c.entry_kind === "round" ? c.children : []));

export function columnsOf(cycle: HierarchyCycle | null, dash: ServedDashboard | null): Column[] {
  const nodes = candidatesOf(cycle);
  const at = new Map(nodes.map((n) => [n.address, n]));
  const by: Level = "fitness";
  const columns = dash
    ? dash.line.map((a) => armColumn(a.reading, a.address, by, at.get(a.address), a.in_flight))
    : nodes.map((n) => armColumn(n.facts.reading, n.address, by, n, false));
  const pick = cycle?.facts.standing?.selection ?? null;
  const lead = pick === null ? undefined : columns.find((c) => c.arm === pick.key && c.round === pick.round);
  if (lead) {
    lead.lead = true;
    const byAddress = new Map(columns.map((c) => [c.address, c]));
    for (let c: Column | undefined = lead; c && !c.spine; c = c.parent === null ? undefined : byAddress.get(c.parent)) {
      c.spine = true;
    }
  }
  return columns;
}

export function groupsOf(columns: readonly Column[]): Group[] {
  const groups: Group[] = [];
  columns.forEach((c, i) => {
    const last = groups.at(-1);
    if (last?.round === c.round) last.to = i + 1;
    else groups.push({ round: c.round, from: i, to: i + 1 });
  });
  return groups;
}

export interface Slot {
  x: number;
  w: number;
}

export interface Layout {
  slots: Slot[];
  // The space before each group, by its round: the optimizer's, open where it is looked into.
  gaps: Map<number, Slot>;
  width: number;
}

// What the picture is entered at: nothing, a round, one candidate, or the space before a round.
export type Focus = { round: number; arm: string | null; gap: boolean } | null;

const WIDEST = 64;

// Every column always stands on the screen: going closer widens the one entered and narrows the rest, so
// where it sits in the run is never lost.
export function layoutOf(columns: readonly Column[], full: number, focus: Focus, axis = 0): Layout {
  const groups = groupsOf(columns);
  // The axis' own words stand left of the first column, and the last keeps off the edge.
  const width = full - axis * 1.3;
  const gap = Math.min(width > 700 ? 20 : 10, (width * 0.25) / Math.max(1, groups.length));
  const inside = (c: Column) =>
    focus !== null && !focus.gap && c.round === focus.round && (focus.arm === null || c.arm === focus.arm);
  const chosen = columns.filter(inside).length;
  const gapOpen = focus?.gap && groups.some((g) => g.round === focus.round) ? Math.min(width * 0.62, 420) : 0;
  const room = width - gap * groups.length - gapOpen;
  const rest = columns.length - chosen;
  let wide = Math.min(room / Math.max(1, columns.length), WIDEST);
  let thin = wide;
  if (chosen > 0 && focus !== null && rest > 0) {
    const share = focus.arm === null ? Math.max(0.62, chosen / columns.length) : Math.min(0.7, 460 / width);
    wide = (room * share) / chosen;
    if (focus.arm === null) wide = Math.min(wide, 120);
    thin = Math.min((room * (1 - share)) / rest, WIDEST);
  }
  // From the left, so a run that is still short grows to the right.
  let x = axis;
  const slots: Slot[] = [];
  const gaps = new Map<number, Slot>();
  for (const g of groups) {
    const before = gap + (focus?.gap && focus.round === g.round ? gapOpen : 0);
    gaps.set(g.round, { x, w: before });
    x += before;
    for (let i = g.from; i < g.to; i++) {
      const w = inside(columns[i]!) ? wide : thin;
      slots.push({ x, w });
      x += w;
    }
  }
  return { slots, gaps, width: full };
}

export function columnAt(layout: Layout, x: number): number {
  let best = -1;
  let near = Infinity;
  layout.slots.forEach((s, i) => {
    const d = x < s.x ? s.x - x : x > s.x + s.w ? x - s.x - s.w : 0;
    if (d < near) [best, near] = [i, d];
  });
  return best;
}

// The levels' band on one axis: the served bounds of everything drawn on it.
export function domainOf(estimates: readonly (Estimate | null)[]): [number, number] {
  const seen = estimates.flatMap((e) => (e === null ? [] : [e.value, e.ci_lo ?? e.value, e.ci_hi ?? e.value]));
  if (seen.length === 0) return [0, 1];
  const lo = Math.min(...seen);
  const hi = Math.max(...seen);
  const pad = (hi - lo || 1) * 0.06;
  return [lo - pad, hi + pad];
}

export type RowOrder = "served" | "moved" | "wanted";

export interface Ink {
  hit: string;
  miss: string;
  err: string;
}

export interface Field {
  // Row positions, top to bottom.
  rows: number[];
  rowOf: ReadonlyMap<number, number>;
  // Where one group of rows begins.
  breaks: { row: number; label: string }[];
  byColumn: ReadonlyMap<string, ReadonlyMap<number, CellRow>>;
  ink: ReadonlyMap<string, Ink>;
}

const armOfKey = (key: string): string => key.slice(key.lastIndexOf("/") + 1);

export function cellsByColumn(cells: readonly CellRow[]): Map<string, Map<number, CellRow>> {
  const by = new Map<string, Map<number, CellRow>>();
  for (const cell of cells) {
    const arm = armOfKey(cell.candidate);
    let own = by.get(arm);
    if (!own) by.set(arm, (own = new Map()));
    own.set(cell.position, cell);
  }
  return by;
}

export type Move = "gained" | "lost" | null;

export function moveOf(own: CellRow | undefined, before: CellRow | undefined): Move {
  if (!own || !before) return null;
  if (own.status === "HIT" && before.status === "MISS") return "gained";
  return own.status === "MISS" && before.status === "HIT" ? "lost" : null;
}

// One path a class and column, in a square a column wide and a row high: a zoom moves the square and
// repaints no path.
export const cellPath = (row: number): string => `M.05 ${row + 0.06}h.9v.88h-.9z`;

const MOVED = { gained: "Now right", lost: "Now wrong", same: "Unchanged", unasked: "Not asked" } as const;

export function fieldOf(
  read: CellsResponse,
  by: ReadonlyMap<string, ReadonlyMap<number, CellRow>>,
  order: RowOrder,
  own: ReadonlyMap<number, CellRow> | undefined,
  before: ReadonlyMap<number, CellRow> | undefined,
): Field {
  // Rows nobody was asked are no part of the picture: the row list has them.
  const served = read.samples.filter((s) => s.hit_spread !== "unmeasured");
  const labelOf = (s: (typeof served)[number]): string => {
    if (order === "wanted") return s.ground_truth ?? "No answer given";
    const cell = own?.get(s.position);
    // Inside one candidate its own answers stand first: what it was never asked says nothing about it.
    if (order === "served") return own && !cell ? MOVED.unasked : "";
    if (!cell) return MOVED.unasked;
    return MOVED[moveOf(cell, before?.get(s.position)) ?? "same"];
  };
  // Grouping gathers the served rows and never re-sorts them; what a change moved stands first.
  const groups = new Map<string, number[]>(order === "moved" ? Object.values(MOVED).map((g) => [g, []]) : order === "served" ? [["", []]] : []);
  for (const s of served) {
    const label = labelOf(s);
    const held = groups.get(label);
    if (held) held.push(s.position);
    else groups.set(label, [s.position]);
  }
  const rows = [...groups.values()].flat();
  const rowOf = new Map(rows.map((p, i) => [p, i]));
  const breaks: Field["breaks"] = [];
  let at = 0;
  for (const [label, held] of groups) {
    if (held.length > 0 && label) breaks.push({ row: at, label });
    at += held.length;
  }
  const ink = new Map<string, Ink>();
  for (const [arm, cells] of by) {
    const mine: Ink = { hit: "", miss: "", err: "" };
    for (const [position, cell] of cells) {
      const row = rowOf.get(position);
      if (row === undefined) continue;
      mine[cell.status === "HIT" ? "hit" : cell.status === "MISS" ? "miss" : "err"] += cellPath(row);
    }
    ink.set(arm, mine);
  }
  return { rows, rowOf, breaks, byColumn: by, ink };
}
