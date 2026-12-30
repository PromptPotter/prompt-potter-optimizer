import { ForkPress } from "@/components/act/ForkPress";
import { Said } from "@/components/ui";
import type { LensFork } from "@/lib/api/types";

export function ApplyScenarioPanel({ isLive, fork }: { isLive: boolean; fork: LensFork | null }) {
  if (!fork) return null;
  const { press, round, lede } = fork;
  return (
    <div className="mask-apply">
      {/* served: `LensFork.lede`, worded where the cut is decided. */}
      <p className="note-lede">
        <Said tone={lede.tone} label={lede.label} value={lede.value} sub={lede.sub} />
      </p>
      <p className="note-info">
        The criterion and the sample subset are the only two settings a preview can reach: both
        re-read rows already measured. A node parameter, a model or a prompt has no measurement to
        be re-read under, so it forks with no preview — that is Steer &amp; fork on a searchpoint.
        Budget and sample look-ahead are the only two that move a running cycle in place.
      </p>
      {/* served: `LensFork.press`, none where the lede says why. */}
      {press && (
        <ForkPress
          ask={press}
          hint={`Set up a branch at round ${round} carrying this criterion, keeping every round before it. Its Start runs it${isLive ? " and stops this run" : ""}.`}
        >
          Apply from round {round}
        </ForkPress>
      )}
    </div>
  );
}
