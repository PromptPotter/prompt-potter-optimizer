import type { DraftPatch, OriginLastResolution, RaisedCommand } from "@/lib/api/types";
import { Button } from "@/components/ui";
import { QuestionAnswer } from "./QuestionAnswer";

// What the check-in found out and what it still asks. A proposal arrives already shaped as the
// `edit-draft-campaign` a click fires, worded — never rebuild one.
export function OriginCheckinPanel({
  lastResolution,
  raised,
  onApply,
}: {
  lastResolution: OriginLastResolution | null;
  raised: RaisedCommand[];
  onApply: (patch: DraftPatch) => void;
}) {
  const questions = lastResolution?.questions ?? [];
  if (questions.length === 0 && raised.length === 0) return null;
  return (
    <section className="asks" aria-label="Proposals and questions">
      {raised.map((cmd, i) => (
        <div key={i} className="ask">
          <p>{cmd.label}</p>
          <p className="quiet">{cmd.evidence}</p>
          <Button variant="primary" aria-label={`Use this: ${cmd.label}`} onClick={() => onApply(cmd.payload.patch)}>Use this</Button>
        </div>
      ))}
      {questions.map((q, i) => (
        <div key={`q${i}`} className="ask">
          <QuestionAnswer question={q} onApply={onApply} />
        </div>
      ))}
    </section>
  );
}
