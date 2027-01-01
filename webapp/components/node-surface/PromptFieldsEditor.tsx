import type { NodePrompt } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { promptField } from "@/lib/derivations";
import type { NodeScope } from "@/lib/address";
import { CommitInput, Term } from "@/components/ui";
import { LockButton } from "./NodeConfigEditor";

// One prompt node's loci: `fields`, the roster the node declares (its served `prompt` rows), then each element this
// prompt adds beside it.
export function PromptFieldsEditor({
  scope,
  node,
  prompts,
  yours,
  fields: keys,
  edited,
  onEdit,
  compact = false,
  locks,
  onLock,
}: {
  scope: NodeScope;
  node: string;
  prompts: Record<string, NodePrompt>;
  // A check-in's prompt a person typed or brought.
  yours: boolean;
  fields: readonly string[];
  // The fields this config sets over the optimizer's template; absent for a target prompt.
  edited?: readonly string[] | undefined;
  // Absent = read-only: the prompt as banked.
  onEdit: ((field: string, text: string) => void) | undefined;
  locks: Record<string, boolean>;
  onLock: ((field: string, locked: boolean) => void) | undefined;
  compact?: boolean | undefined;
}) {
  const readOnly = !onEdit;
  const own = prompts[node];
  const value = own?.fields ?? {};
  const fewShot = own ? own.shots.length : null;
  const added = Object.keys(value).filter((key) => !keys.includes(key));
  const rows = [...keys, ...added].map((key) => ({ key, ...promptField(key) }));
  const shown = compact && readOnly ? rows.filter((f) => value[f.key]?.trim()) : rows;

  return (
    <section className={cx("prompt-editor", compact && "is-compact")}>
      <span className="prompt-editor-title">
        {readOnly ? "Prompt, as banked" : scope === "optimizer" ? "Optimizer prompt" : yours ? "Your prompt, as it stands" : "Starting prompt"}
        {Object.keys(prompts).length > 1 ? <code className="opt-detail-id">{node}</code> : null}
      </span>
      <div className="prompt-editor-grid">
        {shown.map((f) => {
          const locked = locks[f.key];
          return (
            // A div, not a label: the lock beside the name must not join the box's accessible name.
            <div key={f.key} className="prompt-field">
              <span className="prompt-field-label">
                {f.label}
                {edited?.includes(f.key) ? (
                  <Term
                    className="prompt-field-edited"
                    content={`This config sets ${f.label.toLowerCase()} over the template, as nodes.${node}.config.${f.key}.`}
                  >
                    edited
                  </Term>
                ) : null}
                {onLock && locked !== undefined ? (
                  <LockButton
                    locked={locked}
                    readOnly={readOnly}
                    onClick={() => onLock(f.key, !locked)}
                  />
                ) : null}
              </span>
              <CommitInput
                className="prompt-field-input"
                aria-label={f.label}
                rows={compact ? 2 : (f.rows ?? 2)}
                // A field its node sets nowhere is blank.
                value={value[f.key] ?? ""}
                spellCheck
                placeholder={f.hint ?? undefined}
                readOnly={readOnly}
                disabled={readOnly}
                onCommit={(text) => onEdit?.(f.key, text)}
              />
            </div>
          );
        })}
      </div>
      {fewShot !== null && fewShot > 0 ? (
        <p className="prompt-editor-fewshot">
          + {fewShot} shot{fewShot === 1 ? "" : "s"} (kept as-is)
        </p>
      ) : null}
    </section>
  );
}
