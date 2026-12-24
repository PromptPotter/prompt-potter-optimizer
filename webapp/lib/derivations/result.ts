import type { HierarchyCycle } from "@/lib/api/types";

// What came out of a run, as every surface says it: the held-back examples' verdict once it is read, else the
// one over the examples the search worked with.
export function resultOf(facts: HierarchyCycle["facts"] | null | undefined) {
  const bench = facts?.bench?.vs_origin ?? null;
  const unseen = bench?.state === "read";
  return { pair: unseen ? bench : (facts?.standing?.vs_origin ?? null), unseen };
}
