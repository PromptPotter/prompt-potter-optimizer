import { memo, useMemo } from "react";
import type { NodePrompt } from "@/lib/api/types";
import { promptFieldLabel, wordDiff } from "@/lib/derivations";

type Prompts = Record<string, NodePrompt>;

const Words = memo(function Words({ before, after }: { before: string | null; after: string }) {
  const parts = useMemo(() => (before === null ? [{ text: after, side: "same" as const }] : wordDiff(before, after)), [before, after]);
  return (
    <p className="prompt-words">
      {parts.map((p, i) => (p.side === "new" ? <ins key={i}>{p.text}</ins> : p.side === "old" ? <del key={i}>{p.text}</del> : <span key={i}>{p.text}</span>))}
    </p>
  );
});

// A candidate's prompts as one readable text; with *before*, what it added is marked and what it dropped is
// struck. A part both leave empty is not said.
export function PromptText({ prompts, before }: { prompts: Prompts; before: Prompts | null }) {
  const nodes = Object.entries(prompts);
  return (
    <div className="prompt-text">
      {nodes.map(([node, { fields, shots }]) => {
        const was = before?.[node];
        const keys = [...new Set([...Object.keys(fields), ...Object.keys(was?.fields ?? {})])];
        const had = new Set(was?.shots ?? []);
        return (
          <section key={node} aria-label={`Prompt of ${node}`}>
            {nodes.length > 1 && <h4 className="prompt-node">{node}</h4>}
            {keys.map((key) => {
              const now = fields[key] ?? "";
              const then = before === null ? null : (was?.fields[key] ?? "");
              if (now.trim() === "" && (then ?? "").trim() === "") return null;
              return (
                <div key={key} className="prompt-part">
                  <h5>{promptFieldLabel(key)}</h5>
                  <Words before={then} after={now} />
                </div>
              );
            })}
            {shots.length > 0 && (
              <div className="prompt-part">
                <h5>{promptFieldLabel("shots")}</h5>
                {shots.map((s, i) => (
                  <p key={i} className="prompt-words">{before !== null && !had.has(s) ? <ins>{s}</ins> : s}</p>
                ))}
              </div>
            )}
          </section>
        );
      })}
    </div>
  );
}
