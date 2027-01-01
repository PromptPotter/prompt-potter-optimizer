import type { MouseEvent } from "react";
import s from "./Strip.module.css";

// Each mark is this wide at most, and all of them together no wider than the strip: many blend into bands.
const MARK_PX = 8;
const STRIP_PX = 136;

export const stripWidth = (marks: number) => Math.min(MARK_PX * marks, STRIP_PX);

export interface StripMark {
  ink: string;
  label: string;
}

// One row's marks side by side, each in its column's place, so the strips of a list stand as one map. A place nothing
// was measured at stays bare; `at` draws one line down the whole list.
export function Strip({
  marks,
  at = null,
  label,
  onPick,
}: {
  marks: readonly (StripMark | null)[];
  at?: number | null;
  label: string;
  onPick: (index: number) => void;
}) {
  const wide = stripWidth(marks.length) / marks.length;
  const inks = marks.map((mark, i) => `${mark?.ink ?? "transparent"} ${i * wide}px ${(i + 1) * wide}px`);
  // The mark under the pointer, else the nearest one.
  const under = (e: MouseEvent) => {
    const x = e.nativeEvent.offsetX / wide - 0.5;
    return marks.reduce<number | null>(
      (near, mark, i) => (mark !== null && (near === null || Math.abs(i - x) < Math.abs(near - x)) ? i : near),
      null,
    );
  };
  return (
    <button
      type="button"
      tabIndex={-1}
      className={s.strip}
      aria-label={label}
      style={{ width: stripWidth(marks.length), backgroundImage: `linear-gradient(to right, ${inks.join(", ")})` }}
      onMouseMove={(e) => {
        const i = under(e);
        e.currentTarget.title = (i !== null && marks[i]?.label) || label;
      }}
      onClick={(e) => {
        const i = under(e);
        if (i !== null) onPick(i);
      }}
    >
      {at !== null && <i className={s.at} style={{ left: (at + 0.5) * wide }} aria-hidden="true" />}
    </button>
  );
}
