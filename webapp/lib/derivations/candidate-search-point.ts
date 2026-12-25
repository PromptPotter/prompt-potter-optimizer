// Seeds from the RESOLVED config, so an editor opens on every value the arm ran.

import type { NodePrompt, ServedArm } from "@/lib/api/types";

export interface CandidateSearchPoint {
  origin_prompts: Record<string, NodePrompt>;
  pipeline_overlay: Record<string, unknown>;
}

export function searchPoint(
  prompts: Record<string, NodePrompt> | null | undefined,
  overlay: Record<string, unknown> | null | undefined,
): CandidateSearchPoint {
  return {
    origin_prompts: prompts ?? {},
    pipeline_overlay: overlay ?? {},
  };
}

// One arm of a round, in flight or filed: both reads serve the one `ServedArm` shape.
export function servedArm(arms: readonly ServedArm[], key: string | null): ServedArm | null {
  if (!key) return null;
  return arms.find((a) => a.reading.arm.key === key) ?? null;
}

export function armSearchPoint(arm: ServedArm | null): CandidateSearchPoint | null {
  return arm ? searchPoint(arm.prompts, arm.resolved_params) : null;
}
