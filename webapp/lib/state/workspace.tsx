import { createContext, useContext, useEffect, useMemo, type ReactNode } from "react";
import {
  EMPTY_ADDRESS,
  NO_KEYS,
  campaignKeys,
  formatAddress,
  formatPick,
  keysAfter,
  nodeOfKey,
  parseAddress,
  parsePick,
  pickedAddressOf,
  samePin,
  type Address,
  type AddressRefusal,
  type CandidatePick,
  type Pin,
  type SelectedNode,
  type ViewKeys,
  type ViewedSubject,
} from "@/lib/address";
import * as desks from "@/lib/desk";
import { FIRST_DESK, winId, type Desk, type Win, type WindowKind } from "@/lib/desk";
import { activeRead, dashboardRead, entryRead, hierarchyRead } from "@/lib/api/reads";
import type { HierarchyCycle, ListedCampaign, RunEntry } from "@/lib/api/types";
import { GONE_NOTICE_MS } from "@/lib/cadence";
import { registryOf, useRegistry } from "@/lib/hooks/useRegistry";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { heldRead, readResult, subscribe, type ReadDescriptor, type ReadResult } from "@/lib/read-cache";
import { useAuth } from "./auth";
import { createModuleStore } from "./module-store";
import { forgetViewed, setViewState, viewStateOf } from "./view-state";
import { spellsServed } from "./scoring-mask";

// The viewed cycle, once: its `address` (every read's and the hierarchy's cycle key) and what its served
// entry places it by, each null until an entry says it: the `campaign` it sits in, the top-level cycle it
// ran under (`root`, itself at depth 1) and that cycle's campaign (ingest, Files, view memory).
export interface ViewedCycle {
  address: string;
  campaign: string | null;
  root: string | null;
  rootCampaign: string | null;
}

// An address the workspace just left or would not open, said for `GONE_NOTICE_MS`: a chosen
// cycle whose campaign is gone, or a hash naming no address this version reads, which stays in
// the bar until the screen moves.
export interface GoneAddress {
  address: string;
  cause: "gone" | AddressRefusal;
}

interface Workspace {
  screen: Address;
  // A hash refused on load: while held nothing is viewed, never another run beneath.
  held: string | null;
  // The window last pressed or opened: what a phone shows, and what the next one opens beside. A fresh
  // object per ask, so one already open is scrolled to again.
  front: { id: string };
  goneAddress: GoneAddress | null;
  // The screen joined with the reads it names, one object per address for every reader.
  viewed: ViewedCycle | null;
  // The addresses the screen stands on that no listing of the caller's holds, one per line: an inner
  // tree's, the host's exhibit's. Each is asked for its own entry.
  unlisted: string;
}

const FOLLOWING: Address = { subject: null, desk: FIRST_DESK, keys: NO_KEYS, pins: [], solo: null };
const UNOPENED: Workspace = { screen: FOLLOWING, held: null, front: { id: "run" }, goneAddress: null, viewed: null, unlisted: "" };

const store = createModuleStore<Workspace>(UNOPENED);

type Chosen = Extract<NonNullable<ViewedSubject>, { cycle: string }>;

const chosenOf = (subject: ViewedSubject): Chosen | null => (subject !== null && "cycle" in subject ? subject : null);
const lineOf = (subject: ViewedSubject): string | null => (subject !== null && "campaign" in subject ? subject.campaign : null);

// The reads are the signed-in identity's: an anon page joins none (I5).
let signedIn = false;
const peek = <T, B>(read: ReadDescriptor<T, B> | null): ReadResult<T> => readResult(signedIn ? read : null);
const activeNow = (): string | null => shownData(peek(activeRead()))?.address ?? null;
const listed = (): ReadonlyMap<string, RunEntry> => registryOf(shownData(peek(hierarchyRead()))).byAddress;

// What an address is, as the cache holds it now.
interface Join {
  line: ReadResult<RunEntry> | null;
  // The listing's entry, else the viewed line's own.
  held: (address: string) => RunEntry | null;
  cycle: (address: string | null) => HierarchyCycle | null;
}

function joinOf({ subject }: Address): Join {
  const byAddress = listed();
  const line = lineOf(subject);
  const own = line === null ? undefined : byAddress.get(line);
  const read = line === null ? null : own ? heldRead(own) : peek(entryRead(line));
  const tree = read && shownData(read);
  const held = (address: string) =>
    byAddress.get(address) ??
    (tree?.address === address ? tree : null) ??
    (tree?.entry_kind === "campaign" ? tree.children.find((c) => c.address === address) : null) ??
    null;
  return {
    line: read,
    held,
    cycle: (address) => {
      const entry = address === null ? null : (held(address) ?? shownData(peek(entryRead(address))));
      return entry?.entry_kind === "cycle" ? entry : null;
    },
  };
}

function viewedAddressOf(held: string | null, subject: ViewedSubject, active: string | null, join: Join): string | null {
  if (held !== null) return null;
  if (subject === null) return active;
  const line = join.line && shownData(join.line);
  // A campaign's line stands on the leaf it is served now; null while no read holds it.
  return line?.entry_kind === "campaign" ? line.facts.live_cycle : (chosenOf(subject)?.cycle ?? null);
}

function placeOf(address: string, join: Join): ViewedCycle {
  const cycle = join.cycle(address);
  const root = cycle?.owner ?? null;
  return {
    address,
    campaign: cycle?.parent ?? null,
    root,
    rootCampaign: join.cycle(root)?.parent ?? null,
  };
}

// Consumers key reads and chart `options` on the viewed cycle: an unmoved one keeps *prev*, whose
// place never moves once an entry said it.
function viewedOf(address: string | null, join: Join, prev: ViewedCycle | null): ViewedCycle | null {
  if (address === null) return null;
  const next = placeOf(address, join);
  if (prev?.address !== address) return next;
  const known = (["campaign", "root", "rootCampaign"] as const).filter((k) => prev[k] === null && next[k] !== null);
  return known.length === 0 ? prev : { ...next, ...Object.fromEntries(Object.entries(prev).filter(([, v]) => v !== null)) };
}

function unlistedOf(screen: Address, viewed: ViewedCycle | null, join: Join): string {
  const { status } = peek(hierarchyRead());
  if (status === "idle" || status === "loading") return "";
  const asked = [lineOf(screen.subject), viewed?.address, viewed?.root];
  return [...new Set(asked.filter((a) => a != null && join.held(a) === null))].join("\n");
}

// The hash is read once the listener mounts: the static-export HTML and first client render must agree.
let opened = false;
// The screen's address as the bar last showed it; null once a hash is read.
let written: string | null = null;
// The followed run the screen was last reconciled with; the first one seen only sets it.
let pointer: string | null = null;
// The chosen cycle's top-level one, while the listing says it holds its own line.
let holding: string | null = null;
// The top-level campaign the screen's keys are read on; null once a hash names its own.
let keyedOn: string | null = null;
let remembered: string | null = null;
let goneTimer: number | undefined;

function sayGone(goneAddress: GoneAddress): void {
  window.clearTimeout(goneTimer);
  store.set({ goneAddress });
  goneTimer = window.setTimeout(() => store.set({ goneAddress: null }), GONE_NOTICE_MS);
}

// The cycle a top-level cycle's line runs on now, where a fork took the line from it since; null where
// it still holds its line, or no row says.
function lineMovedTo(root: string): string | null {
  const row = listed().get(root);
  return row?.entry_kind === "cycle" && row.facts.line_live !== root ? row.facts.line_live : null;
}

// A chosen cycle moves onto the cycle its OWN served line runs on, the moment the listing says a fork took
// that line, whichever read lands first; a run started beside it, another root or a steered fork, leaves the
// screen where it is, and so does a cycle chosen after its line had left it.
function followLine(screen: Address, join: Join): Address {
  const root = join.cycle(chosenOf(screen.subject)?.cycle ?? null)?.owner ?? null;
  const line = root === null ? null : lineMovedTo(root);
  const left = line !== null && root === holding;
  holding = line === null && root !== null && listed().has(root) ? root : null;
  return left ? { ...screen, subject: { cycle: line }, keys: campaignKeys(screen.keys) } : screen;
}

// A followed run that moves is a new leaf, its keys going with the old one but its campaign's staying.
function followPointer(screen: Address, active: string | null): Address {
  if (active === null || active === pointer) return screen;
  const first = pointer === null;
  pointer = active;
  return first || screen.subject !== null ? screen : { ...screen, keys: campaignKeys(screen.keys) };
}

// `replaceState`, not `push`: Back leaves the app. The page's whole URL is written: in a host's
// `about:srcdoc` frame a relative one resolves on the host's address.
export function showHash(hash: string): void {
  const url = new URL(window.location.href);
  url.hash = hash;
  window.history.replaceState(null, "", url);
}

// A read hash is written back canonical; the
// default view carries no hash at all, never a bare `#/`.
function writeHash(screen: Address): void {
  const want = formatAddress(screen);
  if (want === written) return;
  written = want;
  const bare = want === EMPTY_ADDRESS;
  const now = window.location.hash;
  if (bare ? now === "" || now === EMPTY_ADDRESS : now === want) return;
  showHash(bare ? "" : want);
}

// Only a chosen cycle is remembered: a followed line re-reads its leaf, never the one it stood on.
function remember(viewed: ViewedCycle | null, subject: ViewedSubject): void {
  if (viewed === null || viewed.rootCampaign === null) return;
  const chosen = chosenOf(subject);
  const patch = {
    viewedCycle: chosen && viewed.address,
    viewedPick: chosen?.pick ? formatPick(chosen.pick) : null,
    viewedRoot: chosen && viewed.root,
  };
  const said = `${viewed.rootCampaign} ${patch.viewedCycle} ${patch.viewedPick}`;
  if (said === remembered) return;
  remembered = said;
  setViewState(viewed.rootCampaign, patch);
}

// The viewed cycle's dashboard as the reconciler reads it: the descriptor its panes share.
const viewedDashRead = (screen: Address, viewed: ViewedCycle | null) =>
  viewed && dashboardRead(viewed.address, chosenOf(screen.subject)?.at ?? null, screen.keys.samples);

// A lens the viewed cycle's served criterion already is asks nothing: sent, it re-scores the tree.
// Judged in the commit that lands the cycle's dashboard, or the move's own where it is cached.
function unservedLens(screen: Address, viewed: ViewedCycle | null): Address {
  const { lens } = screen.keys;
  const dash = lens === null ? null : shownData(peek(viewedDashRead(screen, viewed)));
  if (!dash || lens === null) return screen;
  const served = {
    fitness: dash.graded_parts?.fitness ?? null,
    composite: dash.graded_parts?.composite ?? null,
    formula: dash.composite_formula,
  };
  return spellsServed(lens, served) ?{ ...screen, keys: { ...screen.keys, lens: null } } : screen;
}

// The one writer: every move is reconciled with the followed run and the reads of the screen it
// commits, joined to the viewed cycle, then written to the bar and to view memory.
function commit(patch: Partial<Pick<Workspace, "screen" | "held" | "front">>, heard = false): void {
  const was = store.get();
  const active = activeNow();
  const asked = patch.screen ?? was.screen;
  let screen = followLine(followPointer(asked, active), joinOf(asked));
  let join = joinOf(screen);
  // An address the server refuses to read opens nothing.
  const refused = join.line?.status === "failed" && join.line.failure.kind === "invalid" ? lineOf(screen.subject) : null;
  if (refused !== null) {
    screen = { ...screen, subject: null, keys: NO_KEYS };
    join = joinOf(screen);
  }
  const held = patch.held === undefined ? was.held : patch.held;
  const viewed = viewedOf(viewedAddressOf(held, screen.subject, active, join), join, was.viewed);
  // The keys a move kept were its campaign's: a cycle placed in another reads none of them.
  if (viewed?.rootCampaign && viewed.rootCampaign !== keyedOn) {
    if (keyedOn !== null) screen = { ...screen, keys: NO_KEYS };
    keyedOn = viewed.rootCampaign;
  }
  screen = unservedLens(screen, viewed);
  const unlisted = unlistedOf(screen, viewed, join);
  if (screen !== was.screen || viewed !== was.viewed || unlisted !== was.unlisted || Object.keys(patch).length > 0) {
    store.set({ ...patch, screen, viewed, unlisted });
  }
  if (refused !== null) sayGone({ address: refused, cause: "malformed" });
  if (!opened) return;
  if (!heard && (screen.subject !== was.screen.subject || screen.keys !== was.screen.keys)) tell(screen);
  if (held === null) writeHash(screen);
  remember(viewed, screen.subject);
}

// A refused hash leaves the screen where it is and says why, naming the hash; on load there is
// no screen to leave, so it is held empty.
function openHash(hash: string, onLoad: boolean): void {
  const a = parseAddress(hash);
  if ("refused" in a) {
    sayGone({ address: hash, cause: a.refused });
    if (onLoad) {
      written = formatAddress(FOLLOWING);
      store.set({ held: hash, viewed: null });
    }
    return;
  }
  written = keyedOn = null;
  commit({ held: null, screen: a, front: { id: winId(desks.windowsOf(a.desk)[0]!) } });
}

function resumed(to: { cycle: string } | { campaign: string }, here: ViewedCycle | null): ViewedSubject {
  const byAddress = listed();
  const entry = byAddress.get("campaign" in to ? to.campaign : to.cycle);
  const campaign = entry?.entry_kind === "campaign" ? entry.address : (entry?.parent ?? null);
  // Only a campaign SWITCH resumes: on the viewed campaign it re-drills forever against the record.
  if (campaign === null || campaign === here?.rootCampaign) return to;
  const { viewedCycle, viewedPick, viewedRoot } = viewStateOf(campaign);
  // An inner cycle is on no listing, so the top-level one's existence is the check; a cycle chosen
  // on one its line left since lands on the cycle the line runs on.
  if (viewedCycle === null || viewedRoot === null || !byAddress.has(viewedRoot)) return to;
  const line = lineMovedTo(viewedRoot);
  return line !== null ? { cycle: line } : { cycle: viewedCycle, pick: parsePick(viewedPick ?? "") };
}

// Another run or a check-in comes to the front in the Result window, which every subject has; a pick on the
// run in view leaves the desk as it stands. `resume` is a campaign ROOT row's: view memory may open a cycle
// under it.
export function navigate(to: ViewedSubject, opts: { resume?: boolean } = {}): void {
  const { screen, viewed: here } = store.get();
  const target =
    to !== null && opts.resume && (("cycle" in to && !to.pick) || "campaign" in to) ? resumed(to, here) : to;
  const stays = target !== null && "cycle" in target && target.cycle === here?.address;
  const desk = stays || screen.solo !== null ? screen.desk : desks.open(screen.desk, RESULT, null);
  commit({
    held: null,
    screen: { ...screen, subject: target, desk, keys: keysAfter(screen, here?.address ?? null, target) },
    ...(!stays && { front: { id: "run" } }),
  });
}

// The view keys' one writer. A round other than the pick's unpicks: a pick reads its own round.
export function setViewKeys(patch: Partial<ViewKeys>): void {
  const { screen } = store.get();
  const chosen = chosenOf(screen.subject);
  const unpicks = patch.round !== undefined && chosen?.pick && chosen.pick.round !== patch.round;
  commit({
    screen: {
      ...screen,
      subject: unpicks ? { ...chosen, pick: null } : screen.subject,
      keys: { ...screen.keys, ...patch },
    },
  });
}

const RESULT: Win = { kind: "run", key: null, pin: null };

// The desk's one writer: an emptied one is the first desk again.
export function setDesk(next: Desk, front?: string): void {
  const { screen } = store.get();
  const desk = desks.windowsOf(next).length > 0 ? next : FIRST_DESK;
  if (desk !== screen.desk || front !== undefined) commit({ screen: { ...screen, desk }, ...(front !== undefined && { front: { id: front } }) });
}

// The window of *kind* that follows the desk, turned to *key* and brought to the front, beside the one in
// front where it was not open. An omitted key keeps the one it had.
export function openWindow(kind: WindowKind, key?: string | null): void {
  const { screen, front } = store.get();
  const win = { kind, key: key === undefined ? (desks.holds(screen.desk, kind)?.key ?? null) : key, pin: null };
  setDesk(desks.open(screen.desk, win, front.id), kind);
}

// A second window of *kind* that stays on *address*, beside the one in front: how two are read together.
export function openPinned(kind: WindowKind, address: string): void {
  const { screen, front } = store.get();
  const win: Win = { kind, key: null, pin: address };
  setDesk(desks.open(screen.desk, win, front.id), winId(win));
}

export const closeWindow = (id: string): void => setDesk(desks.close(store.get().screen.desk, id));

export function toFront(id: string): void {
  if (store.get().front.id !== id) setDesk(desks.toFront(store.get().screen.desk, id), id);
}

// A window that follows stays on what it shows, or follows again: *address* is its subject now, null lets go.
export function pinWindow(win: Win, address: string | null): void {
  const next = { ...win, pin: address };
  setDesk(desks.change(store.get().screen.desk, winId(win), next), winId(next));
}

// ---- a window taken out into a browser window of its own: the same page at an address naming it alone. The
// two tell each other their pick on one channel, so it follows the desk from where it stands.
interface Outside {
  channel: BroadcastChannel;
  win: Win;
  // The desk it left, and what was left of it: unmoved since, it comes back to exactly where it was.
  before: Desk;
  after: Desk;
}
const outside = new Map<string, Outside>();
const HOME = "home";

function tell(screen: Address): void {
  if (outside.size === 0) return;
  const said = formatAddress({ ...screen, desk: FIRST_DESK, solo: null });
  for (const { channel } of outside.values()) channel.postMessage(said);
}

function hear(solo: string, onHome: () => void): BroadcastChannel {
  const channel = new BroadcastChannel(`promptpotter.desk.${solo}`);
  channel.onmessage = ({ data }: MessageEvent<string>) => {
    if (data === HOME) return onHome();
    const said = parseAddress(data);
    if ("refused" in said) return;
    const { screen } = store.get();
    commit({ screen: { ...screen, subject: said.subject, keys: said.keys, pins: said.pins } }, true);
  };
  return channel;
}

// False where the browser let no window open: the desk keeps it.
export function takeOut(win: Win): boolean {
  const { screen, viewed } = store.get();
  const solo = Math.random().toString(36).slice(2, 10);
  // The run in view is named, so the window stays on it however the followed one moves meanwhile.
  const subject = screen.subject ?? (viewed && { cycle: viewed.address });
  const url = new URL(window.location.href);
  url.hash = formatAddress({ ...screen, subject, desk: { root: { wins: [win], on: 0 }, floats: [] }, solo });
  if (!window.open(url, solo, "popup,width=760,height=860")) return false;
  const after = desks.close(screen.desk, winId(win));
  const back = () => {
    outside.get(solo)?.channel.close();
    outside.delete(solo);
    const now = store.get().screen.desk;
    setDesk(now === after ? screen.desk : desks.open(now, win, null), winId(win));
  };
  outside.set(solo, { channel: hear(solo, back), win, before: screen.desk, after });
  setDesk(after);
  return true;
}

// The pick's one writer: on `cycle` (the viewed one when omitted), keeping the moment while it
// stays the viewed one; null unpicks.
export function pickCandidate(next: CandidatePick | null, cycle?: string): void {
  const { viewed, screen } = store.get();
  const to = cycle ?? viewed?.address;
  if (to === undefined) return;
  navigate({ cycle: to, pick: next, at: to === viewed?.address ? (chosenOf(screen.subject)?.at ?? null) : null });
}

// The roster's one writer: a pin held is let go, any other joins the end; `next` re-masking the
// held `was` takes its place, so it keeps its ink.
export function pin(next: Pin, was?: Pin): void {
  const { screen } = store.get();
  const pins =
    was !== undefined
      ? screen.pins.flatMap((p) => (samePin(p, was) ? [next] : samePin(p, next) ? [] : [p]))
      : screen.pins.some((p) => samePin(p, next))
        ? screen.pins.filter((p) => !samePin(p, next))
        : [...screen.pins, next];
  commit({ screen: { ...screen, pins } });
}

// The caller has already confirmed the verdict (`read-cache.ts::GONE_CONFIRM_LIMIT`).
export function reportAddressGone(address: string): void {
  const { screen } = store.get();
  if (chosenOf(screen.subject)?.cycle !== address) return;
  // A reaped `.inner/` leaf's top-level campaign is still alive.
  forgetViewed(address);
  remembered = null;
  commit({ screen: { ...screen, subject: null, keys: NO_KEYS } });
  sayGone({ address, cause: "gone" });
}

function reportLineGone(line: string): void {
  const { screen } = store.get();
  if (lineOf(screen.subject) !== line) return;
  commit({ screen: { ...screen, subject: null, keys: NO_KEYS } });
  sayGone({ address: line, cause: "gone" });
}

// The one mount: it reads the hash, follows the bar, and reconciles the screen the moment the
// followed run or a line's read moves, in the same tick the readers learn of it.
export function WorkspaceListener(): null {
  const { status } = useAuth();
  const unlisted = store.useStore((s) => s.unlisted);
  // Keyed on the read's id, so the subscription moves only when the viewed dashboard does.
  const dashId = store.useStore((s) => viewedDashRead(s.screen, s.viewed)?.id ?? null);
  useEffect(() => {
    store.set(UNOPENED);
    written = pointer = holding = keyedOn = remembered = null;
    opened = true;
    openHash(window.location.hash, true);
    const onHash = () => openHash(window.location.hash, false);
    window.addEventListener("hashchange", onHash);
    // Taken out, it hears the desk it left and says so when it closes.
    const { solo, desk } = store.get().screen;
    const home = solo === null ? null : hear(solo, () => {});
    if (home && solo !== null) outside.set(solo, { channel: home, win: desks.windowsOf(desk)[0]!, before: desk, after: desk });
    const leave = () => home?.postMessage(HOME);
    window.addEventListener("pagehide", leave);
    return () => {
      window.removeEventListener("pagehide", leave);
      home?.close();
      if (solo !== null) outside.delete(solo);
      window.removeEventListener("hashchange", onHash);
      window.clearTimeout(goneTimer);
      opened = false;
    };
  }, []);
  useEffect(() => {
    signedIn = status === "authed";
    const { screen, viewed } = store.get();
    const dash = dashId === null ? null : viewedDashRead(screen, viewed);
    // Its own address confirming a line gone leaves it.
    const entries = unlisted ? unlisted.split("\n").map((a) => ({ ...entryRead(a), onGone: () => reportLineGone(a) })) : [];
    const reads = signedIn ? [activeRead(), hierarchyRead(), dash, ...entries] : [];
    const offs = reads.flatMap((r) => (r ? [subscribe(() => r as ReadDescriptor<unknown>, () => commit({}))] : []));
    commit({});
    return () => offs.forEach((off) => off());
  }, [status, unlisted, dashId]);
  return null;
}

// A pinned window's own subject: every hook below reads it before the desk's, so a surface inside one is the
// same surface, and two pinned windows of a kind are the comparison.
interface Pinned {
  viewed: ViewedCycle;
  pick: CandidatePick | null;
}
const PinnedScope = createContext<Pinned | null>(null);

const PICK_RE = /\/(r\d+\/[^/]+)$/;

// *address* is a cycle's or a candidate's; its place is what its own entry says, as the viewed one's is.
export function PinnedTo({ address, children }: { address: string; children: ReactNode }) {
  const at = address.replace(PICK_RE, "");
  const entry = shownData(useRead(entryRead(at)));
  const cycle = entry?.entry_kind === "cycle" ? entry : null;
  const root = cycle?.owner ?? null;
  const outer = shownData(useRead(root === null || root === at ? null : entryRead(root)));
  const campaign = cycle?.parent ?? null;
  const rootCampaign = root === at ? campaign : (outer?.parent ?? null);
  const value = useMemo(
    () => ({ viewed: { address: at, campaign, root, rootCampaign }, pick: parsePick(PICK_RE.exec(address)?.[1] ?? "") }),
    [address, at, campaign, root, rootCampaign],
  );
  return <PinnedScope value={value}>{children}</PinnedScope>;
}

// Null while a check-in is viewed: an unstarted campaign has no cycle, so nothing of a run shows.
export function useViewed(): ViewedCycle | null {
  const pinned = useContext(PinnedScope);
  const viewed = store.useStore((s) => s.viewed);
  return pinned ? pinned.viewed : viewed;
}

// The one candidate pick, on the viewed cycle (the hash's `/r{round}/{arm}`); `address` is its hierarchy entry's.
export function usePick(): (CandidatePick & { address: string }) | null {
  const viewed = useViewed();
  const pinned = useContext(PinnedScope);
  const picked = store.useStore((s) => chosenOf(s.screen.subject)?.pick ?? null);
  const chosen = pinned ? pinned.pick : picked;
  return useMemo(
    () => (viewed && chosen ? { ...chosen, address: pickedAddressOf(viewed.address, chosen) } : null),
    [viewed, chosen],
  );
}

export function useCheckin(): { draftId: string | null } | null {
  const pinned = useContext(PinnedScope);
  const checkin = store.useStore((s) => (s.screen.subject !== null && "draftId" in s.screen.subject ? s.screen.subject : null));
  return pinned ? null : checkin;
}

// An offset in the viewed LEAF's ledger (`StepFacts.offset`); null is the head.
export function useAt(): number | null {
  const pinned = useContext(PinnedScope);
  const at = store.useStore((s) => chosenOf(s.screen.subject)?.at ?? null);
  return pinned ? null : at;
}

// The subject is one the operator chose, a campaign's line or a cycle, not the active run followed.
export const useChosen = (): boolean =>
  store.useStore((s) => chosenOf(s.screen.subject) !== null || lineOf(s.screen.subject) !== null);

// The key the following window of *kind* shows, null where none is open: the row a list marks.
export const useKeyOf = (kind: WindowKind): string | null => desks.holds(useDesk(), kind)?.key ?? null;
export const deskNow = (): Desk => store.get().screen.desk;
export const useDesk = (): Desk => store.useStore((s) => s.screen.desk);
export const useSolo = (): boolean => store.useStore((s) => s.screen.solo !== null);
export const useFront = (): { id: string } => store.useStore((s) => s.front);
export function useKeys(): ViewKeys {
  const pinned = useContext(PinnedScope);
  const keys = store.useStore((s) => s.screen.keys);
  return pinned ? NO_KEYS : keys;
}
export const usePins = (): readonly Pin[] => store.useStore((s) => s.screen.pins);
export const useGoneAddress = (): GoneAddress | null => store.useStore((s) => s.goneAddress);

// The round read: the key's, else the pick's own; null follows live.
export function useRound(): number | null {
  const pick = usePick();
  return useKeys().round ?? pick?.round ?? null;
}

export function useMomentAt(cycle: string | null): number | null {
  const at = useAt();
  const viewed = useViewed();
  return cycle !== null && viewed?.address === cycle ? at : null;
}

// The step every pipeline graph lights: the Step window's that follows the desk.
export function useViewedNode(): SelectedNode | null {
  const key = desks.holds(useDesk(), "node")?.key;
  return key ? nodeOfKey(key) : null;
}

// The viewed subject's listing: a check-in's unstarted campaign by its draft id, else the run's
// campaign. Null is no subject listed: `#/new`, or a listing not landed yet.
export function useViewedListing(): ListedCampaign | null {
  const checkin = useCheckin();
  const viewed = useViewed();
  const listed = checkin === null ? viewed?.rootCampaign : checkin.draftId;
  return useRegistry().entries.find((c) => c.address === listed) ?? null;
}
