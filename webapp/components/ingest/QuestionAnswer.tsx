import { useState } from "react";
import type { CheckinQuestion } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { Select } from "@/components/ui";
import { patchAt } from "./SchemaFields";

// A served question carries the patch path its answer is written at, and the answers it takes.
export function QuestionAnswer({ question }: { question: CheckinQuestion }) {
  const { applyPatch } = useIngest();
  const [text, setText] = useState("");

  const submit = (answer: string) => {
    const value = answer.trim();
    if (value) applyPatch(patchAt(question.path, value));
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
