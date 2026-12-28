import {
  PROMPT_FIELD_INFO,
  type DraftCampaignWire,
  type DraftPatch,
  type NodePrompt,
  type PromptFieldInfo,
} from "@/lib/api/types";

// A key the served table does not name is labelled by its own words, with no hint.
export function promptField(key: string): PromptFieldInfo {
  const meta = PROMPT_FIELD_INFO[key];
  if (meta === undefined) return { label: key.replace(/_/g, " "), hint: null, rows: null };
  return meta;
}

export function promptFieldLabel(key: string): string {
  return promptField(key).label;
}

// A draft's `origin_prompts` (fields per step) read as the individual's loci: a draft carries no shots.
export function draftPrompts(
  origin: Record<string, Record<string, string>>,
): Record<string, NodePrompt> {
  return Object.fromEntries(
    Object.entries(origin).map(([node, fields]) => [node, { fields, shots: [] }]),
  );
}

// *fields* with one set to what was typed, none of them blank.
export function withField(fields: Record<string, string>, key: string, text: string): Record<string, string> {
  return Object.fromEntries(Object.entries({ ...fields, [key]: text }).filter(([, said]) => said.trim() !== ""));
}

// One field of a draft's origin prompt, built on what the draft holds at its turn: the patch replaces every node's.
export const promptEdit =
  (node: string, field: string, text: string) =>
  ({ held: { origin_prompts: held } }: DraftCampaignWire): DraftPatch => ({
    origin_prompts: { ...held, [node]: withField(held[node] ?? {}, field, text) },
  });
