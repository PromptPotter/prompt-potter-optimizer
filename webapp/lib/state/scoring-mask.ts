import { MATCHER_INFO } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

// A mask is a lens's text: `evaluator:<name>=<expression>` lays one part over the run's map
// (`cycle_paths.py::Lens`).

// The run's own criterion, off the served knob: the part an answer is graded by, and its text.
export interface ServedScoring {
  fitness: string | null;
  formula: string | null;
}

const matcherOf = (text: string) => wordRows(MATCHER_INFO).find(([, m]) => m.text === text);

// A part's text as the pick list names it: its grader where it is one alone, else the text itself.
export const graderName = (text: string): string => matcherOf(text)?.[0] ?? text;

// What a grader alone reads as its gold; empty beside a typed formula.
export const graderNote = (text: string): string => {
  const gold = matcherOf(text)?.[1].gold;
  return gold === undefined ? "" : `Its gold: ${gold}.`;
};

export function partLens(part: string, expression: string): string {
  return `evaluator:${part}=${expression}`;
}

// The text *lens* lays over *part*; null where it lays none.
export function partText(lens: string, part: string): string | null {
  const head = partLens(part, "");
  return lens.startsWith(head) ? lens.slice(head.length) : null;
}

// Whether *lens* IS the served criterion: it lays the graded part's own text.
export function spellsServed(lens: string, served: ServedScoring): boolean {
  return served.fitness !== null && served.formula !== null && lens === partLens(served.fitness, served.formula);
}

// The one minter of a lens; null asks nothing. The *served* criterion never goes out as a lens:
// sent as one, it re-scores the whole tree.
export function lensOf(text: string, served: ServedScoring | null): string | null {
  const lens = text.trim() || null;
  return lens === null || served === null || !spellsServed(lens, served) ? lens : null;
}
