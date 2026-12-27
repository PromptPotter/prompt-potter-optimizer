import { useId, useState } from "react";
import type { CheckinQuestion, DraftPatch } from "@/lib/api/types";
import { Select } from "@/components/ui";
import { patchAt } from "./SchemaFields";

// Answers to the questions on the task are sent together: they join its text, and one turn reads them all. Each is
// free text, the offered answers its suggestions: "a default label" is no answer until it names one.
export function TaskQuestions({
  questions,
  onAnswer,
}: {
  questions: CheckinQuestion[];
  onAnswer: (answers: Record<string, string>) => void;
}) {
  const [texts, setTexts] = useState<Record<string, string>>({});
  const answers = Object.fromEntries(
    questions.flatMap((q) => (texts[q.prompt]?.trim() ? [[q.prompt, texts[q.prompt]!.trim()]] : [])),
  );
  const id = useId();
  return (
    <>
      {questions.map((q, i) => (
        <li key={q.prompt}>
          {q.prompt}{" "}
          <input
            type="text"
            value={texts[q.prompt] ?? ""}
            onChange={(e) => setTexts({ ...texts, [q.prompt]: e.target.value })}
            placeholder="Your answer"
            aria-label={q.prompt}
            list={`${id}-${i}`}
          />
          <datalist id={`${id}-${i}`}>
            {q.options.map((opt) => (
              <option key={opt} value={opt} />
            ))}
          </datalist>
        </li>
      ))}
      <li>
        <button type="button" disabled={Object.keys(answers).length === 0} onClick={() => onAnswer(answers)}>
          Answer
        </button>
      </li>
    </>
  );
}

// A served question carries the patch path its answer is written at, and the answers it takes.
export function QuestionAnswer({
  question,
  onApply,
}: {
  question: CheckinQuestion;
  onApply: (patch: DraftPatch) => void;
}) {
  const [text, setText] = useState("");

  const submit = (answer: string) => {
    const value = answer.trim();
    if (value) onApply(patchAt(question.path, value));
  };

  return (
    <>
      {question.prompt}{" "}
      {question.options.length > 0 ? (
        <Select
          value={text}
          placeholder="— choose —"
          options={question.options.map((opt) => ({ value: opt, label: opt }))}
          onChange={(opt) => {
            setText(opt);
            submit(opt);
          }}
        />
      ) : (
        <>
          <input
            type="text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Your answer"
            aria-label="Your answer"
          />{" "}
          <button type="button" disabled={!text.trim()} onClick={() => submit(text)}>
            Answer
          </button>
        </>
      )}
    </>
  );
}
