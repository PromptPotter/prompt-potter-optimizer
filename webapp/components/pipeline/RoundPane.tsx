import type { CSSProperties } from "react";
import { StepNodes } from "@/components/node-surface/StepNodes";
import { CopyItem, Empty, Pane, SegmentedControl } from "@/components/ui";
import { cycleIn, roundOf, roundThing, stepOf } from "@/lib/address";
import type { PipelineViewNode, RoundStep } from "@/lib/api/types";
import { interiorNodes, nodeModel, stepsOf, stepStands } from "@/lib/derivations";
import { fmtSecs } from "@/lib/format";
import { useScopedPipeline } from "@/lib/hooks/useConnector";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { useSteps } from "@/lib/hooks/useSteps";
import { useDashboard } from "@/lib/state/dashboard";
import { usePlaceAt } from "@/lib/state/lineage";
import { useViewed, type Turn } from "@/lib/state/workspace";

// One round of the optimizer: its steps as they ran, each as long as it took, and the nodes of the one being read.
export function RoundPane({ of, turn }: { of: string; turn: Turn }) {
  const cycle = cycleIn(of);
  const round = roundOf(of);
  const { dash, read } = useDashboard(cycle);
  const { inkOf, nameOf } = useSteps("optimizer", cycle);
  const view = useScopedPipeline("optimizer", cycle).pipeline?.view;
  const { nodes } = useRoundNodes(cycle, round);
  const campaign = useEntry(usePlaceAt(cycle).campaign);
  const foreign = useViewed()?.address !== cycle;
  const steps = stepsOf(dash, round);
  const step = steps.find((s) => s.node === stepOf(of)) ?? steps.find((s) => s.state === "running") ?? steps[0];
  const node = interiorNodes(view).find((n) => n.id === step?.node);
  return (
    <Pane
      name={
        <>
          {foreign && <span className="text-dim">{campaign?.label ?? cycle} ›</span>} Round {round}
        </>
      }
      menu={Object.keys(nodes).length > 0 && <CopyItem data={nodes}>Copy what its steps read and wrote</CopyItem>}
      read={read}
      subject="the round"
      unasked="No run is asked of."
    >
      {step === undefined ? (
        <Empty>No step of this round is on file.</Empty>
      ) : (
        <div className="stack-10">
          <div className="round-steps">
            <SegmentedControl
              ariaLabel="Steps of the round"
              value={step.node}
              onChange={(to) => turn(roundThing(cycle, round, to).of)}
              options={steps.map((s) => ({
                value: s.node,
                label: (
                  <>
                    {nameOf(s.node)} <small>{s.state === "done" && s.seconds !== null ? fmtSecs(s.seconds) : stepStands(s)}</small>
                  </>
                ),
              }))}
            />
            <div className="round-time" aria-hidden="true">
              {steps.map((s) => (
                <i key={s.node} className={s === step ? "on" : undefined} style={{ flexGrow: s.seconds ?? undefined, "--ink": inkOf(s.node) } as CSSProperties} />
              ))}
            </div>
          </div>
          {node && <StepLine step={step} node={node} cycle={cycle} round={round} />}
          <StepNodes step={step.node} cycle={cycle} round={round} />
        </div>
      )}
    </Pane>
  );
}

// Who answered and what it cost: its calls as asked, whose routing suffix (`:nitro`) an echo drops, and as configured
// while the first is out; the scoring's are the target's.
function StepLine({ step, node, cycle, round }: { step: RoundStep; node: PipelineViewNode; cycle: string; round: number }) {
  const own = useScopedPipeline("optimizer", cycle).pipeline;
  const target = useScopedPipeline("target", cycle).pipeline;
  const calls = useRoundNodes(cycle, round).nodes[node.id] ?? [];
  const asked =
    node.kind === "measurement"
      ? interiorNodes(target?.view).map((n) => nodeModel(target?.node_config_schema, n.id))
      : calls.length === 0 && step.state === "running"
        ? [nodeModel(own?.node_config_schema, node.id)]
        : calls.map((c) => c.asked_model);
  const said = [[...new Set(asked)].filter(Boolean).join(", "), step.billed_usd_text].filter(Boolean).join(" · ");
  return said && <p className="text-dim-sm">{said}</p>;
}
