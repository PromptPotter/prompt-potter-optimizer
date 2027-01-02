// What the screen is, and which one follows: pure, on what the reads say now. `workspace.tsx` holds it, asks the reads and
// writes the bar.
//
// One thing is chosen, or none. The page and the thing are places, each one a
// step Back returns to; what the bar says after its first `;` is set at a place, and Back leaves it as it stands.

import { FOLLOWING, isPoint, type Address, type ViewedSubject } from "@/lib/address";
import type { HierarchyCycle, RunEntry } from "@/lib/api/types";
import type { Thing } from "@/lib/boxes";
import { tagValue } from "@/lib/derivations";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";

// The viewed cycle, once: its `address` (every read's and the hierarchy's cycle key) and what its served
// entry places it by, each null until an entry says it: the `campaign` it sits in, the `dataset` it measures and
// the `connector` it runs on, the top-level cycle it ran under (`root`, itself at depth 1) and that cycle's
// campaign (ingest, Files, view memory).
export interface ViewedCycle {
  address: string;
  campaign: string | null;
  dataset: string | null;
  connector: string | null;
  root: string | null;
  rootCampaign: string | null;
}

export interface Viewing {
  screen: Address;
  // A hash refused on load: while held nothing is viewed, never another run beneath.
  held: string | null;
  // The screen joined with the reads it names, one object per address for every reader.
  viewed: ViewedCycle | null;
  // The addresses the screen stands on that no listing of the caller's holds, one per line: an inner
  // tree's, the host's exhibit's. Each is asked for its own entry.
  unlisted: string;
  // What the reads last said of it. The followed run; the first one seen only sets it.
  followed: string | null;
  // The chosen cycle's top-level one, while the listing says it holds its own line.
  holding: string | null;
  // The top-level campaign the screen's formulas are read on; null once a hash names its own.
  keyedOn: string | null;
}

export const NOTHING_VIEWED: Viewing = { screen: FOLLOWING, held: null, viewed: null, unlisted: "", followed: null, holding: null, keyedOn: null };

// What the reads say now.
export interface World {
  // The run that runs, or ran last.
  active: string | null;
  // Null until the listing has answered.
  listed: ReadonlyMap<string, RunEntry> | null;
  // An address's own entry, where no listing holds it.
  entry: (address: string) => ReadResult<RunEntry>;
}

export const cycleOf = (subject: ViewedSubject): string | null => (subject !== null && "cycle" in subject ? subject.cycle : null);
export const lineOf = (subject: ViewedSubject): string | null => (subject !== null && "campaign" in subject ? subject.campaign : null);

// Another cycle was asked none of this one's questions and has none of what was chosen in it; a reading of a whole run stays.
function unasked(screen: Address): Address {
  return { ...screen, chosen: screen.chosen?.of ? null : screen.chosen, charts: screen.charts?.map((c) => (c.samples === null ? c : { ...c, samples: null })) ?? null };
}

// A check-in and another campaign are read under none of its formulas either.
export function unmasked(screen: Address): Address {
  const { charts, ...rest } = unasked(screen);
  return { ...rest, charts: charts?.map((c) => (c.lens === null ? c : { ...c, lens: null })) ?? null };
}

// The screen a move to *subject* leaves, from the viewed cycle *here*; a campaign's formulas are `follows`' to drop.
export function movedTo(from: Address, here: string | null, subject: ViewedSubject, { active }: World): Address {
  const next = { ...from, subject };
  if (here === null || (subject !== null && "draftId" in subject)) return unmasked(next);
  return here === (subject === null ? active : cycleOf(subject)) ? next : unasked(next);
}

// The screen with *thing* chosen, null for nothing. A point of a run holds the run it was pressed on: no other one that
// starts takes the page from under it.
export const chose = (from: Address, here: string | null, thing: Thing | null): Address => ({
  ...from,
  subject: isPoint(thing) && here !== null ? { cycle: here } : from.subject,
  chosen: thing,
});

// The cycle a top-level cycle's line runs on now, where a fork took the line from it since; null where
// it still holds its line, or no row says.
export function lineMovedTo(root: string, { listed }: World): string | null {
  const row = listed?.get(root);
  return row?.entry_kind === "cycle" && row.facts.line_live !== root ? row.facts.line_live : null;
}

// What an address is, as the reads hold it now.
interface Join {
  line: ReadResult<RunEntry> | null;
  // The listing's entry, else the viewed line's own.
  held: (address: string) => RunEntry | null;
  cycle: (address: string | null) => HierarchyCycle | null;
}

function joinOf({ subject }: Address, { listed, entry }: World): Join {
  const line = lineOf(subject);
  const read = line === null ? null : entry(line);
  // A line answered gone holds nothing, so its own address is asked until the verdict is confirmed.
  const tree = read && failureOf(read)?.kind !== "gone" ? shownData(read) : null;
  const held = (address: string) =>
    listed?.get(address) ??
    (tree?.address === address ? tree : null) ??
    (tree?.entry_kind === "campaign" ? tree.children.find((c) => c.address === address) : null) ??
    null;
  return {
    line: read,
    held,
    cycle: (address) => {
      const own = address === null ? null : (held(address) ?? shownData(entry(address)));
      return own?.entry_kind === "cycle" ? own : null;
    },
  };
}

function viewedAddressOf(subject: ViewedSubject, active: string | null, join: Join): string | null {
  if (subject === null) return active;
  const line = join.line && shownData(join.line);
  // A campaign's line stands on the leaf it is served now; null while no read holds it.
  return line?.entry_kind === "campaign" ? line.facts.live_cycle : (cycleOf(subject));
}

function placeOf(address: string, join: Join): ViewedCycle {
  const cycle = join.cycle(address);
  const root = cycle?.owner ?? null;
  return {
    address,
    campaign: cycle?.parent ?? null,
    dataset: tagValue(cycle, "dataset"),
    connector: cycle?.facts.connector ?? null,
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
  const known = (["campaign", "dataset", "connector", "root", "rootCampaign"] as const).filter((k) => prev[k] === null && next[k] !== null);
  return known.length === 0 ? prev : { ...next, ...Object.fromEntries(Object.entries(prev).filter(([, v]) => v !== null)) };
}

// The one that follows *asked*, whose `viewed` and what the reads said are still the last one's; `refused` is an address
// the server will not read, which opens nothing.
export function follows<V extends Viewing>(asked: V, world: World): { next: V; refused: string | null } {
  let { screen } = asked;
  // A followed run that moves is a new leaf, asked none of the questions of the old one.
  const followed = world.active ?? asked.followed;
  if (asked.followed !== null && followed !== asked.followed && screen.subject === null) screen = unasked(screen);

  // A chosen cycle moves onto the cycle its OWN served line runs on, the moment the listing says a fork took
  // that line, whichever read lands first; a run started beside it, another root or a steered fork, leaves the
  // screen where it is, and so does a cycle chosen after its line had left it.
  const root = joinOf(screen, world).cycle(cycleOf(screen.subject))?.owner ?? null;
  const line = root === null ? null : lineMovedTo(root, world);
  if (line !== null && root === asked.holding) screen = unasked({ ...screen, subject: { cycle: line } });
  const holding = line === null && root !== null && world.listed?.has(root) ? root : null;

  const named = lineOf(screen.subject) ?? cycleOf(screen.subject);
  const refused = named !== null && failureOf(world.entry(named))?.kind === "invalid" ? named : null;
  if (refused !== null) screen = unmasked({ ...screen, subject: null });

  const join = joinOf(screen, world);
  const viewed = viewedOf(asked.held === null ? viewedAddressOf(screen.subject, world.active, join) : null, join, asked.viewed);
  // The formulas a move kept were its campaign's: a cycle placed in another is read under none of them.
  const keyedOn = viewed?.rootCampaign ?? asked.keyedOn;
  if (asked.keyedOn !== null && keyedOn !== asked.keyedOn) screen = unmasked(screen);

  const stoodOn = world.listed === null ? [] : [lineOf(screen.subject), viewed?.address, viewed?.root];
  const unlisted = [...new Set(stoodOn.filter((a) => a != null && join.held(a) === null))].join("\n");
  return { next: { ...asked, screen, viewed, unlisted, followed, holding, keyedOn }, refused };
}
