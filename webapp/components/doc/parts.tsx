// What every document is made of: a sentence, a measured difference, a prompt and what changed in it.

import { useMemo, type ReactNode } from "react";
import type { Estimate, MeasuredLift, NodePrompt, ReadPair, UnreadPair } from "@/lib/api/types";
import { LIFT_SIDE_INFO, READING_STATE_INFO } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { diffText, promptFieldLabel } from "@/lib/derivations";
import { fmtPlotted } from "@/lib/format";

export function Doc({ title, children, lead }: { title: ReactNode; lead?: ReactNode; children?: ReactNode }) {
  return (
    <article className="doc">
      <header className="doc-lead">
        <h2 tabIndex={-1} className={typeof title === "string" && title.length > 60 ? "is-long" : undefined}>{title}</h2>
        {lead}
      </header>
      {children}
    </article>
  );
}

export function Part({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <section>
      <h3>{title}</h3>
      {children}
    </section>
  );
}

// A measured difference and its band on one line, zero marked: a band that crosses it has not told the two apart.
export function Span({ lift, words }: { lift: MeasuredLift; words?: string }) {
  const { estimate: e, side } = lift;
  const [lo, hi] = [e.ci_lo ?? e.value, e.ci_hi ?? e.value];
  const reach = Math.max(Math.abs(lo), Math.abs(hi), 1e-9) * 1.12;
  const x = (v: number) => `${50 + (v / reach) * 50}%`;
  return (
    <svg className={cx("span", `is-${side}`)} role="img" aria-label={`${words ?? "difference"} ${e.text}`}>
      <line className="axis" x1="0" x2="100%" y1="12" y2="12" />
      <line className="zero" x1="50%" x2="50%" y1="3" y2="21" />
      <line className="reach" x1={x(lo)} x2={x(hi)} y1="12" y2="12" />
      <circle className="point" cx={x(e.value)} cy="12" r="5" />
      <text x="50%" y="33" textAnchor="middle">no difference</text>
      <text x={x(hi)} y="33" textAnchor={hi > reach * 0.6 ? "end" : "middle"}>{hi > reach * 0.3 ? fmtPlotted(e.unit, hi, e.form) : ""}</text>
      <text x={x(lo)} y="33" textAnchor={lo < -reach * 0.6 ? "start" : "middle"}>{lo < -reach * 0.3 ? fmtPlotted(e.unit, lo, e.form) : ""}</text>
    </svg>
  );
}

// The served side in a sentence: what the whole range of the difference says.
const holds = (side: MeasuredLift["side"]) =>
  side === "above" ? "All of the likely range is a gain: it holds." : side === "below" ? "All of the likely range is a loss." : "The likely range still includes no difference, so this may be chance.";

// One pair as served: its two levels, the difference on its line and its verdict; an unread one says why.
export function Pair({ pair, from, to }: { pair: ReadPair | UnreadPair; from: string; to?: string }) {
  if (pair.state !== "read") return <p className="quiet">{READING_STATE_INFO[pair.state].sentence}</p>;
  const { headline: h, coverage } = pair;
  return (
    <div>
      <p>
        <b>{h.rate_a_text}</b> {from}, <b>{h.rate_b_text}</b> {to ?? "here"}, on the {coverage.shared} examples both answered. {holds(h.side)}
      </p>
      <Span lift={h} />
      <p className="quiet" title={LIFT_SIDE_INFO[h.side].verdict}>
        {h.estimate.text}. {h.flips.gained} went from wrong to right, {h.flips.lost} from right to wrong.
      </p>
    </div>
  );
}

export const level = (e: Estimate | null | undefined): string => e?.point ?? "no score yet";

type Prompts = Record<string, NodePrompt> | null | undefined;

function Diffed({ text, before }: { text: string; before: string | undefined }) {
  const parts = useMemo(() => (before === undefined ? null : diffText(before, text)), [text, before]);
  return (
    <p className="prose">
      {parts === null
        ? text
        : parts.map((p, i) => (p.kind === "same" ? p.text : p.kind === "ins" ? <ins key={i}>{p.text}</ins> : <del key={i}>{p.text}</del>))}
    </p>
  );
}

// A prompt read whole, one field under another in the order the model reads them; laid over `before`, the
// words that changed are marked in place.
export function Prompt({ prompts, before, only }: { prompts: Prompts; before?: Prompts; only?: string | undefined }) {
  const nodes = Object.entries(prompts ?? {}).filter(([node]) => only === undefined || node === only);
  return (
    <div>
      {nodes.map(([node, p]) => {
        const was = before?.[node];
        const names = [...new Set([...Object.keys(p.fields), ...Object.keys(was?.fields ?? {})])];
        return (
          <div key={node} className="part">
            {nodes.length > 1 && <h3 className="mono">{node}</h3>}
            {names.map((name) => {
              const text = p.fields[name] ?? "";
              const old = before ? (was?.fields[name] ?? "") : undefined;
              return text.trim() || old?.trim() ? (
                <div key={name} className="part">
                  <h4>{promptFieldLabel(name)}</h4>
                  <Diffed text={text} before={old} />
                </div>
              ) : null;
            })}
            {p.shots.length > 0 && <p className="quiet">Worked examples shown to the model: {p.shots.join(", ")}</p>}
          </div>
        );
      })}
    </div>
  );
}
