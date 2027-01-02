import { NODE_KIND_INFO } from "@/lib/api/types";
import { nodeOfKey } from "@/lib/address";
import { draftPrompts, interiorNodes, promptEdit } from "@/lib/derivations";
import { useScopedPipeline, useScopeName } from "@/lib/hooks/useConnector";
import { usePoint } from "@/lib/hooks/usePoint";
import { useCheckinDraft, useIngest } from "@/lib/state/ingest-flow";
import { useViewed } from "@/lib/state/workspace";
import { CandidatePane } from "@/components/searchpoint/CandidatePane";
import { Pane } from "@/components/ui";
import { NodeSurface } from "./NodeSurface";
import { StepNodes } from "./StepNodes";

// One node. A run's is read as the candidate at the chosen point runs it, a check-in's is written on its draft, and one of
// the optimizer's is read with the step it runs in.
export function NodePane({ of }: { of: string }) {
  const { id, scope } = nodeOfKey(of)!;
  const authored = useCheckinDraft() !== null;
  const viewed = useViewed()?.address ?? null;
  const { arm } = usePoint();
  const scopeName = useScopeName(scope);
  const { read, pipeline } = useScopedPipeline(scope);
  const node = interiorNodes(pipeline?.view).find((n) => n.id === id);
  if (scope === "target" && !authored) return <CandidatePane of={arm?.address ?? ""} node={id} />;
  return (
    <Pane
      name={
        <>
          {node && <span className="text-dim">{NODE_KIND_INFO[node.kind].label} ›</span>} {id}
        </>
      }
      toolbar={<span className="tag">{scopeName}</span>}
      read={read}
      subject="this node's pipeline"
      unasked="No campaign or check-in is viewed, so no pipeline holds this node."
    >
      {scope === "optimizer" ? <StepNodes step={node?.step ?? id} cycle={authored ? null : viewed} round={null} /> : <DraftNode id={id} />}
    </Pane>
  );
}

// A node of the open check-in, edited on its draft.
export function DraftNode({ id }: { id: string }) {
  const { applyPatch } = useIngest();
  const draft = useCheckinDraft();
  // The rounds a rewind keeps carry their own node settings and prompts.
  const steers = !draft?.fork?.keep_rounds;
  return (
    <NodeSurface
      id={id}
      prompts={draftPrompts(draft?.held.origin_prompts ?? {})}
      onApply={steers ? applyPatch : undefined}
      onPrompt={steers ? (...edit) => applyPatch(promptEdit(...edit)) : undefined}
    />
  );
}
