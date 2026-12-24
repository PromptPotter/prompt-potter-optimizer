import type { ReactNode } from "react";
import { Term } from "@/components/ui";
import type { Said } from "@/lib/api/types";
import { cx } from "@/lib/cx";

// The one row of figures the stage draws: label over value, a sub line under. It wraps.
export function FigureRow({ children }: { children: ReactNode }) {
  return <dl className="figure-row">{children}</dl>;
}

// A served figure row: a row louder than quiet leads its value with its tone's dot.
export function Figure({ row }: { row: Said }) {
  const { label, value, sub, tone, detail } = row;
  const marked = tone !== "quiet";
  return (
    <div className={cx("figure", marked && `tone-${tone}`)}>
      <dt>{label}</dt>
      <dd className="figure-value">
        {marked && <span className="phase-dot" aria-hidden="true" />}
        {detail ? <Term content={detail} layout="control">{value}</Term> : value}
      </dd>
      {sub && <dd className="figure-sub">{sub}</dd>}
    </div>
  );
}
