import { useState, type ReactNode } from "react";
import { Button, CommitInput, FailureLine, IconTarget, Term, ValueList } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { ReadFailure } from "@/lib/read-cache";
import { MATCHER_INFO } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { graderName, graderNote, partLens, partText } from "@/lib/state/scoring-mask";
import { TERMS } from "@/lib/terms";

type CriterionRung = 0 | 1 | 2;

interface Matcher {
  // The part it writes, `graded_parts.fitness`.
  part: string;
  value: string;
  options: readonly string[];
  note: string;
  onPick: (matcher: string) => void;
}

// The whole lens, any lens the server reads.
interface TypedLens {
  value: string;
  example: string | undefined;
  onType: (lens: string) => void;
}

// What an answer is graded by, in one line.
export function CriterionLine({ text }: { text: string }) {
  return (
    <span className="criterion-line">
      <span className="criterion-glyph" aria-hidden="true">
        <IconTarget />
      </span>
      {text || "the run's own criterion"}
    </span>
  );
}

// How an answer is graded, picked (*matcher*) or typed as a lens (*typed*); *text* heads it.
export function Criterion({
  text,
  matcher,
  typed,
  formula,
  failure = null,
  summary,
  note,
  fields,
  className,
}: {
  text: string;
  matcher?: Matcher;
  typed?: TypedLens;
  formula?: string | null;
  // Why the read under this lens did not answer; the lens itself is at fault only where it was refused.
  failure?: ReadFailure | null;
  summary?: ReactNode;
  note?: ReactNode;
  // Each part's own text field, under "Formula and more".
  fields?: ReactNode;
  className?: string;
}) {
  const [rung, setRung] = useState<CriterionRung>(1);

  return (
    <div className={cx("criterion", className)}>
      <button
        type="button"
        className="criterion-head"
        aria-expanded={rung > 0}
        onClick={() => setRung(rung === 0 ? 1 : 0)}
      >
        <CriterionLine text={text} />
        <span className="criterion-caret" aria-hidden="true">
          {rung === 0 ? "▸" : "▾"}
        </span>
      </button>

      {rung > 0 && (
        <div className="criterion-body">
          {note ? <div className="l4-subtle">{note}</div> : null}

          {matcher && (
            <div className="criterion-row">
              <Term className="criterion-name" content={TERMS.criterion_fitness}>
                {matcher.part}
              </Term>
              <ValueList
                name="Matcher"
                values={[matcher.value, ...matcher.options.filter((m) => m !== matcher.value)]}
                note={matcher.note}
                onPick={matcher.onPick}
              />
            </div>
          )}

          {typed && (
            <label className="criterion-field">
              <span className="text-dim-sm">Score it as…</span>
              <CommitInput
                className="criterion-input"
                value={typed.value}
                aria-invalid={failure?.kind === "invalid" || undefined}
                onCommit={typed.onType}
              />
              {typed.example ? (
                <span className="text-dim-sm">
                  e.g. <code className="criterion-formula">{typed.example}</code>
                </span>
              ) : null}
            </label>
          )}

          <FailureLine failure={failure} />
          {summary ? <div className="criterion-summary">{summary}</div> : null}

          {rung === 2 && (
            <div className="criterion-full">
              {formula ? (
                <div className="criterion-field">
                  <span className="text-dim-sm">Scored as</span>
                  <code className="criterion-formula">{formula}</code>
                </div>
              ) : null}
              {fields}
            </div>
          )}

          {(!!formula || !!fields) && (
            <Button variant="ghost" aria-expanded={rung === 2} onClick={() => setRung(rung === 2 ? 1 : 2)}>
              {rung === 2 ? "Less" : "Formula and more"}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}

// The criterion of a lens (`evaluator:<name>=<expression>`), a grader picked or any text typed; an empty lens reads
// under *own*, the text of the part *fitness* names, empty where the host holds none.
export function LensEditor({
  lens,
  onLens,
  fitness,
  own,
  ...rest
}: {
  lens: string;
  onLens: (lens: string) => void;
  fitness: string | null;
  own: string;
} & Omit<Parameters<typeof Criterion>[0], "text" | "matcher" | "typed" | "fields">) {
  const laid = lens.trim();
  const text = laid === "" ? own : ((fitness && partText(laid, fitness)) ?? laid);
  return (
    <Criterion
      {...rest}
      text={text}
      {...(fitness && {
        matcher: {
          part: fitness,
          value: graderName(text),
          options: wordKeys(MATCHER_INFO),
          note: graderNote(text),
          onPick: (name: string) => onLens(partLens(fitness, MATCHER_INFO[name]?.text ?? name)),
        },
      })}
      typed={{
        value: lens,
        example: fitness && own ? partLens(fitness, `(${own}) * (1 - 0.1 * degraded)`) : undefined,
        onType: onLens,
      }}
    />
  );
}
