import type {
  ArmReading,
  HierarchyCandidate,
  InnerCycleOutline,
  LineRate,
  VerificationMark,
} from "@/lib/api/types";

interface BarBase {
  // `node.address`
  key: string;
  idx: number;
  label: string;
  // An open Steer & fork draft withdrew it: the number rests on a setup nothing would run (`useWithdrawn`).
  withdrawn: boolean;
}

// One bar of the candidates chart. `node` is the served tree row and the ONE reference to it;
// everything an arm measured or decided is read off `reading`, the half chosen for this row.
export interface ArmBar extends BarBase {
  node: HierarchyCandidate;
  // served: its `dash.line` row's — a closed round's or the live one's, WHOLE, never field by field.
  reading: ArmReading;
  // served: `LineArm.in_flight`, whether a cell of it is out now.
  inFlight: boolean;
  // served: `LineArm.overlap`, on the read's pinned sample set; null unless this bar answered it WHOLE.
  overlap: LineRate | null;
  // served: `LineArm.verify` / `.bench`, this cycle's own passes on the arm.
  verify: VerificationMark | null;
  bench: VerificationMark | null;
}

// An inner run drawn as a bar: no arm, so no reading — its level is its outline's served `facts.standing_rate`.
interface CycleBar extends BarBase {
  node: InnerCycleOutline;
  reading: null;
}

export type CandidateBar = ArmBar | CycleBar;
