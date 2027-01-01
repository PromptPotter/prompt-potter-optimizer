import type { Candidate, HierarchyCandidate, InnerCycleOutline } from "@/lib/api/types";

interface BarBase {
  // `node.address`, a round's own label where it ran no arm.
  key: string;
  label: string;
  // Null on an inner run.
  round: number | null;
}

// One bar of the candidates chart: its `dash.line` row, a closed round's or the live one's, WHOLE, beside `node`,
// the served tree row and the ONE reference to it.
export interface ArmBar extends BarBase, Candidate {
  node: HierarchyCandidate;
}

// No arm, so no reading: an inner run, its level its outline's served `facts.standing`, or the empty place of a closed
// round that ran none.
interface BareBar extends BarBase {
  node: InnerCycleOutline | null;
  reading: null;
}

export type CandidateBar = ArmBar | BareBar;
