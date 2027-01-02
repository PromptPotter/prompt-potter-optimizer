import { roundOf } from "@/lib/address";
import type { Candidate, LineageNode, ServedArm, ServedDashboard } from "@/lib/api/types";
import { fmtPlotted, NBSP } from "@/lib/format";
import type { CandidateBar } from "@/lib/types";
import { candidateAt, childNodes, type LineageIndex } from "./lineage-candidates";

export const CROWN = "♛";

// A round as every surface spells it: no round label is served, its number is.
export function roundLabel(round: number): string {
  return `R${round}`;
}

// A candidate as every surface names it: the one a line began with is its start.
export function candidateName({ address, label }: { address: string; label: string }): string {
  return roundOf(address) === 0 ? "Start" : label;
}

// How much *to* has over *from* on the test set, in their own unit; null where either was not asked it.
export function testLift(dash: ServedDashboard | null, from: string, to: string): string | null {
  const [was, now] = [from, to].map((address) => dash?.line.find((c) => c.address === address)?.bench?.level);
  return was && now ? fmtPlotted(now.unit, now.value - was.value, "lift").split(NBSP)[0]! : null;
}

// The round's arms one optimizer call built, a lookup on two served keys (`ServedArm.built_from`,
// `NodeBlock.call_id`).
export function armsBuiltBy(arms: ServedArm[], callId: string): ServedArm[] {
  return arms.filter((arm) => arm.built_from.some((from) => from.call_id === callId));
}

export function barsAreCycles(viewedNode: LineageNode | undefined): boolean {
  return viewedNode?.entry_kind === "candidate" && childNodes(viewedNode).length > 0;
}

interface CandidateBarsInput {
  index: LineageIndex;
  viewedNode: LineageNode | undefined;
  // served: `dash.line`, the viewed cycle's live line across its fork chain; a bar is a mask over it.
  line: readonly Candidate[];
  // The rounds this run closed and the one it stands in: one that draws no arm keeps an empty place.
  rounds: readonly number[];
  // A held round reads as its leading arm, the one its election is read off; one not yet held as every arm it races.
  leaders: boolean;
}

export function candidateBars({ index, viewedNode, line, rounds, leaders }: CandidateBarsInput): CandidateBar[] {
  // A cycle's bars are its served line, each arm keyed into the tree by address, then the inner
  // runs it holds unplaced; a candidate's are its inner cycles.
  const base = (key: string, label: string, round: number | null) => ({ key, label, round });
  const cycles = (viewedNode ? childNodes(viewedNode) : []).flatMap<CandidateBar>((node) =>
    node.entry_kind === "inner_cycle" ? [{ ...base(node.address, node.label, null), node, reading: null }] : [],
  );
  if (viewedNode?.entry_kind !== "cycle") return cycles;
  const arms = line.flatMap<CandidateBar>((arm) => {
    const { election } = arm.reading;
    const node = !leaders || !election.held || election.leading ? candidateAt(index, arm.address) : null;
    return node ? [{ ...arm, ...base(node.address, candidateName(node), arm.reading.arm.round), node }] : [];
  });
  const empty = rounds
    .filter((round) => !arms.some((arm) => arm.round === round))
    .map<CandidateBar>((round) => ({ ...base(roundLabel(round), roundLabel(round), round), node: null, reading: null }));
  return [...[...arms, ...empty].sort((a, b) => a.round! - b.round!), ...cycles];
}
