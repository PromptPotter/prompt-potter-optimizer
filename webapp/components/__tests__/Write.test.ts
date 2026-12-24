import { expect, it } from "vitest";
import { askOf } from "@/components/Write";
import type { OptimizerLimit, ServedArm } from "@/lib/api/types";

const arm = {
  reading: { arm: { round: 4, key: "k1" } },
  prompts: { classify: { fields: { instructions: "sort it" }, shots: [] } },
} as unknown as ServedArm;
const none = { prompts: null, params: null, intents: {}, limits: {} };
const LIMITS: OptimizerLimit[] = [{ node: "plan", knob: "arms", label: "Versions a round", value: 4, integer: true }];

it("sends a hand's words, settings and limits on the version they were typed on, and no send drops a limit it refused", () => {
  const start = { origin_prompts: arm.prompts, pipeline_overlay: {}, config_overrides: {}, node_narrowing: {} };
  expect(askOf(arm, none, LIMITS)).toEqual({ round: 4, candidate_id: "k1", start });

  const prompts = { classify: { fields: { instructions: "sort it well" }, shots: [] } };
  const params = { classify: { temperature: 0 } };
  expect(askOf(arm, { ...none, prompts, params, limits: { rounds: "3", "plan.arms": "2" } }, LIMITS)).toEqual({
    round: 4,
    candidate_id: "k1",
    start: {
      origin_prompts: prompts,
      pipeline_overlay: params,
      config_overrides: { nodes: { plan: { config: { arms: 2 } } } },
      node_narrowing: {},
    },
    budget: { rounds: 3 },
  });

  for (const limits of [{ rounds: "-1" }, { rounds: "x" }, { "plan.arms": "1.5" }]) {
    expect(askOf(arm, { ...none, limits }, LIMITS)).toBeNull();
  }
});
