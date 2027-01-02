import type { DraftCampaignWire } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { graderName, graderNote } from "@/lib/state/scoring-mask";
import { Criterion } from "@/components/criterion/Criterion";
import { SetupFields, patchAt, type Commit } from "./SetupFields";

// How an answer is graded: the pick list writes `fitness`. Every part's own field stands under "Formula and more"; a
// new part or a moved knob is `--set`'s and REST's.
export function ScoringSection({ draft, onCommit }: { draft: DraftCampaignWire; onCommit: Commit }) {
  const { applyPatch } = useIngest();
  const { graders } = draft;
  const { fitness } = draft.config.graded_parts;
  const grader = draft.config.evaluator[fitness] ?? "";

  return (
    <Criterion
      text={graderName(grader)}
      matcher={{
        part: fitness,
        value: graderName(grader),
        options: graders.map(graderName),
        note: graderNote(grader),
        onPick: (name) =>
          applyPatch(patchAt(["config", "evaluator", fitness], graders.find((text) => graderName(text) === name) ?? name)),
      }}
      fields={<SetupFields rows={draft.setup.scoring ?? []} onCommit={onCommit} wide />}
    />
  );
}

// The step's answer while it stands closed.
export function scoringAnswer(draft: DraftCampaignWire): string {
  const { evaluator, graded_parts } = draft.config;
  return graderName(evaluator[graded_parts.fitness] ?? "");
}
