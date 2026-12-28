import { PANEL_TRIGGER_INFO, type OverlapReading } from "@/lib/api/types";
import { Details, HoverCard } from "@/components/ui";
import { fmtCells } from "@/lib/format";

// The arms off the line a trigger read onto the origin panel, and why: a monitor no election reads.
export function OverlapTriggers({ overlap }: { overlap: OverlapReading }) {
  const rates = overlap.triggered_rates;
  if (rates.length === 0) return null;
  return (
    <Details
      summary={`triggered · ${rates.length}`}
      facts={rates.map(({ arm, level, trigger }) => ({
        key: arm.key,
        label: arm.label,
        value: (
          <>
            {level.point} on {fmtCells(level.n)}{" "}
            <HoverCard content={PANEL_TRIGGER_INFO[trigger].sentence} focusable>
              <span>{PANEL_TRIGGER_INFO[trigger].label}</span>
            </HoverCard>
          </>
        ),
      }))}
    />
  );
}
