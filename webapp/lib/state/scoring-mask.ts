import { CELL_BINDINGS, type CellBinding } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";

// A dial at weight 0 is off, so the weights ARE the selection.
export type ScoringMask =
  | { kind: "dials"; weights: Readonly<Record<string, number>> }
  | { kind: "expression"; lens: string };

export const NO_DIALS: ScoringMask = { kind: "dials", weights: {} };

const CORE_BINDINGS: readonly CellBinding[] = wordRows(CELL_BINDINGS).map(([, m]) => m);

// The core's dials, then the campaign connector's own (`useConnector.ts::useCellBindings`).
export function dialTerms(own: readonly CellBinding[]): readonly CellBinding[] {
  return [...CORE_BINDINGS, ...own].filter((m) => m.dial !== null);
}

// The spelling `compiler.py::parse_dials` reads; served vocabulary order, so one set is one string.
export function dialsText(
  weights: Readonly<Record<string, number>>,
  own: readonly CellBinding[],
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

function spelled(mask: ScoringMask, own: readonly CellBinding[]): string | null {
  if (mask.kind === "expression") return mask.lens.trim() || null;
  const text = dialsText(mask.weights, own);
  return text ? DIALS + text : null;
}

// The run's own criterion: its formula, and the mask `servedMask` reads off it.
export interface ServedScoring {
  formula: string | null;
  mask: ScoringMask;
}

// Whether *lens* IS the served criterion, in either spelling: its formula, or its dials weight by
// weight (an off dial is an absent one). Read off the lens's own text, so a connector's term is
// compared, never dropped for being outside the vocabulary at hand.
export function spellsServed(lens: string, served: ServedScoring): boolean {
  if (served.formula !== null && lens === SCORE + served.formula) return true;
  if (served.mask.kind === "expression") return lens === served.mask.lens;
  if (!lens.startsWith(DIALS)) return false;
  const [a, b] = [dialsOf(lens.slice(DIALS.length)), served.mask.weights];
  const on = (w: number | undefined) => (w !== undefined && w > 0 ? w : 0);
  return [...new Set([...Object.keys(a), ...Object.keys(b)])].every((name) => on(a[name]) === on(b[name]));
}

// The one minter of a lens; null asks nothing. The *served* criterion never goes out as a lens:
// sent as one, it re-scores the whole tree.
export function lensOf(mask: ScoringMask, own: readonly CellBinding[], served: ServedScoring | null): string | null {
  const lens = spelled(mask, own);
  return lens === null || served === null || !spellsServed(lens, served) ? lens : null;
}

// A lens as its editor re-opens it: `dials:` as its dials, any other as an expression.
export function maskOf(lens: string): ScoringMask {
  return lens.startsWith(DIALS) ? { kind: "dials", weights: dialsOf(lens.slice(DIALS.length)) } : { kind: "expression", lens };
}
