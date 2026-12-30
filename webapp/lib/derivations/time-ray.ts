import type { HierarchyStep } from "@/lib/api/types";
import type { AxisSlot, PlotAxis } from "@/lib/plot-axis";

// A bar's slot, its band its round; `arm` is its arm's key, which a step of no round names.
export interface BarSlot extends AxisSlot {
  arm: string | null;
}

// One stop: the served step, or the run of `cluster` neighbours it stands for.
export interface RayStep {
  // Its address keys the stop, never a window index, which shifts when a new cycle is discovered.
  first: HierarchyStep;
  // What the stop says and where a press goes. Its `offset` is in its `parent`'s OWN ledger: below
  // the viewed cycle that is an address to navigate to, never this lane's playhead.
  last: HierarchyStep;
  cluster: number;
}

// Only steps BELOW `root` cluster: the root's own events are the story being told.
export function raySteps(served: readonly HierarchyStep[], root: string): RayStep[] {
  const steps: RayStep[] = [];
  for (const step of served) {
    const prev = steps[steps.length - 1];
    if (prev && prev.last.parent === step.parent && step.parent !== root)
      steps[steps.length - 1] = { ...prev, last: step, cluster: prev.cluster + 1 };
    else steps.push({ first: step, last: step, cluster: 1 });
  }
  return steps;
}

// `x` is a fraction of the plot; a `band` step is its round's, under no one bar.
export interface PlacedStep {
  step: RayStep;
  x: number;
  band: boolean;
}

interface Slot {
  lo: number;
  hi: number;
  band: boolean;
  at: number[];
}

// Each step on the bars' axis, by served fields alone: the bar its (round, arm) addresses, the bar that
// asked it (an inner run's host), the bar its cycle hangs from, the bar its arm names where it has no round (a bench
// pass); else its round's band (a hold, a parent re-measured, an election); any other (a pause, the
// stop, a round's hold before it has a bar, an inner step of no host) joins the first band still
// running at its time, else the last. An inner run's round is its own ledger's. A slot spreads its
// steps in served order.
export function placeSteps(
  steps: readonly RayStep[],
  { slots: bars, centers, bands }: PlotAxis<BarSlot>,
  rootKey: string,
  parentOf: (address: string) => string | null,
): PlacedStep[] {
  if (bars.length === 0) return [];
  const column = new Map(bars.map((b, i) => [b.key, i]));
  const half = Math.min(0.5, ...centers.slice(1).map((c, i) => (c - centers[i]!) / 2));
  const barOf = ({ parent, facts }: HierarchyStep): number | undefined => {
    for (const named of [facts.candidate, facts.host]) if (named !== null && column.has(named)) return column.get(named);
    for (let a: string | null = parent; a !== null; a = parentOf(a)) if (column.has(a)) return column.get(a);
    const named = facts.round === null ? bars.findIndex((b) => b.arm !== null && b.arm === facts.arm) : -1;
    return named < 0 ? undefined : named;
  };

  const slots = new Map<string, Slot>();
  const ends = new Map<number, number>();
  const join = (key: string, k: number, lo: number, hi: number, band: boolean, round: number | null | undefined) => {
    const slot = slots.get(key) ?? { lo, hi, band, at: [] };
    slot.at.push(k);
    slots.set(key, slot);
    if (round != null) ends.set(round, Math.max(ends.get(round) ?? 0, Date.parse(steps[k]!.last.facts.ts)));
  };
  const band = (round: number, k: number): boolean => {
    const ran = bars.flatMap((b, i) => (b.band === round ? [centers[i]!] : []));
    if (ran.length > 0) join(`r${round}`, k, ran[0]! - half, ran[ran.length - 1]! + half, true, round);
    return ran.length > 0;
  };
  const timeless: number[] = [];
  steps.forEach(({ last }, k) => {
    const i = barOf(last);
    const { round } = last.facts;
    if (i !== undefined) join(`c${i}`, k, centers[i]! - half * 0.8, centers[i]! + half * 0.8, false, bars[i]!.band);
    else if (round === null || last.parent !== rootKey || !band(round, k)) timeless.push(k);
  });
  const rounds = [...new Set(bands.map((b) => b.band))].sort((a, b) => a - b);
  for (const k of timeless) {
    const t = Date.parse(steps[k]!.last.facts.ts);
    band(rounds.find((r) => t <= (ends.get(r) ?? -Infinity)) ?? rounds[rounds.length - 1]!, k);
  }

  const placed: PlacedStep[] = [];
  for (const { lo, hi, band, at } of slots.values()) {
    at.sort((a, b) => a - b).forEach((k, j) => {
      placed[k] = { step: steps[k]!, x: lo + ((hi - lo) * (j + 0.5)) / at.length, band };
    });
  }
  return placed.filter(Boolean);
}
