import { closeDoc, navigate, openDoc, pickCandidate, setAt, setViewKeys, standing, standingOuter } from "@/lib/state/workspace";

// One step farther: a document that is no place in the picture closes first, then the cell, the candidate, the
// round, then the run this one measured a candidate of, and at last the run becomes one strip among all.
export function stepOut(): void {
  const { subject, open, keys } = standing();
  if (open !== null) return closeDoc();
  if (subject !== null && "cycle" in subject) {
    if (subject.pick) {
      const { round } = subject.pick;
      pickCandidate(null);
      return setViewKeys({ round });
    }
    if (keys.round !== null) return setViewKeys({ round: null });
    if (subject.at != null) return setAt(null);
  }
  const outer = standingOuter();
  if (outer !== null) return navigate({ cycle: outer });
  openDoc("all");
}
