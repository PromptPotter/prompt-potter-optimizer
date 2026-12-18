import { useState } from "react";
import { cx } from "@/lib/cx";
import { figureOf } from "@/lib/derivations";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/poll";
import { navigate, useViewed } from "@/lib/state/workspace";
import { useConnector } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import {
  Button,
  CopyButton,
  Dialog,
  HoverCard,
  IconSliders,
  Pane,
  ToolbarSpacer,
} from "@/components/ui";
import { PipelineFlow } from "@/components/pipeline/PipelineFlow";
import { NodeKnobsPanel } from "@/components/pipeline/NodeKnobsPanel";
import { BackendRetries } from "./BackendRetries";
import { BackendRevisionDrift } from "./BackendRevisionDrift";
import { KnobClashes, useKnobClashes } from "./KnobClashes";
import { RoundAxis } from "./RoundAxis";

export function OptimizerPane() {
  const [knobsOpen, setKnobsOpen] = useState(false);
  const clashes = useKnobClashes();
  // Null until the clash check lands; its failure is said in the dialog, `KnobClashes`'s read state.
  const clashCount = clashes.active?.length ?? null;
  const { dash, isLive } = useViewedDashboard();
  const runState = figureOf(useViewedCycle(), "state");
  const active = dash?.active ?? null;
  const { nodes: roundNodes } = useRoundNodes();
  const read = useConnector();
  const optimizerSetup = shownData(read)?.optimizer_setup ?? null;

  // One predicate, `isLive`, for its class and its glow (the served `active` is null unless
  // appending). What the round axis beside it does not already say: where the line runs on, the node firing,
  // else the SERVER's phase (never a local "idle": that word covers paused, held and dead alike).
  const status = isLive ? (active?.node ?? null) : (runState?.value ?? null);
  // A rebase moved this line on: its served sentence opens the cycle it runs on now, beside this one's.
  const viewed = useViewed();
  const successor = dash?.successor ?? null;
  const runsOn = successor?.value ?? null;

  const toolbar = (
    <>
      <RoundAxis />
      <span className={cx("workflow-status", isLive && "is-running")} aria-live="polite">
        {successor === null ? (
          status
        ) : runsOn === null || viewed === null ? (
          successor.label
        ) : (
          <Button
            variant="ghost"
            onClick={() =>
              navigate({ path: [...viewed.path.slice(0, -1), { campaignId: viewed.leaf.campaignId, cycleId: runsOn }] })
            }
          >
            {successor.label}
          </Button>
        )}
      </span>
      <ToolbarSpacer />
      {Object.keys(roundNodes).length === 0 ? (
        <HoverCard content="No node of this round has finished yet">
          <CopyButton data={roundNodes} disabled title="Copy the viewed round's nodes as JSON" />
        </HoverCard>
      ) : (
        <CopyButton data={roundNodes} title="Copy the viewed round's nodes as JSON" />
      )}
      <Button
          variant="ghost"
          className={cx("workflow-mech", clashCount !== null && clashCount > 0 && "has-clash")}
          aria-haspopup="dialog"
          aria-expanded={knobsOpen}
          aria-label={
            clashCount === null
              ? "Optimizer knobs — the clash check has not read"
              : clashCount > 0
                ? `Optimizer knobs — ${clashCount} clash${clashCount === 1 ? "" : "es"} in this config`
                : "Optimizer knobs"
          }
          title="Optimizer knobs"
          onClick={() => setKnobsOpen(true)}
        >
          <IconSliders />
          {clashCount !== null && clashCount > 0 ? (
            <span className="workflow-mech-count">{clashCount}</span>
          ) : null}
      </Button>
    </>
  );

  return (
    <Pane toolbar={toolbar} className="optimizer-pane" read={read} subject="this run’s optimizer">
      <BackendRevisionDrift />
      <BackendRetries />
      <div className="workflow-graph box-full">
        <PipelineFlow
          bare
          layer={{
            view: optimizerSetup?.view ?? null,
            read,
            connector: null,
            reach: optimizerSetup?.reach ?? null,
            scope: "optimizer",
            nestsNode: optimizerSetup?.measurement_node ?? null,
            active,
            isLive,
          }}
          tone="neutral"
        />
      </div>
      <Dialog
        open={knobsOpen}
        title="Optimizer knobs"
        onClose={() => setKnobsOpen(false)}
      >
        <p className="mech-lead">The manifest&apos;s values, with this campaign&apos;s overlay</p>
        <KnobClashes />
        <NodeKnobsPanel />
      </Dialog>
    </Pane>
  );
}
