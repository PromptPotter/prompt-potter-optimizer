import {
  type Candidate,
  type HierarchyCandidate,
  type InnerCycleOutline,
  type LineageNode,
  type BenchColumn,
  type Estimate,
  type OverlapReading,
  type ServedArm,
} from "@/lib/api/types";
import type { ViewKeys } from "@/lib/address";
import type { CandidateBar } from "@/lib/types";
import { candidateAt, childNodes, type LineageIndex } from "./lineage-candidates";

export type BarLevel = Pick<Estimate, "value" | "point"> & Partial<Pick<Estimate, "ci_lo" | "ci_hi">>;

// A cycle bar's level is its selection's rate on the origin panel: a fitness, so blank under the other metrics.
export function barLevel(metric: BenchColumn, bar: CandidateBar): BarLevel | null {
  if (bar.withdrawn) return null;
  if (bar.reading) return bar.reading.own?.[metric] ?? null;
  const pair = bar.node.facts.standing?.vs_origin;
  return metric === "fitness" && pair?.state === "read"
    ? { value: pair.headline.rate_b, point: pair.headline.rate_b_text }
    : null;
}

// The round's arms one optimizer call built, each beside the reply item that wrote it, a lookup on two served
// keys (`ServedArm.built_from`, `NodeBlock.call_id`).
export function armsBuiltBy(arms: ServedArm[], callId: string): { arm: ServedArm; item: string }[] {
  return arms.flatMap((arm) =>
    arm.built_from.filter((from) => from.call_id === callId).map((from) => ({ arm, item: from.item })),
  );
}

export function barsAreCycles(viewedNode: LineageNode | undefined): boolean {
  return viewedNode?.entry_kind === "candidate" && childNodes(viewedNode).length > 0;
}

// The served origin panel holds a line to draw: its lead read, or an arm a trigger read onto it.
export function overlapReads(overlap: OverlapReading | null): overlap is OverlapReading {
  return overlap != null && [overlap.lead, ...overlap.triggered.map((t) => t.reading)].some((r) => r.state === "read");
}

// The overlap reading's rung: 2 a picked set, 1 the served overlap shown, 0 neither.
export function overlapRung(
  keys: Pick<ViewKeys, "samples" | "overlapHidden">,
  { overlap, areCycles }: { overlap: OverlapReading | null; areCycles: boolean },
): 0 | 1 | 2 {
  if (areCycles) return 0;
  if (keys.samples != null) return 2;
  return !keys.overlapHidden && overlapReads(overlap) ? 1 : 0;
}

type Row = { node: InnerCycleOutline; arm: null } | { node: HierarchyCandidate; arm: Candidate };

interface CandidateBarsInput {
  index: LineageIndex;
  viewedNode: LineageNode | undefined;
  // served: `dash.line`, the viewed cycle's live line across its fork chain; a bar is a mask over it.
  line: readonly Candidate[];
  // Off, a held round reads as its leading arm, the one its election is read off; a round not yet
  // held shows every arm it races.
  every: boolean;
  // served `rests_on` read against the open draft (`useWithdrawn`): a withdrawn bar reads `?`.
  withdrawn: ReadonlySet<string>;
}

export function candidateBars({
  index,
  viewedNode,
  line,
  every,
  withdrawn,
}: CandidateBarsInput): CandidateBar[] {
  // A cycle's bars are its served line, each arm keyed into the tree by address, then the inner
  // runs it holds unplaced; a candidate's are its inner cycles.
  const cycles = (viewedNode ? childNodes(viewedNode) : []).flatMap<Row>((node) =>
    node.entry_kind === "inner_cycle" ? [{ node, arm: null }] : [],
  );
  const rows: Row[] =
    viewedNode?.entry_kind === "cycle"
      ? [
          ...line.flatMap<Row>((arm) => {
            const node = candidateAt(index, arm.address);
            return node ? [{ node, arm }] : [];
          }),
          ...cycles,
        ]
      : cycles;
  const shown = rows.filter(
    ({ arm }) => every || !arm || !arm.reading.election.held || arm.reading.election.leading,
  );
  return shown.map<CandidateBar>(({ node, arm }) => {
    const bar = { key: node.address, label: node.label, withdrawn: withdrawn.has(node.address) };
    return arm === null ? { ...bar, node, reading: null } : { ...arm, ...bar, node };
  });
}
