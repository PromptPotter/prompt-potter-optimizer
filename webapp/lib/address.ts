// The hash: the viewed subject's hierarchy address as served (`domain/cycle_paths.py::Subject.address`), the page, and the
// one thing chosen on it, a candidate or a round of the subject as the end of its own address; then what the page shows
// as `;name=value`: never where its boxes stand, which is the reader's own (`lib/state/arrangement.ts`). The server
// validates an address, never this file.

import { ID_COMPONENT_RE, type CycleHop } from "@/lib/api/types";
import { FIRST_CHART, WORD_KINDS, type Thing } from "./boxes";

// An id of the browser's own parts of the hash: a draft's, a view's key, an arm's.
const validIdComponent = (s: string): boolean => ID_COMPONENT_RE.test(s);

// A cycle's address ends on `<campaign>::<cycle>`, a campaign's on its id: what a hash opens before any
// read has served its entry.
export const namesCycle = (address: string): boolean => /::[^~]*$/.test(address);

// A cycle still served as a bare hop (a launch's, the open L4 cell's), as its address under *above*.
export function hopAddress({ campaign_id, cycle_id }: Pick<CycleHop, "campaign_id" | "cycle_id">, above?: string): string {
  return `${above === undefined ? "" : `${above}~`}${campaign_id}::${cycle_id}`;
}

// A client-side closed set on purpose: no route names a page. `campaigns` is a phone's list, the sidebar elsewhere.
const PAGE_IDS = ["chat", "campaign", "account", "campaigns"] as const;
export type PageId = (typeof PAGE_IDS)[number];

// The one page open; `tab` picks the account's.
export interface Page {
  id: PageId;
  tab: string | null;
}

// A node id alone is ambiguous: `promptpotter-self`'s TARGET pipeline reuses the OPTIMIZER's node ids.
export type NodeScope = "optimizer" | "target";

export interface SelectedNode {
  id: string;
  scope: NodeScope;
}

// A node as the thing chosen, `<scope>.<node id>`, and back.
export const nodeThing = ({ scope, id }: SelectedNode): Thing => ({ kind: "node", of: `${scope}.${id}` });

export function nodeOfKey(key: string): SelectedNode | null {
  const dot = key.indexOf(".");
  if (dot < 0) return null;
  const scope = key.slice(0, dot);
  const id = key.slice(dot + 1);
  return (scope === "optimizer" || scope === "target") && id ? { scope, id } : null;
}

// A point of a run, by its served address: a candidate (`<cycle>/r3/<arm>`, none for the best so far) or a round
// (`<cycle>/r3`), this one with the step read in it, by the optimizer's node that ran it (`<cycle>/r3/step=<node>`).
const STEP = "/step=";
export const BEST: Thing = { kind: "candidate", of: "" };
export const roundAddress = (cycle: string, round: number): string => `${cycle}/r${round}`;
export const roundThing = (cycle: string, round: number, step: string | null = null): Thing => ({
  kind: "round",
  of: `${roundAddress(cycle, round)}${step === null ? "" : `${STEP}${step}`}`,
});
export const stepOf = (of: string): string | null => of.split(STEP)[1] ?? null;
export const withoutStep = (of: string): string => of.split(STEP)[0]!;
export const roundOf = (address: string): number => Number(address.split("/")[1]?.slice(1));
export const cycleIn = (address: string): string => address.split("/")[0]!;
export const isPoint = (thing: Thing | null): thing is Thing => thing !== null && (thing.kind === "round" || (thing.kind === "candidate" && thing.of !== ""));

// null follows the active run; a check-in's null draft is a fresh one no file or pick has minted. A
// campaign's served `address` is its LINE, at any depth (`[<chain>~]<campaign>`): its leaf is the
// served `facts.live_cycle` on every render, so a fork moves it; a `cycle` is the address a person chose.
export type ViewedSubject =
  | { cycle: string }
  | { campaign: string }
  | { draftId: string | null }
  | null;

// One subject read beside the viewed one: a hierarchy address, on a set of questions; null is all it was asked.
export interface Pin {
  address: string;
  samples: number[] | null;
}

export const CHART_ROWS = ["score", "spend", "time", "descent"] as const;
export type ChartRow = (typeof CHART_ROWS)[number];

// One chart of the page, whole: which rows it draws, and what it is read under. Two charts share nothing.
export interface Chart {
  // Its box's `of`.
  id: number;
  // At least one, in `CHART_ROWS`' order.
  rows: readonly ChartRow[];
  // The spend row's grain: each candidate's own bill, not its round's.
  perCandidate: boolean;
  // The descent drawn as the whole campaign's tree, under the chart and not in its row.
  freed: boolean;
  // Each round held reads as the one arm its election was read off, for a run of hundreds of rounds.
  leaders: boolean;
  // The share of each candidate's answers replayed from the archive, drawn over its score.
  cached: boolean;
  // Its formula (minted by `scoring-mask.ts::lensOf` alone) and its questions; null is the run's own.
  lens: string | null;
  samples: number[] | null;
}

export const chartOf = (id: number): Chart => ({ id, rows: ["score", "descent"], perCandidate: false, freed: false, leaders: false, cached: false, lens: null, samples: null });
export const FIRST_CHARTS: readonly Chart[] = [chartOf(FIRST_CHART)];

export interface Address {
  subject: ViewedSubject;
  page: Page;
  // THE one thing a person pressed, which the panel shows: a candidate, a round, a question by the archived answer read
  // of it, a node, or a reading of the whole run. Null is none.
  chosen: Thing | null;
  // Null says none: a fresh page opens its reader's own.
  charts: readonly Chart[] | null;
  // In roster order; a move of the subject keeps them.
  pins: readonly Pin[];
}

// A sample set, each id once and ascending: the one form a key, a pin and its evidence subject hold, as the server's.
export const sampleSet = (ids: readonly number[]): number[] => [...new Set(ids)].sort((a, b) => a - b);

// A pin's text, `<address>[;samples=…]`, and a chart's, `<id>.<row>…[;<word>]…[;lens=…][;samples=…]` (`CHART_WORDS`):
// one spelling each, so one text is one pin and one chart.
const samplesText = (samples: readonly number[] | null): string[] => (samples === null ? [] : [`samples=${sampleSet(samples).join(",")}`]);
export const pinText = (pin: Pin): string => [pin.address, ...samplesText(pin.samples)].join(";");
const CHART_WORDS = [
  ["perCandidate", "each=candidate"],
  ["freed", "tree=freed"],
  ["leaders", "bars=leaders"],
  ["cached", "cached=shown"],
] as const;
export const chartText = (chart: Chart): string =>
  [
    [chart.id, ...chart.rows].join("."),
    ...CHART_WORDS.flatMap(([of, word]) => (chart[of] ? [word] : [])),
    ...(chart.lens === null ? [] : [`lens=${encodeURIComponent(chart.lens)}`]),
    ...samplesText(chart.samples),
  ].join(";");

const namedIn = (named: readonly string[], name: string) => named.find((seg) => seg.startsWith(`${name}${KEY_SEP}`))?.slice(name.length + 1);
function samplesIn(named: readonly string[]): number[] | null {
  const samples = namedIn(named, "samples");
  return samples !== undefined && SAMPLES_RE.test(samples) ? samplesOf(samples) : null;
}

// A text back to what it spells; null where it is not that one spelling.
function parsePin(text: string): Pin | null {
  const [address = "", ...named] = text.split(";");
  const segs = address.split("/");
  const taken = takeSubject(segs);
  if (!taken?.subject || "draftId" in taken.subject || segs.length > 0) return null;
  const pin = { address, samples: samplesIn(named) };
  return pinText(pin) === text ? pin : null;
}

export function parseChart(text: string): Chart | null {
  const [head = "", ...named] = text.split(";");
  const [id, ...drawn] = head.split(".");
  const rows = CHART_ROWS.filter((row) => drawn.includes(row));
  const words = Object.fromEntries(CHART_WORDS.map(([of, word]) => [of, named.includes(word)]));
  const chart = { ...chartOf(Number(id)), rows, ...words, lens: decoded(namedIn(named, "lens") ?? "") || null, samples: samplesIn(named) };
  return rows.length > 0 && chart.id > 0 && chartText(chart) === text ? chart : null;
}

export const samePin = (a: Pin, b: Pin): boolean => pinText(a) === pinText(b);

export const sameCharts = (a: readonly Chart[], b: readonly Chart[]): boolean => a.map(chartText).join("~") === b.map(chartText).join("~");

// Why a hash opens nothing: a link in a grammar before this one, or one in no grammar this version reads.
export type AddressRefusal = "retired" | "malformed";

export interface RefusedAddress {
  refused: AddressRefusal;
}

const MALFORMED: RefusedAddress = { refused: "malformed" };
// The words only the grammars before this one wrote: a cycle's segment, the views and the keys of a page of views.
const RETIRED = new Set(["c", "compare", "leader", "round", "observe", "lens", "samples", "cost", "tree", "spend", "at"]);
const DRAFT_SEG = "d";
const NEW_SEG = "new";
const KEY_SEP = "=";

export const CHAT: Page = { id: "chat", tab: null };
// A page that follows the active run.
export const FOLLOWING: Address = { subject: null, page: CHAT, chosen: null, charts: null, pins: [] };

// `workspace.tsx` writes this address as no hash at all.
export const EMPTY_ADDRESS = "#/";

export function formatAddress({ subject, page, chosen, charts, pins }: Address): string {
  const segs: string[] = [];
  const named: string[] = [];
  const own = isPoint(chosen) && subject !== null && "cycle" in subject && cycleIn(chosen.of) === subject.cycle;
  if (subject !== null && "draftId" in subject) {
    segs.push(...(subject.draftId === null ? [NEW_SEG] : [DRAFT_SEG, subject.draftId]));
  } else if (subject !== null && "campaign" in subject) {
    segs.push(subject.campaign);
  } else if (subject !== null) {
    segs.push(own ? chosen.of : subject.cycle);
  }
  // What a page opens with is omitted, so the common address stays short.
  if (page.id !== "chat") segs.push(page.tab === null ? page.id : `${page.id}${KEY_SEP}${page.tab}`);
  if (chosen !== null && !own) segs.push(chosen.of ? `${chosen.kind}${KEY_SEP}${encodeURIComponent(chosen.of)}` : chosen.kind);
  // A formula may hold `;` or `/`.
  for (const chart of charts ?? []) named.push(`chart=${encodeURIComponent(chartText(chart))}`);
  for (const pin of pins) named.push(`pin=${encodeURIComponent(pinText(pin))}`);
  return `#/${[segs.join("/"), ...named].join(";")}`;
}

// Two hashes on one place: what stands before the first `;`, the subject, the page and the thing chosen.
export const samePlace = (a: string, b: string | null): boolean => a.split(";")[0] === b?.split(";")[0];

const isPage = (s: string): s is PageId => (PAGE_IDS as readonly string[]).includes(s);

function parsePage(seg: string): Page | null {
  const [id = "", tab, extra] = seg.split(KEY_SEP);
  if (!isPage(id) || extra !== undefined || (tab !== undefined && !validIdComponent(tab))) return null;
  return { id, tab: tab ?? null };
}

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

// A thing that is no point of the viewed cycle: its kind, and which one.
function parseThing(seg: string): Thing | null {
  const eq = seg.indexOf(KEY_SEP);
  const kind = eq < 0 ? seg : seg.slice(0, eq);
  const of = eq < 0 ? "" : (decoded(seg.slice(eq + 1)) ?? "");
  if (eq < 0) return WORD_KINDS.find((word) => word === kind) ? { kind: kind as Thing["kind"], of } : kind === BEST.kind ? BEST : null;
  if (kind === "node") return nodeOfKey(of) && { kind, of };
  if (kind === "question") return validIdComponent(of) ? { kind, of } : null;
  const [point, ...junk] = [takeSubject(of.split("/"))?.point, ...of.split("/").slice(3)];
  return point?.kind === kind && junk.length === 0 ? point : null;
}

// Takes the subject's segments off the front of *segs*, and the point they end on; undefined is a malformed subject.
function takeSubject(segs: string[]): { subject: ViewedSubject; point: Thing | null } | undefined {
  const head = segs[0];
  if (head === NEW_SEG) {
    segs.shift();
    return { subject: { draftId: null }, point: null };
  }
  if (head === DRAFT_SEG) {
    const draftId = segs[1];
    segs.splice(0, 2);
    return draftId !== undefined && validIdComponent(draftId) ? { subject: { draftId }, point: null } : undefined;
  }
  if (head === undefined || parsePage(head) || parseThing(head)) return { subject: null, point: null };
  segs.shift();
  if (!namesCycle(head)) return { subject: { campaign: head }, point: null };
  const subject = { cycle: head };
  if (!/^r\d+$/.test(segs[0] ?? "")) return { subject, point: null };
  const round = `${head}/${segs.shift()}`;
  const next = segs[0];
  if (next?.startsWith(STEP.slice(1))) {
    segs.shift();
    return validIdComponent(stepOf(`/${next}`) ?? "") ? { subject, point: { kind: "round", of: `${round}/${next}` } } : undefined;
  }
  // What follows a round is its candidate, unless it is the page.
  if (next === undefined || parsePage(next)) return { subject, point: { kind: "round", of: round } };
  segs.shift();
  return validIdComponent(next) ? { subject, point: { kind: "candidate", of: `${round}/${next}` } } : undefined;
}

export function parseAddress(hash: string): Address | RefusedAddress {
  const [head = "", ...named] = hash.replace(/^#\/?/, "").split(";");
  const segs = head.split("/").filter(Boolean);
  if ([...segs, ...named].some((seg) => RETIRED.has(seg.split(KEY_SEP)[0]!))) return { refused: "retired" };
  const taken = takeSubject(segs);
  if (taken === undefined) return MALFORMED;
  const { subject, point } = taken;
  const page = segs[0] === undefined ? null : parsePage(segs[0]);
  const [thing, ...junk] = page === null ? segs : segs.slice(1);
  const chosen = thing === undefined ? point : parseThing(thing);
  // Trailing junk is not ignorable, nor is a second thing.
  if (junk.length > 0 || (thing !== undefined && (chosen === null || point !== null))) return MALFORMED;

  const read: Address = { ...FOLLOWING, subject, page: page ?? CHAT, chosen };
  const pins: Pin[] = [];
  const charts: Chart[] = [];
  for (const seg of named) {
    const eq = seg.indexOf(KEY_SEP);
    const name = seg.slice(0, eq);
    const value = seg.slice(eq + 1);
    const text = decoded(value) ?? "";
    const pin = name === "pin" ? parsePin(text) : null;
    const chart = name === "chart" ? parseChart(text) : null;
    if (pin && !pins.some((p) => samePin(p, pin))) pins.push(pin);
    else if (chart && !charts.some((c) => c.id === chart.id)) charts.push(chart);
    else return MALFORMED;
  }
  return { ...read, pins, charts: charts.length > 0 ? charts : null };
}
