// What is on the screen: one conversation and the boxes opened in it. The hash holds all of it,
// `#/<subject>/<box>/<box>…;name=value`, and every box opened is one step of the browser's history, so
// Back returns to where the press was, at its scroll.

import { useSyncExternalStore } from "react";
import { createModuleStore } from "./state/module-store";
import { STORAGE_KEYS } from "./storage-keys";

export const BOX_KINDS = [
  "setup", "run", "answer", "candidate", "family", "nodes", "node", "rows", "row", "cell", "steer", "check",
  "money", "speed", "compare", "history", "take", "files", "about", "inner",
  "profile", "usage", "keys", "activity", "preferences", "storage", "app",
] as const;
export type BoxKind = (typeof BOX_KINDS)[number];
export interface BoxRef {
  kind: BoxKind;
  key: string | null;
}

// The three a run's conversation always holds, in this order; the account's conversation holds the last seven.
export const STANDING: readonly BoxRef[] = [ref("setup"), ref("run"), ref("answer")];
export const ACCOUNT_BOXES: readonly BoxRef[] = [ref("profile"), ref("usage"), ref("keys"), ref("activity"), ref("preferences"), ref("storage"), ref("app")];

export const YOU = "you";
const DRAFT = "d.";

export interface Place {
  // A campaign's address (its line, so a fork moves it), a cycle's, `d.<draft>` a set-up, `you`; null is home.
  subject: string | null;
  boxes: readonly BoxRef[];
  // The one box drawn large: the whole screen on a phone, beside the thread on a wide one. Null follows
  // the screen's own rule, `""` is none.
  big: string | null;
  // An offset in the run's ledger: the thread as it stood then.
  at: number | null;
  samples: readonly number[] | null;
  lens: string | null;
  held: readonly string[];
}

const HOME: Place = { subject: null, boxes: [], big: null, at: null, samples: null, lens: null, held: [] };

export function ref(kind: BoxKind, key: string | null = null): BoxRef {
  return { kind, key };
}
export const boxId = ({ kind, key }: BoxRef): string => (key === null ? kind : `${kind}=${encodeURIComponent(key)}`);

function decoded(text: string): string | null {
  try {
    return decodeURIComponent(text);
  } catch (e) {
    if (e instanceof URIError) return null;
    throw e;
  }
}

export function parseBox(text: string): BoxRef | null {
  const eq = text.indexOf("=");
  const kind = eq < 0 ? text : text.slice(0, eq);
  if (!(BOX_KINDS as readonly string[]).includes(kind)) return null;
  const key = eq < 0 ? null : decoded(text.slice(eq + 1));
  return eq >= 0 && key === null ? null : { kind: kind as BoxKind, key };
}

export function formatPlace({ subject, boxes, big, at, samples, lens, held }: Place): string {
  const named = [
    big !== null && `big=${big}`,
    at !== null && `at=${at}`,
    samples !== null && `samples=${samples.join(",")}`,
    lens !== null && `lens=${encodeURIComponent(lens)}`,
    ...held.map((h) => `held=${encodeURIComponent(h)}`),
  ].filter((s): s is string => typeof s === "string");
  return `#/${[[subject, ...boxes.map(boxId)].filter((s) => s !== null).join("/"), ...named].join(";")}`;
}

// Null where the hash is no address of this version.
export function parsePlace(hash: string): Place | null {
  const [head = "", ...named] = hash.replace(/^#\/?/, "").split(";");
  const segs = head.split("/").filter(Boolean);
  const subject = segs.shift() ?? null;
  const place: Place = { ...HOME, subject };
  const boxes: BoxRef[] = [];
  // A candidate's served address ends on `r<round>/<arm>`: its box.
  if (/^r\d+$/.test(segs[0] ?? "") && segs[1] !== undefined) boxes.push(ref("candidate", segs.splice(0, 2).join("/")));
  for (const seg of segs) {
    const box = parseBox(seg);
    if (box === null) return null;
    boxes.push(box);
  }
  const held: string[] = [];
  for (const seg of named) {
    const eq = seg.indexOf("=");
    const [name, value] = [seg.slice(0, eq), seg.slice(eq + 1)];
    const text = decoded(value);
    if (eq < 0 || text === null) return null;
    if (name === "big") place.big = value;
    else if (name === "at" && /^\d+$/.test(value)) place.at = Number(value);
    else if (name === "samples" && /^\d+(,\d+)*$/.test(value)) place.samples = value.split(",").map(Number);
    else if (name === "lens") place.lens = text;
    else if (name === "held") held.push(text);
    else return null;
  }
  return { ...place, boxes, held };
}

export const isRun = (subject: string | null): subject is string => subject !== null && subject !== YOU && !subject.startsWith(DRAFT);
export const draftOf = (subject: string | null): string | null => (subject?.startsWith(DRAFT) ? subject.slice(DRAFT.length) : null);
export const draftSubject = (draftId: string): string => `${DRAFT}${draftId}`;

// What this device remembers of a conversation, so that it stands as it was left: ids and flags, never a number
// that was measured.
interface Memory {
  boxes: string[];
  big: string | null;
  folded: Record<string, boolean>;
  from: Record<string, string>;
  y: number;
  at: number;
}
const KEPT = 100;

function readMemory(): Record<string, Memory> {
  try {
    const kept: unknown = JSON.parse(window.localStorage.getItem(STORAGE_KEYS.threads) ?? "{}");
    return kept !== null && typeof kept === "object" ? (kept as Record<string, Memory>) : {};
  } catch {
    return {};
  }
}

interface Screen {
  place: Place;
  // A hash this version does not read, said once where the thread would stand.
  unread: boolean;
  folded: Readonly<Record<string, boolean>>;
  // The box each box was asked for in: the way back up.
  from: Readonly<Record<string, string>>;
  // Where to go once drawn: a box, or a scroll.
  reveal: { box: string } | { y: number } | null;
}

const store = createModuleStore<Screen>({ place: HOME, unread: false, folded: {}, from: {}, reveal: null });

const nowAt = () => window.scrollY;

function remember(): void {
  const { place, folded, from } = store.get();
  if (place.subject === null) return;
  const all = readMemory();
  all[place.subject] = { boxes: place.boxes.map(boxId), big: place.big, folded: { ...folded }, from: { ...from }, y: nowAt(), at: Date.now() };
  const kept = Object.entries(all).sort((a, b) => b[1].at - a[1].at).slice(0, KEPT);
  try {
    window.localStorage.setItem(STORAGE_KEYS.threads, JSON.stringify(Object.fromEntries(kept)));
  } catch {
    /* private mode or a full disk: nothing is remembered */
  }
}

// Every move. A step is written over the one it leaves first, with the scroll to come back to.
function go(place: Place, reveal: Screen["reveal"], how: "push" | "replace" = "push"): void {
  const was = store.get().place;
  remember();
  const url = new URL(window.location.href);
  if (how === "push") {
    window.history.replaceState({ y: nowAt() }, "", url);
    url.hash = formatPlace(place);
    window.history.pushState({ y: 0, inside: true }, "", url);
  } else {
    url.hash = formatPlace(place);
    window.history.replaceState(window.history.state, "", url);
  }
  store.set({ place, unread: false, reveal, ...(was.subject === place.subject ? {} : keptOf(place.subject)) });
  remember();
}

function keptOf(subject: string | null): Pick<Screen, "folded" | "from"> {
  const kept = subject === null ? undefined : readMemory()[subject];
  return { folded: kept?.folded ?? {}, from: kept?.from ?? {} };
}

// A conversation as it was left. A host's frame has no history of its own to step in, so it replaces.
export function openThread(subject: string | null, how: "push" | "replace" = "push"): void {
  const kept = subject === null ? undefined : readMemory()[subject];
  const boxes = (kept?.boxes ?? []).flatMap((b) => parseBox(b) ?? []);
  go({ ...HOME, subject, boxes, big: null }, { y: kept === undefined ? 0 : kept.y }, how);
}

const standsIn = (place: Place, box: BoxRef) =>
  (place.subject === YOU ? ACCOUNT_BOXES : STANDING).some((s) => s.kind === box.kind && box.key === null);

// Asked for again a box moves to the end, never shows twice; one that always stands is gone to where it is.
export function openBox(kind: BoxKind, key: string | null = null, pressedIn: string | null = null): void {
  const { place, folded, from } = store.get();
  const box = ref(kind, key);
  const id = boxId(box);
  store.set({ folded: { ...folded, [id]: false }, from: pressedIn === null || pressedIn === id ? from : { ...from, [id]: pressedIn } });
  const boxes = standsIn(place, box) ? place.boxes : [...place.boxes.filter((b) => boxId(b) !== id), box];
  go({ ...place, boxes, big: onPhone() ? "" : place.big }, { box: id });
}

export function closeBox(id: string): void {
  const { place } = store.get();
  go({ ...place, boxes: place.boxes.filter((b) => boxId(b) !== id), big: place.big === id ? "" : place.big }, null);
}

export function setBig(id: string | null): void {
  go({ ...store.get().place, big: id ?? "" }, null);
}

// Down from the whole screen: the step back where this page made it, so Back never opens the box again.
export function setSmall(): void {
  if ((window.history.state as { inside?: boolean } | null)?.inside) return window.history.back();
  go({ ...store.get().place, big: "" }, null, "replace");
}

export function setFolded(id: string, folded: boolean): void {
  store.set({ folded: { ...store.get().folded, [id]: folded } });
  remember();
}

// A look at the same thread: another moment, set of examples, rule, or roster.
export function look(patch: Partial<Pick<Place, "at" | "samples" | "lens" | "held">>): void {
  go({ ...store.get().place, ...patch }, null, "at" in patch ? "push" : "replace");
}

export function hold(address: string): void {
  const { held } = store.get().place;
  look({ held: held.includes(address) ? held.filter((h) => h !== address) : [...held, address] });
}

export const goTo = (id: string): void => {
  store.set({ folded: { ...store.get().folded, [id]: false }, reveal: { box: id } });
};

const WIDE = "(min-width: 1100px)";
export const onPhone = (): boolean => !window.matchMedia(WIDE).matches;
export const useWide = (): boolean =>
  useSyncExternalStore(
    (moved) => {
      const wide = window.matchMedia(WIDE);
      wide.addEventListener("change", moved);
      return () => wide.removeEventListener("change", moved);
    },
    () => !onPhone(),
  );

export const revealed = (): void => store.set({ reveal: null });

export const usePlace = (): Place => store.useStore((s) => s.place);
export const useScreen = (): Screen => store.useStore();
export const useFolded = (id: string): boolean | undefined => store.useStore((s) => s.folded[id]);

function openHash(): void {
  const place = parsePlace(window.location.hash);
  const kept = window.history.state as { y?: number } | null;
  if (place === null) return store.set({ place: HOME, unread: true, folded: {}, from: {}, reveal: null });
  // A step back goes to its scroll, a link to the box it ends on.
  const last = place.boxes.at(-1);
  const left = keptOf(place.subject);
  const folded = last && kept?.y === undefined ? { ...left.folded, [boxId(last)]: false } : left.folded;
  store.set({ place, unread: false, ...left, folded, reveal: kept?.y !== undefined ? { y: kept.y } : last ? { box: boxId(last) } : null });
}

// The page's one listener, mounted before anything reads the place.
export function listen(): () => void {
  window.history.scrollRestoration = "manual";
  openHash();
  window.addEventListener("popstate", openHash);
  window.addEventListener("hashchange", openHash);
  window.addEventListener("pagehide", remember);
  return () => {
    window.removeEventListener("popstate", openHash);
    window.removeEventListener("hashchange", openHash);
    window.removeEventListener("pagehide", remember);
  };
}
