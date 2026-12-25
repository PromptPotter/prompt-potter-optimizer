import { useCallback, useMemo } from "react";
import { samePin, type Pin } from "@/lib/address";
import { pinnedRead, pinSubject, servedSubject } from "@/lib/api/reads";
import type { Evidence, PairwiseComparison, Said, SubjectReading } from "@/lib/api/types";
import { candidateAt, originAt, originOf, type ObservePoint } from "@/lib/derivations";
import { useViewedLineage } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { usePins, useViewed } from "@/lib/state/workspace";
import { useRegistry } from "./useRegistry";
import { seriesVar } from "@/lib/theme";
import { useEvidence, type EvidenceAsk } from "./useEvidence";
import { useObserveSubject } from "./useObserveSubject";
import { failureOf, readyData, shownData, useRead } from "./useRead";
import type { ReadFailure, ReadResult } from "@/lib/read-cache";

// `compared` with no keys is the ONLY reading that says "identical"; `unread` is a side the read did
// not read, in the read's own sentence; null is not read yet (the read's own status says whether it
// is loading or failed).
export type OriginChanges =
  | { status: "unrecorded" }
  | { status: "unread"; said: Said }
  | { status: "compared"; keys: string[]; same: number }
  | null;

// One subject Leader reads: the origin, the point, or a pin the operator holds beside them. Its ink
// is its place in the roster, the one the bars, the Forest and the evidence charts paint it in.
export interface RosterEntry {
  pin: Pin;
  // As the listing, the viewed tree or its own entry names it, so it reads before its values do; null where none does.
  label: string | null;
  // Null until a read serves its entry, and where that read `refused` it, in the refusal's sentence.
  subject: string | null;
  refused: string | null;
  ink: string;
  pinned: boolean;
}

export interface LeaderEvidence {
  origin: SubjectReading | null;
  // Null while the point IS the origin, or the tree has not placed it yet.
  shown: SubjectReading | null;
  vsOrigin: PairwiseComparison | null;
  read: ReadResult<Evidence>;
  // The read's refusal of the ask's expression or mask, said where it was typed.
  invalid: ReadFailure | null;
  changes: OriginChanges;
  // ORIGIN first, then the point, then every pin not already one of them, in pin order.
  roster: readonly RosterEntry[];
}

function recorded(subject: SubjectReading | null): boolean {
  return !!subject?.config && Object.keys(subject.config).length > 0;
}

// The point's setup against the origin's: the pair's own config keys, so a pin never moves them.
function changesOf(
  evidence: Evidence | null,
  originKey: string | undefined,
  // `undefined`: the point IS the origin.
  shownKey: string | undefined,
): OriginChanges {
  if (!evidence) return null;
  const origin = evidence.subjects.find((s) => s.key === originKey) ?? null;
  // The origin against itself needs no pair and no metric, only its own row's setup.
  if (shownKey === undefined && origin !== null) {
    return recorded(origin) ? { status: "compared", keys: [], same: Object.keys(origin.config ?? {}).length } : { status: "unrecorded" };
  }
  // Every two rows are one served pair, oldest first (`comparison.py::PairwiseComparison`), whatever the
  // metric reads: its config keys read alike either way round, and are null where either side recorded none.
  const pair = evidence.metric.pairwise.find(
    (p) => (p.subject_a === originKey && p.subject_b === shownKey) || (p.subject_a === shownKey && p.subject_b === originKey),
  );
  // A side with no row is in no pair: the read says why, never a wait.
  const unread = evidence.said.find((s) => s.key === "unread");
  if (!pair && unread && [originKey, shownKey].some((k) => k !== undefined && evidence.unread_subjects.includes(k))) {
    return { status: "unread", said: unread };
  }
  if (!pair?.config_keys) return { status: "unrecorded" };
  const { differs, one_sided: oneSided, same } = pair.config_keys;
  return { status: "compared", keys: [...differs, ...oneSided], same: same.length };
}

const bare = (address: string): Pin => ({ address, lens: null, samples: null });

// The roster Leader reads, [origin, point, …pins], for `point` (null: the origin alone).
export function useLeaderRoster(point: ObservePoint | null) {
  const viewed = useViewed();
  const viewedCycle = viewed?.address ?? null;
  const { index, treeRead } = useViewedLineage();
  const { dash } = useViewedDashboard();
  const { byAddress: lines } = useRegistry();
  const pins = usePins();
  // The served address of the arm on the cycle that walked it, so an inherited arm is found where it ran.
  const address = point
    ? (dash?.line.find((a) => a.reading.arm.round === point.round && a.reading.arm.key === point.key)?.address ?? null)
    : undefined;
  const subjectAt = useCallback((at: string) => servedSubject(lines.get(at)) ?? servedSubject(index.byAddress.get(at)), [lines, index]);
  // The viewed tree lands first: most pins are its own.
  const unheld = treeRead.status === "loading" ? [] : [...new Set(pins.map((p) => p.address))].filter((at) => subjectAt(at) === null);
  const pinned = shownData(useRead(unheld.length > 0 ? pinnedRead(unheld) : null));
  return useMemo(() => {
    const placed = address ? candidateAt(index, address) : null;
    // A refused proposal measured no individual: there is no point to read beside the origin.
    const shown = placed?.facts.reading.end === "invalid" ? null : placed;
    const origin = viewedCycle === null || address === null ? null : shown ? originOf(index, shown) : address === undefined ? originAt(index, viewedCycle) : null;
    const lead = origin ? (shown && shown.address !== origin.address ? [bare(origin.address), bare(shown.address)] : [bare(origin.address)]) : [];
    const held = [...lead, ...pins.filter((p) => !lead.some((l) => samePin(l, p)))];
    const roster = held.map((pin, i): RosterEntry => {
      const read = pinned?.get(pin.address);
      const entry = lines.get(pin.address) ?? index.byAddress.get(pin.address);
      const subject = subjectAt(pin.address) ?? read?.subject ?? null;
      return {
        pin,
        label: entry && "label" in entry ? entry.label : (read?.label ?? null),
        subject: subject && pinSubject(subject, pin),
        refused: subject === null ? (read?.refused ?? null) : null,
        ink: seriesVar(i),
        pinned: pins.some((p) => samePin(p, pin)),
      };
    });
    return { roster, placed, lead: lead.length, attached: dash?.producer.attached === true };
  }, [index, lines, viewedCycle, address, pins, subjectAt, pinned, dash?.producer.attached]);
}

// The pins Leader reads, each in its roster ink: the marks the bars and the Forest paint.
export function usePinMarks(): readonly { address: string; ink: string }[] {
  const { roster } = useLeaderRoster(useObserveSubject().point);
  return useMemo(() => roster.filter((r) => r.pinned).map((r) => ({ address: r.pin.address, ink: r.ink })), [roster]);
}

export function useLeaderEvidence(point: ObservePoint | null, ask: EvidenceAsk): LeaderEvidence {
  const { roster, placed, lead, attached } = useLeaderRoster(point);
  const subjects = useMemo(() => roster.flatMap((r) => (r.subject === null ? [] : [r.subject])), [roster]);
  // The origin's evaluator grades the read: a pin under another formula reads unread beside it.
  const originKey = lead > 0 ? (roster[0]?.subject ?? undefined) : undefined;
  const read = useEvidence(subjects, attached, originKey === undefined ? ask : { ...ask, gradedBy: originKey });
  const evidence = readyData(read);

  const shownKey = lead > 1 ? (roster[1]?.subject ?? undefined) : undefined;
  const subject = (key: string | undefined) =>
    key === undefined ? null : (evidence?.subjects.find((s) => s.key === key) ?? null);
  const vsOrigin =
    shownKey === undefined
      ? undefined
      : evidence?.metric.pairwise.find((p) => p.subject_a === originKey && p.subject_b === shownKey);
  const origin = subject(originKey);
  const shown = subject(shownKey);
  return {
    origin,
    shown,
    vsOrigin: vsOrigin ?? null,
    read,
    invalid: failureOf(read)?.kind === "invalid" ? failureOf(read) : null,
    roster,
    // A point the tree has not placed reads the origin alone, which is no comparison yet.
    changes:
      point !== null && placed === null
        ? null
        : placed?.facts.reading.end === "invalid"
          ? { status: "unrecorded" }
          : changesOf(evidence, originKey, shownKey),
  };
}
