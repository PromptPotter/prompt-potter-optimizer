import { useState, type ComponentType, type ReactNode } from "react";
import {
  Button,
  CommitInput,
  FailureLine,
  IconBolt,
  IconCirclePlus,
  IconClose,
  IconCoin,
  IconDatabase,
  IconPulse,
  IconTarget,
  IconType,
  IconWarning,
  Menu,
  MenuItem,
  SegmentedControl,
  Term,
  ValueList,
} from "@/components/ui";
import { cx } from "@/lib/cx";
import { readWeights, writeWeights, type Weighable, type Weights } from "@/lib/derivations";
import { useWeighables } from "@/lib/hooks/useConnector";
import type { ReadFailure } from "@/lib/read-cache";
import { capRefusal } from "@/lib/run-limits";
import { partLens, partText, sampleList } from "@/lib/state/scoring-mask";
import { TERMS } from "@/lib/terms";

const GLYPHS: Record<string, ComponentType> = {
  errored: IconWarning,
  degraded: IconPulse,
  latency: IconBolt,
  cached: IconDatabase,
  tokens: IconType,
  target_prompt_chars: IconType,
  cost: IconCoin,
};

const KINDS = [
  { value: "dials" as const, label: "Dials", hint: "Weigh per-cell terms against correctness" },
  {
    value: "expression" as const,
    label: "Expression",
    hint: "Type the criterion yourself — anything the dials cannot spell",
  },
];

type CriterionRung = 0 | 1 | 2;

interface Matcher {
  value: string;
  options: readonly string[];
  note: string;
  onPick: (matcher: string) => void;
}

// The typed mode: the whole lens, any lens the server reads.
interface TypedLens {
  value: string;
  example: string | undefined;
  onType: (lens: string) => void;
}

const pct = (weight: number) => String(Number((weight * 100).toPrecision(4)));

// The weights a part's text spells: none where it is unwritten, null where no slider wrote it or no part is named.
function spelled(text: string, fitness: string | null, terms: readonly Weighable[]): Weights | null {
  if (fitness === null) return null;
  return text === "" ? {} : readWeights(text, fitness, terms);
}

// What a run is scored by, in one line: each weight by its name, a text no slider wrote as itself.
export function CriterionLine({
  text,
  fitness,
  terms,
  lead = fitness,
}: {
  text: string;
  fitness: string | null;
  // The names of the run it heads.
  terms: readonly Weighable[];
  lead?: string | null;
}) {
  const weights = spelled(text, fitness, terms);
  const dials = terms.flatMap(({ name }) => {
    const weight = weights?.[name];
    return weight === undefined ? [] : [`${name} ${pct(weight)}%`];
  });
  return (
    <span className="criterion-line">
      <span className="criterion-glyph" aria-hidden="true">
        <IconTarget />
      </span>
      {weights === null ? text || "the run's own criterion" : [lead, ...dials].join(" · ")}
    </span>
  );
}

// *text*: the text of the composite part (`graded_parts.composite`), which its sliders read and write; empty, it is
// unwritten and reads as *fitness*, the part its factors scale. A null *fitness* names no part a slider could write.
export function Criterion({
  text,
  fitness,
  onText,
  matcher,
  typed,
  onDials,
  address = null,
  formula,
  samples,
  onSamples,
  failure = null,
  summary,
  note,
  fields,
  startRung = 0,
  className,
}: {
  text: string;
  fitness: string | null;
  // An edit of the text as it stands when it is sent, so a second slider never undoes the first.
  onText: (edit: (text: string) => string) => void;
  matcher?: Matcher;
  typed?: TypedLens;
  // Back to the sliders from a text they cannot spell; none where no part's text is theirs to write.
  onDials?: (() => void) | undefined;
  // The cycle whose connector's names it weighs; null is the viewed one.
  address?: string | null;
  formula?: string | null;
  samples?: string;
  onSamples?: (raw: string) => void;
  // Why the read under this lens did not answer; the lens itself is at fault only where it was refused.
  failure?: ReadFailure | null;
  summary?: ReactNode;
  note?: ReactNode;
  // Each part's own text field, under "Formula and more".
  fields?: ReactNode;
  startRung?: CriterionRung;
  className?: string;
}) {
  const [rung, setRung] = useState<CriterionRung>(startRung);
  // A slider at 0 has no other way to stay on screen.
  const [added, setAdded] = useState<readonly string[]>([]);
  const [typing, setTyping] = useState(false);

  const terms = useWeighables(address);
  const weights = spelled(text, fitness, terms);
  const inType = typed !== undefined && (typing || weights === null);
  const shown = terms.filter((t) => t.primary || weights?.[t.name] !== undefined || added.includes(t.name));
  const addable = terms.filter((t) => !shown.includes(t));
  // Where no lens is typed, the way back stands only beside a text to leave.
  const switches = onDials !== undefined && (typed !== undefined || weights === null);

  const setWeight = (name: string, weight: number) => {
    if (fitness === null) return;
    onText((now) => {
      const held = spelled(now, fitness, terms);
      // A text no slider wrote, landed since this slider was drawn, stands.
      return held === null ? now : writeWeights(fitness, { ...held, [name]: weight }, terms);
    });
  };

  return (
    <div className={cx("criterion", className)}>
      <button
        type="button"
        className="criterion-head"
        aria-expanded={rung > 0}
        onClick={() => setRung(rung === 0 ? 1 : 0)}
      >
        <CriterionLine
          text={weights === null ? typed?.value.trim() || text : text}
          fitness={weights === null ? null : fitness}
          terms={terms}
          lead={matcher?.value ?? fitness}
        />
        <span className="criterion-caret" aria-hidden="true">
          {rung === 0 ? "▸" : "▾"}
        </span>
      </button>

      {rung > 0 && (
        <div className="criterion-body">
          {note ? <p className="l4-subtle">{note}</p> : null}

          <div className="criterion-rows">
            {fitness === null ? null : (
              <div className="criterion-row">
                <span className="criterion-glyph" aria-hidden="true">
                  <IconTarget />
                </span>
                <Term className="criterion-name" content={TERMS.criterion_fitness}>
                  {fitness}
                </Term>
                {matcher ? (
                  <ValueList
                    name="Matcher"
                    values={[matcher.value, ...matcher.options.filter((m) => m !== matcher.value)]}
                    note={matcher.note}
                    onPick={matcher.onPick}
                  />
                ) : (
                  <span className="criterion-anchor">the run&rsquo;s own matcher</span>
                )}
              </div>
            )}

            {inType ? (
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
            ) : weights === null ? (
              <code className="criterion-formula">{text}</code>
            ) : (
              shown.map((term) => (
                <DialRow
                  key={term.name}
                  term={term}
                  weight={weights[term.name]}
                  onWeight={(weight) => setWeight(term.name, weight)}
                  onRemove={
                    term.primary
                      ? undefined
                      : () => {
                          setAdded(added.filter((name) => name !== term.name));
                          if (weights[term.name] !== undefined) setWeight(term.name, 0);
                        }
                  }
                />
              ))
            )}
          </div>

          {!inType && weights !== null && addable.length > 0 && (
            <Menu
              align="left"
              renderTrigger={({ open, toggle }) => (
                <button
                  type="button"
                  className="criterion-add"
                  aria-expanded={open}
                  aria-label="Add a term to the criterion"
                  onClick={toggle}
                >
                  <IconCirclePlus />
                </button>
              )}
            >
              {({ close }) =>
                addable.map((term) => (
                  <MenuItem
                    key={term.name}
                    onClick={() => {
                      setAdded([...added, term.name]);
                      close();
                    }}
                  >
                    {term.name}
                    <span className="criterion-add-hint">{term.description}</span>
                  </MenuItem>
                ))
              }
            </Menu>
          )}

          <FailureLine failure={failure} />
          {summary ? <div className="criterion-summary">{summary}</div> : null}

          {rung === 2 && (
            <div className="criterion-full">
              {switches && (
                <SegmentedControl
                  options={KINDS}
                  value={inType || weights === null ? "expression" : "dials"}
                  onChange={(kind) => {
                    setTyping(kind === "expression");
                    if (kind === "dials" && weights === null) onDials();
                  }}
                  ariaLabel="How to say the criterion"
                />
              )}
              {formula ? (
                <div className="criterion-field">
                  <span className="text-dim-sm">Scored as</span>
                  <code className="criterion-formula">{formula}</code>
                </div>
              ) : null}
              {fields}
              {onSamples && (
                <label className="criterion-field">
                  <span className="text-dim-sm">…over these samples only</span>
                  <CommitInput
                    className="criterion-input"
                    value={samples ?? ""}
                    placeholder="3,7,11 — blank for every sample it measured"
                    refusal={(raw) =>
                      sampleList(raw) === undefined ? "samples are named by number, with commas between" : null
                    }
                    onCommit={onSamples}
                  />
                </label>
              )}
            </div>
          )}

          {(!!formula || !!onSamples || !!fields || switches) && (
            <Button variant="ghost" aria-expanded={rung === 2} onClick={() => setRung(rung === 2 ? 1 : 2)}>
              {rung === 2 ? "Less" : "Formula and more"}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}

// The criterion of a lens (`evaluator:<name>=<expression>`), edited by the sliders or typed; an empty lens reads
// under *own*, the text the subject was scored by, empty where the host holds none.
export function LensEditor({
  lens,
  onLens,
  parts,
  own = "",
  ...rest
}: {
  lens: string;
  onLens: (lens: string) => void;
  // The served role words; none served, a lens is only typed.
  parts: { fitness: string | null; composite: string | null } | null;
  own?: string;
} & Omit<Parameters<typeof Criterion>[0], "text" | "fitness" | "onText" | "matcher" | "typed" | "onDials" | "fields">) {
  const terms = useWeighables(rest.address);
  const composite = parts?.composite ?? null;
  // One part in both roles scales nothing but itself.
  const fitness = parts === null || parts.fitness === composite ? null : parts.fitness;
  const text = lens.trim() === "" ? own : composite === null ? null : partText(lens.trim(), composite);
  const lay = (next: string) => {
    // The subject's own criterion is no lens.
    if (composite !== null) onLens(next === (own || fitness) ? "" : partLens(composite, next));
  };
  return (
    <Criterion
      {...rest}
      text={text ?? lens}
      fitness={text === null ? null : fitness}
      onText={(edit) => lay(edit(text ?? ""))}
      typed={{
        value: lens,
        example:
          fitness === null || composite === null ? undefined : partLens(composite, `${fitness} * (1 - 0.1 * degraded)`),
        onType: onLens,
      }}
      onDials={fitness === null ? undefined : () => lay(spelled(own, fitness, terms) === null ? fitness : own || fitness)}
    />
  );
}

function DialRow({
  term,
  weight,
  onWeight,
  onRemove,
}: {
  term: Weighable;
  // `undefined`: the text holds no factor of it, which is weight 0.
  weight: number | undefined;
  onWeight: (weight: number) => void;
  onRemove: (() => void) | undefined;
}) {
  const Glyph = GLYPHS[term.name];

  return (
    <div className={cx("criterion-row", weight === undefined && "off")}>
      <span className="criterion-glyph" aria-hidden="true">
        {Glyph ? <Glyph /> : null}
      </span>
      <Term className="criterion-name" content={term.description || term.name}>
        {term.name}
      </Term>
      {/* Commits on release: on a pin the mask is in the evidence read's key, so a drag is one read. */}
      <CommitInput
        type="range"
        className="criterion-range"
        min={0}
        max={1}
        step={0.01}
        value={weight === undefined ? "0" : String(weight)}
        aria-label={`${term.name} importance`}
        onCommit={(raw) => onWeight(Number(raw))}
      />
      <CommitInput
        className="criterion-pct"
        inputMode="decimal"
        value={weight === undefined ? "0" : pct(weight)}
        aria-label={`${term.name} importance, percent`}
        required
        refusal={capRefusal({ maximum: 100, scale: 1 })}
        onCommit={(raw) => onWeight(Number((Number(raw) / 100).toPrecision(6)))}
      />
      <span className="criterion-unit">%</span>
      <span className="criterion-anchor">{term.factor.includes("rows=origin") ? "anchor measured at origin" : ""}</span>
      {onRemove ? (
        <button type="button" className="criterion-remove" aria-label={`Remove ${term.name}`} onClick={onRemove}>
          <IconClose size={12} />
        </button>
      ) : (
        <span />
      )}
    </div>
  );
}
