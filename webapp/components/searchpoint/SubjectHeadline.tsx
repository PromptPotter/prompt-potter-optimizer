import type { ArmReading } from "@/lib/api/types";
import { HoverCard } from "@/components/ui";

// The shown searchpoint's training fitness; the final result is the masthead's alone.
export function SubjectHeadline({ reading }: { reading: ArmReading | null }) {
  const fitness = reading?.own?.fitness?.point;
  if (reading == null || fitness == null) return null;
  // served: its count sentence, null on a whole walk of its own.
  const short = reading.samples.count;
  return (
    <div className="subject-headline">
      <HoverCard
        className="subject-lift-card"
        focusable
        content={
          <>
            <p className="subject-lift-note">This candidate on the training questions it measured, never the final result.</p>
            {short?.detail ? <p className="subject-lift-note">{short.detail}</p> : null}
          </>
        }
      >
        <span className="subject-headline-acc">
          {fitness}
          {short?.value ? <span className="text-dim-xs"> {short.value}</span> : null}
        </span>
      </HoverCard>
    </div>
  );
}
