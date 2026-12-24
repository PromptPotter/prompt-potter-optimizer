import { useState, type ReactNode } from "react";
import { Button, CommitInput, FailureLine, IconTarget } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { ReadFailure } from "@/lib/read-cache";
import { sampleList } from "@/lib/state/scoring-mask";

type CriterionRung = 0 | 1 | 2;

// One part's text, or a lens laying one: what a run is scored by, printed as served.
export function CriterionLine({ text }: { text: string }) {
  return (
    <span className="criterion-line">
      <span className="criterion-glyph" aria-hidden="true">
        <IconTarget />
      </span>
      {text}
    </span>
  );
}

// *lens*: the `evaluator:<name>=<expression>` it edits; empty reads under the run's own map.
export function Criterion({
  lens,
  onLens,
  served,
  parts,
  formula,
  samples,
  onSamples,
  failure = null,
  summary,
  note,
  startRung = 0,
  className,
}: {
  lens: string;
  onLens?: (lens: string) => void;
  // The run's own criterion, printed where no lens is set.
  served?: string | null;
  // The served role words, which the lens field's example lays; none served, no example.
  parts?: { fitness: string | null; composite: string | null };
  formula?: string | null;
  samples?: string;
  onSamples?: (raw: string) => void;
  // Why the read under this lens did not answer; the lens itself is at fault only where it was refused.
  failure?: ReadFailure | null;
  summary?: ReactNode;
  note?: ReactNode;
  startRung?: CriterionRung;
  className?: string;
}) {
  const [rung, setRung] = useState<CriterionRung>(startRung);
  const example =
    parts?.fitness && parts.composite
      ? `evaluator:${parts.composite}=${parts.fitness} * (1 - 0.1 * degraded)`
      : undefined;

  return (
    <div className={cx("criterion", className)}>
      <button
        type="button"
        className="criterion-head"
        aria-expanded={rung > 0}
        onClick={() => setRung(rung === 0 ? 1 : 0)}
      >
        <CriterionLine text={lens.trim() || served || "the run's own criterion"} />
        <span className="criterion-caret" aria-hidden="true">
          {rung === 0 ? "▸" : "▾"}
        </span>
      </button>

      {rung > 0 && (
        <div className="criterion-body">
          {note ? <p className="l4-subtle">{note}</p> : null}

          {onLens && (
            <label className="criterion-field">
              <span className="criterion-label">Score it as…</span>
              <CommitInput
                className="criterion-input"
                value={lens}
                placeholder={example}
                aria-invalid={failure?.kind === "invalid" || undefined}
                onCommit={onLens}
              />
            </label>
          )}

          <FailureLine failure={failure} />
          {summary ? <div className="criterion-summary">{summary}</div> : null}

          {rung === 2 && (
            <div className="criterion-full">
              {formula ? (
                <div className="criterion-field">
                  <span className="criterion-label">Scored as</span>
                  <code className="criterion-formula">{formula}</code>
                </div>
              ) : null}
              {onSamples && (
                <label className="criterion-field">
                  <span className="criterion-label">…over these samples only</span>
                  <CommitInput
                    className="criterion-input"
                    value={samples ?? ""}
                    placeholder="3,7,11 — blank for every sample it measured"
                    validate={(text) => sampleList(text) !== undefined}
                    onCommit={onSamples}
                  />
                </label>
              )}
            </div>
          )}

          {(!!formula || !!onSamples) && (
            <Button variant="ghost" aria-expanded={rung === 2} onClick={() => setRung(rung === 2 ? 1 : 2)}>
              {rung === 2 ? "Less" : "Formula and more"}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
