import {
  type HierarchyCandidate,
  type InnerCycleOutline,
  type LineArm,
  type LineageNode,
  DISPLAY_METRIC_INFO,
  type DisplayMetric,
  type OverlapReading,
  type ServedArm,
} from "@/lib/api/types";
import type { ViewKeys } from "@/lib/address";
import type { CandidateBar } from "@/lib/types";
import { fmtPlotted } from "@/lib/format";
import { metricLevel } from "./headline-stats";
import { candidateAt, childNodes, type LineageIndex } from "./lineage-candidates";

// A cycle bar's served standing rate is a fitness, so it is blank under the other metrics.
export function barLevel(metric: DisplayMetric, bar: CandidateBar): number | null {
  if (bar.withdrawn) return null;
  if (bar.reading) return metricLevel(metric, bar.reading);
  return metric === "fitness" ? bar.node.facts.standing_rate : null;
}

export function barValueLabel(metric: DisplayMetric, bar: CandidateBar): string {
  return fmtPlotted(DISPLAY_METRIC_INFO[metric].unit, barLevel(metric, bar));
}

// The round's arms one optimizer call built, each beside the reply item that wrote it, a lookup on two served
// keys (`ServedArm.built_from`, `NodeBlock.call_id`); `null` where an arm of the round was filed before arms named
// their reply items: not filed for this round.
export function armsBuiltBy(arms: ServedArm[], callId: string): { arm: ServedArm; item: string }[] | null {
  if (arms.some((arm) => arm.built_from === null)) return null;
  return arms.flatMap((arm) =>
    (arm.built_from ?? []).filter((from) => from.call_id === callId).map((from) => ({ arm, item: from.item })),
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

type Row = { node: InnerCycleOutline; arm: null } | { node: HierarchyCandidate; arm: LineArm };

interface CandidateBarsInput {
  index: LineageIndex;
  viewedNode: LineageNode | undefined;
  // served: `dash.line`, the viewed cycle's live line across its fork chain; a bar is a mask over it.
  line: readonly LineArm[];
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
  return shown.map<CandidateBar>(({ node, arm }, idx) => {
    const bar = { key: node.address, idx, label: node.label, withdrawn: withdrawn.has(node.address) };
    if (arm === null) return { ...bar, node, reading: null };
    const { reading, in_flight: inFlight, overlap, verify, bench } = arm;
    return { ...bar, node, reading, inFlight, overlap, verify, bench };
  });
}
