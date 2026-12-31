import { MATCHER_INFO, type DraftCampaignWire } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { useIngest } from "@/lib/state/ingest-flow";
import { Criterion } from "@/components/criterion/Criterion";
import { GoalLine } from "./GoalLine";
import { SetupFields, patchAt, type Commit } from "./SetupFields";

const matcherOf = (text: string) => wordRows(MATCHER_INFO).find(([, m]) => m.text === text);

// A `fitness` text as the pick list names it: its matcher where it is one alone, else the text itself.
const graderName = (text: string): string => matcherOf(text)?.[0] ?? text;

// What the run is for, then how an answer is graded: the pick list writes `fitness`. Every part's own field stands
// under "Formula and more"; a new part or a moved knob is `--set`'s and REST's.
export function ScoringSection({ draft, onCommit }: { draft: DraftCampaignWire; onCommit: Commit }) {
  const { applyPatch } = useIngest();
  const { graders } = draft;
  const { fitness } = draft.config.graded_parts;
  const grader = draft.config.evaluator[fitness] ?? "";
  const gold = matcherOf(grader)?.[1].gold;

  return (
    <>
      <GoalLine />
      <Criterion
        text={graderName(grader)}
        matcher={{
          part: fitness,
          value: graderName(grader),
          options: graders.map(graderName),
          note: gold === undefined ? "" : `Its gold: ${gold}.`,
          onPick: (name) =>
            applyPatch(patchAt(["config", "evaluator", fitness], graders.find((text) => graderName(text) === name) ?? name)),
        }}
        fields={<SetupFields rows={draft.setup.scoring ?? []} onCommit={onCommit} wide />}
      />
    </>
  );
}

// The step's answer while it stands closed.
export function scoringAnswer(draft: DraftCampaignWire): string {
  const { evaluator, graded_parts } = draft.config;
  return graderName(evaluator[graded_parts.fitness] ?? "");
}
