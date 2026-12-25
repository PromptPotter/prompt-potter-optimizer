import { useImperativeHandle, useMemo, useState, type DragEvent, type Ref } from "react";
import { libraryRead } from "@/lib/api";
import type { DraftPatch, NodePrompt, SnippetVersion } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import {
  snippetSupersedes,
  type KnownSnippet,
  promptField,
  promptFieldsPatch,
  withSnippet,
} from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { PromptSegments } from "./PromptSegments";
import type { NodeScope } from "@/lib/address";
import { endSnippetDrag, useDraggedSnippet } from "@/lib/state/snippet-drag";
import { Term } from "@/components/ui";
import { LockButton } from "./NodeConfigEditor";

function asStrings(keys: readonly string[], value: Record<string, string>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const key of keys) out[key] = value[key] ?? "";
  return out;
}

// A JSON body or a fenced block reads by its columns: it takes the monospace face.
const STRUCTURED = /^\s*[{[]|```/;

// A snippet tapped in a library lands as a drop does: after the field's own text, committed at once.
export interface PromptFieldsHandle {
  insert: (field: string, text: string) => void;
}

// One prompt node's loci. `fields` is the roster the node declares: its served `prompt` rows.
export function PromptFieldsEditor({
  ref,
  target,
  onTarget,
  scope,
  node,
  prompts,
  fields: keys,
  edited,
  onApply,
  asTyped = false,
  compact = false,
  folded = false,
  locks,
  onLock,
}: {
  ref?: Ref<PromptFieldsHandle> | undefined;
  // The field a tapped snippet lands in, marked on its row; opening or focusing a field picks it.
  target?: string | null | undefined;
  onTarget?: ((field: string) => void) | undefined;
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
  // Each field one line, its first, opening to its box.
  folded?: boolean | undefined;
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
  // Every library snippet, the account's banked edits among them, is read back out of the text.
  const libraryState = useRead(libraryRead());
  // Framing only, drawn nowhere: a revalidating library keeps the snippets it framed.
  const library = shownData(libraryState);
  const served = useMemo<KnownSnippet[]>(
    () =>
      library === null
        ? []
        : library.snippets.map((s) => ({
            text: s.text,
            id: s.id,
            supersedes: snippetSupersedes(s),
          })),
    [library],
  );
  // Typed since the last bank, by field: framed until the served library holds it, and never in
  // another field.
  const [typed, setTyped] = useState<Record<string, readonly KnownSnippet[]>>({});
  const unbanked = (key: string, all = typed): KnownSnippet[] =>
    (all[key] ?? []).filter((e) => !served.some((s) => s.text === e.text));
  const knownIn = (key: string): KnownSnippet[] => [...served, ...unbanked(key)];
  // The edits the patch carries: the server checks each against its text and banks it as the
  // next version of the snippet it was typed over (`EditDraftPatch.snippet_versions`).
  const versionsIn = (next: Record<string, string>, all: typeof typed): SnippetVersion[] =>
    keys.flatMap((key) =>
      unbanked(key, all).flatMap((e) =>
        e.supersedes !== null && (next[key] ?? "").includes(e.text)
          ? [{ supersedes: e.supersedes, text: e.text }]
          : [],
      ),
    );
  const dragged = useDraggedSnippet();
  const droppable = !readOnly && dragged !== null;

  // Never re-sends a sent value: a check-in's patch is a CommandRecord filed on its draft.
  const commit = (next: Record<string, string>, all = typed) => {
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
    const versions = versionsIn(next, all);
    onApply({
      ...promptFieldsPatch(scope, node, prompts, { ...laid, ...Object.fromEntries(clears) }),
      ...(versions.length > 0 ? { snippet_versions: versions } : {}),
    });
  };

  const write = (key: string, text: string, edit?: { was: KnownSnippet; text: string }) => {
    const next = { ...draft, [key]: text };
    const all = edit
      ? {
          ...typed,
          [key]: [
            ...(typed[key] ?? []).filter((e) => e.text !== edit.was.text),
            { text: edit.text, id: null, supersedes: edit.was.id ?? edit.was.supersedes },
          ],
        }
      : typed;
    setDraft(next);
    setTyped(all);
    if (asTyped) commit(next, all);
  };

  // A drop is an edit committed at once: the field takes the snippet after its own text.
  const land = (key: string, snippet: string) => {
    if (readOnly) return;
    const next = { ...draft, [key]: withSnippet(draft[key] ?? "", snippet) };
    setDraft(next);
    commit(next);
  };
  useImperativeHandle(ref, () => ({ insert: land }));
  const drop = (key: string) => (e: DragEvent<HTMLElement>) => {
    if (!droppable) return;
    e.preventDefault();
    land(key, dragged.text);
    endSnippetDrag();
  };

  const fewShot = own ? own.shots.length : null;
  const rows = keys.map((key) => ({ key, ...promptField(key) }));
  const shown = compact && readOnly ? rows.filter((f) => (draft[f.key] ?? "").trim()) : rows;

  return (
    <section className={cx("prompt-editor", compact && "is-compact", folded && "is-folded")}>
      <span className="prompt-editor-title">
        {readOnly ? "Prompt, as banked" : scope === "optimizer" ? "Optimizer prompt" : "Starting prompt"}
        {Object.keys(prompts).length > 1 ? <code className="opt-detail-id">{node}</code> : null}
      </span>
      <div className="prompt-editor-grid">
        {shown.map((f) => {
          const locked = locks[f.key];
          const suited = dragged?.suits.some((part) => part === f.key) === true;
          const text = draft[f.key] ?? "";
          const label = (
            <span className="prompt-field-label">
              {f.label}
              {target === f.key ? <span className="prompt-field-target">inserts here</span> : null}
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
          );
          // One shape whatever the text holds, so typing never remounts the box under the caret.
          const box = (
            <div
              className={cx("prompt-field-blocks", droppable && (suited ? "is-suited" : "is-unsuited"))}
              onFocus={onTarget ? () => onTarget(f.key) : undefined}
              // Moving between the field's own boxes is no blur of the field.
              onBlur={(e) => {
                if (!e.currentTarget.contains(e.relatedTarget)) commit(draft);
              }}
              onDragOver={(e) => {
                if (!droppable) return;
                e.preventDefault();
                e.dataTransfer.dropEffect = "copy";
              }}
              onDrop={drop(f.key)}
            >
              <PromptSegments
                label={f.label}
                text={text}
                known={knownIn(f.key)}
                library={library}
                rows={compact ? 2 : (f.rows ?? 2)}
                placeholder={f.hint ?? undefined}
                structured={folded && STRUCTURED.test(text)}
                readOnly={readOnly}
                onText={(v, edit) => write(f.key, v, edit)}
              />
            </div>
          );
          if (folded) {
            const isTarget = target === f.key;
            return (
              <details
                key={f.key}
                className={cx("prompt-field-fold", isTarget && "is-target")}
                onToggle={(e) => {
                  if (e.currentTarget.open) onTarget?.(f.key);
                }}
              >
                <summary>
                  {label}
                  <span className={cx("prompt-field-first", !text.trim() && "is-empty")}>
                    {text.trim() ? text.trim().split("\n", 1)[0] : "empty"}
                  </span>
                </summary>
                {box}
              </details>
            );
          }
          return (
            // A div, not a label: the lock beside the name must not join the box's accessible name.
            <div key={f.key} className="prompt-field">
              {label}
              {box}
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
