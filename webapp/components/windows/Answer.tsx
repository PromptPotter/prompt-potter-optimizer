import { Button, Empty, ReadState } from "@/components/ui";
import { WinHead } from "@/components/desk/WinHead";
import { OpenedCell } from "@/components/measurements/OpenedCell";
import { shownData } from "@/lib/hooks/useRead";
import { useCells } from "@/lib/hooks/useCells";
import { openWindow } from "@/lib/state/workspace";

const CYCLE = { scope: "cycle" } as const;

// One answer: the question, what was wanted, what came, and the way through every step. The step to the next
// one walks the run's rows as they were served.
export function AnswerWindow({ answer }: { answer: string | null }) {
  const { read } = useCells(CYCLE);
  const cells = shownData(read)?.cells ?? [];
  const at = cells.findIndex((c) => c.answer === answer);
  const step = (by: -1 | 1) => {
    const next = cells[at + by];
    return { disabled: at < 0 || next === undefined, onClick: () => next && openWindow("answer", next.answer) };
  };
  if (answer === null) return <Empty>Press an example to read its answer here.</Empty>;
  return (
    <>
      <WinHead>
        <Button variant="ghost" className="win-act" {...step(-1)}>Before</Button>
        <Button variant="ghost" className="win-act" {...step(1)}>Next</Button>
      </WinHead>
      <ReadState read={read} subject="this answer">{(body) => <OpenedCell answer={answer} gradedAt={body.graded_at} />}</ReadState>
    </>
  );
}
