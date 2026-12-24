// The hash: the viewed subject's hierarchy address as served (`domain/cycle_paths.py::Subject.address`),
// the open document, then the view keys as `;name=value`. The server validates an address, never this file.

import { ID_COMPONENT_RE, type CycleHop } from "@/lib/api/types";

// An id of the browser's own parts of the hash: a draft's, a document's key, an arm's.
const validIdComponent = (s: string): boolean => ID_COMPONENT_RE.test(s);

// A cycle's address ends on `<campaign>::<cycle>`, a campaign's on its id: what a hash opens before any
// read has served its entry.
export const namesCycle = (address: string): boolean => /::[^~]*$/.test(address);

// A cycle still served as a bare hop (a launch's, the open L4 cell's), as its address under *above*.
export function hopAddress({ campaign_id, cycle_id }: Pick<CycleHop, "campaign_id" | "cycle_id">, above?: string): string {
  return `${above === undefined ? "" : `${above}~`}${campaign_id}::${cycle_id}`;
}

// What the one document says beside the picture, where the address below it (round, candidate) does not already
// name it. `all` is the farthest place: every run as a strip.
export const DOC_KINDS = [
  "all",
  "run",
  "steps",
  "rows",
  "row",
  "cell",
  "node",
  "bill",
  "limits",
  "log",
  "files",
  "compare",
  "steer",
  "account",
] as const;
export type DocKind = (typeof DOC_KINDS)[number];

// The open document; `key` picks its subject (a cell's archive answer, a row's position, a node, an account tab).
export interface OpenDoc {
  kind: DocKind;
  key: string | null;
}

// A node id alone is ambiguous: `promptpotter-self`'s TARGET pipeline reuses the OPTIMIZER's node ids.
export type NodeScope = "optimizer" | "target";

export interface SelectedNode {
  id: string;
  scope: NodeScope;
}

// The `node` document's key: `<scope>.<node id>`.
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
// served `facts.live_cycle` on every render, so a fork moves it; a `cycle` is the address a person chose.
export type ViewedSubject =
  | { cycle: string; pick?: CandidatePick | null; at?: number | null }
  | { campaign: string }
  | { draftId: string | null }
  | null;

// What rides beside the subject on the viewed leaf; a subject switch clears them.
export interface ViewKeys {
  // null follows live; a pick reads its own round.
  round: number | null;
  // The examples every candidate is compared on; `null` is the served set.
  samples: number[] | null;
  // Minted by `scoring-mask.ts::lensOf` alone; `null` reads under the run's own criterion.
  lens: string | null;
}

export const NO_KEYS: ViewKeys = { round: null, samples: null, lens: null };

// The keys a move within the root campaign keeps: the lens.
export const campaignKeys = ({ lens }: ViewKeys): ViewKeys => ({ ...NO_KEYS, lens });

function pickOf(subject: ViewedSubject): string | null {
  return subject !== null && "cycle" in subject && subject.pick ? formatPick(subject.pick) : null;
}

// The keys a move from the viewed cycle *here* to *to* keeps: another cycle keeps the campaign's keys,
// cleared where it turns out another campaign's (`workspace.tsx::commit`), and clears the rest; a pick
// changed on the same cycle reads its own round.
export function keysAfter(from: Address, here: string | null, to: ViewedSubject): ViewKeys {
  if (here === null || to === null || "draftId" in to) return NO_KEYS;
  if (!("cycle" in to) || to.cycle !== here) return campaignKeys(from.keys);
  if (pickOf(to) === pickOf(from.subject)) return from.keys;
  return { ...from.keys, round: pickOf(to) || pickOf(from.subject) ? null : from.keys.round };
}

// One subject read beside the viewed one: a hierarchy address under its own mask, never the viewed lens.
export interface Pin {
  address: string;
  lens: string | null;
  samples: number[] | null;
}

export interface Address {
  subject: ViewedSubject;
  open: OpenDoc | null;
  keys: ViewKeys;
  // In roster order; a move of the subject keeps them.
  pins: readonly Pin[];
}

// A sample set, each id once and ascending: the one form a key, a pin and its evidence subject hold, as the server's.
export const sampleSet = (ids: readonly number[]): number[] => [...new Set(ids)].sort((a, b) => a - b);

// A pin's text, `<address>[;lens=…][;samples=…]`, in the grammar the address's own mask keys are
// written in, so one mask is one pin.
export function pinText({ address, lens, samples }: Pin): string {
  const segs = [address];
  if (lens !== null) segs.push(`lens=${encodeURIComponent(lens)}`);
  if (samples !== null) segs.push(`samples=${sampleSet(samples).join(",")}`);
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
const DRAFT_SEG = "d";
const NEW_SEG = "new";
const KEY_SEP = "=";

// `workspace.tsx` writes this address as no hash at all.
export const EMPTY_ADDRESS = "#/";

export function formatAddress({ subject, open, keys, pins }: Address): string {
  const segs: string[] = [];
  const named: string[] = [];
  if (subject !== null && "draftId" in subject) {
    segs.push(...(subject.draftId === null ? [NEW_SEG] : [DRAFT_SEG, subject.draftId]));
  } else if (subject !== null && "campaign" in subject) {
    segs.push(subject.campaign);
  } else if (subject !== null) {
    segs.push(subject.pick ? pickedAddressOf(subject.cycle, subject.pick) : subject.cycle);
    if (subject.at != null) named.push(`at=${subject.at}`);
  }
  if (open !== null) named.push(`open=${docText(open)}`);
  if (keys.round !== null) named.push(`round=${keys.round}`);
  if (keys.samples !== null) named.push(`samples=${keys.samples.join(",")}`);
  // A formula may hold `;` or `/`.
  if (keys.lens !== null) named.push(`lens=${encodeURIComponent(keys.lens)}`);
  for (const pin of pins) named.push(`pin=${encodeURIComponent(pinText(pin))}`);
  return `#/${[segs.join("/"), ...named].join(";")}`;
}

export const docText = ({ kind, key }: OpenDoc): string => (key === null ? kind : `${kind}.${key}`);

function parseDoc(text: string): OpenDoc | null {
  const dot = text.indexOf(".");
  const kind = dot < 0 ? text : text.slice(0, dot);
  const key = dot < 0 ? null : text.slice(dot + 1);
  if (!(DOC_KINDS as readonly string[]).includes(kind)) return null;
  // A file is named by its path.
  if (key !== null && kind === "files") return key.split("/").every(validIdComponent) ? { kind, key } : null;
  if (key !== null && (!validIdComponent(key) || (kind === "node" && !nodeOfKey(key)))) return null;
  return { kind: kind as DocKind, key };
}

const COUNT_RE = /^\d+$/;
const SAMPLES_RE = /^(\d+(,\d+)*)?$/;
const samplesOf = (value: string): number[] => sampleSet(value ? value.split(",").map(Number) : []);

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
  if (head === undefined) return null;
  segs.shift();
  if (!namesCycle(head)) return { campaign: head };
  if (!/^r\d+$/.test(segs[0] ?? "")) return { cycle: head, pick: null, at: null };
  const pick = parsePick(segs.slice(0, 2).join("/"));
  segs.splice(0, 2);
  return pick ? { cycle: head, pick, at: null } : undefined;
}

export function parseAddress(hash: string): Address | RefusedAddress {
  const [head = "", ...named] = hash.replace(/^#\/?/, "").split(";");
  const segs = head.split("/").filter(Boolean);
  if (segs[0] === RETIRED_CYCLE_SEG) return { refused: "retired" };
  const subject = takeSubject(segs);
  if (subject === undefined) return MALFORMED;
  // Trailing junk is not ignorable.
  if (segs.length > 0) return MALFORMED;

  const keys: ViewKeys = { ...NO_KEYS };
  const pins: Pin[] = [];
  let at: number | null = null;
  let open: OpenDoc | null = null;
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
    } else if (name === "open") {
      open = parseDoc(value);
      if (open === null) return MALFORMED;
    } else if (name === "at" && COUNT_RE.test(value) && subject !== null && "cycle" in subject) at = Number(value);
    else if (name === "round" && COUNT_RE.test(value)) keys.round = Number(value);
    else if (name === "samples" && SAMPLES_RE.test(value)) keys.samples = samplesOf(value);
    else if (name === "lens" && value) {
      const lens = decoded(value);
      if (lens === null) return MALFORMED;
      keys.lens = lens;
    } else return MALFORMED;
  }
  return {
    subject: subject !== null && "cycle" in subject ? { ...subject, at } : subject,
    open,
    keys,
    pins,
  };
}
