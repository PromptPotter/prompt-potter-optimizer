import type { ArmReading } from "@/lib/api/types";
import { fmtUnit } from "@/lib/format";
import { HoverCard } from "@/components/ui";

// The shown searchpoint's own fitness; the bench and the run's spend are the masthead's alone.
export function SubjectHeadline({ reading }: { reading: ArmReading | null }) {
  const fitness = reading?.own?.fitness?.value;
  if (reading == null || fitness == null) return null;
  const { scored, short_of: shortOf } = reading.samples;
  return (
    <div className="subject-headline">
      <HoverCard
        className="subject-lift-card"
        focusable
        content={
          <>
            <p className="subject-lift-note">This candidate on the rows it measured.</p>
            {shortOf != null ? (
              <p className="subject-lift-note">
                It holds {scored} of the {shortOf} samples its own walk was asked — a partial panel,
                not a verdict.
              </p>
            ) : null}
          </>
        }
      >
        <span className="subject-headline-acc">
          {fmtUnit("score", fitness)}
          {shortOf != null ? (
            <span className="subject-headline-short">
              {" "}
              {scored}/{shortOf}
            </span>
          ) : null}
        </span>
      </HoverCard>
    </div>
  );
}
