import {
  type CapabilityMenu,
  type DraftPatch,
  type NodeOutputSchema,
  type NodeReach,
  type ParamIntent,
  SCHEMA_DESCRIPTION_PREFIX,
  type PipelineViewNode,
} from "@/lib/api/types";
import { useNodeSchema } from "@/lib/hooks/useConnector";
import {
  type CandidateSearchPoint,
  type ConfigMode,
  authoredAnswerFields,
  authoredOutputSchema,
  descriptionSubtree,
  nodeLockPatch,
} from "@/lib/derivations";
import { Button } from "@/components/ui";
import type { NodeScope } from "@/lib/address";
import type { EditSubject } from "./PromptFieldsEditor";
import { PromptText } from "@/components/windows/PromptText";
import { PromptWithLibrary } from "./PromptWithLibrary";
import { LockButton, NodeConfigEditor } from "./NodeConfigEditor";
import { SchemaTreeEditor } from "./SchemaTreeEditor";

export function NodeSurface({
  node,
  point,
  overlay,
  address = null,
  label,
  mode,
  compact,
  modelCapabilities,
  promptScope = "target",
  edited,
  onApply,
  onConfigChange,
  onNarrowing,
  writtenIn = null,
}: {
  node: PipelineViewNode | null;
  // Whose pipeline the prompt rows are: an optimizer node's edit is an optimizer override.
  promptScope?: NodeScope;
  // The fields a config sets over the optimizer's template.
  edited?: readonly string[] | undefined;
  point: CandidateSearchPoint;
  // The draft's overlay (search-space) or the candidate's values — never `point.pipeline_overlay`.
  overlay: Record<string, unknown>;
  // The cycle whose pipeline's rows it reads; absent, the viewed one.
  address?: string | null;
  label?: string;
  mode: ConfigMode;
  compact?: boolean | undefined;
  modelCapabilities?: CapabilityMenu | undefined;
  onApply?: ((patch: DraftPatch) => void) | undefined;
  onConfigChange?: ((overlay: Record<string, Record<string, unknown>>) => void) | undefined;
  onNarrowing?: ((node: string, rows: ParamIntent[]) => void) | undefined;
  // The subject an edit is written in: a snippet banks there.
  writtenIn?: EditSubject | null;
}) {
  const kind = node?.kind;
  const schema = useNodeSchema(promptScope, address);
  // A node shows its own prompt; the whole pipeline shows each prompt node's, by its served `prompt` rows.
  const promptNodes = (schema.config ? Object.entries(schema.config) : [])
    .filter(([id]) => node === null || id === node.id)
    .map(([id, params]) => [id, params.filter((p) => p.kind === "prompt")] as const)
    .filter(([, params]) => params.length > 0);
  // Absent from the served map = no contract declared, distinct from a declared-null one.
  const ownOutput = node && schema.output ? schema.output[node.id] : undefined;
  const nodeOutput = node
    ? ownOutput === undefined
      ? null
      : { [node.id]: ownOutput }
    : schema.output;


  // A registry schema (`schema_family`) is the backend's: an inline one over it is ignored at parse.
  const nodeId = node?.id;
  const author = mode === "search-space" ? onApply : undefined;
  const authored = nodeId ? authoredOutputSchema(overlay, nodeId) : undefined;
  const rows = nodeId ? schema.config?.[nodeId] : undefined;
  const toggle = rows?.find((p) => p.role === "answer_format");
  const asksForSchema = toggle?.permitted.includes("json") === true;
  const onAuthor =
    author &&
    nodeId &&
    kind === "llm" &&
    rows?.some((p) => p.role === "schema_family") !== true &&
    (authored !== undefined || (!ownOutput && asksForSchema))
      ? (next: Record<string, unknown>, answers?: string[]) =>
          author({
            node_output: { node: nodeId, output_schema: next, answer_fields: answers ?? null },
          })
      : undefined;
  const lockKeys =
    author && nodeId
      ? (keys: readonly string[], locked: boolean) =>
          author(nodeLockPatch(schema.config, nodeId, keys, locked))
      : undefined;
  const ofKind = (kind: string) => (rows ?? []).filter((p) => p.kind === kind);
  const locksOf = (kind: string, prefix = "") =>
    Object.fromEntries(
      ofKind(kind).map((p) => [p.key.slice(prefix.length), p.movable_by.length === 0]),
    );
  const described = ofKind("description").map((p) => p.key);
  const tree: ContractTree = {
    tuning: nodeId ? schema.reach?.[nodeId] : undefined,
    types: ownOutput?.editable_types ?? [],
    authored,
    answers: nodeId ? authoredAnswerFields(overlay, nodeId) : undefined,
    locks: lockKeys ? locksOf("description", SCHEMA_DESCRIPTION_PREFIX) : undefined,
    onLock: lockKeys
      ? (path: string, locked: boolean) => lockKeys(descriptionSubtree(described, path), locked)
      : undefined,
    onAuthor,
  };

  return (
    <>
      {label ? <p className="setup-preview-sub">{label}</p> : null}

      {promptNodes.map(([name, params]) =>
        onApply ? (
          <PromptWithLibrary
            key={name}
            scope={promptScope}
            node={name}
            edited={edited}
            prompts={point.origin_prompts}
            fields={params.map((p) => p.key)}
            compact={compact}
            onApply={onApply}
            writtenIn={writtenIn}
            locks={Object.fromEntries(params.map((p) => [p.key, p.movable_by.length === 0]))}
            onLock={lockKeys ? (field, locked) => lockKeys([field], locked) : undefined}
          />
        ) : point.origin_prompts[name] ? (
          <section key={name} className="node-prompt">
            <h3>{promptNodes.length > 1 ? `The prompt of ${name}` : "Its prompt"}</h3>
            <PromptText prompts={{ [name]: point.origin_prompts[name] }} before={null} />
          </section>
        ) : null,
      )}

      <NodeConfigEditor
        mode={mode}
        scope={promptScope}
        address={address}
        node={node?.id}
        overlay={overlay}
        compact={compact}
        modelCapabilities={modelCapabilities}
        onApply={author}
        onChange={onConfigChange}
        onNarrowing={onNarrowing}
        keysAskedElsewhere={onAuthor && authored ? described : undefined}
      />

      {compact ? (
        <details className="node-output-fold">
          <summary>The shape of its answer</summary>
          <OutputContract schema={nodeOutput} {...tree} />
        </details>
      ) : (
        <OutputContract schema={nodeOutput} {...tree} />
      )}
    </>
  );
}

type AuthorSchema = (schema: Record<string, unknown>, answers?: string[]) => void;

interface ContractTree {
  // Served (`NodeReach`): how many of the node's descriptions the search may tune.
  tuning: NodeReach | undefined;
  types: readonly string[];
  authored: Record<string, unknown> | undefined;
  answers: string[] | undefined;
  locks: Record<string, boolean> | undefined;
  onLock: ((path: string, locked: boolean) => void) | undefined;
  onAuthor: AuthorSchema | undefined;
}

function OutputContract({
  schema,
  onAuthor,
  ...tree
}: {
  schema: Record<string, NodeOutputSchema | null> | null;
} & ContractTree) {
  const entries = Object.entries(schema ?? {});
  const nodes = entries
    .map(([node, out]) => [node, out?.contract ?? []] as const)
    .filter(([, fields]) => fields.length > 0);
  // `null` = the read has not landed, and the config editor above already says so.
  if (schema === null) return null;
  if (onAuthor) return <SchemaAuthor {...tree} onAuthor={onAuthor} />;
  if (nodes.length === 0) {
    return (
      <p className="config-hint">
        {entries.length === 1
          ? "It answers in free text, and the answer is read out of it."
          : "Every step answers in free text."}
      </p>
    );
  }

  return (
    <div className="node-output-schema">
      <span className="node-output-title">The shape of its answer</span>
      {nodes.map(([node, fields]) => (
        <dl key={node} className="node-output-list" aria-label={`${node} output schema`}>
          {fields.map((f) => (
            <div key={f.path} className="node-output-row" data-depth={f.depth}>
              <dt className="node-output-field">
                <code>{f.name}</code>
                {f.required && (
                  <span className="node-output-req" title="Required">
                    *
                  </span>
                )}
              </dt>
              <dd className="node-output-desc">
                {f.type && <span className="node-output-type">{f.type}</span>}
                {f.limit && <span className="node-output-limit">{f.limit}</span>}
                {f.enums.length > 0 && (
                  <span className="node-output-enum">{f.enums.join(" · ")}</span>
                )}
                {f.description}
              </dd>
            </div>
          ))}
        </dl>
      ))}
    </div>
  );
}

// Reasoning first, so it is in context before the answer.
const STARTER = {
  type: "object",
  properties: {
    reasoning: { type: "string", description: "" },
    answer: { type: "string", description: "" },
  },
};

function SchemaAuthor({
  tuning,
  types,
  authored,
  answers,
  locks,
  onLock,
  onAuthor,
}: Omit<ContractTree, "onAuthor"> & { onAuthor: AuthorSchema }) {
  return (
    <div className="node-output-schema">
      <div className="schema-head">
        <span className="node-output-title">The shape of its answer</span>
        {onLock && tuning && tuning.descriptions > 0 ? (
          <>
            <LockButton
              locked={tuning.descriptions_open === 0}
              onClick={() => onLock("", tuning.descriptions_open > 0)}
            />
            <small className="config-hint">
              {tuning.descriptions_open}/{tuning.descriptions} descriptions the search may change
            </small>
          </>
        ) : null}
      </div>
      {authored ? (
        <SchemaTreeEditor
          schema={authored}
          answers={answers}
          types={types}
          locks={onLock ? locks : undefined}
          onLock={onLock}
          onChange={onAuthor}
        />
      ) : (
        <Button className="schema-add" onClick={() => onAuthor(STARTER)}>
          Define the structure
        </Button>
      )}
    </div>
  );
}
