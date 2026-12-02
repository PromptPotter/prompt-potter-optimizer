import type { ArmReading } from "@/lib/api/types";
import { fmtUnit } from "@/lib/format";
import { useViewedDashboard } from "@/lib/state/poll";
import { HoverCard } from "@/components/ui";

// The shown searchpoint's own fitness; the bench and the run's spend are the masthead's alone.
export function SubjectHeadline({ reading }: { reading: ArmReading | null }) {
  const { dash } = useViewedDashboard();
  const fitness = reading?.own?.fitness?.value;
  if (reading == null || fitness == null) return null;
  // served: its line row's count sentence, joined on `arm.key`; an arm off the line has none.
  const short = dash?.line.find((a) => a.reading.arm.key === reading.arm.key)?.short_panel ?? null;
  return (
    <div className="subject-headline">
      <HoverCard
        className="subject-lift-card"
        focusable
        content={
          <>
            <p className="subject-lift-note">This candidate on the rows it measured.</p>
            {short?.detail ? <p className="subject-lift-note">{short.detail}</p> : null}
          </>
        }
      >
        <span className="subject-headline-acc">
          {fmtUnit("score", fitness)}
          {short?.value ? <span className="subject-headline-short"> {short.value}</span> : null}
        </span>
      </HoverCard>
    </div>
  );
}
