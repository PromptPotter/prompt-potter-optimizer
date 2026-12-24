import { describe, expect, it } from "vitest";
import { configRows, forkOverlay, rowIntents } from "../node-config";
import type { NodeConfigParam } from "@/lib/api/types";
import { fixture } from "@/lib/test-fixtures";

const schema: Record<string, NodeConfigParam[]> = {
  llm_only: [
    fixture("NodeConfigParam", {
      key: "model",
      value: "openai/gpt-oss-120b",
      kind: "model",
      options: ["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
      movable_by: ["proposer"],
      source: "dataset",
      permitted: ["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
    }),
    fixture("NodeConfigParam", {
      key: "reasoning_effort",
      role: "effort",
      value: "low",
      kind: "enum",
      options: ["low", "medium", "high"],
      movable_by: ["proposer"],
      source: "dataset",
      permitted: ["low", "medium", "high"],
    }),
    fixture("NodeConfigParam", {
      key: "temperature",
      kind: "number",
      integer: false,
      minimum: null,
      maximum: null,
      value: 0,
      movable_by: ["proposer"],
      source: "dataset",
    }),
    fixture("NodeConfigParam", {
      key: "max_tokens",
      kind: "number",
      value: null,
      movable_by: ["proposer"],
      source: "dataset",
    }),
  ],
};

const NESTED = fixture("NodeConfigParam", {
  key: "layout",
  value: { instruction: ["plan"] },
  kind: "nested",
  movable_by: ["proposer"],
  source: "dataset",
});
// `schema_owned` fences only the OPTIMIZER, never the operator setting the value.
const OWNED = fixture("NodeConfigParam", {
  key: "answer_fields",
  value: ["answer"],
  kind: "nested",
  never_axis: "schema_owned",
  movable_by: [],
  source: "dataset",
});
const prompt = (key: string, open: boolean): NodeConfigParam =>
  fixture("NodeConfigParam", {
    key,
    value: "text",
    kind: "prompt",
    movable_by: open ? ["proposer"] : [],
    held: !open,
    source: "dataset",
  });
const HELD = fixture("NodeConfigParam", { key: "num_results", kind: "number", movable_by: [] });
const OWN = { llm_only: { reasoning_effort: "high" } };

// The fork's start: its `pipeline_overlay`, and the rows' intents its `node_narrowing`. Each row: the params beside the
// schema's, the candidate's overlay, the operator's edits, the overlay sent, and the params sent held.
const FORK: [string, NodeConfigParam[], Record<string, Record<string, unknown>>, Record<string, string>, Record<string, unknown>, string[]][] = [
  ["keeps candidate params + operator edits, drops inherited-untouched", [], OWN, { temperature: "0.7" }, { llm_only: { reasoning_effort: "high", temperature: 0.7 } }, []],
  ["an untouched box re-emits exactly the candidate overlay, never the floor it seeds over", [], OWN, {}, OWN, []],
  ["lets the operator override the model", [], OWN, { model: "openai/gpt-oss-20b" }, { llm_only: { reasoning_effort: "high", model: "openai/gpt-oss-20b" } }, []],
  ["emits a nested param as its OBJECT", [NESTED], {}, { layout: '{"instruction":["critique"]}' }, { llm_only: { layout: { instruction: ["critique"] } } }, []],
  ["emits a seeded key whose box is emptied as null, the wire's clear", [NESTED], { llm_only: { layout: { instruction: ["plan"] } } }, { layout: "" }, { llm_only: { layout: null } }, []],
  ["lets the operator set a schema-owned key, and never makes it an axis", [OWNED], { llm_only: { answer_fields: ["answer"] } }, { answer_fields: '["reasoning"]' }, { llm_only: { answer_fields: ["reasoning"] } }, ["answer_fields"]],
  ["keeps a prompt's text out of the overlay, and a held prompt held", [prompt("instruction", true), prompt("persona", false)], {}, {}, {}, ["persona"]],
  ["sends a param the campaign holds as held", [HELD], {}, {}, {}, ["num_results"]],
];

describe("the fork's start", () => {
  it.each(FORK)("%s", (_, extra, own, edits, sent, held) => {
    const rows = configRows({ llm_only: [...schema.llm_only!, ...extra] }, own, "values").map((r) => ({ ...r, text: edits[r.key] ?? r.text }));
    expect(forkOverlay(own, { llm_only: rows })).toEqual(sent);
    expect(rowIntents(rows).filter((r) => !r.open).map((r) => r.key)).toEqual(held);
  });
});
