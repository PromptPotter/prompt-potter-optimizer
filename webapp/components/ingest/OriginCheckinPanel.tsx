import type { DraftPatch, OriginLastResolution, RaisedCommand } from "@/lib/api/types";
import { QuestionAnswer, TaskQuestions } from "./QuestionAnswer";

// A proposal arrives already shaped as the `edit-draft-campaign` a click fires, worded — never rebuild one.
export function OriginCheckinPanel({
  lastResolution,
  raised,
  onApply,
  onAnswer,
}: {
  lastResolution: OriginLastResolution | null;
  raised: RaisedCommand[];
  onApply: (patch: DraftPatch) => void;
  onAnswer: (answers: Record<string, string>) => void;
}) {
  const questions = lastResolution?.questions ?? [];
  const onTask = questions.filter((q) => q.field === "task_description");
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
            <button type="button" onClick={() => onApply(cmd.payload.patch)}>
              Apply
            </button>
          </li>
        ))}
        {questions
          .filter((q) => !onTask.includes(q))
          .map((q, i) => (
            <li key={`q${i}`}>
              <QuestionAnswer question={q} onApply={onApply} />
            </li>
          ))}
        {onTask.length > 0 ? <TaskQuestions questions={onTask} onAnswer={onAnswer} /> : null}
      </ul>
    </section>
  );
}
