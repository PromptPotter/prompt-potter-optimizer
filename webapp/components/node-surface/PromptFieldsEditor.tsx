import type { ReactNode } from "react";
import type { NodePrompt } from "@/lib/api/types";
import { promptField } from "@/lib/derivations";
import { Part, type PartProps } from "@/components/searchpoint/Part";
import { CommitInput, Term } from "@/components/ui";
import { LockButton } from "./NodeConfigEditor";

// What a run knows of a prompt: each field's line with what became of it, the fields it lost among them.
export interface ToldPrompt {
  lost: readonly string[];
  line: (field: string, given: PartProps) => ReactNode;
}

// One prompt node's fields, a line each: those the node declares (its served `prompt` rows), then each element this
// prompt adds beside them. Read, only those that hold a text. One a call filled reads as *sent*, its own text under it.
export function PromptFieldsEditor({
  title,
  node,
  prompt,
  sent = {},
  fields: keys,
  told,
  edited,
  onEdit,
  locks,
  onLock,
}: {
  title: string;
  node: string;
  prompt: NodePrompt | undefined;
  sent?: Record<string, string> | undefined;
  fields: readonly string[];
  told: ToldPrompt | undefined;
  // The fields this config sets over the optimizer's template; absent for a target prompt.
  edited?: readonly string[] | undefined;
  // Absent = read-only: the prompt as banked.
  onEdit: ((field: string, text: string) => void) | undefined;
  locks: Record<string, boolean>;
  onLock: ((field: string, locked: boolean) => void) | undefined;
}) {
  const value = prompt?.fields ?? {};
  const shots = prompt?.shots ?? [];
  const lost = told?.lost ?? [];
  const rows = [...new Set([...Object.keys(sent), ...keys, ...Object.keys(value), ...lost])].filter(
    (key) => onEdit !== undefined || lost.includes(key) || !!(sent[key] ?? value[key])?.trim(),
  );
  return (
    <section>
      <h3 className="text-title-xs">{title}</h3>
      {rows.map((key) => {
        const { label, hint, rows: tall } = promptField(key);
        // A field its node sets nowhere is blank.
        const written = value[key] ?? "";
        const text = sent[key] ?? written;
        const locked = locks[key];
        const editor = onEdit && (
          <CommitInput
            className="prompt-field-input"
            aria-label={label}
            rows={tall ?? 2}
            value={written}
            spellCheck
            placeholder={hint ?? undefined}
            onCommit={(typed) => onEdit(key, typed)}
          />
        );
        const filled = text !== written;
        const given: PartProps = {
          label,
          text,
          beside: (
            <>
              {locked !== undefined && <LockButton locked={locked} readOnly={!onLock} onClick={() => onLock?.(key, !locked)} />}
              {edited?.includes(key) && (
                <Term
                  className="prompt-field-edited"
                  content={`This config sets ${label.toLowerCase()} over the template, as nodes.${node}.config.${key}.`}
                >
                  edited
                </Term>
              )}
              <span className="text-dim-xs ellipsis">{text.slice(0, 300) || hint}</span>
            </>
          ),
          children: filled ? undefined : editor,
          more: filled && (
            <Part label="as written" text={written} beside={<span className="text-dim-xs ellipsis">before the round filled its {"{{slots}}"}</span>}>
              {editor}
            </Part>
          ),
        };
        return told?.line(key, given) ?? <Part key={key} {...given} />;
      })}
      {rows.length === 0 && <p className="text-dim-sm">No text of its own: it runs the prompt it was shipped with.</p>}
      {!told && shots.length > 0 && (
        <p className="text-dim-xs">
          + {shots.length} shot{shots.length === 1 ? "" : "s"} (kept as-is)
        </p>
      )}
    </section>
  );
}
