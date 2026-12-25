import { MATCHER_INFO, type DraftCampaignWire } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import type { FieldSchema } from "@/lib/derivations";
import type { IngestFlow } from "@/lib/hooks/useIngestFlow";
import { Criterion } from "@/components/criterion/Criterion";
import { SchemaFields, patchAt, type Commit } from "./SchemaFields";

const PARTS = ["config", "evaluator"];

const matcherOf = (text: string) => wordRows(MATCHER_INFO).find(([, m]) => m.text === text);

// A `fitness` text as the pick list names it: its matcher where it is one alone, else the text itself.
const graderName = (text: string): string => matcherOf(text)?.[0] ?? text;

// The draft's two texts by the hand that writes them: the pick list `fitness`, the sliders the composite
// part (`graded_parts.composite`). Every part's own field stands under "Formula and more"; a new part or a moved knob is `--set`'s and REST's.
export function ScoringSection({
  draft,
  schema,
  onApply,
  onCommit,
}: {
  draft: DraftCampaignWire;
  schema: FieldSchema;
  onApply: IngestFlow["applyPatch"];
  onCommit: Commit;
}) {
  const { evaluator, graded_parts } = draft.config;
  const { fitness, composite } = graded_parts;
  const parts = PARTS.reduce<FieldSchema | undefined>((at, key) => at?.properties?.[key], schema);
  const grader = evaluator[fitness] ?? "";
  const graders = parts?.properties?.[fitness]?.examples ?? [];
  const gold = matcherOf(grader)?.[1].gold;
  // One part in both roles scales nothing but itself.
  const scaled = fitness === composite ? null : fitness;
  // The scaled part named alone weighs nothing, which is what the composite's served blank says.
  const weigh = (edit: (text: string) => string) =>
    onApply((served) => {
      const next = edit(served.config.evaluator[composite] ?? "");
      return patchAt([...PARTS, composite], next === fitness ? (parts?.properties?.[composite]?.blank ?? null) : next);
    });

  return (
    <Criterion
      startRung={1}
      text={evaluator[composite] ?? ""}
      fitness={scaled}
      onText={weigh}
      onDials={scaled === null ? undefined : () => weigh(() => scaled)}
      matcher={{
        value: graderName(grader),
        options: graders.map(graderName),
        note: gold === undefined ? "" : `Its gold: ${gold}.`,
        onPick: (name) =>
          onApply(patchAt([...PARTS, fitness], graders.find((text) => graderName(text) === name) ?? name)),
      }}
      note="What this campaign optimizes for. Fitness always counts; pull a dial up to also reward a faster, shorter or cheaper prompt. Each anchor is measured on the origin and locked there."
      fields={<SchemaFields schema={schema} values={draft} onCommit={onCommit} wide />}
    />
  );
}

// The step's answer while it stands closed.
export function scoringAnswer(draft: DraftCampaignWire): string {
  const { evaluator, graded_parts } = draft.config;
  return graderName(evaluator[graded_parts.fitness] ?? "");
}
