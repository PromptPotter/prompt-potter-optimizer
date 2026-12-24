// The desk as data: a tree of splits and tab groups over windows, and the windows that float. Pure: the
// address spells it (`;desk=`), `state/workspace.tsx` holds it, `components/desk/Desk.tsx` draws it.

// Client-side on purpose: no route names a window. The order is the Open menu's, most needed first.
export const WINDOW_KINDS = [
  "run", "race", "why", "rows", "answer", "nodes", "node", "steer", "money", "compare", "log", "runs", "account",
] as const;
export type WindowKind = (typeof WINDOW_KINDS)[number];

// `key` says what of its kind it shows (an answer, a step, an account tab); `pin` is the hierarchy address a
// pinned window stays on, null where it follows the desk's one subject.
export interface Win {
  kind: WindowKind;
  key: string | null;
  pin: string | null;
}

export interface Tabs {
  wins: readonly Win[];
  on: number;
}
export interface Split {
  dir: "row" | "col";
  kids: readonly DeskNode[];
  // Each kid's share of the whole, in percent.
  at: readonly number[];
}
export type DeskNode = Tabs | Split;

// A rectangle in percent of the desk.
export interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}
export interface Float {
  win: Win;
  at: Rect;
}
export interface Desk {
  root: DeskNode | null;
  floats: readonly Float[];
}

export type Side = "left" | "right" | "above" | "below";
export type Drop = { on: string; side: Side | "tab" } | { float: { x: number; y: number } };

const isTabs = (n: DeskNode): n is Tabs => "wins" in n;

// One window follows per kind; pinned ones are told apart by what they stay on.
export const winId = ({ kind, key, pin }: Win): string => (pin === null ? kind : `${kind}@${pin}${key === null ? "" : `=${key}`}`);

const single = (win: Win): Tabs => ({ wins: [win], on: 0 });
export const FIRST_DESK: Desk = { root: single({ kind: "run", key: null, pin: null }), floats: [] };
export const deskOf = (...kinds: WindowKind[]): Desk => ({
  root: { wins: kinds.map((kind) => ({ kind, key: null, pin: null })), on: 0 },
  floats: [],
});

const groupsOf = (n: DeskNode | null): Tabs[] => (n === null ? [] : isTabs(n) ? [n] : n.kids.flatMap(groupsOf));

// Every window in reading order, the floating ones last: a phone's strip, and the order Tab walks.
export const windowsOf = (d: Desk): Win[] => [...groupsOf(d.root).flatMap((g) => g.wins), ...d.floats.map((f) => f.win)];
export const holds = (d: Desk, id: string): Win | null => windowsOf(d).find((w) => winId(w) === id) ?? null;

// The tree with *f* over each tab group; an emptied group goes, and a split left with one kid is that kid.
function mapGroups(n: DeskNode | null, f: (g: Tabs) => DeskNode | null): DeskNode | null {
  if (n === null) return null;
  if (isTabs(n)) return f(n);
  const kept = n.kids.flatMap((k, i) => {
    const kid = mapGroups(k, f);
    return kid === null ? [] : [{ kid, at: n.at[i]! }];
  });
  if (kept.length <= 1) return kept[0]?.kid ?? null;
  // A kid split the way its parent is joins it, so an edge is always between two neighbours.
  const flat = kept.flatMap(({ kid, at }) =>
    !isTabs(kid) && kid.dir === n.dir ? kid.kids.map((k, i) => ({ kid: k, at: (at * kid.at[i]!) / 100 })) : [{ kid, at }],
  );
  const sum = flat.reduce((s, k) => s + k.at, 0);
  return { dir: n.dir, kids: flat.map((k) => k.kid), at: flat.map((k) => (k.at / sum) * 100) };
}

const has = (g: Tabs, id: string) => g.wins.some((w) => winId(w) === id);

export function close(d: Desk, id: string): Desk {
  const root = mapGroups(d.root, (g) => {
    const i = g.wins.findIndex((w) => winId(w) === id);
    if (i < 0) return g;
    const wins = g.wins.filter((_, n) => n !== i);
    return wins.length === 0 ? null : { wins, on: Math.min(g.on > i ? g.on - 1 : g.on, wins.length - 1) };
  });
  return { root, floats: d.floats.filter((f) => winId(f.win) !== id) };
}

const FLOAT = { w: 38, h: 60 };
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

// *win* put at *drop*, out of wherever it was.
export function place(d: Desk, win: Win, drop: Drop): Desk {
  const id = winId(win);
  if ("on" in drop && drop.on === id) return d;
  const was = d.floats.find((f) => winId(f.win) === id)?.at;
  const rest = close(d, id);
  if ("float" in drop) {
    const { w, h } = was ?? FLOAT;
    const at = { x: clamp(drop.float.x, 0, 100 - w), y: clamp(drop.float.y, 0, 100 - h), w, h };
    return { ...rest, floats: [...rest.floats, { win, at }] };
  }
  if (rest.root === null) return { ...rest, root: single(win) };
  const { on, side } = drop;
  // Set down on a floating window it has no edge to dock to: it floats beside.
  if (!groupsOf(rest.root).some((g) => has(g, on))) return place(rest, win, { float: { x: 30, y: 15 } });
  return {
    ...rest,
    root: mapGroups(rest.root, (g) => {
      if (!has(g, on)) return g;
      if (side === "tab") return { wins: [...g.wins, win], on: g.wins.length };
      const pair = side === "left" || side === "above" ? [single(win), g] : [g, single(win)];
      return { dir: side === "left" || side === "right" ? "row" : "col", kids: pair, at: [50, 50] };
    }),
  };
}

export function toFront(d: Desk, id: string): Desk {
  const float = d.floats.find((f) => winId(f.win) === id);
  if (float) return d.floats.at(-1) === float ? d : { ...d, floats: [...d.floats.filter((f) => f !== float), float] };
  const group = groupsOf(d.root).find((g) => has(g, id));
  const on = group?.wins.findIndex((w) => winId(w) === id) ?? -1;
  if (!group || group.on === on) return d;
  return { ...d, root: mapGroups(d.root, (g) => (g === group ? { ...g, on } : g)) };
}

// *id* replaced in its place, as a new key or a pin leaves it.
export function change(d: Desk, id: string, next: Win): Desk {
  if (winId(next) !== id && holds(d, winId(next))) return toFront(close(d, id), winId(next));
  const swap = (w: Win) => (winId(w) === id ? next : w);
  return {
    root: mapGroups(d.root, (g) => (has(g, id) ? { ...g, wins: g.wins.map(swap) } : g)),
    floats: d.floats.map((f) => (winId(f.win) === id ? { ...f, win: next } : f)),
  };
}

// *win* opened from the window *from*: the one that follows is turned to it; a new one lands beside its
// opener, as a tab of the group that is already there, so a desk grows no slivers; a pinned window is never
// covered: the new one stands next to it.
export function open(d: Desk, win: Win, from: string | null): Desk {
  const id = winId(win);
  if (holds(d, id)) return toFront(change(d, id, win), id);
  const groups = groupsOf(d.root);
  const at = Math.max(0, groups.findIndex((g) => from !== null && has(g, from)));
  const here = groups[at];
  if (!here) return place(d, win, { float: { x: 30, y: 15 } });
  const beside = groups[at + 1] ?? groups[at - 1];
  const next = (beside ?? here).wins[(beside ?? here).on]!;
  return place(d, win, { on: winId(next), side: beside && next.pin === null ? "tab" : "right" });
}

// Where everything stands: each window's rectangle and tab group, each edge a drag moves.
export interface Placed {
  win: Win;
  id: string;
  at: Rect;
  tabs: readonly Win[];
  shown: boolean;
  floats: boolean;
}
export interface Edge {
  // The split it belongs to, by kid index from the root, and the edge's own index in it.
  path: readonly number[];
  i: number;
  dir: Split["dir"];
  at: Rect;
  // The split's own rectangle, which a drag is measured in.
  of: Rect;
}

export function laid(d: Desk): { windows: Placed[]; edges: Edge[] } {
  const windows: Placed[] = [];
  const edges: Edge[] = [];
  const walk = (n: DeskNode, at: Rect, path: number[]) => {
    if (isTabs(n)) {
      n.wins.forEach((win, i) => windows.push({ win, id: winId(win), at, tabs: n.wins, shown: i === n.on, floats: false }));
      return;
    }
    let past = 0;
    n.kids.forEach((kid, i) => {
      const share = n.at[i]!;
      const row = n.dir === "row";
      const r = row
        ? { ...at, x: at.x + (at.w * past) / 100, w: (at.w * share) / 100 }
        : { ...at, y: at.y + (at.h * past) / 100, h: (at.h * share) / 100 };
      if (i > 0) edges.push({ path, i: i - 1, dir: n.dir, at: row ? { ...r, w: 0 } : { ...r, h: 0 }, of: at });
      walk(kid, r, [...path, i]);
      past += share;
    });
  };
  if (d.root) walk(d.root, { x: 0, y: 0, w: 100, h: 100 }, []);
  for (const { win, at } of d.floats) windows.push({ win, id: winId(win), at, tabs: [win], shown: true, floats: true });
  return { windows, edges };
}

const LEAST = 12;

// The edge *i* of the split at *path* moved by *by* percent of that split.
export function moveEdge(d: Desk, path: readonly number[], i: number, by: number): Desk {
  const walk = (n: DeskNode, rest: readonly number[]): DeskNode => {
    if (isTabs(n)) return n;
    if (rest.length > 0) return { ...n, kids: n.kids.map((k, j) => (j === rest[0] ? walk(k, rest.slice(1)) : k)) };
    const both = n.at[i]! + n.at[i + 1]!;
    const first = clamp(n.at[i]! + by, LEAST, both - LEAST);
    return { ...n, at: n.at.map((s, j) => (j === i ? first : j === i + 1 ? both - first : s)) };
  };
  return d.root ? { ...d, root: walk(d.root, path) } : d;
}

export const sizeFloat = (d: Desk, id: string, to: Partial<Rect>): Desk => ({
  ...d,
  floats: d.floats.map((f) => {
    if (winId(f.win) !== id) return f;
    const w = clamp(to.w ?? f.at.w, LEAST, 100);
    const h = clamp(to.h ?? f.at.h, LEAST, 100);
    return { ...f, at: { w, h, x: clamp(to.x ?? f.at.x, 0, 100 - w), y: clamp(to.y ?? f.at.y, 0, 100 - h) } };
  }),
});

// ---- its spelling: `row(a.b*:60_col(c:50_d:50):40)!e:30.15.38.60`. A tab group joins its windows with `.`,
// the shown one starred; a window is `kind`, `kind=key`, `kind@pin`, each part percent-encoded.

const part = (s: string) => encodeURIComponent(s).replace(/[.!*()_~']/g, (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`);
const spellWin = ({ kind, key, pin }: Win) => `${kind}${key === null ? "" : `=${part(key)}`}${pin === null ? "" : `@${part(pin)}`}`;
const spellNode = (n: DeskNode): string =>
  isTabs(n)
    ? n.wins.map((w, i) => `${spellWin(w)}${n.wins.length > 1 && i === n.on ? "*" : ""}`).join(".")
    : `${n.dir}(${n.kids.map((k, i) => `${spellNode(k)}:${Math.round(n.at[i]!)}`).join("_")})`;

export const spellDesk = (d: Desk): string =>
  [
    d.root ? spellNode(d.root) : "",
    ...d.floats.map(({ win, at }) => `${spellWin(win)}:${[at.x, at.y, at.w, at.h].map(Math.round).join(".")}`),
  ].join("!");

const WIN_RE = /^([a-z]+)(?:=([^@]*))?(?:@(.+))?$/;

function readWin(text: string): Win | null {
  const m = WIN_RE.exec(text);
  if (!m || !(WINDOW_KINDS as readonly string[]).includes(m[1]!)) return null;
  try {
    const [key, pin] = [m[2], m[3]].map((s) => (s ? decodeURIComponent(s) : null));
    return { kind: m[1] as WindowKind, key: key ?? null, pin: pin ?? null };
  } catch (e) {
    if (e instanceof URIError) return null;
    throw e;
  }
}

function readTabs(text: string): Tabs | null {
  const parts = text.split(".");
  const wins = parts.map((p) => readWin(p.replace(/\*$/, "")));
  if (!wins.every((w): w is Win => w !== null)) return null;
  return { wins, on: Math.max(0, parts.findIndex((p) => p.endsWith("*"))) };
}

function readNode(text: string): DeskNode | null {
  const m = /^(row|col)\((.*)\)$/.exec(text);
  if (!m) return readTabs(text);
  const parts: string[] = [""];
  let depth = 0;
  for (const c of m[2]!) {
    if (c === "_" && depth === 0) parts.push("");
    else {
      parts[parts.length - 1] += c;
      depth += c === "(" ? 1 : c === ")" ? -1 : 0;
    }
  }
  const kids = parts.map((p) => {
    const cut = p.lastIndexOf(":");
    return { kid: readNode(p.slice(0, cut)), at: Number(p.slice(cut + 1)) };
  });
  if (kids.length < 2 || !kids.every((k) => k.kid !== null && k.at > 0)) return null;
  const sum = kids.reduce((s, k) => s + k.at, 0);
  return { dir: m[1] as Split["dir"], kids: kids.map((k) => k.kid!), at: kids.map((k) => (k.at / sum) * 100) };
}

// Null where the text spells no desk, or one window twice.
export function readDesk(text: string): Desk | null {
  const [tree = "", ...floating] = text.split("!");
  const root = tree === "" ? null : readNode(tree);
  if (tree !== "" && root === null) return null;
  const floats: Float[] = [];
  for (const f of floating) {
    const cut = f.lastIndexOf(":");
    const win = readWin(f.slice(0, cut));
    const [x, y, w, h] = f.slice(cut + 1).split(".").map(Number);
    if (!win || ![x, y, w, h].every((n) => Number.isFinite(n))) return null;
    floats.push({ win, at: { x: x!, y: y!, w: w!, h: h! } });
  }
  const desk = { root, floats };
  const ids = windowsOf(desk).map(winId);
  return ids.length > 0 && new Set(ids).size === ids.length ? desk : null;
}

// The three that come with the app; a device keeps its own beside them.
export const LAYOUTS: readonly { name: string; says: string; desk: string }[] = [
  { name: "Watch", says: "the run at work, its candidates, its log", desk: "row(run:40_col(race:62_log:38):60)" },
  { name: "Study", says: "candidates, one opened, its examples", desk: "row(race:42_why.node:30_rows.answer:28)" },
  { name: "Compare", says: "the verdict beside each run's candidates", desk: "row(compare:55_col(race:50_money:50):45)" },
];
