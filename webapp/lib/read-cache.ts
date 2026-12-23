import {
  API,
  door,
  failureKind,
  failurePasses,
  type Conditional,
  type FailureKind,
  type FeedVersions,
} from "@/lib/api/client";
import { operatorMessage } from "@/lib/api/errors";
import { READ_ROUTES, type FeedVersion, type StampedFeedFrame } from "@/lib/api/types";
import { RECONNECT_POLL_MS } from "@/lib/cadence";
import { reportIncident } from "@/lib/diagnostics";
import { openLiveStream } from "@/lib/live-stream";

export const READ_CACHE_MAX_KEYS = 64;
export const GONE_CONFIRM_LIMIT = 3;

export type ReadLoad<T> = (signal: AbortSignal, validator: string | null) => Promise<Conditional<T>>;

export interface ReadFailure {
  kind: FailureKind;
  message: string;
}

export type ReadResult<T> =
  | { status: "idle" }
  | { status: "loading"; kept: T | null }
  | { status: "ready"; data: T }
  | { status: "failed"; failure: ReadFailure; kept: T | null };

// The one ready result: a cached body's, or a body another transport of the same answer holds.
export function heldRead<T>(data: T): ReadResult<T> {
  return { status: "ready", data };
}

// A read names everything that varies per read; the cache runs each once per id.
export interface ReadDescriptor<T, B = T> {
  id: string;
  // Which read it is, as an incident names it.
  kind: string;
  load: ReadLoad<B>;
  // Idle until the session is confirmed; a 401 re-probes it.
  auth?: boolean;
  // A 404 is this read's ordinary empty answer: it lands as a null body, answered like any other —
  // no incident, no gone verdict.
  expects?: null extends B ? "gone" : never;
  // Whether the pane follows what an answer stood on, or is done with it (a filed round, a read-once pane).
  final?: (body: B) => boolean;
  // While this stays the same, a re-keyed read shows the last body the key landed as `kept`.
  keep?: string;
  // A body that is not the answer yet (a warming dashboard): the read stays `loading` on it.
  accept?: (body: B) => body is B & T;
  // After `GONE_CONFIRM_LIMIT` straight 404s: the retry stops and this runs once per id, a reader's that declares it.
  onGone?: () => void;
}

// The cache stores bodies untyped; each descriptor types its own id's.
type AnyRead = ReadDescriptor<unknown>;

export interface Answer<B> {
  data: B;
  // The feed versions it stood on; null where none are known.
  stood: FeedVersions | null;
}

interface Flight {
  promise: Promise<Answer<unknown>>;
  abort: AbortController;
  // External `readThrough` callers; a subscriber-driven flight has none.
  waiters: number;
}

interface Sub {
  read: () => AnyRead;
  notify: () => void;
}

interface Slot {
  id: string;
  // Who asks when no one subscribes: the last `readThrough`.
  asker: AnyRead;
  subs: Set<Sub>;
  entry: { data: unknown; validator: string | null } | null;
  failure: ReadFailure | null;
  misses: number;
  stopped: boolean;
  flight: Flight | null;
  result: ReadResult<unknown>;
  // Its last answer's (`Answer.stood`); null too before it ever answered.
  stood: FeedVersions | null;
  // Each frame that came while it flew: its landing re-asks where it stood behind one.
  owed: Map<string, FeedVersion>;
}

const IDLE: ReadResult<never> = { status: "idle" };

// A subject's version only moves forward within its serving process; another is a restart, never older.
function ahead(version: FeedVersion, held: FeedVersion): boolean {
  return version.process !== held.process || version.n > held.n;
}

function finished(slot: Slot): boolean {
  return slot.entry !== null && descriptorOf(slot).final?.(slot.entry.data) === true;
}

// The one rule of what a move re-asks: an answer that stood on nothing known is behind every move, one that
// said its versions only behind a subject it named, and a final one behind none.
function behind(slot: Slot, produced: Iterable<[string, FeedVersion]>): boolean {
  if (finished(slot)) return false;
  return [...produced].some(([subject, version]) => {
    if (slot.stood === null) return true;
    const held = slot.stood[subject];
    return held !== undefined && ahead(version, held);
  });
}

// What an answer composed of *parts* stood on: each subject at the oldest version a part named it at, and
// nothing known where one part's is not, or two were served by different processes.
export function stoodOnAll(parts: readonly (FeedVersions | null)[]): FeedVersions | null {
  const oldest: Record<string, FeedVersion> = {};
  for (const part of parts) {
    if (part === null) return null;
    for (const [subject, version] of Object.entries(part)) {
      const held = oldest[subject];
      if (held && held.process !== version.process) return null;
      if (!held || version.n < held.n) oldest[subject] = version;
    }
  }
  return oldest;
}

// Insertion order is recency.
const slots = new Map<string, Slot>();
const keeps = new Map<string, unknown>();

function descriptorOf(slot: Slot): AnyRead {
  let newest: Sub | undefined;
  for (const sub of slot.subs) newest = sub;
  return newest ? newest.read() : slot.asker;
}

function accepted(read: AnyRead, slot: Slot): { data: unknown } | null {
  const entry = slot.entry;
  if (entry === null) return null;
  return read.accept && !read.accept(entry.data) ? null : entry;
}

function resultOf(slot: Slot): ReadResult<unknown> {
  const read = descriptorOf(slot);
  const own = accepted(read, slot);
  const kept = own?.data ?? (read.keep !== undefined ? (keeps.get(read.keep) ?? null) : null);
  if (slot.failure) return { status: "failed", failure: slot.failure, kept };
  if (own) return heldRead(own.data);
  return { status: "loading", kept };
}

function changed(slot: Slot): void {
  slot.result = resultOf(slot);
  for (const sub of slot.subs) sub.notify();
  syncRetry();
}

// *spare* is the slot being handed out: idle only until its caller subscribes or flies it.
function evict(spare?: Slot): void {
  for (const map of [slots, keeps] as Map<string, unknown>[]) {
    for (const [id, held] of map) {
      if (map.size <= READ_CACHE_MAX_KEYS) break;
      const slot = held as Slot;
      if (map === slots && (slot === spare || slot.subs.size > 0 || slot.flight)) continue;
      map.delete(id);
    }
  }
}

function slotFor(read: AnyRead): Slot {
  let slot = slots.get(read.id);
  if (slot) {
    slots.delete(read.id);
    slots.set(read.id, slot);
    return slot;
  }
  slot = {
    id: read.id,
    asker: read,
    subs: new Set(),
    entry: null,
    failure: null,
    misses: 0,
    stopped: false,
    flight: null,
    result: IDLE,
    stood: null,
    owed: new Map(),
  };
  slot.result = resultOf(slot);
  slots.set(read.id, slot);
  evict(slot);
  return slot;
}

function remember(read: AnyRead, data: unknown): void {
  if (read.keep === undefined) return;
  keeps.delete(read.keep);
  keeps.set(read.keep, data);
  evict();
  // A sibling id still loading under this key now keeps this body, mounted or not: a loading slot
  // subscribed later shows the key's newest body, never the one it was made under.
  for (const slot of slots.values()) {
    if (slot.entry !== null) continue;
    if (descriptorOf(slot).keep === read.keep) changed(slot);
  }
}

function land(slot: Slot, data: unknown, validator: string | null): void {
  const read = descriptorOf(slot);
  const same = slot.entry?.data === data && slot.failure === null;
  slot.entry = { data, validator };
  slot.failure = null;
  slot.misses = 0;
  if (same) return;
  changed(slot);
  if (accepted(read, slot)) remember(read, data);
}

function fail(slot: Slot, e: unknown): void {
  const read = descriptorOf(slot);
  const kind = failureKind(e);
  // A POST read's id goes on with its body, which may hold prompt text.
  reportIncident(e, { surface: read.kind, address: slot.id.split("\x1f", 1)[0] ?? null });
  if (kind === "gone") {
    // A body for an address that no longer exists must not paint the next mount.
    slot.entry = null;
    slot.misses += 1;
    if (slot.misses === GONE_CONFIRM_LIMIT) {
      slot.stopped = true;
      // Once per id, by a reader that owns the verdict, whichever descriptor is newest.
      const readers = slot.subs.size > 0 ? [...slot.subs].map((sub) => sub.read()) : [read];
      readers.find((reader) => reader.onGone)?.onGone?.();
    }
  } else {
    slot.misses = 0;
  }
  slot.failure = { kind, message: operatorMessage(e, kind) };
  changed(slot);
}

async function fly(slot: Slot, read: AnyRead, flight: Flight): Promise<Answer<unknown>> {
  const mine = () => slot.flight === flight && slots.get(slot.id) === slot;
  try {
    const signal = flight.abort.signal;
    let res = await read.load(signal, slot.entry?.validator ?? null);
    let stood = res.stood ?? null;
    if (mine()) slot.stood = stood;
    if (res.kind === "not_modified") {
      const held = slot.entry;
      if (held) {
        if (mine()) land(slot, held.data, held.validator);
        return { data: held.data, stood };
      }
      // The body was dropped or cleared mid-flight, so the 304 describes nothing held.
      res = await read.load(signal, null);
      if (res.kind === "not_modified") throw new Error(`304 to an unconditional read: ${slot.id}`);
      stood = res.stood ?? null;
      if (mine()) slot.stood = stood;
    }
    if (mine()) land(slot, res.data, res.validator);
    return { data: res.data, stood };
  } catch (e) {
    if (flight.abort.signal.aborted) throw e;
    // The read's ordinary empty answer: a null body, to its waiters as to its subscribers.
    if (failureKind(e) === read.expects) {
      if (mine()) land(slot, null, null);
      return { data: null, stood: null };
    }
    if (mine()) fail(slot, e);
    throw e;
  } finally {
    if (slot.flight === flight) {
      slot.flight = null;
      const owed = [...slot.owed];
      slot.owed.clear();
      if (slot.subs.size > 0 && behind(slot, owed)) ask(slot, true);
    }
    settleReached();
  }
}

function start(slot: Slot, read: AnyRead): Flight {
  const flight: Flight = {
    promise: Promise.resolve({ data: null, stood: null }),
    abort: new AbortController(),
    waiters: 0,
  };
  // Asked after every frame owed so far: its answer stands on them.
  slot.owed.clear();
  slot.flight = flight;
  flight.promise = fly(slot, read, flight);
  // Subscribers read the slot, not the promise.
  flight.promise.catch(() => {});
  return flight;
}

// The flight in the air was asked before a change: it still lands for its own waiters, stores
// nothing, and is aborted only when none of them is left.
function supersede(slot: Slot): void {
  const old = slot.flight;
  if (!old) return;
  slot.flight = null;
  if (old.waiters === 0) old.abort.abort();
}

function ask(slot: Slot, fresh: boolean): void {
  if (fresh) supersede(slot);
  if (!slot.flight) start(slot, descriptorOf(slot));
}

// `signal` is the CALLER's: it leaves the flight, and only the last waiter leaving aborts it.
export function answerThrough<T, B>(read: ReadDescriptor<T, B>, signal: AbortSignal): Promise<Answer<B>> {
  const slot = slotFor(read as unknown as AnyRead);
  slot.asker = read as unknown as AnyRead;
  const flight = slot.flight ?? start(slot, slot.asker);
  flight.waiters += 1;
  const leave = (): void => {
    flight.waiters -= 1;
    if (flight.waiters > 0 || (slot.flight === flight && slot.subs.size > 0)) return;
    if (slot.flight === flight) slot.flight = null;
    flight.abort.abort();
  };
  signal.addEventListener("abort", leave, { once: true });
  return flight.promise.finally(() => signal.removeEventListener("abort", leave)) as Promise<Answer<B>>;
}

export async function readThrough<T, B>(read: ReadDescriptor<T, B>, signal: AbortSignal): Promise<B> {
  return (await answerThrough(read, signal)).data;
}

export function readResult<T, B>(read: ReadDescriptor<T, B> | null): ReadResult<T> {
  if (read === null) return IDLE;
  return slotFor(read as unknown as AnyRead).result as ReadResult<T>;
}

// The address's body is forgotten: whoever reads it next asks, a subscriber at once.
export function dropCachedRead(id: string): void {
  const slot = slots.get(id);
  if (!slot) return;
  if (slot.subs.size === 0) {
    supersede(slot);
    slots.delete(id);
    return;
  }
  slot.entry = null;
  changed(slot);
  ask(slot, true);
}

// The account's feed is the signed-in identity's alone: an anon page opens none (I5).
function followFeed(signedIn: boolean): void {
  closeFeedStream?.();
  closeFeedStream =
    signedIn && door.streams()
      ? openLiveStream<StampedFeedFrame>(() => `${API}${READ_ROUTES.feed}`, { surface: "feed" }, { frame: moved })
      : null;
}

// Whose the cached bodies are: `undefined` until the session's probe names it.
let identity: string | null | undefined;

// Every body, kept body, verdict, flight and feed version belongs to the last identity but *said*'s
// (the answer naming the new one). A mounted read is re-asked under the new one; signed out, an auth
// read is left to `useRead`'s gate. The cache forgets whose it was: the next adoption is a first one.
export function clearReadCache(signedIn: boolean, said?: string): void {
  identity = undefined;
  keeps.clear();
  followFeed(signedIn);
  for (const slot of [...slots.values()]) {
    if (slot.id === said) continue;
    supersede(slot);
    if (slot.subs.size === 0) {
      slots.delete(slot.id);
      continue;
    }
    slot.entry = null;
    slot.stood = null;
    slot.failure = null;
    slot.misses = 0;
    slot.stopped = false;
    changed(slot);
    if (signedIn || !descriptorOf(slot).auth) ask(slot, false);
  }
  settleReached();
}

// The probe *said* names the session's identity. The first adoption keeps every body: each was read
// under the session it names, and an auth read waited in `useRead`'s gate. A flip forgets the last's.
export function adoptIdentity(next: string | null, said: string): void {
  if (next === identity) return;
  if (identity === undefined) followFeed(next !== null);
  else clearReadCache(next !== null, said);
  identity = next;
}

function mounted(): Slot[] {
  return [...slots.values()].filter((slot) => slot.subs.size > 0 && !slot.stopped);
}

// A failure that passes (`failurePasses`), and a 404 until `GONE_CONFIRM_LIMIT` confirms it, is
// re-asked on the reconnect beat; a refusal the server would repeat rests until a move it is behind.
function retrying(slot: Slot): boolean {
  const failed = slot.failure?.kind ?? null;
  return failed !== null && (failed === "gone" || failurePasses(failed));
}

let retry: ReturnType<typeof setInterval> | null = null;

function syncRetry(): void {
  const wanted = mounted().some(retrying);
  if (wanted && retry === null) {
    retry = setInterval(() => {
      for (const slot of mounted()) if (retrying(slot)) ask(slot, false);
    }, RECONNECT_POLL_MS);
  }
  if (!wanted && retry !== null) {
    clearInterval(retry);
    retry = null;
  }
}

// Where no stream says what moved, the page asks (`api/host-door.ts`): every mounted read whose answer stands on
// something that moves, joining a flight in the air. A failed one is the retry's, or rests until the reader's *pressed*.
export function askMounted(pressed: boolean): void {
  for (const slot of mounted()) {
    const stands = slot.stood === null || Object.keys(slot.stood).length > 0;
    if (slot.failure ? pressed : stands && !finished(slot)) ask(slot, false);
  }
}

// A mounted read asked again now, whatever its subject, and followed again if it was retired.
export function reaskRead(id: string): void {
  const slot = slots.get(id);
  if (!slot || slot.subs.size === 0) return;
  slot.stopped = false;
  ask(slot, true);
}

// A read whose address an act consumes (Start mints its draft): it keeps its body and asks nothing
// more, so no move, ack or beat meets the address gone (I7). `reaskRead` follows it again.
export function retireRead(id: string): void {
  const slot = slots.get(id);
  if (!slot) return;
  slot.stopped = true;
  supersede(slot);
  syncRetry();
  settleReached();
}

// The server says what moved (`GET /feed`): each subject at its version, then each move. A frame is
// a hint, never the body: it re-asks every mounted read whose answer is `behind` it, and what the
// read answers is what the cache keeps. Compared with the version each answer stood on, never the
// frame before: an answer read before the feed's first frame misses no move between them.
let closeFeedStream: (() => void) | null = null;

function moved({ subject, version }: Pick<StampedFeedFrame, "subject" | "version">): void {
  for (const slot of mounted()) {
    // What the answer in the air stands on is known once it lands, so it owes every move until then.
    if (slot.flight) slot.owed.set(subject, version);
    else if (behind(slot, [[subject, version]])) ask(slot, true);
  }
}

function owes(slot: Slot, produced: FeedVersions): boolean {
  return slot.flight !== null && behind(slot, Object.entries(produced));
}

const reaching = new Set<() => boolean>();

function settleReached(): void {
  for (const done of [...reaching]) if (done()) reaching.delete(done);
}

// What a command's write produced (its ack's `FEED_VERSIONS_HEADER`), told as the feed tells a
// move: every mounted read behind it is re-asked, and this resolves once none still flies behind it.
export function reached(produced: FeedVersions): Promise<void> {
  for (const [subject, version] of Object.entries(produced)) moved({ subject, version });
  return new Promise((resolve) => {
    const done = (): boolean => {
      if (mounted().some((slot) => owes(slot, produced))) return false;
      resolve();
      return true;
    };
    if (!done()) reaching.add(done);
  });
}

// `read` is the subscriber's newest descriptor: its `final` counts, its effects run. The first
// subscriber of an id asks; the others share its flight and body.
export function subscribe(read: () => AnyRead, notify: () => void): () => void {
  const slot = slotFor(read());
  const sub: Sub = { read, notify };
  const first = slot.subs.size === 0;
  slot.subs.add(sub);
  if (first) {
    slot.stopped = false;
    slot.misses = 0;
    ask(slot, false);
  }
  syncRetry();
  return () => {
    slot.subs.delete(sub);
    if (slot.subs.size === 0) supersede(slot);
    syncRetry();
    evict();
    settleReached();
  };
}
