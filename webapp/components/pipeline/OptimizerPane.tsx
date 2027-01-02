import { useContext, useState } from "react";
import { TakeOut } from "@/components/act/TakeOut";
import { nodeThing, roundThing } from "@/lib/address";
import { cx } from "@/lib/cx";
import { stepsOf } from "@/lib/derivations";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { navigate, NONE_VIEWED, press, useViewed } from "@/lib/state/workspace";
import { useConnector, useScopeName } from "@/lib/hooks/useConnector";
import { usePoint } from "@/lib/hooks/usePoint";
import { shownData } from "@/lib/hooks/useRead";
import {
  Button,
  Dialog,
  IconSliders,
  Pane,
  Standing,
} from "@/components/ui";
import { PipelineFlow } from "@/components/pipeline/PipelineFlow";
import { NodeKnobsPanel } from "@/components/pipeline/NodeKnobsPanel";
import { BackendRetries } from "./BackendRetries";
import { BackendRevisionDrift } from "./BackendRevisionDrift";
import { KnobClashes, useKnobClashes } from "./KnobClashes";
import { useTarget } from "./PipelineSmall";

// The optimizer as its own pipeline, the campaign's in the step that runs it; a step the round on show ran opens as it
// ran there, any other its settings.
export function Optimizer() {
  const { dash } = useViewedDashboard();
  const cycle = useViewedCycle();
  const read = useConnector();
  const setup = shownData(read)?.optimizer_setup ?? null;
  const target = useTarget();
  const viewed = useViewed();
  const { round } = usePoint();

  // A rebase moved this line on: its served sentence opens the cycle it runs on now, beside this one's.
  const successor = dash?.successor ?? null;
  const runsOn = cycle?.facts.line_live ?? null;

  return (
    <section aria-label="The optimizer">
      {successor &&
        (runsOn === null ? (
          <span className="text-dim-sm">{successor.label}</span>
        ) : (
          <Button variant="ghost" onClick={() => navigate({ cycle: runsOn })}>
            {successor.label}
          </Button>
        ))}
      <BackendRevisionDrift />
      <BackendRetries />
      <PipelineFlow
        nest={target}
        layer={{
          pipeline: setup,
          read,
          connector: null,
          scope: "optimizer",
          nestsNode: setup?.measurement_node ?? null,
        }}
        onStep={(id) => {
          const ran = viewed && round !== null && stepsOf(dash, round).some((s) => s.node === id);
          press(ran ? roundThing(viewed.address, round, id) : nodeThing({ scope: "optimizer", id }));
        }}
      />
    </section>
  );
}

// What is done to the optimizer as a whole: its knobs, and a box of its own.
export function OptimizerActs() {
  const [knobsOpen, setKnobsOpen] = useState(false);
  const clashes = useKnobClashes();
  const { stands } = useContext(Standing);
  // Null until the clash check lands; its failure is said in the dialog, `KnobClashes`'s read state.
  const clashCount = clashes.active?.length ?? null;
  return (
    <>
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
      {!stands("optimizer") && <TakeOut box={{ kind: "optimizer", of: "" }} label="the optimizer" />}
      <Dialog
        open={knobsOpen}
        title="Optimizer knobs"
        onClose={() => setKnobsOpen(false)}
      >
        <p className="mech-lead">The manifest&apos;s values, with this campaign&apos;s overlay</p>
        <KnobClashes />
        <NodeKnobsPanel />
      </Dialog>
    </>
  );
}

// The optimizer in a box of its own.
export function OptimizerPane() {
  const scopeName = useScopeName("optimizer");
  return (
    <Pane name={scopeName === "optimizer" ? undefined : scopeName} actions={<OptimizerActs />} read={useConnector()} subject="this run’s optimizer" unasked={NONE_VIEWED}>
      <Optimizer />
    </Pane>
  );
}
