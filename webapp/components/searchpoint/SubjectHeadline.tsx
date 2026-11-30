import type { ArmReading } from "@/lib/api/types";
import { fmtUnit } from "@/lib/format";
import { HoverCard } from "@/components/ui";

// The shown searchpoint's own fitness; the bench and the run's spend are the masthead's alone.
export function SubjectHeadline({ reading }: { reading: ArmReading | null }) {
  const fitness = reading?.own?.fitness?.value;
  if (reading == null || fitness == null) return null;
  const { scored, short_of: shortOf } = reading.samples;
  const cut = shortOf != null;
  return (
    <div className="subject-headline">
      <HoverCard
        className="subject-lift-card"
        focusable
        content={
          <>
            <p className="subject-lift-note">This candidate on the rows it measured.</p>
            {cut ? (
              <p className="subject-lift-note">
                Measurement stopped at {scored} of the {shortOf} samples its round reached — a
                partial panel, not a verdict.
              </p>
            ) : null}
          </>
        }
      >
        <span className="subject-headline-acc">
          {fmtUnit("score", fitness)}
          {cut ? (
            <span className="subject-headline-cut">
              {" "}
              {scored}/{shortOf}
            </span>
          ) : null}
        </span>
      </HoverCard>
    </div>
  );
}
