import { CELL_BINDINGS, type CellBinding } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

// A name a slider weighs: its row, and the factor its weight is written in (`cell_bindings.py::CellBinding.factor`).
export type Weighable = CellBinding & { factor: string };
// By name, each above 0 and at most 1: weight 0 is no factor.
export type Weights = Readonly<Record<string, number>>;

const SLOT = "{w}";
const CORE = wordRows(CELL_BINDINGS).map(([, row]) => row);

// The core's names, then the connector's own: the one order the factors stand in.
export function weighables(own: readonly CellBinding[]): readonly Weighable[] {
  return [...CORE, ...own].flatMap((row) => (row.factor === null ? [] : [{ ...row, factor: row.factor }]));
}

const written = (term: Weighable, weight: number) => ` * ${term.factor.replaceAll(SLOT, String(weight))}`;

// The text of the composite part (`graded_parts.composite`): *fitness*, by its name, scaled by one factor a weight.
export function writeWeights(fitness: string, weights: Weights, terms: readonly Weighable[]): string {
  const factors = terms.map((term) => {
    const weight = weights[term.name];
    return weight === undefined || weight === 0 ? "" : written(term, weight);
  });
  return fitness + factors.join("");
}

// The weights *text* spells, or null where `writeWeights` did not write it.
export function readWeights(text: string, fitness: string, terms: readonly Weighable[]): Weights | null {
  if (!text.startsWith(fitness)) return null;
  const weights: Record<string, number> = {};
  let rest = text.slice(fitness.length);
  for (const term of terms) {
    const head = ` * ${term.factor.slice(0, term.factor.indexOf(SLOT))}`;
    if (!rest.startsWith(head)) continue;
    const weight = Number.parseFloat(rest.slice(head.length));
    // Two names' factors may open alike: only the whole one is this name's.
    if (!(weight > 0 && weight <= 1) || !rest.startsWith(written(term, weight))) continue;
    weights[term.name] = weight;
    rest = rest.slice(written(term, weight).length);
  }
  return rest === "" ? weights : null;
}
