import { useState } from "react";
import type { RunGoal } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { settingRefusal } from "@/lib/setting";
import { CommitInput, SegmentedControl, Term } from "@/components/ui";

const MEANT = `The run stops once the winning prompt, measured again on fresh rows, is surely this good. That is read at the
lower end of what those rows allow, so near it a few more rows are asked. At 100 % it uses its whole budget. Within the
seconds you give, an answer keeps its full score, at twice them three quarters, and the winner is picked by that score. A
reused answer keeps the time it was measured with, and one prompt can take half or twice as long at another hour. The last
part speaks directly after right answers: a prompt as right as the winner so far and cheaper, or faster, replaces it,
and one as right and dearer does not. With a number, a prompt that takes twice as much wins only with that many more
right in 100. A price or time nobody reported decides nothing.`;

const NEXT = [
  { value: "price" as const, label: "cheaper" },
  { value: "time" as const, label: "faster" },
];

const boxFocused = (part: HTMLElement | null) => part?.querySelector("input")?.focus();

/** What the run is for, in one line: a press on a part makes it a field. */
export function GoalLine() {
  const { goal, setGoal } = useIngest();
  if (goal === null) return null;
  const { right, within_s } = goal;
  const share = Number((right * 100).toPrecision(12));
  const speed = within_s === null ? "any speed" : `within ${within_s} s`;
  const setRight = (n: number | null) => setGoal({ right: (n ?? 100) / 100 });
  const setSpeed = (n: number | null) => setGoal({ within_s: n && Math.round(n * 10) / 10 });
  return (
    <div className="chat-goal">
      Goal: <GoalPart said={`${share} % right`} unit="% right" now={share} least={1} most={100} onSet={setRight} />,{" "}
      <GoalPart said={speed} unit="s an answer" now={within_s} least={0.1} most={3600} onSet={setSpeed} />,{" "}
      <NextPart then={goal.then} more_right={goal.more_right} onSet={setGoal} />{" "}
      {/* Last, so its card covers no part a press opens. */}
      <Term content={MEANT}>?</Term>
    </div>
  );
}

type Next = Pick<RunGoal, "then" | "more_right"> & { onSet: (edit: Partial<RunGoal>) => void };

// Open over the text it was pressed at, as `GoalPart` is; an emptied box charges nothing.
function NextPart({ then, more_right, onSet }: Next) {
  const { busy } = useIngest();
  const [open, setOpen] = useState<string | null>(null);
  const said =
    more_right !== null
      ? `twice the ${then} only for ${more_right} more right in 100`
      : `then the ${then === "price" ? "cheaper" : "faster"}`;
  if (open !== said) return <button type="button" className="quiet-btn" disabled={busy} onClick={() => setOpen(said)}>{said}</button>;
  return (
    <span>
      then the{" "}
      <SegmentedControl
        options={NEXT}
        value={then}
        onChange={(next) => (next === then ? setOpen(null) : onSet({ then: next }))}
        ariaLabel="What decides between prompts as right"
      />
      , twice the {then} only for
      <CommitInput
        inputMode="decimal"
        size={3}
        aria-label="more right in 100"
        placeholder="any"
        value={more_right === null ? "" : String(more_right)}
        refusal={settingRefusal({ kind: "number", minimum: 0.1, maximum: 100 })}
        onCommit={(typed) => onSet({ more_right: typed.trim() ? Number(typed) : null })}
      />
      more right in 100
    </span>
  );
}

type Part = { said: string; unit: string; now: number | null; least: number; most: number; onSet: (n: number | null) => void };

// An emptied box sets null. Open over the text it was pressed at: a value that lands closes it, a refused one leaves it.
function GoalPart({ said, unit, now, least, most, onSet }: Part) {
  const { busy } = useIngest();
  const [open, setOpen] = useState<string | null>(null);
  if (open !== said) return <button type="button" className="quiet-btn" disabled={busy} onClick={() => setOpen(said)}>{said}</button>;
  const text = now === null ? "" : String(now);
  return (
    <span ref={boxFocused} onBlur={(e) => e.target instanceof HTMLInputElement && e.target.value === text && setOpen(null)}>
      <CommitInput
        inputMode="decimal"
        size={4}
        aria-label={unit}
        value={text}
        refusal={settingRefusal({ kind: "number", minimum: least, maximum: most })}
        onCommit={(typed) => onSet(typed.trim() ? Number(typed) : null)}
      />{" "}
      {unit}
    </span>
  );
}
