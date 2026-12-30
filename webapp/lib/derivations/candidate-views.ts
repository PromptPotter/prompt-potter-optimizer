import {
  type Candidate,
  type LineageNode,
  type BenchColumn,
  type Estimate,
  type OverlapReading,
  type ServedArm,
  type ServedRound,
} from "@/lib/api/types";
import type { ViewKeys } from "@/lib/address";
import type { CandidateBar } from "@/lib/types";
import { candidateAt, childNodes, type LineageIndex } from "./lineage-candidates";

export const CROWN = "♛";

// A round as every surface spells it: no round label is served, its number is.
export function roundLabel(round: number): string {
  return `R${round}`;
}

export type BarLevel = Pick<Estimate, "value" | "point"> & Partial<Pick<Estimate, "ci_lo" | "ci_hi">>;

// A cycle bar's level is its selection's rate on the origin panel: a fitness, so blank under the other metrics.
export function barLevel(metric: BenchColumn, bar: CandidateBar): BarLevel | null {
  if (bar.reading) return bar.reading.own?.[metric] ?? null;
  const pair = bar.node?.facts.standing?.vs_origin;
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
  return overlap != null && (overlap.lead.state === "read" || overlap.triggered_rates.length > 0);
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

interface CandidateBarsInput {
  index: LineageIndex;
  viewedNode: LineageNode | undefined;
  // served: `dash.line`, the viewed cycle's live line across its fork chain; a bar is a mask over it.
  line: readonly Candidate[];
  // served: `dash.rounds`; one no arm of the line ran in keeps an empty place.
  closed: readonly ServedRound[];
  // Off, a held round reads as its leading arm, the one its election is read off; a round not yet
  // held shows every arm it races.
  every: boolean;
}

export function candidateBars({ index, viewedNode, line, closed, every }: CandidateBarsInput): CandidateBar[] {
  // A cycle's bars are its served line, each arm keyed into the tree by address, then the inner
  // runs it holds unplaced; a candidate's are its inner cycles.
  const base = (key: string, label: string, round: number | null) => ({ key, label, round });
  const cycles = (viewedNode ? childNodes(viewedNode) : []).flatMap<CandidateBar>((node) =>
    node.entry_kind === "inner_cycle" ? [{ ...base(node.address, node.label, null), node, reading: null }] : [],
  );
  if (viewedNode?.entry_kind !== "cycle") return cycles;
  const arms = line.flatMap<CandidateBar>((arm) => {
    const { election } = arm.reading;
    const node = every || !election.held || election.leading ? candidateAt(index, arm.address) : null;
    return node ? [{ ...arm, ...base(node.address, node.label, arm.reading.arm.round), node }] : [];
  });
  const empty = closed
    .filter(({ round }) => !line.some((arm) => arm.reading.arm.round === round))
    .map<CandidateBar>(({ round }) => ({ ...base(roundLabel(round), roundLabel(round), round), node: null, reading: null }));
  return [...[...arms, ...empty].sort((a, b) => a.round! - b.round!), ...cycles];
}
