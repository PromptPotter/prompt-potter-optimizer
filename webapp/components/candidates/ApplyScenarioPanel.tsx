import { useState } from "react";
import { commands } from "@/lib/api";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { useFiles } from "@/lib/hooks/useFiles";
import { Button, FailureLine, HoverCard, Said } from "@/components/ui";
import { encodeCyclePath, type CyclePath } from "@/lib/ids";
import type { LensFork } from "@/lib/api/types";

export function ApplyScenarioPanel({
  path,
  isLive,
  fork,
}: {
  path: CyclePath | null;
  isLive: boolean;
  fork: LensFork | null;
}) {
  const press = fork?.press ?? null;
  // The fork is the cycle's and criterion's it was applied on: another paints its own button. Never the press's
  // round, which a round closing under a held lens moves mid-POST: the answer would drop and the button re-arm.
  const here = `${path && encodeCyclePath(path)}\n${JSON.stringify(press?.start.config_overrides.evaluator ?? null)}`;
  // The round the click posted: a round closing moves the served cut, never the round its fork was cut at.
  const [posted, setPosted] = useState(0);
  const [forked, setForked] = useState<{ here: string; round: number } | null>(null);
  // Its ack answers a job: forked once that job's branch runs, else the job's own refusal.
  const launch = useLaunch<"apply-scenario">("apply-scenario", here, () => setForked({ here, round: posted }));
  // The readout is every reader's; the fork is pressed only where its reader files one.
  const forks = useFiles(path)("fork-cycle");

  if (!path || !fork || !press) return null;
  const at = fork.round;
  const pending = launch.sending !== null || launch.waiting;

  // served: `LensFork.press`, built where the cut is decided and posted as served.
  const apply = () => {
    setPosted(press.round);
    void launch.send("apply-scenario", () => commands["fork-cycle"](press));
  };

  return (
    <div className="mask-apply">
      {/* served: `LensFork.lede`, worded where the cut is decided. */}
      <p className="note-lede">
        <Said tone={fork.lede.tone} label={fork.lede.label} value={fork.lede.value} sub={fork.lede.sub} />
      </p>
      <p className="note-info">
        The criterion and the sample subset are the only two settings a preview can reach: both
        re-read rows already measured. A node parameter, a model or a prompt has no measurement to
        be re-read under, so it forks with no preview — that is the steer panel on a searchpoint.
        Budget and sample look-ahead are the only two that move a running cycle in place.
      </p>
      <FailureLine failure={launch.failure} lead="apply:" />
      {forked?.here === here ? (
        <p className="note-info">
          Forked at round {forked.round}. The sidebar follows the new branch as it comes up.
        </p>
      ) : forks ? (
        <HoverCard
          content={`Mint a branch at round ${at} carrying this criterion, keeping every round before it. Tagged operator_rewind in lineage.`}
        >
          <Button disabled={pending} onClick={apply}>
            {pending ? "Applying…" : isLive ? `Stop & apply from round ${at}` : `Apply from round ${at}`}
          </Button>
        </HoverCard>
      ) : null}
    </div>
  );
}
