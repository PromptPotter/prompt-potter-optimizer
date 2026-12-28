import { useState } from "react";
import type { DraftPatch, NodePrompt } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { promptField, promptFieldsPatch } from "@/lib/derivations";
import type { NodeScope } from "@/lib/address";
import { Term } from "@/components/ui";
import { LockButton } from "./NodeConfigEditor";

function asStrings(keys: readonly string[], value: Record<string, string>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const key of keys) out[key] = value[key] ?? "";
  return out;
}

// One prompt node's loci. `fields` is the roster the node declares: its served `prompt` rows.
export function PromptFieldsEditor({
  scope,
  node,
  prompts,
  fields: keys,
  edited,
  onApply,
  asTyped = false,
  compact = false,
  locks,
  onLock,
}: {
  scope: NodeScope;
  node: string;
  prompts: Record<string, NodePrompt>;
  fields: readonly string[];
  // The fields this config sets over the optimizer's template; absent for a target prompt.
  edited?: readonly string[] | undefined;
  // Absent = read-only: the prompt as banked.
  onApply: ((patch: DraftPatch) => void) | undefined;
  // Each keystroke is handed on, to a host that keeps the text itself: its offer is asked for before a press leaves
  // the field. Unset, a field is handed on as it is left, one filed edit each.
  asTyped?: boolean | undefined;
  locks: Record<string, boolean>;
  onLock: ((field: string, locked: boolean) => void) | undefined;
  compact?: boolean | undefined;
}) {
  const readOnly = !onApply;
  const own = prompts[node];
  const value = own?.fields ?? {};
  // `ui/CommitInput`'s two latches, not CommitInput itself: every field merges into ONE patch.
  const fingerprint = JSON.stringify(asStrings(keys, value));
  const [prevFp, setPrevFp] = useState(fingerprint);
  const [sentFp, setSentFp] = useState(fingerprint);
  const [draft, setDraft] = useState<Record<string, string>>(() => asStrings(keys, value));
  if (fingerprint !== prevFp) {
    setPrevFp(fingerprint);
    setSentFp(fingerprint);
    setDraft(asStrings(keys, value));
  }
  // Never re-sends a sent value: a check-in's patch is a CommandRecord filed on its draft.
  const commit = (next: Record<string, string>) => {
    if (!onApply) return;
    const nextFp = JSON.stringify(asStrings(keys, next));
    if (nextFp === sentFp) return;
    setSentFp(nextFp);
    // A cleared field the config sets over the template drops that edit: the template shows again.
    const cleared = keys.filter((key) => edited?.includes(key) && (next[key] ?? "") === "");
    const laid = asStrings(
      keys.filter((key) => !cleared.includes(key)),
      next,
    );
    // `null`, the wire's clear, on the config alone: a target's fields replace the whole map.
    const clears = scope === "optimizer" ? cleared.map((key) => [key, null] as const) : [];
    onApply(promptFieldsPatch(scope, node, prompts, { ...laid, ...Object.fromEntries(clears) }));
  };

  const write = (key: string, text: string) => {
    const next = { ...draft, [key]: text };
    setDraft(next);
    if (asTyped) commit(next);
  };

  const fewShot = own ? own.shots.length : null;
  const rows = keys.map((key) => ({ key, ...promptField(key) }));
  const shown = compact && readOnly ? rows.filter((f) => (draft[f.key] ?? "").trim()) : rows;

  return (
    <section className={cx("prompt-editor", compact && "is-compact")}>
      <span className="prompt-editor-title">
        {readOnly ? "Prompt, as banked" : scope === "optimizer" ? "Optimizer prompt" : "Starting prompt"}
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
              <textarea
                className="prompt-field-input"
                aria-label={f.label}
                rows={compact ? 2 : (f.rows ?? 2)}
                value={draft[f.key] ?? ""}
                placeholder={f.hint ?? undefined}
                readOnly={readOnly}
                disabled={readOnly}
                onChange={(e) => write(f.key, e.target.value)}
                onBlur={() => commit(draft)}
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
