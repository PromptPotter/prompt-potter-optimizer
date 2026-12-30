import { useState } from "react";
import type { Wish } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { settingRefusal } from "@/lib/setting";
import { CommitInput, SegmentedControl, Term } from "@/components/ui";

const MEANT = `The run stops once the winning prompt, measured again on fresh rows, is surely this good. That is read at the
lower end of what those rows allow, so near it a few more rows are asked. At 100 % it uses its whole budget. Within the
seconds you give, an answer keeps its full score, at twice them three quarters, and the winner is picked by that score. A
reused answer keeps the time it was measured with, and one prompt can take half or twice as long at another hour. The last
part speaks after right answers: between new prompts equally right the cheaper wins, or the faster. With a number, a
prompt that takes twice as much wins only with that many more right in 100. One that gets no more right than the winner
so far never replaces it, however cheap or fast.`;

// The number a press on the last part lays.
const OPENS_AT = 20;
const COUNTS = [
  { value: "price" as const, label: "price" },
  { value: "time" as const, label: "time" },
];

const boxFocused = (part: HTMLElement | null) => part?.querySelector("input")?.focus();

/** What the run serves, in one line: a press on a part makes it a field. */
export function GoalLine() {
  const { goal, setGoal } = useIngest();
  if (goal === null) return null;
  const { right, within_s, formula, wish } = goal;
  const share = Number((right * 100).toPrecision(12));
  const speed = within_s === null ? "any speed" : `within ${within_s} s`;
  const setRight = (n: number | null) => setGoal({ right: (n ?? 100) / 100 });
  const setSpeed = (n: number | null) => setGoal({ within_s: n && Math.round(n * 10) / 10 });
  return (
    <div className="chat-goal">
      Goal: <GoalPart said={`${share} % right`} unit="% right" now={share} least={1} most={100} onSet={setRight} />,{" "}
      {formula !== null ? <>scored by <code>{formula}</code></> : (
        <GoalPart said={speed} unit="s an answer" now={within_s} least={0.1} most={3600} onSet={setSpeed} />
      )}
      , <WishPart wish={wish} onSet={(next) => setGoal({ wish: next })} />{" "}
      {/* Last, so its card covers no part a press opens. */}
      <Term content={MEANT}>?</Term>
    </div>
  );
}

// Unpressed it speaks between equals alone; a press lays a number, and an emptied box takes it back.
function WishPart({ wish, onSet }: { wish: Wish; onSet: (wish: Wish) => void }) {
  const { busy } = useIngest();
  const { counts, more_right } = wish;
  if (more_right === null)
    return (
      <button type="button" className="quiet-btn" disabled={busy} onClick={() => onSet({ counts, more_right: OPENS_AT })}>
        then the {counts === "price" ? "cheaper" : "faster"}
      </button>
    );
  return (
    <span>
      twice the{" "}
      <SegmentedControl
        options={COUNTS}
        value={counts}
        onChange={(next) => onSet({ counts: next, more_right })}
        ariaLabel="What counts after right answers"
      />{" "}
      only for
      <CommitInput
        inputMode="decimal"
        size={3}
        aria-label="more right in 100"
        value={String(more_right)}
        refusal={settingRefusal({ kind: "number", minimum: 0.1, maximum: 100 })}
        onCommit={(typed) => onSet({ counts, more_right: typed.trim() ? Number(typed) : null })}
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
