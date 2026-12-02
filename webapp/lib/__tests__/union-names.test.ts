import { describe, expectTypeOf, it } from "vitest";
import type {
  HierarchyEntry,
  HierarchyResponse,
  ReadAnswers,
  RunEntry,
} from "@/lib/api/types";

// tsc reads these (the gate's typecheck): a union keeps its Python name, and a listed row is typed
// by what the listing serves.
describe("a served union is named as the server names it", () => {
  it("HierarchyEntry is what `GET /hierarchy/{address}` answers", () => {
    expectTypeOf<HierarchyEntry>().toEqualTypeOf<ReadAnswers["hierarchy-subtree"]>();
  });

  it("a listed campaign's cycles are RunEntry, never a candidate", () => {
    type Listed = Extract<HierarchyResponse["entries"][number], { entry_kind: "campaign" }>;
    expectTypeOf<Listed | Listed["children"][number]>().toEqualTypeOf<RunEntry>();
  });
});
