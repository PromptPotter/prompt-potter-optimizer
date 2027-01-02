import { cycleIn } from "@/lib/address";
import { candidateOn, servedArm } from "@/lib/derivations";
import { useDashboard, useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";
import { useRound } from "./useRound";

// The candidate at the address *of*, none for the best so far: read on the viewed run where that one's line holds it,
// which its verify and fork are filed on, else on its own. It was *made* from its parent, and first from the start.
export function useCandidate(of: string) {
  const viewed = useViewed()?.address ?? null;
  const { dash: here } = useViewedDashboard();
  const at = of || (here?.selected ?? here?.observed)?.address || null;
  const cycle = at === null || here?.line.some((c) => c.address === at) ? viewed : cycleIn(at);
  const { dash, read } = useDashboard(cycle);
  const line = candidateOn(dash, at);
  const round = useRound(cycle, line?.reading.arm.round ?? null);
  const arm = servedArm(round.arms, line?.address);
  const made = (arm?.changed_from ?? []).flatMap((from) => dash?.line.find((c) => c.reading.arm.key === from.arm)?.address ?? []);
  return { cycle, dash, read, line, round, arm, parent: made[0] ?? "", start: made.at(-1) ?? "" };
}
