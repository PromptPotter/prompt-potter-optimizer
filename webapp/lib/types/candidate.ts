import type { Candidate, HierarchyCandidate, InnerCycleOutline } from "@/lib/api/types";

interface BarBase {
  // `node.address`
  key: string;
  label: string;
  // An open Steer & fork draft withdrew it: the number rests on a setup nothing would run (`useWithdrawn`).
  withdrawn: boolean;
}

// One bar of the candidates chart: its `dash.line` row, a closed round's or the live one's, WHOLE, beside `node`,
// the served tree row and the ONE reference to it.
export interface ArmBar extends BarBase, Candidate {
  node: HierarchyCandidate;
}

// An inner run drawn as a bar: no arm, so no reading — its level is its outline's served `facts.standing_rate`.
interface CycleBar extends BarBase {
  node: InnerCycleOutline;
  reading: null;
}

export type CandidateBar = ArmBar | CycleBar;
