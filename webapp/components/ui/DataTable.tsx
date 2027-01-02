import type { CSSProperties, ReactNode } from "react";
import { cx } from "@/lib/cx";
import { ownPress } from "./press";
import { Rows, rowsItem } from "./Rows";
import s from "./DataTable.module.css";

export interface Column<T> {
  id: string;
  label: ReactNode;
  width: string;
  cell: (row: T) => ReactNode;
  // What the heading means, on a hover.
  hint?: string;
  align?: "start" | "end";
  // A cell that wraps grows its row instead of truncating.
  wrap?: boolean;
  // On a phone the cell is a full-width line under its row's grid line, led by its label, wrapping.
  wide?: boolean;
  // The ground a cell stands on.
  shade?: (row: T) => CSSProperties | undefined;
  // The table has no sort of its own: a press re-asks the read, highest first, and `on` is what it answered.
  sort?: { on: boolean; press: () => void };
}

const FOLDED = "18px";

// The Table skin of `Rows`: records × columns, in the order served. With `folds` every heading folds its column;
// `dense` packs figures: one mono size, rows as low as their text.
export function DataTable<T>({
  columns,
  rows,
  getRowId,
  activeRowId = null,
  onRowClick,
  ariaLabel,
  empty,
  maxHeight = "70vh",
  className,
  dense = false,
  folds,
  rowCount,
}: {
  columns: readonly Column<T>[];
  rows: readonly T[] | undefined;
  getRowId: (row: T) => string;
  activeRowId?: string | null;
  onRowClick?: (row: T) => void;
  ariaLabel: string;
  empty?: ReactNode;
  maxHeight?: string;
  className?: string;
  dense?: boolean;
  // The folded columns' ids and their flip, kept by the host.
  folds?: { flipped: readonly string[]; flip: ((id: string) => void) | null };
  // The served count of records, where the rows are a page of it.
  rowCount?: number | undefined;
}) {
  const items = (rows ?? []).map((row) => ({
    key: getRowId(row),
    depth: 0,
    kind: "row",
    row,
    ...(onRowClick && { press: () => onRowClick(row) }),
  }));
  const folded = (c: Column<T>) => folds?.flipped.includes(c.id) === true;
  const width = (c: Column<T>) => (folded(c) ? FOLDED : c.width);
  // The phone's grid line holds the narrow columns alone; from 640px every column has its track.
  const template = {
    "--columns": columns.map(width).join(" "),
    "--columns-narrow": columns.flatMap((c) => (c.wide ? [] : [width(c)])).join(" "),
  } as CSSProperties;

  return (
    <div className={cx(s.table, dense && s.dense, className)} role="table" aria-label={ariaLabel} aria-rowcount={rowCount ?? items.length}>
      <Rows
        items={items}
        activeKey={activeRowId}
        flip={null}
        role="rowgroup"
        maxHeight={maxHeight}
        head={
          <div className={s.head} role="row" style={template}>
            {columns.map((c) => (
              <span
                key={c.id}
                role="columnheader"
                className={cx(s.th, c.align === "end" && s.end, c.wide && s.wide, c.sort?.on && s.sorted, folds && s.foldable)}
                title={c.hint}
                aria-sort={c.sort?.on ? "descending" : undefined}
              >
                {folded(c) ? null : c.sort ? (
                  <button type="button" className={s.sort} onClick={c.sort.press}>
                    {c.label}
                    {c.sort.on && " ▾"}
                  </button>
                ) : (
                  c.label
                )}
                {folds?.flip && (
                  <button
                    type="button"
                    className={s.fold}
                    aria-label="Fold this column"
                    aria-expanded={!folded(c)}
                    onClick={() => folds.flip?.(c.id)}
                  >
                    {folded(c) ? "›" : "‹"}
                  </button>
                )}
              </span>
            ))}
          </div>
        }
        empty={<div className={s.empty}>{empty ?? "Nothing to show."}</div>}
      >
        {({ key, row, press }, at) => {
          const active = key === activeRowId;
          return (
            // eslint-disable-next-line jsx-a11y/click-events-have-key-events -- `Rows` hears every row's keys and presses it
            <div
              key={key}
              role="row"
              {...at}
              tabIndex={at.tabIndex}
              className={cx(rowsItem, s.row, press && s.clickable, active && s.active)}
              style={{ ...at.style, ...template }}
              aria-rowindex={at["data-index"] + 1}
              aria-current={active || undefined}
              onClick={press && ((e) => ownPress(e.currentTarget, e.target) && press())}
            >
              {columns.map((c) => (
                <span
                  key={c.id}
                  role="cell"
                  className={cx(s.td, c.align === "end" && s.end, c.wrap && s.wrap, c.wide && s.wide, c.shade && s.shaded)}
                  style={folded(c) ? undefined : c.shade?.(row)}
                >
                  {folded(c) ? null : (
                    <>
                      {c.wide && <span className={s.lead}>{c.label}</span>}
                      {c.cell(row)}
                    </>
                  )}
                </span>
              ))}
            </div>
          );
        }}
      </Rows>
    </div>
  );
}
