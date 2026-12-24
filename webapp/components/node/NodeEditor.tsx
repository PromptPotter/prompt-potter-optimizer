// One node, or a whole pipeline (`node` null), as its host may change it: a check-in's draft or a branch's start.

import { SCHEMA_DESCRIPTION_PREFIX, type CapabilityMenu, type DraftPatch, type NodePrompt, type ParamIntent, type PipelineViewNode } from "@/lib/api/types";
import type { NodeScope } from "@/lib/address";
import { authoredAnswerFields, authoredOutputSchema, descriptionSubtree, nodeLockPatch, type ConfigMode } from "@/lib/derivations";
import { useNodeSchema } from "@/lib/hooks/useConnector";
import { Check, Fold } from "@/components/ui";
import { Shape, ShapeEditor } from "./AnswerShape";
import { PromptEditor } from "./PromptEditor";
import { SettingsEditor } from "./Settings";

export function NodeEditor({
  node,
  scope = "target",
  address = null,
  prompts,
  overlay,
  mode,
  capabilities,
  edited,
  banks,
  onApply,
  onConfig,
  onNarrowing,
}: {
  node: PipelineViewNode | null;
  scope?: NodeScope;
  address?: string | null;
  prompts: Record<string, NodePrompt>;
  overlay: Record<string, unknown>;
  mode: ConfigMode;
  capabilities: CapabilityMenu | undefined;
  edited?: readonly string[] | undefined;
  banks: boolean;
  onApply: (patch: DraftPatch) => void;
  onConfig?: (overlay: Record<string, Record<string, unknown>>) => void;
  onNarrowing?: (node: string, rows: ParamIntent[]) => void;
}) {
  const schema = useNodeSchema(scope, address);
  const id = node?.id;
  const author = mode === "search-space" ? onApply : undefined;
  const rows = id ? schema.config?.[id] : undefined;
  const prompted = Object.entries(schema.config ?? {}).flatMap(([n, params]) => {
    const own = params.filter((p) => p.kind === "prompt");
    return (id === undefined || n === id) && own.length > 0 ? [[n, own] as const] : [];
  });
  const lock = author && id ? (keys: readonly string[], locked: boolean) => author(nodeLockPatch(schema.config, id, keys, locked)) : undefined;

  // A registry's shape is the backend's: one written over it is ignored when the answer is read.
  const own = id ? schema.output?.[id] : undefined;
  const authored = id ? authoredOutputSchema(overlay, id) : undefined;
  const asks = rows?.find((p) => p.role === "answer_format")?.permitted.includes("json") === true;
  const authors = author !== undefined && id !== undefined && node?.kind === "llm" && rows?.some((p) => p.role === "schema_family") !== true && (authored !== undefined || (!own && asks));
  const described = (rows ?? []).filter((p) => p.kind === "description");
  const tuning = id ? schema.reach?.[id] : undefined;

  return (
    <>
      {prompted.map(([n, params]) => (
        <section key={n}>
          <h3>{prompted.length > 1 ? <span className="mono">{n}</span> : "Prompt"}</h3>
          <PromptEditor
            scope={scope}
            node={n}
            prompts={prompts}
            fields={params.map((p) => p.key)}
            edited={edited ?? []}
            banks={banks}
            locks={Object.fromEntries(params.map((p) => [p.key, p.movable_by.length === 0]))}
            onLock={lock ? (field, locked) => lock([field], locked) : undefined}
            onApply={onApply}
          />
        </section>
      ))}
      <Fold title="Model and settings" open={prompted.length === 0}>
        <SettingsEditor
          mode={mode}
          scope={scope}
          address={address}
          node={id}
          overlay={overlay}
          capabilities={capabilities}
          onApply={author}
          onChange={onConfig}
          onNarrowing={onNarrowing}
        />
      </Fold>
      {id && (
        <Fold title="The shape of its answer">
          {authors ? (
            <>
              {lock && tuning && tuning.descriptions > 0 && (
                <Check checked={tuning.descriptions_open > 0} onChange={(on) => lock(described.map((p) => p.key), !on)}>
                  The search may reword what each field is for ({tuning.descriptions_open} of {tuning.descriptions})
                </Check>
              )}
              <ShapeEditor
                schema={authored}
                answers={authoredAnswerFields(overlay, id)}
                types={own?.editable_types ?? []}
                locks={Object.fromEntries(described.map((p) => [p.key.slice(SCHEMA_DESCRIPTION_PREFIX.length), p.movable_by.length === 0]))}
                onLock={lock && ((path, locked) => lock(descriptionSubtree(described.map((p) => p.key), path), locked))}
                onChange={(next, answers) => author({ node_output: { node: id, output_schema: next, answer_fields: answers ?? null } })}
              />
            </>
          ) : (
            <Shape schema={own} />
          )}
        </Fold>
      )}
    </>
  );
}
