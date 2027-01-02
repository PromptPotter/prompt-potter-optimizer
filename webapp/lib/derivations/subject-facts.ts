import type { SubjectFact, SubjectFacts } from "@/lib/api/types";

// One fact beside every compared subject, null where one has none.
export interface FactLine {
  fact: SubjectFact;
  held: readonly (SubjectFact | null)[];
}

// THE comparison, by what is served: a fact every subject words alike is said once; any other, one that only some
// have among them, is a line of its own. In served order; a subject not answered yet decides nothing.
export function compareFacts(subjects: readonly (SubjectFacts | null)[]): { same: FactLine[]; differs: FactLine[] } {
  const named = new Map(subjects.flatMap((s) => s?.facts ?? []).map((f) => [f.key, f]));
  const lines = [...named.values()].map((fact) => ({
    fact,
    held: subjects.map((s) => s?.facts.find((f) => f.key === fact.key) ?? null),
  }));
  const said = (f: SubjectFact | null | undefined) => f && [f.text, f.open, f.elements?.digest].join();
  const alike = ({ fact, held }: FactLine) => subjects.every((s, i) => s === null || said(held[i]) === said(fact));
  // A level and its range stand together: a range alone would name no figure.
  const figure = ({ fact }: FactLine) => fact.key.replace(/_band$/, "");
  const apart = new Set(lines.filter((line) => !alike(line)).map(figure));
  return { same: lines.filter((line) => !apart.has(figure(line))), differs: lines.filter((line) => apart.has(figure(line))) };
}
