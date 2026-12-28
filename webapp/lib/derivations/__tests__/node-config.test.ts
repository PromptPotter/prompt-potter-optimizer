import { describe, expect, it } from "vitest";
import { configRows, movedLocks, seedOverlayFromRows } from "../node-config";
import type { NodeConfigParam } from "@/lib/api/types";

// A plain text knob nothing moves; a case states what its param differs in.
const param = (over: Partial<NodeConfigParam>): NodeConfigParam => ({
  key: "", value: null, declared: null, kind: "string", integer: false, nullable: false,
  minimum: null, exclusive_minimum: null, maximum: null, exclusive_maximum: null,
  options: [], description: "", summary: "", never_axis: "", movable_by: [], held: false,
  source: "default", permitted: [], role: "", pickable: "any", axis: [], lockable: true, ...over,
});

const schema: Record<string, NodeConfigParam[]> = {
  llm_only: [
    param({
      key: "model",
      value: "openai/gpt-oss-120b",
      kind: "model",
      options: ["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
      movable_by: ["proposer"],
      source: "dataset",
      permitted: ["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
    }),
    param({
      key: "reasoning_effort",
      role: "effort",
      value: "low",
      kind: "enum",
      options: ["low", "medium", "high"],
      movable_by: ["proposer"],
      source: "dataset",
      permitted: ["low", "medium", "high"],
    }),
    param({
      key: "temperature",
      kind: "number",
      integer: false,
      minimum: null,
      maximum: null,
      value: 0,
      movable_by: ["proposer"],
      source: "dataset",
    }),
    param({
      key: "max_tokens",
      kind: "number",
      value: null,
      movable_by: ["proposer"],
      source: "dataset",
    }),
  ],
};

const NESTED = param({
  key: "layout",
  value: { instruction: ["plan"] },
  kind: "nested",
  movable_by: ["proposer"],
  source: "dataset",
});
// `schema_owned` fences only the OPTIMIZER, never the operator setting the value.
const OWNED = param({
  key: "answer_fields",
  value: ["answer"],
  kind: "nested",
  never_axis: "schema_owned",
  movable_by: [],
  source: "dataset",
});
const prompt = (key: string, open: boolean): NodeConfigParam =>
  param({
    key,
    value: "text",
    kind: "prompt",
    movable_by: open ? ["proposer"] : [],
    held: !open,
    source: "dataset",
  });
const HELD = param({ key: "num_results", kind: "number", movable_by: [] });
const OWN = { llm_only: { reasoning_effort: "high" } };

// The fork's start, sent with no round trip: the values emission is its `pipeline_overlay`, the moved locks its
// `optimizer_narrowing`. Each row: the params beside the schema's, the candidate's overlay, the operator's edits, the
// overlay sent.
const FORK: [string, NodeConfigParam[], Record<string, unknown>, Record<string, string>, Record<string, Record<string, unknown>>][] = [
  ["keeps candidate params + operator edits, drops inherited-untouched", [], OWN, { "llm_only.temperature": "0.7" }, { llm_only: { reasoning_effort: "high", temperature: 0.7 } }],
  ["an untouched dialog re-emits exactly the candidate overlay, never the floor it seeds over", [], OWN, {}, OWN],
  ["lets the operator override the model", [], OWN, { "llm_only.model": "openai/gpt-oss-20b" }, { llm_only: { reasoning_effort: "high", model: "openai/gpt-oss-20b" } }],
  ["emits a nested param as its OBJECT", [NESTED], {}, { "llm_only.layout": '{"instruction":["critique"]}' }, { llm_only: { layout: { instruction: ["critique"] } } }],
  ["emits an emptied box as null, the wire's clear, and one that held nothing not at all", [], { llm_only: { reasoning_effort: null } }, { "llm_only.temperature": "" }, { llm_only: { temperature: null } }],
  ["lets the operator set a schema-owned key", [OWNED, HELD], { llm_only: { answer_fields: ["answer"] } }, { "llm_only.answer_fields": '["reasoning"]' }, { llm_only: { answer_fields: ["reasoning"] } }],
  ["keeps a prompt's text out of the overlay", [prompt("instruction", true), prompt("persona", false)], { llm_only: { instruction: "evolved" } }, {}, {}],
];

describe("the fork's start", () => {
  it.each(FORK)("%s", (_, extra, seed, edits, sent) => {
    const rows = configRows({ llm_only: [...schema.llm_only!, ...extra] }, seed, "values");
    expect(seedOverlayFromRows(rows, edits)).toEqual(sent);
    expect(movedLocks(rows), "a lock no one pressed was sent").toEqual({});
    const pressed = rows.map((r) => (r.key === "model" ? { ...r, allowed: ["b"] } : { ...r, locked: !r.locked }));
    const locks = rows.map((r) => [r.key, r.key === "model" ? { allowed: ["b"] } : { open: r.locked }]);
    expect(movedLocks(pressed)).toEqual({ llm_only: Object.fromEntries(locks) });
  });
});
