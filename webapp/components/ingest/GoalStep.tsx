import { Fragment } from "react";
import { GOAL_AXIS_INFO, type RunGoal, type SetupStep as Step } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import type { GoalEdit } from "@/lib/hooks/useIngestFlow";
import { type Setting, settingText, settingValue } from "@/lib/setting";
import { SettingRow } from "@/components/setting/SettingRow";
import { SegmentedControl, Term } from "@/components/ui";
import { LOOK } from "./SetupFields";
import { SetupStep } from "./SetupStep";

const NEXT = [
  { value: "price" as const, label: "price" },
  { value: "time" as const, label: "time" },
];
const NEXT_SAID = "Beside right answers, count the";

// Each number that is set, then what counts beside right answers.
function goalSaid(goal: RunGoal): string {
  const { right, within_s, within_usd, then, more_right } = goal;
  const typed = (axis: keyof typeof GOAL_AXIS_INFO) => settingText({ kind: "number", ...GOAL_AXIS_INFO[axis] }, goal[axis]);
  return [
    `${settingText({ kind: "number", ...GOAL_AXIS_INFO.right }, right)} % right`,
    within_s === null ? "" : `within ${typed("within_s")} s`,
    within_usd === null ? "" : `at most $${typed("within_usd")} per 1,000 answers`,
    more_right === null
      ? `then the ${then === "price" ? "cheaper" : "faster"}`
      : `twice the ${then} for ${more_right} more right in 100, half for ${more_right} fewer`,
  ].filter(Boolean).join(", ");
}

const NO_GAPS: ReadonlySet<Step | null> = new Set();

/** What the run is for: its step's one line, and a field for each part, set until the run has started. */
export function GoalStep({
  goal,
  setGoal,
  gapped = NO_GAPS,
}: {
  goal: RunGoal | null;
  setGoal: ((edit: GoalEdit) => void) | null;
  gapped?: ReadonlySet<Step | null>;
}) {
  if (goal === null) return null;
  return (
    <SetupStep step="goal" answer={goalSaid(goal)} gapped={gapped}>
      <fieldset className="goal-fields" disabled={setGoal === null}>
        {wordRows(GOAL_AXIS_INFO).map(([axis, info]) => {
          const type: Setting = { kind: "number", ...info };
          const words = `${info.title} (${info.unit})`;
          return (
            <Fragment key={axis}>
              {axis === "more_right" && (
                <p>
                  {NEXT_SAID}{" "}
                  <SegmentedControl options={NEXT} value={goal.then} onChange={(then) => setGoal?.({ then })} ariaLabel={NEXT_SAID} />
                </p>
              )}
              <p>
                <SettingRow
                  look={LOOK}
                  type={type}
                  name={words}
                  label={<><Term content={info.meant}>{words}</Term>{" "}</>}
                  text={settingText(type, goal[axis])}
                  blank={info.blank}
                  // An emptied share is the whole of it; any other box emptied drops its number.
                  onCommit={(text) => setGoal?.({ [axis]: settingValue(type, text) ?? (axis === "right" ? 1 : null) })}
                />
              </p>
            </Fragment>
          );
        })}
      </fieldset>
    </SetupStep>
  );
}
