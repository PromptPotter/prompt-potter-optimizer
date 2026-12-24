import { useState, type ReactNode } from "react";
import type { Estimate, Tone } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { PLACEHOLDER } from "@/lib/format";
import { Button } from "./Button";

export interface RowItem {
  key: string;
  label: ReactNode;
  value?: ReactNode;
  // What stands under the label, in full.
  note?: ReactNode;
  tone?: Tone | undefined;
  mark?: ReactNode;
  on?: boolean;
  onPress?: (() => void) | undefined;
  // What this row alone can do, beside it.
  act?: ReactNode;
}

const PAGE = 120;

// The one list: a label, a value, a note, a press. A long one shows a page and says how many are left.
export function Rows({ items, empty }: { items: readonly RowItem[]; empty?: ReactNode }) {
  const [shown, setShown] = useState(PAGE);
  if (items.length === 0) return empty === undefined ? null : <p className="quiet">{empty}</p>;
  return (
    <>
      <ul className="rows">
        {items.slice(0, shown).map((r) => {
          const inside = (
            <>
              {r.mark !== undefined && <i className="row-mark" aria-hidden="true">{r.mark}</i>}
              <span className="row-label">{r.label}</span>
              {r.value !== undefined && <span className="row-value">{r.value}</span>}
              {r.note !== undefined && r.note !== null && r.note !== "" && <span className="row-note">{r.note}</span>}
            </>
          );
          return (
            <li key={r.key} className={cx("row", r.tone && `tone-${r.tone}`, r.on && "is-on")}>
              {r.onPress ? (
                <button type="button" className="row-in" aria-current={r.on ? true : undefined} onClick={r.onPress}>
                  {inside}
                </button>
              ) : (
                <div className="row-in">{inside}</div>
              )}
              {r.act}
            </li>
          );
        })}
      </ul>
      {items.length > shown && (
        <Button variant="plain" onClick={() => setShown((n) => n + PAGE)}>
          Show {Math.min(PAGE, items.length - shown)} more of {items.length - shown}
        </Button>
      )}
    </>
  );
}

// The one figure: a served estimate and its band, the band quieter; a dash where nothing was read.
export function Num({ of, bare = false }: { of: Estimate | null | undefined; bare?: boolean }) {
  if (of == null) return PLACEHOLDER;
  return (
    <span className="num">
      <b>{of.point}</b>
      {!bare && of.band && <small> {of.band}</small>}
    </span>
  );
}
