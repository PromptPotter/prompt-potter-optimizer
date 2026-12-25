import { useEffect, useMemo } from "react";
import {
  decodeCyclePath,
  encodeCyclePath,
  pathLeaf,
  pathOfAddress,
  pathRoot,
  type CyclePath,
} from "@/lib/ids";
import {
  DEFAULT_VIEWS,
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
  withViews,
  type Address,
  type AddressRefusal,
  type CandidatePick,
  type FamilyId,
  type Pin,
  type SelectedNode,
  type View,
  type ViewKeys,
  type ViewedSubject,
} from "@/lib/address";
import { activeRead, dashboardRead, hierarchyRead, subtreeRead } from "@/lib/api/reads";
import { CYCLE_PATH_HOP_SEP, type CycleHop, type HierarchyCampaign, type ListedCampaign, type RunEntry } from "@/lib/api/types";
import { GONE_NOTICE_MS } from "@/lib/cadence";
import { registryOf, useCampaign, useRegistry } from "@/lib/hooks/useRegistry";
import { shownData } from "@/lib/hooks/useRead";
import { readResult, subscribe, type ReadDescriptor, type ReadResult } from "@/lib/read-cache";
import { useAuth } from "./auth";
import { createModuleStore } from "./module-store";
import { setViewState, viewStateOf } from "./view-state";
import { spellsServed } from "./scoring-mask";

type Hop = CyclePath[number];

// The viewed cycle, once: its whole path, that path's encoded `address` (every read's and the
// hierarchy's cycle key), and the ROOT hop (ingest, Files, view memory) beside the LEAF hop (display).
export interface ViewedCycle {
  path: CyclePath;
  address: string;
  root: Hop;
  leaf: Hop;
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
  // The view the last `openView` asked to see: a fresh object per ask, so an open view is scrolled to again.
  reveal: { family: FamilyId } | null;
  goneAddress: GoneAddress | null;
  // The screen joined with the reads it names, one object per address for every reader.
  viewed: ViewedCycle | null;
}

const FOLLOWING: Address = { subject: null, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] };
const UNOPENED: Workspace = { screen: FOLLOWING, held: null, reveal: null, goneAddress: null, viewed: null };

const store = createModuleStore<Workspace>(UNOPENED);

// What the address joins to be a viewed cycle: the listing, the followed run, a nested line's deep read.
interface Join {
  byAddress: ReadonlyMap<string, RunEntry>;
  listingLanded: boolean;
  active: CycleHop | null;
  lineTree: ReadResult<HierarchyCampaign>;
}

type Chosen = Extract<NonNullable<ViewedSubject>, { path: CyclePath }>;

const chosenOf = (subject: ViewedSubject): Chosen | null => (subject !== null && "path" in subject ? subject : null);
const lineOf = (subject: ViewedSubject): string | null => (subject !== null && "campaign" in subject ? subject.campaign : null);
// A nested campaign's line, which no listing holds: its own address's deep read serves it.
const nestedLineOf = (line: string | null): string | null =>
  line !== null && line.includes(CYCLE_PATH_HOP_SEP) ? line : null;
// Its own address confirming it gone leaves the line, as a landed listing without it leaves a top one.
const lineTreeRead = (nested: string | null) =>
  nested ? { ...subtreeRead(nested, null, null), onGone: () => reportLineGone(nested) } : null;

// A campaign's line stands on the leaf it is served now; null while no read holds it.
function lineLeafOf(line: string, join: Join): string | null {
  const entry = nestedLineOf(line) ? shownData(join.lineTree) : join.byAddress.get(line);
  return entry?.entry_kind === "campaign" ? entry.facts.live_cycle : null;
}

function viewedPathOf(held: string | null, subject: ViewedSubject, join: Join): CyclePath | null {
  if (held !== null) return null;
  if (subject === null) return join.active ? [{ campaignId: join.active.campaign_id, cycleId: join.active.cycle_id }] : null;
  const line = lineOf(subject);
  const leaf = line === null ? null : lineLeafOf(line, join);
  return leaf !== null ? pathOfAddress(leaf) : (chosenOf(subject)?.path ?? null);
}

// Consumers key reads and chart `options` on the viewed cycle: an unmoved address keeps *prev*.
function viewedOf(held: string | null, subject: ViewedSubject, join: Join, prev: ViewedCycle | null): ViewedCycle | null {
  const path = viewedPathOf(held, subject, join);
  if (path === null) return null;
  const address = encodeCyclePath(path);
  return prev?.address === address ? prev : { path, address, root: pathRoot(path), leaf: pathLeaf(path) };
}

// The reads are the signed-in identity's: an anon page joins none (I5).
let signedIn = false;
const peek = <T, B>(read: ReadDescriptor<T, B> | null): ReadResult<T> => readResult(signedIn ? read : null);
const activeNow = (): CycleHop | null => shownData(peek(activeRead()))?.hop ?? null;

// The join as the cache holds it now; a line is read off its own owner's tree, the one *screen* names.
function joinOf(screen: Address, active: CycleHop | null): Join {
  const listing = peek(hierarchyRead());
  return {
    byAddress: registryOf(shownData(listing)).byAddress,
    listingLanded: listing.status === "ready",
    active,
    lineTree: peek(lineTreeRead(nestedLineOf(lineOf(screen.subject)))),
  };
}

// The hash is read once the listener mounts: the static-export HTML and first client render must agree.
let opened = false;
// The screen's address as the bar last showed it; null once a hash is read.
let written: string | null = null;
// The followed run the screen was last reconciled with; the first one seen only sets it.
let pointer: string | null = null;
let remembered: string | null = null;
let goneTimer: number | undefined;

function sayGone(goneAddress: GoneAddress): void {
  window.clearTimeout(goneTimer);
  store.set({ goneAddress });
  goneTimer = window.setTimeout(() => store.set({ goneAddress: null }), GONE_NOTICE_MS);
}

// The cycle a chosen path's line runs on now, where the listing serves its root hop's row and a fork
// took the line from it since; null where the path still holds its line, or no row says.
function lineMovedTo(chosen: CyclePath): string | null {
  const row = registryOf(shownData(peek(hierarchyRead()))).byAddress.get(encodeCyclePath([pathRoot(chosen)]));
  return row?.entry_kind === "cycle" && row.facts.line_live !== row.address ? row.facts.line_live : null;
}

// A chosen path moves only onto a fork of its OWN campaign, the cycle its served line runs on where a fork
// took it; a followed run that moves is a new leaf, its keys going with the old one but its campaign's staying.
function followPointer(screen: Address, active: CycleHop | null): Address {
  const next = active ? `${active.campaign_id}::${active.cycle_id}` : null;
  if (active === null || next === pointer) return screen;
  const prev = pointer;
  pointer = next;
  const chosen = chosenOf(screen.subject);
  const root = chosen ? pathRoot(chosen.path) : null;
  const forkOfChosen = root !== null && root.campaignId === active.campaign_id && root.cycleId !== active.cycle_id;
  if (prev === null || (!forkOfChosen && screen.subject !== null)) return screen;
  const sameCampaign = forkOfChosen || prev.startsWith(`${active.campaign_id}::`);
  const line = forkOfChosen && chosen ? lineMovedTo(chosen.path) : null;
  return {
    ...screen,
    subject: line !== null ? { path: pathOfAddress(line) } : forkOfChosen ? null : screen.subject,
    keys: sameCampaign ? campaignKeys(screen.keys) : NO_KEYS,
  };
}

// A line its landed read does not hold is gone.
function goneLine(screen: Address, join: Join): string | null {
  const line = lineOf(screen.subject);
  if (line === null || lineLeafOf(line, join) !== null) return null;
  return (nestedLineOf(line) ? join.lineTree.status : join.listingLanded ? "ready" : "loading") === "ready" ? line : null;
}

// `replaceState`, not `push`: Back leaves the app. A read hash is written back canonical; the
// default view carries no hash at all, never a bare `#/`.
function writeHash(screen: Address): void {
  const want = formatAddress(screen);
  if (want === written) return;
  written = want;
  const bare = want === EMPTY_ADDRESS;
  const now = window.location.hash;
  if (bare ? now === "" || now === EMPTY_ADDRESS : now === want) return;
  window.history.replaceState(null, "", bare ? window.location.pathname + window.location.search : want);
}

// Only a chosen path is remembered: a followed line re-reads its leaf, never the one it stood on.
function remember(viewed: ViewedCycle | null, subject: ViewedSubject): void {
  if (viewed === null) return;
  const chosen = chosenOf(subject);
  const patch = { viewedPath: chosen ? viewed.address : null, viewedPick: chosen?.pick ? formatPick(chosen.pick) : null };
  const said = `${viewed.root.campaignId} ${patch.viewedPath} ${patch.viewedPick}`;
  if (said === remembered) return;
  remembered = said;
  setViewState(viewed.root.campaignId, patch);
}

// The viewed cycle's dashboard as the reconciler reads it: the descriptor its panes share.
const viewedDashRead = (screen: Address, viewed: ViewedCycle | null) =>
  viewed && dashboardRead(viewed.path, chosenOf(screen.subject)?.at ?? null, screen.keys.samples);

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
function commit(patch: Partial<Pick<Workspace, "screen" | "held" | "reveal">>): void {
  const was = store.get();
  const active = activeNow();
  let screen = followPointer(patch.screen ?? was.screen, active);
  const join = joinOf(screen, active);
  const gone = goneLine(screen, join);
  if (gone !== null) screen = { ...screen, subject: null, keys: NO_KEYS };
  const held = patch.held === undefined ? was.held : patch.held;
  const viewed = viewedOf(held, screen.subject, join, was.viewed);
  screen = unservedLens(screen, viewed);
  if (screen !== was.screen || viewed !== was.viewed || Object.keys(patch).length > 0) store.set({ ...patch, screen, viewed });
  if (gone !== null) sayGone({ address: gone, cause: "gone" });
  if (!opened) return;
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
  written = null;
  commit({ held: null, screen: a });
}

function resumed(to: { path: CyclePath } | { campaign: string }, here: ViewedCycle | null): ViewedSubject {
  const { byAddress } = registryOf(shownData(peek(hierarchyRead())));
  const entry = "campaign" in to ? byAddress.get(to.campaign) : undefined;
  const path = "path" in to ? to.path : entry?.entry_kind === "campaign" ? pathOfAddress(entry.facts.live_cycle) : [];
  const hop = path[0];
  // Only a campaign SWITCH resumes: on the viewed campaign it re-drills forever against the record.
  if (path.length !== 1 || !hop || hop.campaignId === here?.root.campaignId) return to;
  const mem = viewStateOf(hop.campaignId);
  const recalled = decodeCyclePath(mem.viewedPath ?? "");
  const root = recalled?.[0];
  if (!recalled || !root || root.campaignId !== hop.campaignId) return to;
  // Inner hops never appear in `/hierarchy`, so the ROOT hop's existence is the check; a path chosen
  // on a cycle its line left since lands on the cycle the line runs on.
  if (!byAddress.has(encodeCyclePath([root]))) return to;
  const line = lineMovedTo(recalled);
  return line !== null ? { path: pathOfAddress(line) } : { path: recalled, pick: parsePick(mem.viewedPick ?? "") };
}

// The list screen closes on a subject switch; a check-in opens on its chat. `resume` is a campaign
// ROOT row's: view memory may deepen the path.
export function navigate(to: ViewedSubject, opts: { resume?: boolean } = {}): void {
  const { screen, viewed: here } = store.get();
  const target =
    to !== null && opts.resume && (("path" in to && !to.pick) || "campaign" in to) ? resumed(to, here) : to;
  commit({
    held: null,
    screen: {
      ...screen,
      subject: target,
      views: target !== null && "draftId" in target ? DEFAULT_VIEWS : withViews(screen.views.filter((v) => v.family !== "campaigns")),
      keys: keysAfter(screen, here?.path ?? null, target),
    },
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

// Opened again it moves to the end, never shows twice; an omitted key keeps the one it had.
export function openView(family: FamilyId, key?: string | null): void {
  const { screen } = store.get();
  const was = screen.views.find((v) => v.family === family);
  const view = { family, key: key === undefined ? (was ? was.key : null) : key };
  commit({ screen: { ...screen, views: [...screen.views.filter((v) => v.family !== family), view] }, reveal: { family } });
}

export function closeView(family: FamilyId): void {
  const { screen } = store.get();
  commit({ screen: { ...screen, views: withViews(screen.views.filter((v) => v.family !== family)) } });
}

// The open views become exactly `families`, in order, each keeping the key it had: one act.
export function arrange(families: readonly FamilyId[]): void {
  const { screen, reveal } = store.get();
  const views = withViews(families.map((family) => ({ family, key: screen.views.find((v) => v.family === family)?.key ?? null })));
  const last = families.at(-1);
  commit({ screen: { ...screen, views }, reveal: last ? { family: last } : reveal });
}

// The pick's one writer: on `path` (the viewed one when omitted), keeping the moment while the
// path stays the viewed one; null unpicks.
export function pickCandidate(next: CandidatePick | null, path?: CyclePath): void {
  const here = store.get().viewed;
  const to = path ?? here?.path;
  if (!to) return;
  const stays = here !== null && encodeCyclePath(to) === here.address;
  navigate({ path: to, pick: next, at: stays ? (chosenOf(store.get().screen.subject)?.at ?? null) : null });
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
  const gone = chosenOf(screen.subject)?.path ?? null;
  if (!gone || encodeCyclePath(gone) !== address) return;
  // Memory would restore the dead address on reload; a reaped `.inner/` leaf's root campaign is still alive.
  setViewState(pathRoot(gone).campaignId, { viewedPath: null, viewedPick: null });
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
  const nested = store.useStore((s) => nestedLineOf(lineOf(s.screen.subject)));
  // Keyed on the read's id, so the subscription moves only when the viewed dashboard does.
  const dashId = store.useStore((s) => viewedDashRead(s.screen, s.viewed)?.id ?? null);
  useEffect(() => {
    store.set(UNOPENED);
    written = pointer = remembered = null;
    opened = true;
    openHash(window.location.hash, true);
    const onHash = () => openHash(window.location.hash, false);
    window.addEventListener("hashchange", onHash);
    return () => {
      window.removeEventListener("hashchange", onHash);
      window.clearTimeout(goneTimer);
      opened = false;
    };
  }, []);
  useEffect(() => {
    signedIn = status === "authed";
    const { screen, viewed } = store.get();
    const dash = dashId === null ? null : viewedDashRead(screen, viewed);
    const reads = signedIn ? [activeRead(), hierarchyRead(), lineTreeRead(nested), dash] : [];
    const offs = reads.flatMap((r) => (r ? [subscribe(() => r as ReadDescriptor<unknown>, () => commit({}))] : []));
    commit({});
    return () => offs.forEach((off) => off());
  }, [status, nested, dashId]);
  return null;
}

// Null while a check-in is viewed: an unstarted campaign has no cycle, so nothing of a run shows.
export const useViewed = (): ViewedCycle | null => store.useStore((s) => s.viewed);

// The one candidate pick, on the viewed path (the hash's `/r{round}/{arm}`); `address` is its hierarchy entry's.
export function usePick(): (CandidatePick & { address: string }) | null {
  const viewed = useViewed();
  const chosen = store.useStore((s) => chosenOf(s.screen.subject)?.pick ?? null);
  return useMemo(
    () => (viewed && chosen ? { ...chosen, address: pickedAddressOf(viewed.address, chosen) } : null),
    [viewed, chosen],
  );
}

export const useCheckin = (): { draftId: string | null } | null =>
  store.useStore((s) => (s.screen.subject !== null && "draftId" in s.screen.subject ? s.screen.subject : null));

// An offset in the viewed LEAF's ledger (`StepFacts.offset`); null is the head.
export const useAt = (): number | null => store.useStore((s) => chosenOf(s.screen.subject)?.at ?? null);

// The subject is one the operator chose, a campaign's line or a cycle, not the active run followed.
export const useChosen = (): boolean =>
  store.useStore((s) => chosenOf(s.screen.subject) !== null || lineOf(s.screen.subject) !== null);

export const useViews = (): readonly View[] => store.useStore((s) => s.screen.views);
export const useKeys = (): ViewKeys => store.useStore((s) => s.screen.keys);
export const usePins = (): readonly Pin[] => store.useStore((s) => s.screen.pins);
export const useReveal = (): { family: FamilyId } | null => store.useStore((s) => s.reveal);
export const useGoneAddress = (): GoneAddress | null => store.useStore((s) => s.goneAddress);

// The round read: the key's, else the pick's own; null follows live.
export const useRound = (): number | null =>
  store.useStore((s) => s.screen.keys.round ?? chosenOf(s.screen.subject)?.pick?.round ?? null);

export function useMomentAt(path: CyclePath | null): number | null {
  const at = useAt();
  const viewed = useViewed();
  if (at === null || path === null || viewed === null) return null;
  return encodeCyclePath(path) === viewed.address ? at : null;
}

// What every pipeline graph lights and the one `NodeDetail` shows: the open `node` view's.
export function useViewedNode(): SelectedNode | null {
  const view = useViews().find((v) => v.family === "node");
  return view?.key ? nodeOfKey(view.key) : null;
}

// The viewed subject's listing: a check-in's unstarted campaign by its draft id, else the run's
// campaign. Null is no subject listed: `#/new`, or a listing not landed yet.
export function useViewedListing(): ListedCampaign | null {
  const checkin = useCheckin();
  const viewed = useViewed();
  const { unstarted } = useRegistry();
  const campaign = useCampaign(checkin === null ? (viewed?.root.campaignId ?? null) : null);
  if (checkin === null) return campaign;
  return unstarted.find((c) => c.address === checkin.draftId) ?? null;
}
