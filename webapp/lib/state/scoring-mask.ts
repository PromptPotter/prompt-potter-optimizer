import { CELL_TERM_META, type CellTerm } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

// A dial at weight 0 is off, so the weights ARE the selection.
export type ScoringMask =
  | { kind: "dials"; weights: Readonly<Record<string, number>> }
  | { kind: "expression"; lens: string };

export const NO_DIALS: ScoringMask = { kind: "dials", weights: {} };

const CORE_TERMS: readonly CellTerm[] = wordRows(CELL_TERM_META).map(([, m]) => m);

// The core's dials, then the campaign connector's own (`useConnector.ts::useCellTerms`).
export function dialTerms(own: readonly CellTerm[]): readonly CellTerm[] {
  return [...CORE_TERMS, ...own].filter((m) => m.dial !== null);
}

// The spelling `compiler.py::parse_dials` reads; served vocabulary order, so one set is one string.
export function dialsText(
  weights: Readonly<Record<string, number>>,
  own: readonly CellTerm[],
): string {
  return dialTerms(own).flatMap((m) => {
    const w = weights[m.name];
    return w !== undefined && w > 0 ? [`${m.name}=${w}`] : [];
  }).join(",");
}

export function dialsOf(text: string): Record<string, number> {
  const weights: Record<string, number> = {};
  for (const pair of text.split(",")) {
    const [name, raw] = pair.split("=").map((part) => part.trim());
    const weight = Number(raw);
    if (name && raw && Number.isFinite(weight)) weights[name] = weight;
  }
  return weights;
}

export function servedMask(
  formula: string | null | undefined,
  weights: Readonly<Record<string, number>> | null | undefined,
): ScoringMask {
  if (weights) return { kind: "dials", weights };
  return formula ? { kind: "expression", lens: SCORE + formula } : NO_DIALS;
}

const SCORE = "score:";
const DIALS = "dials:";

function spelled(mask: ScoringMask, own: readonly CellTerm[]): string | null {
  if (mask.kind === "expression") return mask.lens.trim() || null;
  const text = dialsText(mask.weights, own);
  return text ? DIALS + text : null;
}

// The run's own criterion: its formula, and the mask `servedMask` reads off it.
export interface ServedScoring {
  formula: string | null;
  mask: ScoringMask;
}

// The one minter of a lens; null asks nothing. The *served* criterion, in either spelling, never
// goes out as a lens: sent as one, it re-scores the whole tree.
export function lensOf(mask: ScoringMask, own: readonly CellTerm[], served: ServedScoring | null): string | null {
  const lens = spelled(mask, own);
  if (served === null || lens === null) return lens;
  return lens === spelled(served.mask, own) || lens === SCORE + served.formula ? null : lens;
}

// A lens as its editor re-opens it: `dials:` as its dials, any other as an expression.
export function maskOf(lens: string): ScoringMask {
  return lens.startsWith(DIALS) ? { kind: "dials", weights: dialsOf(lens.slice(DIALS.length)) } : { kind: "expression", lens };
}
