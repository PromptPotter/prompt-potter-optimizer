// A prompt written field by field. A phrase out of the library keeps its frame, and an edit typed over it is
// banked as its next version.

import { useMemo, useState } from "react";
import { libraryRead } from "@/lib/api";
import type { DraftPatch, LibrarySnippet, NodePrompt, SnippetVersion } from "@/lib/api/types";
import type { NodeScope } from "@/lib/address";
import { freeText, joinSegments, promptField, promptFieldLabel, promptFieldsPatch, segmentPrompt, snippetSource, snippetSupersedes, withFreeText, withSnippet, withSnippetText, type KnownSnippet } from "@/lib/derivations";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { Button, Check, Dialog, FailureLine, Fold, ReadState, Rows, Segments } from "@/components/ui";

const strings = (keys: readonly string[], value: Record<string, string>) => Object.fromEntries(keys.map((k) => [k, value[k] ?? ""]));
const lines = (text: string, least: number) => Math.min(18, Math.max(least, text.split("\n").reduce((n, l) => n + 1 + Math.floor(l.length / 60), 0)));

function Boxes({ label, text, known, sourceOf, rows, hint, onText, onEdit }: { label: string; text: string; known: readonly KnownSnippet[]; sourceOf: (k: KnownSnippet) => string | null; rows: number; hint: string | null; onText: (t: string) => void; onEdit: (was: KnownSnippet, t: string) => void }) {
  const parts = segmentPrompt(text, known);
  const framed = parts.length > 1;
  // A dropped phrase takes one of the two newlines that stood it on its own lines.
  const remove = (i: number) => {
    const [left, right] = [joinSegments(parts.slice(0, i)), joinSegments(parts.slice(i + 1))];
    onText(left.endsWith("\n") ? left.slice(0, -1) + right : left + (right.startsWith("\n") ? right.slice(1) : right));
  };
  return parts.map((s, i) => {
    if (s.kind === "free") {
      const value = freeText(s);
      return (
        <textarea key={`f${i}`} aria-label={framed ? `${label}, text` : label} rows={lines(value, framed ? 1 : rows)} value={value} placeholder={framed ? "…" : (hint ?? undefined)} onChange={(e) => onText(joinSegments(parts.map((x, j) => (j === i ? withFreeText(s, e.target.value) : x))))} />
      );
    }
    const source = sourceOf(s.snippet);
    return (
      <div key={`s${i}`} className="sheet">
        <div className="doc-nav">
          <small className="quiet">{s.snippet.supersedes === null ? "" : "Your edit of a phrase from "}{source ?? "the library"}</small>
          <Button variant="plain" onClick={() => remove(i)}>Remove</Button>
        </div>
        <textarea
          aria-label={`${label}, phrase from ${source ?? "the library"}`}
          rows={lines(s.text, 1)}
          value={s.text}
          onChange={(e) => {
            if (e.target.value.trim() === "") return remove(i);
            onEdit(s.snippet, e.target.value);
            onText(joinSegments(withSnippetText(parts, i, e.target.value)));
          }}
        />
      </div>
    );
  });
}

const PAGE = 30;

function Library({ field, onPick, onClose }: { field: string; onPick: (s: LibrarySnippet) => void; onClose: () => void }) {
  const read = useRead(libraryRead());
  const [query, setQuery] = useState("");
  const [fits, setFits] = useState<"part" | "all">("part");
  const [source, setSource] = useState<string | null>(null);
  return (
    <Dialog open title={`A phrase for ${promptFieldLabel(field).toLowerCase()}`} onClose={onClose}>
      <ReadState read={read} subject="the library">
        {(library) => {
          const name = (id: string) => library.sources.find((x) => x.id === id)?.short_title ?? id;
          const known = library.parts.some((p) => p === field);
          const q = query.trim().toLowerCase();
          const sources = [...new Set(library.snippets.map(snippetSource))];
          const found = library.snippets.filter(
            (s) =>
              (!known || fits === "all" || s.suits.some((p) => p === field)) &&
              (source === null || snippetSource(s) === source) &&
              (q === "" || s.text.toLowerCase().includes(q) || s.tags.some((t) => t.toLowerCase().includes(q))),
          );
          return (
            <>
              <label className="field"><span>Look for</span><input type="search" value={query} placeholder="words or a tag" onChange={(e) => setQuery(e.target.value)} /></label>
              {known && <Segments label="Which phrases" value={fits} options={[{ value: "part", label: "Written for this part" }, { value: "all", label: "Any part" }]} onChange={setFits} />}
              {sources.length > 1 && <Segments label="Where from" value={source ?? ""} options={[{ value: "", label: "Every source" }, ...sources.map((s) => ({ value: s, label: name(s) }))]} onChange={(s) => setSource(s || null)} />}
              {library.refused.map((r) => <FailureLine key={r.message} failure={{ message: r.message }} />)}
              <p className="quiet" aria-live="polite">{found.length} of {library.snippets.length}</p>
              <Rows
                empty={library.snippets.length === 0 ? "No pack you can read holds a phrase yet." : "No phrase is like that."}
                items={found.slice(0, PAGE * 4).map((s) => ({
                  key: `${s.pack}/${s.id}`,
                  label: s.text,
                  note: [
                    s.provenance.kind === "cited" ? `${name(s.provenance.source)} · ${s.provenance.method}` : `version ${s.provenance.version} by ${s.provenance.author}`,
                    s.pack,
                    s.presumes.length > 0 ? `only for runs with ${s.presumes.join(", ").replaceAll("_", " ")}` : "",
                  ].filter(Boolean).join(" · "),
                  onPress: () => {
                    onPick(s);
                    onClose();
                  },
                }))}
              />
            </>
          );
        }}
      </ReadState>
    </Dialog>
  );
}

export function PromptEditor({
  scope,
  node,
  prompts,
  fields: keys,
  edited = [],
  banks,
  locks,
  onLock,
  onApply,
}: {
  scope: NodeScope;
  node: string;
  prompts: Record<string, NodePrompt>;
  fields: readonly string[];
  // The fields this config sets over the optimizer's own template.
  edited?: readonly string[];
  // Whether an edited phrase is banked with the edit.
  banks: boolean;
  locks: Record<string, boolean>;
  onLock: ((field: string, locked: boolean) => void) | undefined;
  onApply: (patch: DraftPatch) => void;
}) {
  const own = prompts[node];
  const value = own?.fields ?? {};
  const served = JSON.stringify(strings(keys, value));
  const [seen, setSeen] = useState(served);
  const [sent, setSent] = useState(served);
  const [draft, setDraft] = useState(() => strings(keys, value));
  if (served !== seen) {
    setSeen(served);
    setSent(served);
    setDraft(strings(keys, value));
  }
  const library = shownData(useRead(libraryRead()));
  const held = useMemo<KnownSnippet[]>(() => (library?.snippets ?? []).map((s) => ({ text: s.text, id: s.id, supersedes: snippetSupersedes(s) })), [library]);
  // Typed since the last bank, by field: framed until the served library holds it.
  const [typed, setTyped] = useState<Record<string, readonly KnownSnippet[]>>({});
  const unbanked = (key: string) => (typed[key] ?? []).filter((e) => !held.some((s) => s.text === e.text));
  const [picking, setPicking] = useState<string | null>(null);

  const commit = (next: Record<string, string>) => {
    const now = JSON.stringify(strings(keys, next));
    if (now === sent) return;
    setSent(now);
    // A field cleared of what the config set over the template drops that edit: the template shows again.
    const cleared = keys.filter((k) => edited.includes(k) && (next[k] ?? "") === "");
    const laid = strings(keys.filter((k) => !cleared.includes(k)), next);
    const clears = scope === "optimizer" ? Object.fromEntries(cleared.map((k) => [k, null])) : {};
    const versions: SnippetVersion[] = !banks ? [] : keys.flatMap((k) => unbanked(k).flatMap((e) => (e.supersedes !== null && (next[k] ?? "").includes(e.text) ? [{ supersedes: e.supersedes, text: e.text }] : [])));
    onApply({ ...promptFieldsPatch(scope, node, prompts, { ...laid, ...clears }), ...(versions.length > 0 ? { snippet_versions: versions } : {}) });
  };
  const sourceOf = (k: KnownSnippet): string | null => {
    const work = library?.snippets.find((s) => s.id === (k.id ?? k.supersedes))?.lineage_source;
    return work === undefined ? null : (library?.sources.find((x) => x.id === work)?.short_title ?? work);
  };

  return (
    <div>
      {keys.map((key, i) => {
        const { label, hint, rows } = promptField(key);
        const text = draft[key] ?? "";
        const locked = locks[key];
        return (
          <Fold key={key} title={label} glance={text.trim() ? text.trim().split("\n", 1)[0] : "empty"} open={i === 0 && scope === "target"}>
            <div className="field" onBlur={(e) => !e.currentTarget.contains(e.relatedTarget) && commit(draft)}>
              <Boxes
                label={label}
                text={text}
                known={[...held, ...unbanked(key)]}
                sourceOf={sourceOf}
                rows={rows ?? 3}
                hint={hint}
                onText={(t) => setDraft((d) => ({ ...d, [key]: t }))}
                onEdit={(was, t) => setTyped((p) => ({ ...p, [key]: [...(p[key] ?? []).filter((e) => e.text !== was.text), { text: t, id: null, supersedes: was.id ?? was.supersedes }] }))}
              />
              {edited.includes(key) && <small>Changed here over the optimizer&apos;s own text. Empty it to get that back.</small>}
              <Button variant="plain" onClick={() => setPicking(key)}>Add a phrase from the library</Button>
            </div>
            {onLock && locked !== undefined && <Check checked={!locked} onChange={(on) => onLock(key, !on)}>The search may rewrite it</Check>}
          </Fold>
        );
      })}
      {own && own.shots.length > 0 && <p className="quiet">{own.shots.length} worked examples go with it, as they are.</p>}
      {picking !== null && (
        <Library
          field={picking}
          onClose={() => setPicking(null)}
          onPick={(s) => {
            // It lands after what the field says, committed at once.
            const next = { ...draft, [picking]: withSnippet(draft[picking] ?? "", s.text) };
            setDraft(next);
            commit(next);
          }}
        />
      )}
    </div>
  );
}
