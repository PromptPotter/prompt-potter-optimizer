import { useState } from "react";
import { NODE_KIND_INFO, type NodeBlock, type NodePrompt, type PipelineViewNode } from "@/lib/api/types";
import { nodeThing } from "@/lib/address";
import { candidateOn, interiorNodes } from "@/lib/derivations";
import { fmtValue } from "@/lib/format";
import { useScopedPipeline } from "@/lib/hooks/useConnector";
import { useFork } from "@/lib/hooks/useFork";
import { shownData } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { useSteps } from "@/lib/hooks/useSteps";
import { useDashboard } from "@/lib/state/dashboard";
import { useCheckinDraft, useIngest } from "@/lib/state/ingest-flow";
import { FailureLine, ReadState, Select } from "@/components/ui";
import { NodeSurface } from "./NodeSurface";
import { StepOutput } from "./StepOutput";

// A node's settings and its prompt's fields, by key: to the optimizer both are its `config`.
type OnSet = ((id: string, config: Record<string, unknown>) => void) | undefined;

// One step of the optimizer, a section for each node that runs in it, in the order they run: what it is set to and, of a
// *round* of the run *cycle*, what came out. A change goes to the open check-in; of a run, to the fork it opens, cut where
// that round started.
export function StepNodes({ step, cycle, round }: { step: string; cycle: string | null; round: number | null }) {
  const { applyPatch } = useIngest();
  const checkin = useCheckinDraft();
  const draft = cycle === null ? checkin : null;
  const { read, pipeline } = useScopedPipeline("optimizer", cycle);
  const { nameOf } = useSteps("optimizer", cycle);
  const { dash } = useDashboard(cycle);
  const best = candidateOn(dash, dash?.selected?.address ?? null)?.reading.arm;
  const from = shownData(useRound(cycle, round).read)?.election?.adopted ?? (best && { round: best.round, arm: best.key });
  const fork = useFork(cycle !== null && from ? { address: cycle, round: from.round, candidate_id: from.arm } : null);
  const nodes = interiorNodes(pipeline?.view).filter((n) => n.step === step);

  const onSet: OnSet =
    draft || fork.open
      ? (id, set) => {
          const config = { optimization: { nodes: { [id]: { config: set } } } };
          if (draft) applyPatch({ config });
          else void fork.open?.({ config }, nodeThing({ scope: "optimizer", id }));
        }
      : undefined;
  const body = (node: PipelineViewNode) => (
    <div className="stack-10">
      <p className="bnode-role">{node.description || NODE_KIND_INFO[node.kind].role}</p>
      {cycle === null || round === null ? (
        <OptimizerNode id={node.id} cycle={cycle} onSet={onSet} />
      ) : (
        <RanNode key={`${node.id}@${round}`} node={node} cycle={cycle} round={round} onSet={onSet} />
      )}
    </div>
  );
  return (
    <ReadState read={read} subject="the optimizer's nodes">
      {() => (
        <div className="stack-10">
          {fork.open && <p className="text-dim-sm">A change here opens as a fork; nothing runs before its Start.</p>}
          <FailureLine failure={fork.failure} lead="fork:" />
          {nodes.length === 1
            ? body(nodes[0]!)
            : nodes.map((node) => (
                <details key={node.id} className="fold step-node" open>
                  <summary>
                    {nameOf(node.id)} <span className="text-dim-sm">{NODE_KIND_INFO[node.kind].label}</span>
                  </summary>
                  {body(node)}
                </details>
              ))}
        </div>
      )}
    </ReadState>
  );
}

// What one call sent: the template's fields as filled, or its bare messages by who speaks.
const sentBy = ({ input: { template_fields: filled, messages } }: NodeBlock): Record<string, string> =>
  Object.fromEntries(
    Object.keys(filled).length > 0
      ? Object.entries(filled).map(([key, value]) => [key, fmtValue(value, { pretty: true })])
      : messages.map(({ role, content }) => [String(role), fmtValue(content, { pretty: true })]),
  );

// A node as it ran in a round: of one that called a model several times one call is read, the newest until another is asked.
function RanNode({ node, cycle, round, onSet }: { node: PipelineViewNode; cycle: string; round: number; onSet: OnSet }) {
  const calls = useRoundNodes(cycle, round).nodes[node.id] ?? [];
  const [picked, setPicked] = useState<string | null>(null);
  const block = calls.find((c) => c.call_id === picked) ?? calls.at(-1) ?? null;
  return (
    <>
      {calls.length > 1 && block && (
        <Select
          aria-label="Which call of this node to show"
          value={block.call_id}
          options={calls.map((c, i) => ({ value: c.call_id, label: `call ${i + 1} of ${calls.length}` })).reverse()}
          onChange={setPicked}
        />
      )}
      <OptimizerNode id={node.id} cycle={cycle} sent={block ? sentBy(block) : undefined} onSet={onSet} />
      <StepOutput node={node} block={block} cycle={cycle} round={round} />
    </>
  );
}

// What a node of the optimizer is set to: its settings, and its prompt under the viewed config, whose field edits are laid
// on. Nothing of a node that takes neither.
function OptimizerNode({ id, cycle, sent, onSet }: { id: string; cycle: string | null; sent?: Record<string, string> | undefined; onSet: OnSet }) {
  const setup = shownData(useScopedPipeline("optimizer", cycle).read)?.optimizer_setup;
  if (!setup?.node_config_schema[id]?.length) return null;
  const origin = setup.prompts[id];
  const prompts: Record<string, NodePrompt> = origin ? { [id]: { fields: origin.fields, shots: [] } } : {};
  return (
    <div>
      <NodeSurface
        id={id}
        scope="optimizer"
        address={cycle}
        prompts={prompts}
        sent={sent}
        edited={origin?.edited}
        // Of one that calls a model, the call's settings lead.
        behind={origin && setup.knobs[id]}
        onApply={
          onSet &&
          (({ config }) => {
            const set = config?.pipeline_overlay?.[id];
            if (set) onSet(id, set);
          })
        }
        // A cleared field the config sets over the template drops that edit: the template shows again.
        onPrompt={onSet && ((_, field, text) => onSet(id, { [field]: text === "" && origin?.edited.includes(field) ? null : text }))}
      />
      {origin && origin.versions_declared > 1 && (
        <p className="detail-note">
          Showing prompt {origin.version} of {origin.versions_declared} this node declares.
        </p>
      )}
    </div>
  );
}
