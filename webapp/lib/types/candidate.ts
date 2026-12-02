import type {
  ArmReading,
  HierarchyCandidate,
  HierarchyCycle,
  LineRate,
  Said,
  VerificationMark,
} from "@/lib/api/types";

interface BarBase {
  // `node.address`
  key: string;
  idx: number;
  label: string;
}

// One bar of the candidates chart. `node` is the served tree row and the ONE reference to it;
// everything an arm measured or decided is read off `reading`, the half chosen for this row.
export interface ArmBar extends BarBase {
  node: HierarchyCandidate;
  // served: its `dash.line` row's — a closed round's or the live one's, WHOLE, never field by field.
  reading: ArmReading;
  // served: `LineArm.open_cells`, the positions of its cells out now.
  openCells: readonly number[];
  // served: `LineArm.overlap`, on the read's pinned sample set; null unless this bar answered it WHOLE.
  overlap: LineRate | null;
  // served: `LineArm.short_panel`, its count sentence; null on a whole walk.
  shortPanel: Said | null;
  // served: `LineArm.verify` / `.bench`, this cycle's own passes on the arm.
  verify: VerificationMark | null;
  bench: VerificationMark | null;
}

// A run drawn as a bar: no arm, so no reading — its level is its cycle's served `facts.standing`.
interface CycleBar extends BarBase {
  node: HierarchyCycle;
  reading: null;
}

export type CandidateBar = ArmBar | CycleBar;
