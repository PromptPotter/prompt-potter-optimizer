import { PANEL_TRIGGER_INFO, READING_STATE_INFO, type OverlapReading } from "@/lib/api/types";
import { Details, HoverCard } from "@/components/ui";
import { fmtCells, fmtUnit, PLACEHOLDER } from "@/lib/format";

// The arms off the line a trigger read onto the origin panel, and why: a monitor no election reads.
export function OverlapTriggers({ overlap }: { overlap: OverlapReading }) {
  const { triggered } = overlap;
  if (triggered.length === 0) return null;
  return (
    <Details
      summary={`triggered · ${triggered.length}`}
      facts={triggered.map(({ trigger, reading }, i) => {
        const why = PANEL_TRIGGER_INFO[trigger];
        return {
          key: reading.b?.address.individual_id ?? String(i),
          label: reading.b?.address.arm?.label ?? PLACEHOLDER,
          value: (
            <>
              {reading.state === "read"
                ? `${fmtUnit(reading.headline.measurand.unit, reading.headline.rate_b)} on ${fmtCells(reading.b.n)}`
                : READING_STATE_INFO[reading.state].label}{" "}
              <HoverCard content={why.detail} focusable>
                <span>{why.label}</span>
              </HoverCard>
            </>
          ),
        };
      })}
    />
  );
}
