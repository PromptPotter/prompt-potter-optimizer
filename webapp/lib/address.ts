// The hash: the viewed subject in `domain/cycle_paths.py::Subject`'s hierarchy grammar
// (`ids.ts::encodeCyclePath`, then `/r{round}/{arm}`), the open views, then the view keys as `;name=value`.

import { CYCLE_PATH_HOP_SEP, CYCLE_PATH_UNIT_SEP, DISPLAY_METRIC_INFO, type DisplayMetric } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { decodeCyclePath, encodeCyclePath, ownerOfAddress, pathRoot, validIdComponent, type CyclePath } from "./ids";

// A client-side closed set on purpose: no route names a view. `components/shell/families.tsx` labels each.
export const FAMILY_IDS = [
  "chat",
  "leader",
  "candidates",
  "spend",
  "heatmap",
  "samples",
  "optimizer",
  "node",
  "files",
  "account",
  "campaigns",
] as const;
export type FamilyId = (typeof FAMILY_IDS)[number];

// One open view family; `key` picks what it shows (a cell's archive answer, a node, an account tab).
export interface View {
  family: FamilyId;
  key: string | null;
}

// A node id alone is ambiguous: `promptpotter-self`'s TARGET pipeline reuses the OPTIMIZER's node ids.
export type NodeScope = "optimizer" | "target";

export interface SelectedNode {
  id: string;
  scope: NodeScope;
}

// The `node` view's key: `<scope>.<node id>`.
export function nodeKey({ scope, id }: SelectedNode): string {
  return `${scope}.${id}`;
}

export function nodeOfKey(key: string): SelectedNode | null {
  const dot = key.indexOf(".");
  if (dot < 0) return null;
  const scope = key.slice(0, dot);
  const id = key.slice(dot + 1);
  return (scope === "optimizer" || scope === "target") && id ? { scope, id } : null;
}

// A candidate picked on a cycle: its place below the cycle, the served address's `r{round}/{arm_key}` tail.
export interface CandidatePick {
  round: number;
  arm: string;
}

export function formatPick({ round, arm }: CandidatePick): string {
  return `r${round}/${arm}`;
}

export function parsePick(s: string): CandidatePick | null {
  const m = /^r(\d+)\/(.+)$/.exec(s);
  return m && validIdComponent(m[2]!) ? { round: Number(m[1]), arm: m[2]! } : null;
}

// The picked candidate's hierarchy address under its cycle's.
export function pickedAddressOf(cycle: string, pick: CandidatePick): string {
  return `${cycle}/${formatPick(pick)}`;
}

// null follows the active run; a check-in's null draft is a fresh one no file or pick has minted. A
// campaign's served `address` is its LINE, at any depth (`[<chain>~]<campaign>`): its leaf is the
// served `facts.live_cycle` on every render, so a fork moves it; a `path` is a cycle a person chose.
export type ViewedSubject =
  | { path: CyclePath; pick?: CandidatePick | null; at?: number | null }
  | { campaign: string }
  | { draftId: string | null }
  | null;

// What rides beside the subject on the viewed leaf; a subject switch clears them.
// The `;observe=` key, in the order its picker offers it. The Leader shows the leader: the pick
// renders in the inspector alone (`ScoringInspector`).
export const OBSERVE_STATES = ["best", "latest", "round"] as const;
export type ObserveState = (typeof OBSERVE_STATES)[number];

export interface ViewKeys {
  // null follows live; a pick reads its own round.
  round: number | null;
  // `null` is no pick (the served set); `[]` is the picker open with nothing selected.
  samples: number[] | null;
  // `null` follows `resolveObserveSubject`'s own rule.
  observe: ObserveState | null;
  // Minted by `scoring-mask.ts::lensOf` alone; `null` reads under the run's own criterion.
  lens: string | null;
  // The lineage tree freed from the bars into its own card (`;tree=freed`).
  treeFreed: boolean;
  // The bars shown, in served order; `null` is fitness and the elected metric.
  metrics: DisplayMetric[] | null;
  // The overlap reading hidden where a round serves one (`;overlap=off`).
  overlapHidden: boolean;
  // The cost lane's grain: a round's bill across its band, or each candidate's own (`;cost=candidate`).
  costPerCandidate: boolean;
  // The cost lane docked under the candidates' bars, on their axis (`;spend=docked`).
  costDocked: boolean;
}

export const NO_KEYS: ViewKeys = {
  round: null,
  samples: null,
  observe: null,
  lens: null,
  treeFreed: false,
  metrics: null,
  overlapHidden: false,
  costPerCandidate: false,
  costDocked: false,
};

// The keys a move within the root campaign keeps: the lens and the arrangement.
export function campaignKeys({ lens, treeFreed, metrics, overlapHidden, costPerCandidate, costDocked }: ViewKeys): ViewKeys {
  return { ...NO_KEYS, lens, treeFreed, metrics, overlapHidden, costPerCandidate, costDocked };
}

function rootOf(subject: ViewedSubject): string | null {
  if (subject === null || "draftId" in subject) return null;
  return "path" in subject ? pathRoot(subject.path).campaignId : ownerOfAddress(subject.campaign);
}

function pickOf(subject: ViewedSubject): string | null {
  return subject !== null && "path" in subject && subject.pick ? formatPick(subject.pick) : null;
}

// The keys a move from the viewed *here* to *to* keeps: another path keeps the campaign's keys within
// its root campaign and clears the rest; a pick changed on the same path reads its own round.
export function keysAfter(from: Address, here: CyclePath | null, to: ViewedSubject): ViewKeys {
  const toPath = to !== null && "path" in to ? encodeCyclePath(to.path) : null;
  if (here === null) return NO_KEYS;
  if (toPath !== encodeCyclePath(here)) {
    return rootOf(to) === pathRoot(here).campaignId ? campaignKeys(from.keys) : NO_KEYS;
  }
  if (pickOf(to) === pickOf(from.subject)) return from.keys;
  return { ...from.keys, observe: null, round: pickOf(to) || pickOf(from.subject) ? null : from.keys.round };
}

// One subject read beside the viewed one: a hierarchy address under its own mask, never the viewed lens.
export interface Pin {
  address: string;
  lens: string | null;
  samples: number[] | null;
}

export interface Address {
  subject: ViewedSubject;
  // Never empty: the order is the order opened, the newest the ones a screen shows.
  views: readonly View[];
  keys: ViewKeys;
  // In roster order; a move of the subject keeps them.
  pins: readonly Pin[];
}

// A pin's text, `<address>[;lens=…][;samples=…]`, in the grammar the address's own mask keys are
// written in; its samples ascending, as its evidence subject spells them, so one mask is one pin.
export function pinText({ address, lens, samples }: Pin): string {
  const segs = [address];
  if (lens !== null) segs.push(`lens=${encodeURIComponent(lens)}`);
  if (samples !== null) segs.push(`samples=${[...samples].sort((a, b) => a - b).join(",")}`);
  return segs.join(";");
}

// A pin's text back to its pin; null where it is no hierarchy address under a mask.
function parsePin(text: string): Pin | null {
  const [address = "", ...named] = text.split(";");
  const segs = address.split("/");
  const subject = takeSubject(segs);
  if (!subject || "draftId" in subject || segs.length > 0) return null;
  const pin: Pin = { address, lens: null, samples: null };
  for (const seg of named) {
    const eq = seg.indexOf(KEY_SEP);
    const [name, value] = [seg.slice(0, eq), seg.slice(eq + 1)];
    if (name === "lens" && value) pin.lens = decoded(value);
    else if (name === "samples" && SAMPLES_RE.test(value)) pin.samples = samplesOf(value);
  }
  // Only the canonical spelling reads: each key once, the lens first, nothing else.
  return pinText(pin) === text ? pin : null;
}

export const samePin = (a: Pin, b: Pin): boolean => pinText(a) === pinText(b);

// Why a hash opens nothing: a link in the grammar before this one (`#/c/{campaign}/{cycle}…`),
// or one in no grammar this version reads.
export type AddressRefusal = "retired" | "malformed";

export interface RefusedAddress {
  refused: AddressRefusal;
}

const MALFORMED: RefusedAddress = { refused: "malformed" };
// The cycle segment of the grammar before the hierarchy's.
const RETIRED_CYCLE_SEG = "c";
// The view Leader absorbed: its old links refuse, never open Leader.
const RETIRED_FAMILY = "compare";
const DRAFT_SEG = "d";
const NEW_SEG = "new";
const KEY_SEP = "=";

export const DEFAULT_VIEWS: readonly View[] = [{ family: "chat", key: null }];

export function withViews(views: readonly View[]): readonly View[] {
  return views.length > 0 ? views : DEFAULT_VIEWS;
}

// `workspace.tsx` writes this address as no hash at all.
export const EMPTY_ADDRESS = "#/";

export function formatAddress({ subject, views, keys, pins }: Address): string {
  const segs: string[] = [];
  const named: string[] = [];
  if (subject !== null && "draftId" in subject) {
    segs.push(...(subject.draftId === null ? [NEW_SEG] : [DRAFT_SEG, subject.draftId]));
  } else if (subject !== null && "campaign" in subject) {
    segs.push(subject.campaign);
  } else if (subject !== null) {
    const cycle = encodeCyclePath(subject.path);
    segs.push(subject.pick ? pickedAddressOf(cycle, subject.pick) : cycle);
    if (subject.at != null) named.push(`at=${subject.at}`);
  }
  // The default view is omitted, so the common address stays short.
  const bare = views.length === 1 && views[0]!.family === "chat" && views[0]!.key === null;
  if (!bare) for (const v of views) segs.push(v.key === null ? v.family : `${v.family}${KEY_SEP}${v.key}`);
  if (keys.round !== null) named.push(`round=${keys.round}`);
  if (keys.samples !== null) named.push(`samples=${keys.samples.join(",")}`);
  if (keys.observe !== null) named.push(`observe=${keys.observe}`);
  // A formula may hold `;` or `/`.
  if (keys.lens !== null) named.push(`lens=${encodeURIComponent(keys.lens)}`);
  if (keys.treeFreed) named.push("tree=freed");
  if (keys.metrics !== null) named.push(`metrics=${keys.metrics.join(",")}`);
  if (keys.overlapHidden) named.push("overlap=off");
  if (keys.costPerCandidate) named.push("cost=candidate");
  if (keys.costDocked) named.push("spend=docked");
  for (const pin of pins) named.push(`pin=${encodeURIComponent(pinText(pin))}`);
  return `#/${[segs.join("/"), ...named].join(";")}`;
}

function isFamily(s: string): s is FamilyId {
  return (FAMILY_IDS as readonly string[]).includes(s);
}

function parseView(seg: string): View | null {
  const [family, key, extra] = seg.split(KEY_SEP);
  if (family === undefined || !isFamily(family) || extra !== undefined) return null;
  if (key === undefined) return { family, key: null };
  if (family === "node" && !nodeOfKey(key)) return null;
  return validIdComponent(key) ? { family, key } : null;
}

const COUNT_RE = /^\d+$/;
const SAMPLES_RE = /^(\d+(,\d+)*)?$/;
const samplesOf = (value: string): number[] => (value ? value.split(",").map(Number) : []);

// The served metrics named, in served order; null where one is no metric.
function metricsOf(value: string): DisplayMetric[] | null {
  const named = value.split(",");
  const served = wordKeys(DISPLAY_METRIC_INFO);
  if (!named.every((m) => (served as string[]).includes(m))) return null;
  return served.filter((m) => named.includes(m));
}

function decoded(value: string): string | null {
  try {
    return decodeURIComponent(value);
  } catch (e) {
    if (e instanceof URIError) return null;
    throw e;
  }
}

// Takes the subject's segments off the front of *segs*; undefined is a malformed subject.
function takeSubject(segs: string[]): ViewedSubject | undefined {
  const head = segs[0];
  if (head === NEW_SEG) {
    segs.shift();
    return { draftId: null };
  }
  if (head === DRAFT_SEG) {
    const draftId = segs[1];
    segs.splice(0, 2);
    return draftId !== undefined && validIdComponent(draftId) ? { draftId } : undefined;
  }
  if (head === undefined || head === RETIRED_FAMILY || isFamily(head.split(KEY_SEP)[0] ?? "")) return null;
  // A campaign's address ends on an id no unit separator follows: a nested one's chain of hops
  // leads it (`domain/cycle_paths.py::Subject.address`).
  const hops = head.split(CYCLE_PATH_HOP_SEP);
  const last = hops.pop()!;
  if (!last.includes(CYCLE_PATH_UNIT_SEP)) {
    segs.shift();
    const chain = hops.length === 0 || decodeCyclePath(hops.join(CYCLE_PATH_HOP_SEP)) !== null;
    return chain && validIdComponent(last) ? { campaign: head } : undefined;
  }
  const path = decodeCyclePath(head);
  segs.shift();
  if (!path) return undefined;
  if (!/^r\d+$/.test(segs[0] ?? "")) return { path, pick: null, at: null };
  const pick = parsePick(segs.slice(0, 2).join("/"));
  segs.splice(0, 2);
  return pick ? { path, pick, at: null } : undefined;
}

export function parseAddress(hash: string): Address | RefusedAddress {
  const [head = "", ...named] = hash.replace(/^#\/?/, "").split(";");
  const segs = head.split("/").filter(Boolean);
  if (segs[0] === RETIRED_CYCLE_SEG) return { refused: "retired" };
  const subject = takeSubject(segs);
  if (subject === undefined) return MALFORMED;
  const views: View[] = [];
  for (const seg of segs) {
    if (seg === RETIRED_FAMILY) return { refused: "retired" };
    const view = parseView(seg);
    // Trailing junk is not ignorable, and one family never shows twice.
    if (!view || views.some((v) => v.family === view.family)) return MALFORMED;
    views.push(view);
  }

  const keys: ViewKeys = { ...NO_KEYS };
  const pins: Pin[] = [];
  let at: number | null = null;
  const seen = new Set<string>();
  for (const seg of named) {
    const eq = seg.indexOf(KEY_SEP);
    const name = seg.slice(0, eq);
    const value = seg.slice(eq + 1);
    // `pin` alone repeats: one segment per pin, in roster order.
    if (eq < 0 || (seen.has(name) && name !== "pin")) return MALFORMED;
    seen.add(name);
    if (name === "pin") {
      const text = decoded(value);
      const pin = text === null ? null : parsePin(text);
      if (pin === null) return MALFORMED;
      if (!pins.some((p) => samePin(p, pin))) pins.push(pin);
    } else if (name === "at" && COUNT_RE.test(value) && subject !== null && "path" in subject) at = Number(value);
    else if (name === "round" && COUNT_RE.test(value)) keys.round = Number(value);
    else if (name === "observe" && (OBSERVE_STATES as readonly string[]).includes(value)) keys.observe = value as ObserveState;
    else if (name === "samples" && SAMPLES_RE.test(value)) keys.samples = samplesOf(value);
    else if (name === "lens" && value) {
      const lens = decoded(value);
      if (lens === null) return MALFORMED;
      keys.lens = lens;
    } else if (name === "tree" && value === "freed") keys.treeFreed = true;
    else if (name === "overlap" && value === "off") keys.overlapHidden = true;
    else if (name === "cost" && value === "candidate") keys.costPerCandidate = true;
    else if (name === "spend" && value === "docked") keys.costDocked = true;
    else if (name === "metrics") {
      const metrics = metricsOf(value);
      if (metrics === null) return MALFORMED;
      keys.metrics = metrics;
    } else return MALFORMED;
  }
  return {
    subject: subject !== null && "path" in subject ? { ...subject, at } : subject,
    views: withViews(views),
    keys,
    pins,
  };
}
