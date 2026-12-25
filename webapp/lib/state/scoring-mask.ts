// A mask is a lens's text: `evaluator:<name>=<expression>` lays one part over the run's map
// (`cycle_paths.py::Lens`); any other lens (`abort:`) is passed as typed.
export const EVALUATOR_LENS = "evaluator:";

// The run's own criterion, off the served knob: the part each role reads, and the composite's text.
export interface ServedScoring {
  fitness: string | null;
  composite: string | null;
  formula: string | null;
}

export function partLens(part: string, expression: string): string {
  return `${EVALUATOR_LENS}${part}=${expression}`;
}

// The text *lens* lays over *part*; null where it lays none.
export function partText(lens: string, part: string): string | null {
  const head = partLens(part, "");
  return lens.startsWith(head) ? lens.slice(head.length) : null;
}

// Whether *lens* IS the served criterion: it lays the composite part's own text.
export function spellsServed(lens: string, served: ServedScoring): boolean {
  return served.composite !== null && served.formula !== null && lens === partLens(served.composite, served.formula);
}

// The preset the toolbar offers: the composite read as the `fitness` part alone; null where the
// knob names one part for both.
export function fitnessLens(served: ServedScoring): string | null {
  const { fitness, composite } = served;
  return fitness === null || composite === null || fitness === composite ? null : partLens(composite, fitness);
}

// A typed sample list, read as the server reads one (`cycle_paths.py::parse_sample_ids`): split on commas, each
// part trimmed, an empty one skipped. Null is every sample; undefined is a text that names no list.
export function sampleList(text: string): number[] | null | undefined {
  const ids = text.split(",").map((t) => t.trim()).filter(Boolean);
  if (!ids.every((t) => /^\d+$/.test(t))) return undefined;
  return ids.length > 0 ? ids.map(Number) : null;
}

// The one minter of a lens; null asks nothing. The *served* criterion never goes out as a lens:
// sent as one, it re-scores the whole tree.
export function lensOf(text: string, served: ServedScoring | null): string | null {
  const lens = text.trim() || null;
  return lens === null || served === null || !spellsServed(lens, served) ? lens : null;
}
