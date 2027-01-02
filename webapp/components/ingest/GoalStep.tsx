import { Fragment } from "react";
import { GOAL_AXIS_INFO, GOAL_THEN_WORDS, type RunGoal } from "@/lib/api/types";
import { wordKeys, wordRows } from "@/lib/api/words";
import type { GoalEdit } from "@/lib/hooks/useIngestFlow";
import { type Setting, settingText, settingValue } from "@/lib/setting";
import { SettingRow } from "@/components/setting/SettingRow";
import { SegmentedControl, Term } from "@/components/ui";
import { LOOK } from "./SetupFields";
import { SetupStep } from "./SetupStep";

const NEXT = wordKeys(GOAL_THEN_WORDS).map((value) => ({ value, label: value }));
const NEXT_SAID = "Beside right answers, count the";

// The goal in one line, a typed one no server holds yet too: each number it sets in its axis's served words.
function goalSaid(goal: RunGoal): string {
  const parts = wordRows(GOAL_AXIS_INFO).flatMap(([axis, info]) => {
    const n = settingText({ kind: "number", ...info }, goal[axis]);
    return n === "" ? [] : info.said.replaceAll("{n}", n).replace("{then}", goal.then);
  });
  return [...parts, ...(goal.more_right === null ? [GOAL_THEN_WORDS[goal.then]] : [])].join(", ");
}

/** What the run is for: its step's one line, and a field for each part, set until the run has started. */
export function GoalStep({ goal, setGoal }: { goal: RunGoal | null; setGoal: ((edit: GoalEdit) => void) | null }) {
  if (goal === null) return null;
  return (
    <SetupStep step="goal" answer={goalSaid(goal)}>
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
