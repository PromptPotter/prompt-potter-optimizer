import type { ReactNode } from "react";
import type { DraftCampaignWire } from "@/lib/api/types";
import { CopyButton, ReadState, Select } from "@/components/ui";
import { PipelineFlow } from "@/components/pipeline/PipelineFlow";
import { NodeSurface } from "@/components/node-surface/NodeSurface";
import { draftPrompts, interiorNodes, promptEdit } from "@/lib/derivations";
import { useConnector } from "@/lib/hooks/useConnector";
import { useIngest } from "@/lib/state/ingest-flow";

function stepCount(n: number): string {
  return n === 1 ? "1 step" : `${n} steps`;
}

export function pipelineLabel(draft: DraftCampaignWire): string {
  return `${draft.mode ?? "custom"} · ${stepCount(draft.active_steps.length)}`;
}

// A node picked here opens the `node` view; a Mode sends its name, which the server maps to the chain.
export function PipelineSetupSection({
  draft,
  children,
}: {
  draft: DraftCampaignWire;
  // What the chosen mode needs, shown under its description and above the node editor.
  children: ReactNode;
}) {
  const { applyPatch } = useIngest();
  const read = useConnector();
  const single = draft.active_steps.length === 1;
  // The rounds a rewind keeps carry their own node settings and prompts.
  const steers = !draft.fork?.keep_rounds;

  return (
    <ReadState read={read} subject="this check-in's pipeline" className="mech-empty">
      {(pipeline) => {
        const llmNode =
          interiorNodes(pipeline.view).find((n) => n.kind === "llm" && draft.active_steps.includes(n.id)) ?? null;
        // What each node runs, the dataset's own declaration and the draft's edits laid on.
        const overlay = pipeline.params;
        return (
          <>
            <p>
              {draft.connectors.length > 1 ? (
                <label>
                  Answered by{" "}
                  <Select
                    value={pipeline.connector}
                    options={draft.connectors.map((c) => ({ value: c.name, label: `${c.name} · ${c.says}` }))}
                    onChange={(name) => applyPatch({ connector: name })}
                  />
                </label>
              ) : null}{" "}
              {draft.modes.length > 0 ? (
                <label>
                  Mode{" "}
                  <Select
                    value={draft.mode ?? ""}
                    options={draft.modes.map((m) => ({
                      value: m.name,
                      label: `${m.name} · ${stepCount(m.steps.length)}`,
                      disabled: !m.pickable,
                    }))}
                    onChange={(name) => applyPatch({ mode: name })}
                  />
                </label>
              ) : null}{" "}
              <CopyButton
                data={{
                  active_steps: draft.active_steps,
                  resolved_params: overlay,
                  prompts: draft.held.origin_prompts,
                }}
                title="Copy this origin as JSON"
              />
            </p>

            {children}

            {single ? (
              llmNode ? (
                <NodeSurface
                  node={llmNode}
                  prompts={draftPrompts(draft.held.origin_prompts)}
                  overlay={overlay}
                  onApply={steers ? applyPatch : undefined}
                  onPrompt={steers ? (...edit) => applyPatch(promptEdit(...edit)) : undefined}
                />
              ) : (
                <small className="config-hint">This pipeline serves no LLM node.</small>
              )
            ) : (
              <PipelineFlow
                layer={{
                  pipeline,
                  read,
                  connector: pipeline.connector,
                  scope: "target",
                  nestsNode: null,
                }}
                tone="neutral"
              />
            )}
          </>
        );
      }}
    </ReadState>
  );
}
