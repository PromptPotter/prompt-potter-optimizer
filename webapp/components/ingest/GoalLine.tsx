import { useState } from "react";
import { useIngest } from "@/lib/state/ingest-flow";
import { CommitInput, Term } from "@/components/ui";

const MEANT = `The run stops once the winning prompt, measured again on fresh rows, is surely this good. That is read at the
lower end of what those rows allow, so near it a few more rows are asked. At 100 % it uses its whole budget. Within the
seconds you give, an answer keeps its full score, at twice them three quarters, and the winner is picked by that score. A
reused answer keeps the time it was measured with, and one prompt can take half or twice as long at another hour.`;

const boxFocused = (part: HTMLElement | null) => part?.querySelector("input")?.focus();

/** What the run serves, in one line at the message box: a press on a part makes it a field. */
export function GoalLine() {
  const { goal, setGoal } = useIngest();
  if (goal === null) return null;
  const { right, within_s, formula } = goal;
  const share = Number((right * 100).toFixed(2));
  const speed = within_s === null ? "any speed" : `within ${within_s} s`;
  const setRight = (n: number | null) => setGoal({ right: (n ?? 100) / 100 });
  const setSpeed = (n: number | null) => setGoal({ within_s: n && Math.round(n * 10) / 10 });
  return (
    <div className="chat-goal">
      Goal: <GoalPart said={`${share} % right`} unit="% right" now={share} least={1} most={100} onSet={setRight} />,{" "}
      {formula !== null ? <>scored by <code>{formula}</code></> : (
        <GoalPart said={speed} unit="s an answer" now={within_s} least={0.1} most={3600} onSet={setSpeed} />
      )}{" "}
      {/* Last, so its card covers no part a press opens. */}
      <Term content={MEANT}>?</Term>
    </div>
  );
}

type Part = { said: string; unit: string; now: number | null; least: number; most: number; onSet: (n: number | null) => void };

// An emptied box sets null. Open over the text it was pressed at: a value that lands closes it, a refused one leaves it.
function GoalPart({ said, unit, now, least, most, onSet }: Part) {
  const { busy } = useIngest();
  const [open, setOpen] = useState<string | null>(null);
  if (open !== said) return <button type="button" className="quiet-btn" disabled={busy} onClick={() => setOpen(said)}>{said}</button>;
  const text = now === null ? "" : String(now);
  const taken = (typed: string) => !typed.trim() || (Number(typed) >= least && Number(typed) <= most);
  return (
    <span ref={boxFocused} onBlur={(e) => e.target instanceof HTMLInputElement && e.target.value === text && setOpen(null)}>
      <CommitInput
        inputMode="decimal"
        size={4}
        aria-label={unit}
        value={text}
        refusal={(typed) => (taken(typed) ? null : `it is a number from ${least} to ${most}`)}
        onCommit={(typed) => onSet(typed.trim() ? Number(typed) : null)}
      />{" "}
      {unit}
    </span>
  );
}
