import { Button, CopyItem, DataTable, Empty, Pane, ReadState } from "@/components/ui";
import type { CellRow } from "@/lib/api/types";
import { read } from "@/lib/api";
import { PLACEHOLDER } from "@/lib/format";
import { useKeys } from "@/lib/hooks/useKeys";
import { useRead } from "@/lib/hooks/useRead";
import { useSampleRows } from "@/lib/hooks/useSampleRows";
import { choose, useChosen, type Turn } from "@/lib/state/workspace";
import { OpenedCell, Verdict } from "./OpenedCell";
import { answerOf } from "./SamplesTable";

// One question, by the answer being read: what every candidate answered to it, and that answer whole. Its arrows step
// over the list it stands in, as last filtered, keeping to the candidate being read.
export function QuestionPane({ of, turn }: { of: string; turn: Turn }) {
  const { body, all, rows, show } = useSampleRows({});
  const row = all.find(({ cells }) => cells.some((c) => c?.answer === of));
  const at = row?.cells.findIndex((c) => c?.answer === of) ?? null;
  const walk = rows.filter((r) => answerOf(r, at) !== null);
  const place = row ? walk.indexOf(row) : -1;
  const goes = (by: -1 | 1) => {
    const next = place < 0 ? undefined : walk[place + by];
    return (
      next &&
      (() => {
        show({ last: next.position });
        turn(answerOf(next, at)!.answer);
      })
    );
  };
  const [back, on] = [goes(-1), goes(1)];
  const own = useChosen()?.of === of;
  useKeys(own ? { k: back, j: on } : {});
  const names = body?.candidates ?? [];
  const gradedAt = at === null ? null : (names[at]?.graded_at ?? null);
  const answer = useRead(read("answer", { answer: of, graded_at: gradedAt }));
  const asked = row?.cells.flatMap((cell, i) => (cell ? [{ cell, label: names[i]!.label }] : [])) ?? [];
  return (
    <Pane
      name={
        <>
          <button type="button" className="quiet-btn" onClick={() => choose({ kind: "questions", of: "" })}>
            Questions ›
          </button>{" "}
          {row ? `#${row.position}` : "one answer"}
        </>
      }
      actions={
        row && (
          <>
            <Button variant="ghost" title="The question before (k)" aria-label="The question before" disabled={!back} onClick={back}>
              ↑
            </Button>
            <Button variant="ghost" title="The next question (j)" aria-label="The next question" disabled={!on} onClick={on}>
              ↓
            </Button>
          </>
        )
      }
      menu={answer.status === "ready" && <CopyItem data={answer.data}>Copy this answer as JSON</CopyItem>}
    >
      <ReadState read={answer} subject="this answer">
        {(cell) => (
          <div className="stack-10">
            <p className="question-text">{cell.query}</p>
            {cell.ground_truth !== null && (
              <p>
                Right answer: <strong>{cell.ground_truth_text}</strong>
              </p>
            )}
            {asked.length > 1 && (
              <DataTable<{ cell: CellRow; label: string }>
                dense
                ariaLabel="What every candidate answered"
                columns={[
                  { id: "candidate", label: "Candidate", width: "12ch", cell: ({ label }) => label },
                  { id: "said", label: "It said", width: "minmax(8ch, 1fr)", cell: ({ cell: c }) => <span title={c.predicted}>{c.predicted || PLACEHOLDER}</span> },
                  { id: "verdict", label: "Fitness", width: "14ch", cell: ({ cell: c }) => <Verdict cell={c} /> },
                ]}
                rows={asked}
                getRowId={({ cell: c }) => c.answer}
                activeRowId={of}
                onRowClick={({ cell: c }) => turn(c.answer)}
                maxHeight="32vh"
                empty={<Empty>No candidate was asked it.</Empty>}
              />
            )}
            {/* Keyed by the address, so the next question starts on its first node again. */}
            <OpenedCell key={of} cell={cell} by={at === null ? "the candidate" : names[at]!.label} />
          </div>
        )}
      </ReadState>
    </Pane>
  );
}
