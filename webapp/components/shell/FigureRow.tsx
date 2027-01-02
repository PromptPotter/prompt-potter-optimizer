import type { ReactNode } from "react";
import { HoverCard, Term } from "@/components/ui";
import type { Said } from "@/lib/api/types";
import { cx } from "@/lib/cx";

// The one row of figures every entry and the masthead draw: label over value, a sub line under. It wraps.
export function FigureRow({ children }: { children: ReactNode }) {
  return <dl className="figure-row">{children}</dl>;
}

// A served figure row: `detail` joins its value's Term. A row louder than quiet leads its value with
// its tone's dot. What is `drawn` stands in the value's place, and the label's Term says the value.
export function Figure({ row, detail, drawn }: { row: Said; detail?: ReactNode; drawn?: ReactNode }) {
  const { label, value, sub, tone } = row;
  const marked = tone !== "quiet";
  const hover = row.detail ? <>{row.detail}{detail && <>. {detail}</>}</> : detail;
  return (
    <div className={cx("figure", `figure-${row.key}`, marked && `tone-${tone}`)}>
      <dt>{drawn ? <Term content={<>{value}{hover && <>. {hover}</>}</>}>{label}</Term> : label}</dt>
      <dd className="figure-value">
        {marked && <span className="phase-dot" aria-hidden="true" />}
        {drawn ? (
          drawn
        ) : hover ? (
          <Term content={hover} layout="control">
            {value}
          </Term>
        ) : (
          value
        )}
      </dd>
      {/* Clamped: a served reason can be a provider's whole error; its card repeats it whole. */}
      {sub && (
        <dd className="figure-sub">
          <HoverCard content={sub} focusable>
            {sub}
          </HoverCard>
        </dd>
      )}
    </div>
  );
}
