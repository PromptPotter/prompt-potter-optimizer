import type { CSSProperties, ReactNode } from "react";
import s from "./Lanes.module.css";

export interface Lane {
  key: string;
  label: string;
  sub: string;
  // A control the lane's label carries.
  control?: ReactNode;
  body: ReactNode;
  // A body drawing its own axes (a chart canvas) spans the plot's gutters; every other is inset to them.
  bleed?: boolean;
}

// Rows on one x-axis: each body inset to the plot's own edges, so a fraction is one place in every row,
// and one playhead crosses them all. A narrow box stacks each label over its row.
export function Lanes({
  lanes,
  plot,
  playhead,
}: {
  lanes: readonly Lane[];
  plot: { left: number; rightGutter: number } | null;
  playhead: number | null;
}) {
  const edges = { "--plot-l": `${plot?.left ?? 0}px`, "--plot-r": `${plot?.rightGutter ?? 0}px` } as CSSProperties;
  return (
    <div className={s.lanes} style={edges}>
      {lanes.map((lane) => (
        <section key={lane.key} className={s.lane} aria-label={lane.label}>
          <div className={s.label}>
            <strong>{lane.label}</strong>
            <span>{lane.sub}</span>
            {lane.control}
          </div>
          <div className={lane.bleed ? undefined : s.inset}>{lane.body}</div>
        </section>
      ))}
      {playhead !== null && plot && (
        <span className={s.playhead} style={{ "--at": playhead } as CSSProperties} aria-hidden="true" />
      )}
    </div>
  );
}
