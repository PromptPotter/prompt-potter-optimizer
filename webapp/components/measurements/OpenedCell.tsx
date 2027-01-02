import { useState } from "react";
import {
  type Cell,
  type CellRow,
  type CellSpan,
  METERED_FIGURE_WORDS,
  PREFIX_STATE_TITLES,
  SAMPLE_STATUS_LABELS,
  SPAN_FACT_WORDS,
} from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";
import { fitnessStyle } from "@/lib/derivations";
import { cx } from "@/lib/cx";
import { Part } from "@/components/searchpoint/Part";
import { FailureLine, SegmentedControl, Term } from "@/components/ui";

export function Fitness({ value, text }: { value: number | null | undefined; text: string | null | undefined }) {
  if (value == null || text == null) return <span className="ms-dim">—</span>;
  return (
    <span className="ms-fit" style={fitnessStyle(value)}>
      {text}
    </span>
  );
}

// A row and the opened cell say a cell's verdict one way: its word, then the grade it is the verdict of.
export function Verdict({ cell }: { cell: Pick<CellRow, "status" | "fitness" | "fitness_text"> }) {
  return (
    <span className="ms-verdict">
      <span className={cx("ms-status", `is-${cell.status.toLowerCase()}`)}>
        {SAMPLE_STATUS_LABELS[cell.status]}
      </span>
      {cell.fitness != null && <Fitness value={cell.fitness} text={cell.fitness_text} />}
    </span>
  );
}

type SpanTab = "input" | "output" | "details" | "tokens";

const SPAN_TABS = [
  { value: "input", label: "Input" },
  { value: "output", label: "Output" },
  { value: "details", label: "Details" },
  { value: "tokens", label: "Tokens" },
] as const;

function show(v: unknown): string {
  if (v == null) return PLACEHOLDER;
  return typeof v === "string" ? v : JSON.stringify(v, null, 2);
}

function SpanBody({ span, tab }: { span: CellSpan; tab: SpanTab }) {
  if (tab === "input")
    return <pre className="cell-pre">{span.input ?? "No prompt configured on this node."}</pre>;
  if (tab === "output")
    return (
      <pre className="cell-pre">
        {Object.keys(span.outputs).length ? show(span.outputs) : "No output declared for this node."}
      </pre>
    );
  if (tab === "details")
    return (
      <dl className="cell-facts">
        <dt>{SPAN_FACT_WORDS.model}</dt>
        <dd>{span.model ?? PLACEHOLDER}</dd>
        <dt>{SPAN_FACT_WORDS.provider}</dt>
        <dd>{span.provider ?? PLACEHOLDER}</dd>
        <dt>{SPAN_FACT_WORDS.seconds}</dt>
        <dd>{span.seconds_text ?? PLACEHOLDER}</dd>
        <dt>{SPAN_FACT_WORDS.config}</dt>
        <dd>
          <pre className="cell-pre">{show(span.config)}</pre>
        </dd>
      </dl>
    );
  return (
    <dl className="cell-facts">
      <dt>{SPAN_FACT_WORDS.input_tokens}</dt>
      <dd>{span.input_tokens ?? PLACEHOLDER}</dd>
      <dt>{SPAN_FACT_WORDS.output_tokens}</dt>
      <dd>{span.output_tokens ?? PLACEHOLDER}</dd>
      <dt>{SPAN_FACT_WORDS.cache_read_tokens}</dt>
      <dd>{span.cache_read_tokens ?? PLACEHOLDER}</dd>
      <dt>{METERED_FIGURE_WORDS.billed}</dt>
      <dd>{span.cost_usd_text ?? PLACEHOLDER}</dd>
      {span.rate_priced_usd != null && (
        <>
          <dt>{METERED_FIGURE_WORDS.rate_priced}</dt>
          <dd>{span.rate_priced_usd_text ?? PLACEHOLDER}</dd>
        </>
      )}
    </dl>
  );
}

// One answer whole, and folded under it every step it went through and what else was kept of it.
export function OpenedCell({ cell, by }: { cell: Cell; by: string }) {
  const [spanIdx, setSpanIdx] = useState(0);
  const [tab, setTab] = useState<SpanTab>("input");
  const span = cell.spans[spanIdx];
  return (
    <>
      <section className="stack-6">
        <h3 className="text-dim-sm">The whole answer of {by}</h3>
        {cell.ungraded && <p className="text-dim-sm">{cell.ungraded}</p>}
        {cell.error ? <FailureLine failure={{ message: cell.error }} /> : <pre className="cell-pre">{cell.predicted || PLACEHOLDER}</pre>}
      </section>
      {span && (
        <Part
          label="the call"
          beside={
            <span className="text-dim-xs">
              {[cell.seconds_text, cell.role].filter(Boolean).join(" · ")}
              {cell.cached && <> · <Term className="cell-tag" content={PREFIX_STATE_TITLES.replayed}>replayed</Term></>}
            </span>
          }
        >
          <div className="cell-trace">
            <ol className="stack-4" aria-label="Pipeline nodes">
              {cell.spans.map((sp, i) => (
                <li key={sp.node}>
                  <button
                    type="button"
                    className={cx("cell-span", i === spanIdx && "on", sp.node === cell.terminal_node && "terminal")}
                    aria-pressed={i === spanIdx}
                    onClick={() => setSpanIdx(i)}
                  >
                    <span className="cell-span-name">{sp.node}</span>
                    <span className="ms-dim">
                      {sp.model ?? "no model"} · {sp.seconds_text ?? PLACEHOLDER}
                    </span>
                  </button>
                </li>
              ))}
            </ol>
            <div className="cell-inspect">
              <SegmentedControl ariaLabel="Span view" value={tab} onChange={setTab} options={SPAN_TABS} />
              <SpanBody span={span} tab={tab} />
            </div>
          </div>
        </Part>
      )}
      {Object.keys(cell.other_outputs).length > 0 && <Part label="what else was kept" text={show(cell.other_outputs)} />}
    </>
  );
}
