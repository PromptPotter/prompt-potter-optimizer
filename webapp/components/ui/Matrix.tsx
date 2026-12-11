import type { CSSProperties, KeyboardEvent, ReactNode } from "react";
import type { Tone } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { Rows, rowsItem } from "./Rows";
import s from "./Matrix.module.css";

export interface MatrixAxis {
  key: string;
  label: ReactNode;
  title?: string | undefined;
}

// One drawn cell: what it says to a reader who cannot see its ground, its mark, and its ground as a
// tone or the measured shade. A cell with `press` is a control.
export interface MatrixCell {
  label: string;
  mark?: string;
  tone?: Tone;
  shade?: CSSProperties;
  current?: boolean;
  press?: () => void;
}

// Left and right walk a row's controls; left of the first is the row itself, where up and down move.
function alongRow(e: KeyboardEvent<HTMLDivElement>) {
  if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
  const cells = [...e.currentTarget.querySelectorAll("button")];
  const at = cells.indexOf(document.activeElement as HTMLButtonElement);
  const next = e.key === "ArrowRight" ? cells[at + 1] : at <= 0 ? e.currentTarget : cells[at - 1];
  next?.focus();
  e.preventDefault();
}

// The Matrix skin of `Rows`: row keys × column keys × a cell, each cell its own intrinsic size in a
// scroller, the row's header pinned. `cell` answers null where nothing was measured: drawn empty.
export function Matrix({
  ariaLabel,
  rows,
  columns,
  corner,
  cell,
  empty,
  maxHeight = "70vh",
}: {
  ariaLabel: string;
  rows: readonly MatrixAxis[];
  columns: readonly MatrixAxis[];
  corner?: ReactNode;
  cell: (row: string, column: string) => MatrixCell | null;
  empty?: ReactNode;
  maxHeight?: string;
}) {
  const items = rows.map((row) => ({ ...row, depth: 0, kind: "row" }));
  return (
    <div className={s.matrix} role="table" aria-label={ariaLabel} aria-rowcount={rows.length} aria-colcount={columns.length}>
      <Rows
        items={items}
        flip={null}
        role="rowgroup"
        maxHeight={maxHeight}
        head={
          <div className={s.head} role="row">
            <span className={s.pin} role="columnheader">
              {corner}
            </span>
            {columns.map((c) => (
              <span key={c.key} className={s.cell} role="columnheader" title={c.title}>
                {c.label}
              </span>
            ))}
          </div>
        }
        empty={<div className={s.empty}>{empty ?? "Nothing to show."}</div>}
      >
        {(row, at) => (
          <div key={row.key} role="row" {...at} tabIndex={at.tabIndex} className={cx(rowsItem, s.row)} onKeyDown={alongRow}>
            <span className={s.pin} role="rowheader" title={row.title}>
              {row.label}
            </span>
            {columns.map((c) => {
              const drawn = cell(row.key, c.key);
              const look = cx(s.cell, s.mark, drawn?.tone && s[drawn.tone], drawn?.current && s.current);
              return (
                <span key={c.key} className={s.cell} role="cell">
                  {drawn === null ? null : drawn.press ? (
                    <button
                      type="button"
                      tabIndex={-1}
                      className={look}
                      style={drawn.shade}
                      aria-label={drawn.label}
                      aria-current={drawn.current ? true : undefined}
                      onClick={drawn.press}
                    >
                      {drawn.mark}
                    </button>
                  ) : (
                    <span className={look} style={drawn.shade} role="img" aria-label={drawn.label}>
                      {drawn.mark}
                    </span>
                  )}
                </span>
              );
            })}
          </div>
        )}
      </Rows>
    </div>
  );
}
