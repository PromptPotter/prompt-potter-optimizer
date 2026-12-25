import type { HierarchyStep, Said } from "@/lib/api/types";

export interface RayStep {
  // Never a window index, which shifts when a new cycle is discovered.
  key: string;
  // The address of the cycle it was filed on.
  cycle: string;
  // In `cycle`'s OWN ledger: below the viewed cycle it is an address to navigate to, never a moment to fold to.
  offset: number;
  ts: string;
  // served: `StepFacts.gap_before_s`, heartbeats included
  gapBeforeS: number;
  cluster: number;
  activity: Said;
  round: number | null;
  arm: string | null;
  // served: `StepFacts.candidate`, the bar its round and arm name
  candidate: string | null;
  // served: `StepFacts.host`, the outer candidate that asked an inner run's launch
  host: string | null;
}

// Only steps BELOW `root` cluster: the root's own events are the story being told.
export function raySteps(served: readonly HierarchyStep[], root: string): RayStep[] {
  const steps: RayStep[] = [];

  for (const step of served) {
    const { activity, offset, ts, gap_before_s, round, arm, candidate, host } = step.facts;
    const cycle = step.parent;
    const prev = steps[steps.length - 1];
    const address = { activity, round, arm, candidate, host };

    if (prev && prev.cycle === cycle && cycle !== root) {
      steps[steps.length - 1] = {
        ...prev,
        offset,
        ts,
        cluster: prev.cluster + 1,
        ...address,
      };
      continue;
    }

    steps.push({
      key: step.address,
      cycle,
      offset,
      ts,
      gapBeforeS: gap_before_s,
      cluster: 1,
      ...address,
    });
  }
  return steps;
}

// One bar of the shared axis: its address, the round it ran in, its arm.
export interface LaneBar {
  key: string;
  round: number | null;
  arm: string | null;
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
// steps in served order. `centers` are the bars' own (`plot-axis.ts::plotAxis`).
export function placeSteps(
  steps: readonly RayStep[],
  bars: readonly LaneBar[],
  centers: readonly number[],
  rootKey: string,
  parentOf: (address: string) => string | null,
): PlacedStep[] {
  if (bars.length === 0) return [];
  const column = new Map(bars.map((b, i) => [b.key, i]));
  const half = Math.min(0.5, ...centers.slice(1).map((c, i) => (c - centers[i]!) / 2));
  const barOf = (s: RayStep): number | undefined => {
    for (const named of [s.candidate, s.host]) if (named !== null && column.has(named)) return column.get(named);
    for (let a: string | null = s.cycle; a !== null; a = parentOf(a)) if (column.has(a)) return column.get(a);
    const named = s.round === null ? bars.findIndex((b) => b.arm !== null && b.arm === s.arm) : -1;
    return named < 0 ? undefined : named;
  };

  const slots = new Map<string, Slot>();
  const ends = new Map<number, number>();
  const join = (key: string, k: number, lo: number, hi: number, band: boolean, round: number | null) => {
    const slot = slots.get(key) ?? { lo, hi, band, at: [] };
    slot.at.push(k);
    slots.set(key, slot);
    if (round !== null) ends.set(round, Math.max(ends.get(round) ?? 0, Date.parse(steps[k]!.ts)));
  };
  const band = (round: number, k: number): boolean => {
    const ran = bars.flatMap((b, i) => (b.round === round ? [centers[i]!] : []));
    if (ran.length > 0) join(`r${round}`, k, ran[0]! - half, ran[ran.length - 1]! + half, true, round);
    return ran.length > 0;
  };
  const timeless: number[] = [];
  steps.forEach((s, k) => {
    const i = barOf(s);
    if (i !== undefined) join(`c${i}`, k, centers[i]! - half * 0.8, centers[i]! + half * 0.8, false, bars[i]!.round);
    else if (s.round === null || s.cycle !== rootKey || !band(s.round, k)) timeless.push(k);
  });
  const rounds = [...new Set(bars.flatMap((b) => (b.round === null ? [] : [b.round])))].sort((a, b) => a - b);
  for (const k of timeless) {
    const t = Date.parse(steps[k]!.ts);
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
