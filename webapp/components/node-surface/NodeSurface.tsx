import {
  type DraftPatch,
  type NodeConfigParam,
  type NodeOutputSchema,
  type NodePrompt,
  type NodeReach,
  SCHEMA_DESCRIPTION_PREFIX,
} from "@/lib/api/types";
import { useScopedPipeline } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import { useCheckinDraft } from "@/lib/state/ingest-flow";
import {
  authoredAnswerFields,
  authoredOutputSchema,
  descriptionSubtree,
  interiorNodes,
  nodeLockPatch,
} from "@/lib/derivations";
import { Part } from "@/components/searchpoint/Part";
import { Button } from "@/components/ui";
import type { NodeScope } from "@/lib/address";
import { PromptFieldsEditor, type ToldPrompt } from "./PromptFieldsEditor";
import { LockButton, NodeConfigEditor } from "./NodeConfigEditor";
import { SchemaTreeEditor } from "./SchemaTreeEditor";

// THE view of what a node is set to, as the pipeline at *address* runs it, and the editor of it: its settings, its prompt
// a line a part, its structured output.
export function NodeSurface({
  id,
  scope = "target",
  address = null,
  prompts,
  sent,
  edited,
  told,
  folded,
  behind,
  onApply,
  onPrompt,
}: {
  id: string;
  // Whose pipeline it reads: an optimizer node's edit is an optimizer override.
  scope?: NodeScope;
  // The cycle or the candidate whose pipeline it reads; absent, the viewed one's or the check-in's.
  address?: string | null;
  prompts: Record<string, NodePrompt>;
  // Its prompt's texts as one call sent them.
  sent?: Record<string, string> | undefined;
  // The fields a config sets over the optimizer's template.
  edited?: readonly string[] | undefined;
  told?: ToldPrompt | undefined;
  // What its settings say in one line, folded behind it; absent, they stand open.
  folded?: string | undefined;
  // Those of its settings folded behind the others, by key.
  behind?: readonly string[] | undefined;
  // Absent, its settings are read-only.
  onApply?: ((patch: DraftPatch) => void) | undefined;
  // One field of one node's prompt, as typed; absent, the prompt is read-only.
  onPrompt?: ((node: string, field: string, text: string) => void) | undefined;
}) {
  const { read, pipeline } = useScopedPipeline(scope, address);
  const runs = scope === "target" ? (shownData(read)?.params ?? {}) : {};
  const rows = pipeline?.node_config_schema[id] ?? [];
  const output = pipeline?.node_output_schema[id];

  // A registry schema (`schema_family`) is the backend's: an inline one over it is ignored at parse.
  const authored = authoredOutputSchema(runs, id);
  const toggle = rows.find((p) => p.role === "answer_format");
  const asksForSchema = toggle?.permitted.includes("json") === true;
  const draft = useCheckinDraft();
  const narrows = scope === "target";
  const onAuthor =
    onApply &&
    narrows &&
    // A fork answers in its campaign's own form.
    draft?.fork === null &&
    interiorNodes(pipeline?.view).some((n) => n.id === id && n.kind === "llm") &&
    !rows.some((p) => p.role === "schema_family") &&
    (authored !== undefined || (!output && asksForSchema))
      ? (next: Record<string, unknown>, answers?: string[]) =>
          onApply({
            node_output: { node: id, output_schema: next, answer_fields: answers ?? null },
          })
      : undefined;
  const lockKeys =
    narrows && onApply ? (keys: readonly string[], locked: boolean) => onApply(nodeLockPatch(id, rows, keys, locked)) : undefined;
  const ofKind = (kind: string) => rows.filter((p) => p.kind === kind);
  const fields = ofKind("prompt");
  const locksOf = (of: NodeConfigParam[], prefix = "") =>
    Object.fromEntries(of.filter((p) => p.lockable).map((p) => [p.key.slice(prefix.length), p.movable_by.length === 0]));
  const described = ofKind("description").map((p) => p.key);
  const tree: ContractTree = {
    tuning: pipeline?.reach[id],
    types: output?.editable_types ?? [],
    authored,
    answers: authoredAnswerFields(runs, id),
    locks: lockKeys ? locksOf(ofKind("description"), SCHEMA_DESCRIPTION_PREFIX) : undefined,
    onLock: lockKeys
      ? (path: string, locked: boolean) => lockKeys(descriptionSubtree(described, path), locked)
      : undefined,
    onAuthor,
  };

  const settings = (
    <NodeConfigEditor
      node={id}
      read={read}
      pipeline={pipeline}
      onApply={onApply}
      narrows={narrows}
      behind={behind}
      keysAskedElsewhere={onAuthor && authored ? described : undefined}
    />
  );
  const yours = draft?.held.field_provenance["origin_prompts"] === "confirmed";
  const contract = output?.contract ?? [];

  return (
    <div className="stack-10">
      {folded === undefined ? settings : <Part label="Settings" beside={<span className="text-dim-xs ellipsis">{folded}</span>}>{settings}</Part>}

      {fields.length > 0 && (
        <PromptFieldsEditor
          title={sent ? "Prompt, as sent" : scope === "optimizer" ? "Optimizer prompt" : draft === null ? "Prompt" : yours ? "Your prompt, as it stands" : "Starting prompt"}
          node={id}
          prompt={prompts[id]}
          sent={sent}
          fields={fields.map((p) => p.key)}
          told={told}
          edited={edited}
          onEdit={onPrompt && ((field, text) => onPrompt(id, field, text))}
          locks={narrows ? locksOf(fields) : {}}
          onLock={lockKeys && ((field, locked) => lockKeys([field], locked))}
        />
      )}

      {/* Absent from the served map, no contract is declared, distinct from a declared-null one. */}
      {output !== undefined && narrows && <OutputContract contract={contract} {...tree} />}
      {!narrows && contract.length > 0 && (
        <Part label="Answer shape" beside={<span className="text-dim-xs ellipsis">{contract.flatMap((f) => (f.depth === 0 ? f.name : [])).join(", ")}</span>}>
          <OutputContract contract={contract} {...tree} />
        </Part>
      )}
    </div>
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

function OutputContract({ contract, onAuthor, ...tree }: Pick<NodeOutputSchema, "contract"> & ContractTree) {
  if (onAuthor) return <SchemaAuthor {...tree} onAuthor={onAuthor} />;
  if (contract.length === 0) {
    return <p className="config-hint">No structured output — this node answers in free text, and the matcher reads the answer out of it.</p>;
  }

  return (
    <div className="stack-4">
      <span className="text-title-xs">Structured output</span>
      <dl className="stack-3" aria-label="Output schema">
        {contract.map((f) => (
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
              {f.enums.length > 0 && <span className="node-output-enum">{f.enums.join(" · ")}</span>}
              {f.description}
            </dd>
          </div>
        ))}
      </dl>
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
    <div className="stack-4">
      <div className="schema-head">
        <span className="text-title-xs">Structured output</span>
        {onLock && tuning && tuning.descriptions > 0 ? (
          <>
            <LockButton
              locked={tuning.descriptions_open === 0}
              readOnly={false}
              onClick={() => onLock("", tuning.descriptions_open > 0)}
            />
            <small className="config-hint">
              {tuning.descriptions_open}/{tuning.descriptions} descriptions tunable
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
