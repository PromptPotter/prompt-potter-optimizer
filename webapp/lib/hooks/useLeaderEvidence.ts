import { useCallback, useMemo } from "react";
import { cycleIn, pinText, samePin, type Pin } from "@/lib/address";
import { pinnedRead, pinSubject, servedSubject } from "@/lib/api/campaign-reads";
import type { Evidence, HierarchyEntry } from "@/lib/api/types";
import { candidateAt, candidatesAt, cycleAt, originAt, originOf } from "@/lib/derivations";
import { useViewedLineage } from "@/lib/state/lineage";
import { useChosen, usePick, usePins, useViewed } from "@/lib/state/workspace";
import { useRegistry } from "./useRegistry";
import { QUIET_INK, candidateInk } from "@/lib/theme";
import { useEvidence, type EvidenceAsk } from "./useEvidence";
import { usePoint } from "./usePoint";
import { failureOf, shownData, useRead } from "./useRead";
import type { ReadFailure, ReadResult } from "@/lib/read-cache";

// One subject read beside the others: the origin, the best, the chosen candidate, a pin the operator holds beside them,
// or, asked for every one, a candidate of the run.
export interface RosterEntry {
  pin: Pin;
  // As the listing, the viewed tree or its own entry names it, so it reads before its values do; null where none does.
  label: string | null;
  // Null until a read serves its entry, and where that read `refused` it, in the refusal's sentence.
  subject: string | null;
  refused: string | null;
  ink: string;
  // It stands there whatever is chosen or pinned.
  leads: boolean;
  pinned: boolean;
}

// The colour of the candidate at an address, wherever one is drawn.
export type InkOf = (address: string) => string;

export interface LeaderEvidence {
  read: ReadResult<Evidence>;
  // The read's refusal of the ask's expression or mask, said where it was typed.
  invalid: ReadFailure | null;
  // ORIGIN first, then the best, the chosen candidate or every one, and every pin not already one of them, in pin order.
  roster: readonly RosterEntry[];
}

const bare = (address: string): Pin => ({ address, samples: null });

// THE one owner of the colours: the start, the best, each other candidate the run kept, each pin, then the chosen one,
// whose colour so moves no other's.
function inksOf(start: string | null, best: string | null, kept: readonly string[], pins: readonly Pin[], chosen: string | null): ReadonlyMap<string, string> {
  const own = [start, best, ...kept, ...pins.map(pinText), chosen].filter((at) => at !== null);
  return new Map([...new Set(own)].map((at, i) => [at, candidateInk(i)]));
}

// The start, the best, the chosen candidate or `every` one, and the pins, in any state one is in; before its start is a
// candidate the run stands there for it. Another run's candidates wear their column's colour, any other the quiet one.
export function useLeaderRoster(every = false) {
  const pick = usePick();
  const { arm } = usePoint();
  // A chosen round stands for the candidate the page reads it by.
  const ofRound = useChosen()?.kind === "round" ? (arm?.address ?? null) : null;
  const point = pick ?? ofRound;
  const viewed = useViewed()?.address ?? null;
  const { index, treeRead } = useViewedLineage();
  const { byAddress: lines } = useRegistry();
  const pins = usePins();
  const subjectAt = useCallback((at: string) => servedSubject(lines.get(at)) ?? servedSubject(index.byAddress.get(at)), [lines, index]);
  // The viewed tree lands first: most pins are its own.
  const unheld = treeRead.status === "loading" ? [] : [...new Set(pins.map((p) => p.address))].filter((at) => subjectAt(at) === null);
  const pinned = shownData(useRead(unheld.length > 0 ? pinnedRead(unheld) : null));
  return useMemo(() => {
    const run = cycleAt(index, viewed);
    const own = candidatesAt(index, viewed);
    const shown = candidateAt(index, point);
    const origin = shown === null ? originAt(index, viewed) : originOf(index, shown);
    const best = candidateAt(index, run?.facts.deep?.best ?? null);
    const named: readonly (HierarchyEntry | null)[] = [origin ?? run, best, ...(every ? own : [shown])];
    const held = [...named.flatMap((e) => (e ? [bare(e.address)] : [])), ...pins];
    const inks = inksOf(origin?.address ?? null, best?.address ?? null, own.filter((c) => c.facts.selected).map((c) => c.address), pins, shown?.address ?? null);
    const leads = new Set([origin ?? run, best].map((e) => e?.address));
    const roster = held.flatMap((pin, i): RosterEntry[] => {
      if (held.findIndex((p) => samePin(p, pin)) < i) return [];
      const read = pinned?.get(pin.address);
      const entry = lines.get(pin.address) ?? index.byAddress.get(pin.address);
      const subject = subjectAt(pin.address) ?? read?.subject ?? null;
      return [
        {
          pin,
          label: pin.address === viewed && origin === null ? "Start" : entry && "label" in entry ? entry.label : (read?.label ?? null),
          subject: subject && pinSubject(subject, pin),
          refused: subject === null ? (read?.refused ?? null) : null,
          ink: inks.get(pinText(pin)) ?? QUIET_INK,
          leads: leads.has(pin.address),
          pinned: pins.some((p) => samePin(p, pin)),
        },
      ];
    });
    const column = (address: string) =>
      index.byAddress.has(address) ? undefined : roster.find((r) => r.subject !== null && cycleIn(r.subject) === cycleIn(address));
    const inkOf: InkOf = (address) => inks.get(address) ?? column(address)?.ink ?? QUIET_INK;
    return {
      roster,
      inkOf,
      origin: roster.find((r) => r.pin.address === origin?.address)?.subject ?? undefined,
      attached: run?.state.attached === true,
    };
  }, [index, lines, viewed, point, every, pins, subjectAt, pinned]);
}

// The pins, each in its roster ink: the marks the bars and the Forest paint.
export function usePinMarks(): readonly { address: string; ink: string }[] {
  const { roster } = useLeaderRoster();
  return useMemo(() => roster.filter((r) => r.pinned).map((r) => ({ address: r.pin.address, ink: r.ink })), [roster]);
}

const NO_ASK: EvidenceAsk = {};

// Asked only by what draws a pairing: what is known of each subject alone is `subject-facts`, a far cheaper read.
export function useLeaderEvidence(ask: EvidenceAsk = NO_ASK): LeaderEvidence {
  const { roster, origin, attached } = useLeaderRoster();
  // None before its start is a candidate: nothing is there to hold another against.
  const subjects = useMemo(() => (origin === undefined ? [] : roster.flatMap((r) => r.subject ?? [])), [origin, roster]);
  // The origin's evaluator grades the read: a run under another formula reads unread beside it.
  const read = useEvidence(subjects, attached, origin === undefined ? ask : { ...ask, graded_by: origin });
  return { read, invalid: failureOf(read)?.kind === "invalid" ? failureOf(read) : null, roster };
}
