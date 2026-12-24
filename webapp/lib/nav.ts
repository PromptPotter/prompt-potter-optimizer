// Where the page is: the hash alone. `#/<subject>/<sheet>[=key]/…;name=value`, its subject a run's address as
// served (`domain/cycle_paths.py::Subject.address`), a set-up's draft, or nothing (the list of runs). The sheets
// are the stack laid beside it, in the order opened, so a link shows exactly them and Back closes the last one.

import { useSyncExternalStore } from "react";
import { ID_COMPONENT_RE } from "@/lib/api/types";

export const SHEETS = [
  "version", "versions", "examples", "answer", "step", "pipeline", "money", "compare",
  "log", "files", "take", "acts", "write", "new", "account",
] as const;
export type SheetId = (typeof SHEETS)[number];

export interface SheetAt {
  id: SheetId;
  key: string | null;
}

export type Subject = { run: string } | { draft: string } | null;

export interface Address {
  subject: Subject;
  sheets: readonly SheetAt[];
  // A step of the run's log, as an offset into it: the whole page as it stood then.
  at: number | null;
  // The what-if every number is read under (`evaluator:<part>=<expression>` or `abort:<variant>`).
  lens: string | null;
  // Read on these examples alone.
  samples: readonly number[] | null;
  // The evidence subjects held beside this one, each in its served key's spelling.
  held: readonly string[];
  // The hash named something this version does not know: said, never silently opened as something else.
  unknown: boolean;
}

const NOWHERE: Address = { subject: null, sheets: [], at: null, lens: null, samples: null, held: [], unknown: false };

const isSheet = (s: string): s is SheetId => (SHEETS as readonly string[]).includes(s);

function decoded(s: string): string | null {
  try {
    return decodeURIComponent(s);
  } catch (e) {
    if (e instanceof URIError) return null;
    throw e;
  }
}

export function parse(hash: string): Address {
  const [path = "", ...named] = hash.replace(/^#\/?/, "").split(";");
  const segs = path.split("/").filter(Boolean);
  const out = { ...NOWHERE, sheets: [] as SheetAt[], held: [] as string[] };
  const head = segs[0]?.split("=")[0];
  if (head === "d") {
    const draft = segs[1] ?? "";
    segs.splice(0, 2);
    if (ID_COMPONENT_RE.test(draft)) out.subject = { draft };
    else out.unknown = true;
  } else if (head !== undefined && !isSheet(head)) {
    // A name of no run is a campaign's own address, whose newest cycle the page follows.
    out.subject = { run: segs.shift()! };
  }
  while (segs.length > 0) {
    const seg = segs.shift()!;
    // A version is spelled as the server spells it, so an address pasted from anywhere opens it.
    if (/^r\d+$/.test(seg) && segs[0] !== undefined && ID_COMPONENT_RE.test(segs[0])) {
      out.sheets.push({ id: "version", key: `${seg}/${segs.shift()!}` });
      continue;
    }
    const eq = seg.indexOf("=");
    const id = eq < 0 ? seg : seg.slice(0, eq);
    const key = eq < 0 ? null : decoded(seg.slice(eq + 1));
    if (isSheet(id) && id !== "version" && (eq < 0 || key !== null)) out.sheets.push({ id, key });
    else out.unknown = true;
  }
  for (const seg of named) {
    const eq = seg.indexOf("=");
    const [name, value] = [seg.slice(0, eq), decoded(seg.slice(eq + 1))];
    if (value === null || value === "") out.unknown = true;
    else if (name === "at" && /^\d+$/.test(value)) out.at = Number(value);
    else if (name === "lens") out.lens = value;
    else if (name === "samples" && /^\d+(,\d+)*$/.test(value)) out.samples = value.split(",").map(Number);
    else if (name === "held") out.held.push(value);
    else out.unknown = true;
  }
  return out;
}

export function format({ subject, sheets, at, lens, samples, held }: Address): string {
  const segs = subject === null ? [] : "draft" in subject ? ["d", subject.draft] : [subject.run];
  for (const { id, key } of sheets) {
    segs.push(id === "version" ? (key ?? "") : key === null ? id : `${id}=${encodeURIComponent(key)}`);
  }
  const named = [
    at !== null && `at=${at}`,
    lens !== null && `lens=${encodeURIComponent(lens)}`,
    samples !== null && samples.length > 0 && `samples=${samples.join(",")}`,
    ...held.map((h) => `held=${encodeURIComponent(h)}`),
  ].filter((s) => s !== false);
  return `#/${[segs.join("/"), ...named].join(";")}`;
}

let hash = typeof window === "undefined" ? "" : window.location.hash;
let here = parse(hash);
const listeners = new Set<() => void>();

function moved(): void {
  if (window.location.hash === hash) return;
  hash = window.location.hash;
  here = parse(hash);
  for (const l of listeners) l();
}

function subscribe(l: () => void): () => void {
  if (listeners.size === 0) {
    window.addEventListener("popstate", moved);
    window.addEventListener("hashchange", moved);
  }
  listeners.add(l);
  return () => {
    listeners.delete(l);
    if (listeners.size > 0) return;
    window.removeEventListener("popstate", moved);
    window.removeEventListener("hashchange", moved);
  };
}

export const useAddress = (): Address => useSyncExternalStore(subscribe, () => here);
export const addressNow = (): Address => here;

// The entry before this one is kept beside it, so closing a sheet is the browser's own Back where that leads there.
function write(next: Address, replace = false): void {
  const text = format(next);
  if (text === window.location.hash) return;
  // The page's whole URL: in a host's `about:srcdoc` frame a relative one resolves on the host's address.
  const url = new URL(window.location.href);
  url.hash = text;
  if (replace) window.history.replaceState(window.history.state, "", url);
  else window.history.pushState({ before: window.location.hash }, "", url);
  moved();
}

export const patch = (p: Partial<Pick<Address, "at" | "lens" | "samples" | "held">>): void => write({ ...here, ...p });

/** Another subject, its own page first. A what-if and the held ones are the campaign's; they stay on the way to a fork. */
export function go(subject: Subject, sheets: readonly SheetAt[] = [], keep = false): void {
  write(keep ? { ...here, subject, sheets, at: null } : { ...NOWHERE, subject, sheets });
}

/** A served address, whatever level it names, as this page opens it. */
export function goTo(address: string): void {
  write({ ...parse(`#/${address}`), held: here.held });
}

/** Lay a sheet beside the one *depth* names (-1 is the subject's page): what stood past it makes room. */
export function open(depth: number, id: SheetId, key: string | null = null): void {
  write({ ...here, sheets: [...here.sheets.slice(0, depth + 1), { id, key }] });
}

/** The sheet at *depth* shows another of its kind, in its place. */
export function turn(depth: number, key: string | null): void {
  const at = here.sheets[depth];
  if (at) write({ ...here, sheets: [...here.sheets.slice(0, depth), { id: at.id, key }] }, true);
}

export function close(depth: number): void {
  const next = { ...here, sheets: here.sheets.slice(0, depth) };
  const state: unknown = window.history.state;
  const before = typeof state === "object" && state !== null && "before" in state ? state.before : null;
  if (before === format(next)) window.history.back();
  else write(next);
}

export function hold(subject: string): void {
  const held = here.held.includes(subject) ? here.held.filter((h) => h !== subject) : [...here.held, subject];
  patch({ held });
}
