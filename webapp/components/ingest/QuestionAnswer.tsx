import { useState } from "react";
import type { CheckinQuestion, DraftPatch } from "@/lib/api/types";
import { Button, Select } from "@/components/ui";
import { patchAt } from "./SchemaFields";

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
      <p>{question.prompt}</p>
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
        <form className="ask-say" onSubmit={(e) => { e.preventDefault(); submit(text); }}>
          <input
            type="text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Your answer"
            aria-label={question.prompt}
          />
          <Button type="submit" disabled={!text.trim()}>Answer</Button>
        </form>
      )}
    </>
  );
}
