import type { OriginLastResolution, RaisedCommand } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { QuestionAnswer } from "./QuestionAnswer";

// A proposal arrives already shaped as the `edit-draft-campaign` a click fires, worded — never rebuild one.
export function OriginCheckinPanel({
  lastResolution,
  raised,
}: {
  lastResolution: OriginLastResolution | null;
  raised: RaisedCommand[];
}) {
  const { applyPatch } = useIngest();
  const questions = lastResolution?.questions ?? [];
  if (!lastResolution?.assessment && questions.length === 0 && raised.length === 0) return null;

  return (
    <section>
      {lastResolution?.assessment ? (
        <p>
          <i>{lastResolution.assessment}</i>
        </p>
      ) : null}
      <ul>
        {raised.map((cmd, i) => (
          <li key={i}>
            {cmd.label} <small>{cmd.evidence}</small>{" "}
            <button type="button" onClick={() => applyPatch(cmd.payload.patch)}>
              Apply
            </button>
          </li>
        ))}
        {questions.map((q, i) => (
          <li key={`q${i}`}>
            <QuestionAnswer question={q} />
          </li>
        ))}
      </ul>
    </section>
  );
}
