import type { SubjectFact, SubjectReading } from "@/lib/api/types";

// One fact beside every compared subject, null where one has none.
export interface FactLine {
  fact: SubjectFact;
  held: readonly (SubjectFact | null)[];
}

// THE comparison, by what is served: a fact every subject words alike is said once; any other, one that only some
// have among them, is a line of its own. In served order; a subject with no reading yet decides nothing.
export function compareFacts(subjects: readonly (SubjectReading | null)[]): { same: FactLine[]; differs: FactLine[] } {
  const named = new Map(subjects.flatMap((s) => s?.facts ?? []).map((f) => [f.key, f]));
  const lines = [...named.values()].map((fact) => ({
    fact,
    held: subjects.map((s) => s?.facts.find((f) => f.key === fact.key) ?? null),
  }));
  const alike = ({ fact, held }: FactLine) =>
    subjects.every((s, i) => s === null || (held[i]?.text === fact.text && held[i].open === fact.open));
  return { same: lines.filter(alike), differs: lines.filter((line) => !alike(line)) };
}
