import { useEffect } from "react";
import {
  CHAT,
  EMPTY_ADDRESS,
  FIRST_CHARTS,
  formatAddress,
  parseAddress,
  parseChart,
  sameCharts,
  samePin,
  samePlace,
  withoutStep,
  type Address,
  type AddressRefusal,
  type Chart,
  type Page,
  type PageId,
  type Pin,
  type ViewedSubject,
} from "@/lib/address";
import { boxId, type Thing } from "@/lib/boxes";
import { entryRead } from "@/lib/api/campaign-reads";
import { read } from "@/lib/api/reads";
import type { Arrangement, ListedCampaign } from "@/lib/api/types";
import { GONE_NOTICE_MS } from "@/lib/cadence";
import { LISTING, registryOf, useRegistry } from "@/lib/hooks/useRegistry";
import { shownData } from "@/lib/hooks/useRead";
import { heldRead, readResult, subscribe, type ReadDescriptor, type ReadResult } from "@/lib/read-cache";
import { useAuth } from "./auth";
import { createModuleStore } from "./module-store";
import { chose, cycleOf, follows, lineMovedTo, lineOf, movedTo, NOTHING_VIEWED, unmasked, type ViewedCycle, type Viewing, type World } from "./screen";
import { forgetViewed, setViewState, viewStateOf } from "./view-state";

// An address the workspace just left or would not open, said for `GONE_NOTICE_MS`: a chosen
// cycle whose campaign is gone, or a hash naming no address this version reads, which stays in
// the bar until the screen moves.
export interface GoneAddress {
  address: string;
  cause: "gone" | AddressRefusal;
}

interface Workspace extends Viewing {
  // The hash is read once the listener mounts: the static-export HTML and first client render must agree.
  opened: boolean;
  // The reads are the signed-in identity's: an anon page joins none (I5).
  signedIn: boolean;
  // The screen's address as the bar last showed it; null once a hash is read.
  written: string | null;
  // The boxes the reader's account keeps, and the charts among them: what an address that says none opens with.
  own: { kept: Arrangement | null; charts: readonly Chart[] };
  goneAddress: GoneAddress | null;
}

const UNOPENED: Workspace = {
  ...NOTHING_VIEWED,
  opened: false,
  signedIn: false,
  written: null,
  own: { kept: null, charts: FIRST_CHARTS },
  goneAddress: null,
};

const store = createModuleStore<Workspace>(UNOPENED);

const peek = <T, B>(read: ReadDescriptor<T, B>): ReadResult<T> => readResult(store.get().signedIn ? read : null);

function world(): World {
  const listing = peek(LISTING);
  const { byAddress } = registryOf(shownData(listing));
  return {
    active: shownData(peek(read("active-session")))?.address ?? null,
    listed: listing.status === "idle" || listing.status === "loading" ? null : byAddress,
    entry: (address) => {
      const own = byAddress.get(address);
      return own ? heldRead(own) : peek(entryRead(address));
    },
  };
}

const here = (): string | null => store.get().viewed?.address ?? null;

let goneTimer: number | undefined;
function sayGone(goneAddress: GoneAddress): void {
  window.clearTimeout(goneTimer);
  store.set({ goneAddress });
  goneTimer = window.setTimeout(() => store.set({ goneAddress: null }), GONE_NOTICE_MS);
}

// What an entry of the history this page wrote is: a place gone to, or one that a press on a thing opened. Any other entry
// is a whole address.
type Step = "place" | "pressed";
const stepNow = (): Step | null => (["place", "pressed"] as const).find((step) => step === window.history.state) ?? null;

// The page's whole URL is written: in a host's `about:srcdoc` frame a relative one resolves on the host's address.
export function showHash(hash: string, step: Step | null = null): void {
  const url = new URL(window.location.href);
  url.hash = hash;
  // A frame's Back is its host's.
  if (step !== null && window.parent === window) window.history.pushState(step, "", url);
  else window.history.replaceState(stepNow() ?? "place", "", url);
}

// The reader's boxes as their account keeps them; null opens as everybody's do.
export const keptArrangement = (): Arrangement | null => shownData(peek(read("user-settings")))?.arrangement ?? null;

const chartsOf = ({ screen, own }: Workspace): readonly Chart[] => screen.charts ?? own.charts;
export const chartsNow = (): readonly Chart[] => chartsOf(store.get());

// A read hash is written back canonical: with its charts, unless they are the ones it opens with whoever reads it.
function spelled(all: Workspace): string {
  const charts = chartsOf(all);
  const bare = [charts, all.own.charts].every((own) => sameCharts(own, FIRST_CHARTS));
  return formatAddress({ ...all.screen, charts: bare ? null : charts });
}

// Only a chosen cycle is remembered: a followed line re-reads its leaf, never the one it stood on.
function remember({ viewed, screen: { subject, chosen } }: Viewing): void {
  if (viewed === null || viewed.rootCampaign === null) return;
  const held = cycleOf(subject) !== null;
  setViewState(viewed.rootCampaign, {
    viewedCycle: held ? viewed.address : null,
    viewedCandidate: held ? armIn(chosen) : null,
    viewedRoot: held ? viewed.root : null,
  });
}

// The one writer: what follows the screen it commits, then the bar and view memory. *went* is a person's own move, which
// Back returns from where it left a place.
function commit(patch: Partial<Workspace> = {}, went: Step | null = null): void {
  const was = store.get();
  const { next, refused } = follows({ ...was, ...patch }, world());
  const kept = keptArrangement();
  if (kept !== was.own.kept) next.own = { kept, charts: kept === null ? FIRST_CHARTS : kept.charts.flatMap((text) => parseChart(text) ?? []) };
  const { written } = next;
  if (next.opened && next.held === null) next.written = spelled(next);
  if ((Object.keys(next) as (keyof Workspace)[]).some((k) => next[k] !== was[k])) store.set(next);
  if (refused !== null) sayGone({ address: refused, cause: "malformed" });
  if (next.written !== null && next.written !== written) {
    // The default page carries no hash at all, never a bare `#/`.
    showHash(next.written === EMPTY_ADDRESS ? "" : next.written, samePlace(next.written, written) ? null : went);
  }
  if (next.opened && (next.viewed !== was.viewed || next.screen !== was.screen)) remember(next);
}

// A refused hash leaves the screen where it is and says why, naming the hash; on load there is
// no screen to leave, so it is held empty.
function openHash(onLoad: boolean): void {
  const { hash } = window.location;
  const to = parseAddress(hash);
  if ("refused" in to) {
    sayGone({ address: hash, cause: to.refused });
    if (onLoad) commit({ held: hash });
  } else if (!onLoad && stepNow() !== null) {
    // Back or forth: the place it names, under what is set now.
    commit({ held: null, written: null, screen: { ...movedTo(store.get().screen, here(), to.subject, world()), page: to.page, chosen: to.chosen } });
  } else commit({ held: null, written: null, keyedOn: null, screen: to });
}

// Where a campaign's row opens: the run and the candidate last read under it.
function resumed(to: { cycle: string } | { campaign: string }, now: World): { subject: ViewedSubject; chosen: Thing | null } {
  const asked = { subject: to, chosen: null };
  const entry = now.listed?.get("campaign" in to ? to.campaign : to.cycle);
  const campaign = entry?.entry_kind === "campaign" ? entry.address : (entry?.parent ?? null);
  // Only a campaign SWITCH resumes: on the viewed campaign it re-drills forever against the record.
  if (campaign === null || campaign === store.get().viewed?.rootCampaign) return asked;
  const { viewedCycle, viewedCandidate, viewedRoot } = viewStateOf(campaign);
  // An inner cycle is on no listing, so the top-level one's existence is the check; a cycle chosen
  // on one its line left since lands on the cycle the line runs on.
  if (viewedCycle === null || viewedRoot === null || !now.listed?.has(viewedRoot)) return asked;
  const line = lineMovedTo(viewedRoot, now);
  return line !== null
    ? { subject: { cycle: line }, chosen: null }
    : { subject: { cycle: viewedCycle }, chosen: viewedCandidate === null ? null : { kind: "candidate", of: viewedCandidate } };
}

// The chat and the campaign's page have the panel: what is chosen from any other opens on the campaign's.
const withPanel =(page: Page): Page => (page.id === "chat" || page.id === "campaign" ? page : { id: "campaign", tab: null });

// The list screen closes on a subject switch; a check-in opens on its chat. `resume` is a campaign ROOT row's: view
// memory may open a cycle under it. `instead`: what was viewed stands no more, or became *to*, so Back skips it.
export function navigate(to: ViewedSubject, { resume = false, instead = false, chosen = null as Thing | null } = {}): void {
  const { screen } = store.get();
  const now = world();
  const target = to !== null && !("draftId" in to) && resume ? resumed(to, now) : { subject: to, chosen };
  const page = (to !== null && "draftId" in to) || screen.page.id === "campaigns" ? CHAT : screen.page;
  const moved = movedTo(screen, here(), target.subject, now);
  commit({ held: null, screen: target.chosen ? { ...moved, page: withPanel(page), chosen: target.chosen } : { ...moved, page } }, instead ? null : "place");
}

const show = (patch: Partial<Address>, step: Step | null = "place"): void => commit({ screen: { ...store.get().screen, ...patch } }, step);

export const openPage = (id: PageId, tab: string | null = null): void => show({ page: { id, tab } });
export const setCharts = (charts: readonly Chart[]): void => show({ charts });

// THE writer of the one thing chosen, null for nothing: every press on something to read ends here. It stands in the place
// of the thing read now, so one step lets go, however many were read.
export function choose(thing: Thing | null): void {
  const { screen } = store.get();
  show({ ...chose(screen, here(), thing), page: withPanel(screen.page) }, screen.chosen === null ? "pressed" : null);
}

// To another thing of the same kind where one is read: in the panel it is the one chosen, in a box of its own that box's.
export type Turn = (of: string) => void;

// ✕ and Esc: the step back of the press that opened it; what a link or another page brought along is let go where it stands.
export function letGo(): void {
  if (stepNow() === "pressed") window.history.back();
  else choose(null);
}

// A press: the thing held is let go, any other is chosen. A round is held at whichever step of it is read.
export function press(thing: Thing): void {
  const held = store.get().screen.chosen;
  if (held !== null && boxId({ ...held, of: withoutStep(held.of) }) === boxId(thing)) letGo();
  else choose(thing);
}

// The roster's one writer: a pin held is let go, any other joins the end.
export function pin(next: Pin): void {
  const { pins } = store.get().screen;
  const others = pins.filter((p) => !samePin(p, next));
  show({ pins: others.length < pins.length ? others : [...others, next] });
}

// The caller has already confirmed the verdict (`read-cache.ts::GONE_CONFIRM_LIMIT`).
export function reportAddressGone(address: string): void {
  const { screen } = store.get();
  if ((lineOf(screen.subject) ?? cycleOf(screen.subject)) !== address) return;
  // A reaped `.inner/` leaf's top-level campaign is still alive.
  forgetViewed(address);
  commit({ screen: unmasked({ ...screen, subject: null }) });
  sayGone({ address, cause: "gone" });
}

// The one mount: it reads the hash, follows the bar, and reconciles the screen the moment the
// followed run or a line's read moves, in the same tick the readers learn of it.
export function WorkspaceListener(): null {
  const { status } = useAuth();
  const unlisted = store.useStore((s) => s.unlisted);
  useEffect(() => {
    store.set({ ...UNOPENED, opened: true });
    openHash(true);
    const onHash = () => openHash(false);
    window.addEventListener("hashchange", onHash);
    return () => {
      window.removeEventListener("hashchange", onHash);
      window.clearTimeout(goneTimer);
      store.set({ opened: false });
    };
  }, []);
  useEffect(() => {
    const signedIn = status === "authed";
    store.set({ signedIn });
    // Its own address confirming a line gone leaves it.
    const entries = unlisted ? unlisted.split("\n").map((a) => ({ ...entryRead(a), onGone: () => reportAddressGone(a) })) : [];
    const reads = signedIn ? [read("active-session"), LISTING, read("user-settings"), ...entries] : [];
    const offs = reads.map((r) => subscribe(() => r as ReadDescriptor<unknown>, () => commit()));
    commit();
    return () => offs.forEach((off) => off());
  }, [status, unlisted]);
  return null;
}

// Null while a check-in is viewed: an unstarted campaign has no cycle, so nothing of a run shows.
export const useViewed = (): ViewedCycle | null => store.useStore((s) => s.viewed);
export const NONE_VIEWED = "No run is viewed yet.";

const armIn = (chosen: Thing | null): string | null => (chosen?.kind === "candidate" && chosen.of ? chosen.of : null);

// The one thing chosen, and the same where it is a candidate: its hierarchy address.
export const useChosen = (): Thing | null => store.useStore((s) => s.screen.chosen);
export const usePick = (): string | null => store.useStore((s) => armIn(s.screen.chosen));

export const useCheckin = (): { draftId: string | null } | null =>
  store.useStore((s) => (s.screen.subject !== null && "draftId" in s.screen.subject ? s.screen.subject : null));

// The run is one a person went to, a campaign's line or a cycle, not the active one followed.
export const useHoldsRun = (): boolean => store.useStore((s) => (cycleOf(s.screen.subject) ?? lineOf(s.screen.subject)) !== null);

export const usePage = (): Page => store.useStore((s) => s.screen.page);
export const useCharts = (): readonly Chart[] => store.useStore(chartsOf);
export const usePins = (): readonly Pin[] => store.useStore((s) => s.screen.pins);
export const useGoneAddress = (): GoneAddress | null => store.useStore((s) => s.goneAddress);

// The viewed subject's listing: a check-in's unstarted campaign by its draft id, else the run's
// campaign. Null is no subject listed: `#/new`, or a listing not landed yet.
export function useViewedListing(): ListedCampaign | null {
  const checkin = useCheckin();
  const viewed = useViewed();
  const listed = checkin === null ? viewed?.rootCampaign : checkin.draftId;
  return useRegistry().entries.find((c) => c.address === listed) ?? null;
}
