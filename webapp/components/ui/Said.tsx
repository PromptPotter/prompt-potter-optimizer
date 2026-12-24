// The one rendering of a said row (`domain/said.py::Said`): its tone inks and glyphs it in CSS. Only a `live`
// row, whose content changes in place, is announced.

import type { Said as SaidRow } from "@/lib/api/types";
import { cx } from "@/lib/cx";

export function Said({ said, live = false, full = false }: { said: (Pick<SaidRow, "tone" | "label"> & Partial<SaidRow>) | null | undefined; live?: boolean; full?: boolean }) {
  if (!said) return null;
  return (
    <span className={cx("said", `tone-${said.tone}`)} role={live ? "status" : undefined}>
      {said.label}
      {said.value ? <b> {said.value}</b> : null}
      {said.sub ? <span className="quiet"> {said.sub}</span> : null}
      {full && said.detail ? <small className="said-detail">{said.detail}</small> : null}
    </span>
  );
}
