import type { OriginLastResolution, RaisedCommand } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { QuestionAnswer, TaskQuestions } from "./QuestionAnswer";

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
        {raised.map((cmd) => (
          <li key={cmd.label}>
            {cmd.label} <small>{cmd.evidence}</small>{" "}
            <button type="button" onClick={() => applyPatch(cmd.payload.patch)}>
              Apply
            </button>
          </li>
        ))}
        {questions
          .filter((q) => !onTask.includes(q))
          .map((q) => (
            <li key={q.prompt}>
              <QuestionAnswer question={q} />
            </li>
          ))}
        {onTask.length > 0 ? <TaskQuestions questions={onTask} /> : null}
      </ul>
    </section>
  );
}
