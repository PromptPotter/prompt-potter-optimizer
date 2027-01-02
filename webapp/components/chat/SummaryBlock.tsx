import type { ReactNode } from "react";
import { Said } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { HierarchyRow, UnstartedCampaign } from "@/lib/api/types";
import { Figure, FigureRow } from "@/components/shell/FigureRow";

// An entry's served lines under its title, which opens it where `onOpen` is asked, then its figures.
export function SummaryBlock({
  entry,
  dense = false,
  actions,
  onOpen,
}: {
  entry: HierarchyRow | UnstartedCampaign;
  dense?: boolean;
  actions?: ReactNode;
  onOpen?: () => void;
}) {
  return (
    <div className={cx("summary-block", dense && "is-dense")}>
      <header className="summary-block-head">
        <div className="summary-block-titleline">
          {onOpen ? (
            <button type="button" className="quiet-btn summary-block-title" onClick={onOpen}>
              {entry.label}
            </button>
          ) : (
            <span className="summary-block-title">{entry.label}</span>
          )}
          {entry.tags.map((t) => (
            <span key={`${t.kind}:${t.value}`} className="tag summary-block-tag">
              {t.label}
            </span>
          ))}
        </div>
        {actions}
      </header>
      {entry.lines.map((row) => (
        <Said key={row.key} tone={row.tone} label={row.label} sub={row.sub} detail={row.detail} />
      ))}
      {entry.figures.length > 0 && (
        <FigureRow>
          {entry.figures.map((row) => (
            <Figure key={row.key} row={row} />
          ))}
        </FigureRow>
      )}
    </div>
  );
}
