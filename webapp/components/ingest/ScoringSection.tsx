import { MATCHER_INFO, type DraftCampaignWire } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { useIngest } from "@/lib/state/ingest-flow";
import { Criterion } from "@/components/criterion/Criterion";
import { GoalLine } from "./GoalLine";
import { SetupFields, patchAt, type Commit } from "./SetupFields";

const PARTS = ["config", "evaluator"];
// The one name a start weighs (`cell_bindings.py`): price and time are the goal line's.
const SHORTER = "target_prompt_chars";

const matcherOf = (text: string) => wordRows(MATCHER_INFO).find(([, m]) => m.text === text);

// A `fitness` text as the pick list names it: its matcher where it is one alone, else the text itself.
const graderName = (text: string): string => matcherOf(text)?.[0] ?? text;

// The draft's two texts by the hand that writes them: the pick list `fitness`, the length's weight the composite
// part (`graded_parts.composite`). Every part's own field stands under "Formula and more"; a new part or a moved knob is `--set`'s and REST's.
export function ScoringSection({ draft, onCommit }: { draft: DraftCampaignWire; onCommit: Commit }) {
  const { applyPatch } = useIngest();
  const { graders } = draft;
  const { evaluator, graded_parts } = draft.config;
  const { fitness, composite } = graded_parts;
  const rows = draft.setup.scoring ?? [];
  const weighed = rows.flatMap((of) => ("rows" in of ? of.rows : [of])).find((r) => "key" in r && r.key === composite);
  const blank = weighed && "blank" in weighed ? weighed.blank : null;
  const grader = evaluator[fitness] ?? "";
  const gold = matcherOf(grader)?.[1].gold;
  // One part in both roles scales nothing but itself.
  const scaled = fitness === composite ? null : fitness;
  // The scaled part named alone weighs nothing, which is what the composite's served blank says.
  const weigh = (edit: (text: string) => string) =>
    applyPatch((served) => {
      const next = edit(served.config.evaluator[composite] ?? "");
      return patchAt([...PARTS, composite], next === fitness ? blank : next);
    });

  return (
    <Criterion
      text={evaluator[composite] ?? ""}
      fitness={scaled}
      onText={weigh}
      matcher={{
        value: graderName(grader),
        options: graders.map(graderName),
        note: gold === undefined ? "" : `Its gold: ${gold}.`,
        onPick: (name) =>
          applyPatch(patchAt([...PARTS, fitness], graders.find((text) => graderName(text) === name) ?? name)),
      }}
      weighs={SHORTER}
      note={
        <>
          <GoalLine />
          Below, how an answer is graded, and a weight for a shorter prompt: it steers the search, measured against the
          origin&rsquo;s own length.
        </>
      }
      fields={<SetupFields rows={rows} onCommit={onCommit} wide />}
    />
  );
}

// The step's answer while it stands closed.
export function scoringAnswer(draft: DraftCampaignWire): string {
  const { evaluator, graded_parts } = draft.config;
  return graderName(evaluator[graded_parts.fitness] ?? "");
}
