import { useState } from "react";
import { commands, cycleAddress } from "@/lib/api";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { FailureLine, HoverCard, Said } from "@/components/ui";
import { encodeCyclePath, type CyclePath } from "@/lib/ids";
import type { LensFork } from "@/lib/api/types";

export function ApplyScenarioPanel({
  path,
  isLive,
  criterion,
  fork,
}: {
  path: CyclePath | null;
  isLive: boolean;
  criterion: string | null;
  fork: LensFork | null;
}) {
  const scope = path && encodeCyclePath(path);
  const cmd = useCommand<"apply-scenario">("apply-scenario", scope);
  // The fork is the cycle's and criterion's it was applied on: another paints its own button.
  const here = `${scope}\n${criterion}`;
  const [doneAt, setDoneAt] = useState<string | null>(null);
  // The readout is every reader's; the fork is pressed only where its reader files one.
  const forks = useFiles(path)("fork-cycle");

  if (!criterion || !path || !fork) return null;
  const at = fork.round;
  const pending = cmd.pending !== null;

  const apply = () =>
    void cmd.run(
      "apply-scenario",
      () =>
        commands["fork-cycle"]({
          ...cycleAddress(path),
          round: at,
          // No `origin_prompts`: the lifted round 0 is the origin, and the server refuses the pair.
          start: { config_overrides: { scoring: { per_cell: criterion } } },
          keep_rounds: true,
        }),
      () => setDoneAt(here),
    );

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
      <FailureLine failure={cmd.failure} lead="apply:" />
      {doneAt === here ? (
        <p className="note-info">
          Forked at round {at}. The sidebar follows the new branch as it comes up.
        </p>
      ) : forks ? (
        <HoverCard
          content={`Mint a branch at round ${at} carrying this criterion, keeping every round before it. Tagged operator_rewind in lineage.`}
        >
          <button type="button" className="cmp-button" disabled={pending} onClick={apply}>
            {pending ? "Applying…" : isLive ? `Stop & apply from round ${at}` : `Apply from round ${at}`}
          </button>
        </HoverCard>
      ) : null}
    </div>
  );
}
