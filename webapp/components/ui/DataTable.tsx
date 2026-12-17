import type { CSSProperties, ReactNode } from "react";
import { cx } from "@/lib/cx";
import { ownPress } from "./press";
import { Rows, rowsItem, useRowFlips, type RowItem } from "./Rows";
import s from "./DataTable.module.css";

export interface Column<T> {
  id: string;
  label: ReactNode;
  width: string;
  cell: (row: T) => ReactNode;
  align?: "start" | "end";
  // A cell that wraps grows its row instead of truncating.
  wrap?: boolean;
  // On a phone the cell is a full-width line under its row's grid line, led by its label, wrapping.
  wide?: boolean;
}

export interface RowGroup<T> {
  key: string;
  header: ReactNode;
  rows: T[];
  // Overrides the table's `expandedByDefault` for this group.
  open?: boolean;
}

type Records<T> =
  | { rows: readonly T[] | undefined; groups?: undefined }
  | { groups: readonly RowGroup<T>[] | undefined; rows?: undefined };

type Item<T> = RowItem &
  ({ kind: "group"; group: RowGroup<T>; open: boolean } | { kind: "row"; row: T; nth: number });

// The rows a table draws, in the order served: a closed group draws its header alone. `nth` counts
// every record, drawn or folded.
export function tableItems<T>(
  { rows, groups }: Records<T>,
  getRowId: (row: T) => string,
  flipped: readonly string[],
  expandedByDefault: boolean,
): Item<T>[] {
  const out: Item<T>[] = [];
  let nth = 0;
  const push = (row: T, depth: number) => out.push({ key: `r:${getRowId(row)}`, depth, kind: "row", row, nth: ++nth });
  for (const row of rows ?? []) push(row, 0);
  for (const group of groups ?? []) {
    const key = `g:${group.key}`;
    const open = flipped.includes(key) !== (group.open ?? expandedByDefault);
    out.push({ key, depth: 0, kind: "group", group, open });
    if (open) for (const row of group.rows) push(row, 1);
    else nth += group.rows.length;
  }
  return out;
}

// The Table skin of `Rows`: records × columns. It has no sort of its own: a sort re-asks the read.
export function DataTable<T>({
  columns,
  getRowId,
  activeRowId = null,
  onRowClick,
  ariaLabel,
  empty,
  expandedByDefault = false,
  maxHeight = "70vh",
  className,
  subject,
  rowCount,
  ...records
}: {
  columns: readonly Column<T>[];
  getRowId: (row: T) => string;
  activeRowId?: string | null;
  onRowClick?: (row: T) => void;
  ariaLabel: string;
  empty?: ReactNode;
  expandedByDefault?: boolean;
  maxHeight?: string;
  className?: string;
  // The address the groups' flips are kept under; unset, the viewed unit's.
  subject?: string | null;
  // The served count of records, where the rows are a page of it.
  rowCount?: number | undefined;
} & Records<T>) {
  const { flipped, flip } = useRowFlips(subject);
  const items = tableItems(records, getRowId, flipped, expandedByDefault).map((it) =>
    it.kind === "group"
      ? { ...it, ...(flip && { press: () => flip(it.key) }) }
      : { ...it, ...(onRowClick && { press: () => onRowClick(it.row) }) },
  );
  const drawn = (records.rows ?? records.groups?.flatMap((g) => g.rows) ?? []).length;
  // The phone's grid line holds the narrow columns alone; from `--bp-sm` every column has its track.
  const template = {
    "--columns": columns.map((c) => c.width).join(" "),
    "--columns-narrow": columns.flatMap((c) => (c.wide ? [] : [c.width])).join(" "),
  } as CSSProperties;

  return (
    <div className={cx(s.table, className)} role="table" aria-label={ariaLabel} aria-rowcount={rowCount ?? drawn}>
      <Rows
        items={items}
        activeKey={activeRowId === null ? null : `r:${activeRowId}`}
        flip={flip}
        role="rowgroup"
        maxHeight={maxHeight}
        head={
          <div className={s.head} role="row" style={template}>
            {columns.map((c) => (
              <span key={c.id} role="columnheader" className={cx(s.th, c.align === "end" && s.end, c.wide && s.wide)}>
                {c.label}
              </span>
            ))}
          </div>
        }
        empty={<div className={s.empty}>{empty ?? "Nothing to show."}</div>}
      >
        {(item, at) => {
          if (item.kind === "group") {
            return (
              <button
                key={item.key}
                type="button"
                {...at}
                className={cx(rowsItem, s.group, item.open && s.open)}
                aria-expanded={item.open}
                disabled={!item.press}
                onClick={item.press}
              >
                <span className={s.caret} aria-hidden="true">
                  {item.open ? "▾" : "▸"}
                </span>
                {item.group.header}
              </button>
            );
          }
          const { press } = item;
          const active = item.key === `r:${activeRowId}`;
          return (
            // eslint-disable-next-line jsx-a11y/click-events-have-key-events -- `Rows` hears every row's keys and presses it
            <div
              key={item.key}
              role="row"
              {...at}
              tabIndex={at.tabIndex}
              className={cx(rowsItem, s.row, press && s.clickable, active && s.active)}
              style={{ ...at.style, ...template }}
              aria-rowindex={item.nth}
              aria-current={active || undefined}
              onClick={press && ((e) => ownPress(e.currentTarget, e.target) && press())}
            >
              {columns.map((c) => (
                <span
                  key={c.id}
                  role="cell"
                  className={cx(s.td, c.align === "end" && s.end, c.wrap && s.wrap, c.wide && s.wide)}
                >
                  {c.wide && <span className={s.lead}>{c.label}</span>}
                  {c.cell(item.row)}
                </span>
              ))}
            </div>
          );
        }}
      </Rows>
    </div>
  );
}
