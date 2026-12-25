// The Plot's x-axis, derived from the served rows alone: a band scale whose slots (a candidate, a
// cell, a sample) sit at (i + ½)/n in served order, grouped by round. Fractions of the plot, so a
// width change costs no work; the gutters are CSS constants (`ui/Plot.module.css`).

export interface AxisSlot {
  key: string;
  // The round a slot ran in; null where the rows hold no rounds (cells, samples, buckets).
  round: number | null;
  // Its arm's key (`reading.arm.key`), which with the round addresses its bill; none on a slot of no
  // arm (a run's bar, a round no arm is served of).
  arm?: string | null;
  label: string;
  // A candidate the head holds that the viewed moment does not: its place, never a value. An axis
  // of no moment (cells, samples, buckets) has none.
  ahead: boolean;
}

export interface AxisRound {
  round: number;
  // Its slots, first and last, in served order.
  from: number;
  to: number;
}

export interface PlotAxis {
  slots: readonly AxisSlot[];
  centers: readonly number[];
  // One slot's width.
  step: number;
  rounds: readonly AxisRound[];
}

export function plotAxis(slots: readonly AxisSlot[]): PlotAxis {
  const n = slots.length;
  const rounds: AxisRound[] = [];
  slots.forEach(({ round }, i) => {
    const last = rounds[rounds.length - 1];
    if (round === null) return;
    if (last && last.round === round && last.to === i - 1) last.to = i;
    else rounds.push({ round, from: i, to: i });
  });
  return { slots, centers: slots.map((_, i) => (i + 0.5) / n), step: n === 0 ? 0 : 1 / n, rounds };
}

// A round as every surface spells it: no round label is served, its number is.
export function roundLabel(round: number): string {
  return `R${round}`;
}

// The slot a fraction of the plot falls in: a column is the hit, never its drawn mark.
export function slotAt(axis: PlotAxis, f: number): number {
  return Math.min(axis.slots.length - 1, Math.max(0, Math.floor(f * axis.slots.length)));
}

// A round's own band, edge to edge of its slots.
export function roundBand(axis: PlotAxis, r: AxisRound): readonly [number, number] {
  return [r.from * axis.step, (r.to + 1) * axis.step];
}

export type PlotDomain = readonly [number, number];

// ONE padded axis over every value a set of marks draws: a per-row scale hides how they differ.
export function paddedDomain(values: readonly number[]): PlotDomain | null {
  if (values.length === 0) return null;
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const pad = (hi - lo || 1) * 0.1;
  return [lo - pad, hi + pad];
}

// A value axis from its unit and the values drawn on it: a rate or a score is read on its own
// whole range, 0 to 1; an amount (a spend, a count) on 0 to its largest; any other on its padded
// extent. No drawn value: no axis.
export function unitDomain(unit: string, values: readonly number[]): PlotDomain | null {
  if (values.length === 0) return null;
  const hi = Math.max(...values);
  const lo = Math.min(...values);
  if ((unit === "rate" || unit === "score") && lo >= 0 && hi <= 1) return [0, 1];
  if (lo >= 0) return [0, hi > 0 ? hi : 1];
  return paddedDomain(values);
}

// About five round ticks of 1, 2 or 5 × 10^k across a domain.
export function domainTicks([lo, hi]: PlotDomain): number[] {
  const raw = (hi - lo) / 5;
  const pow = 10 ** Math.floor(Math.log10(raw));
  const step = ([1, 2, 5, 10].find((m) => m * pow >= raw) ?? 10) * pow;
  const ticks: number[] = [];
  for (let k = Math.ceil(lo / step); k * step <= hi + step * 1e-9; k++) ticks.push(k * step);
  return ticks;
}

// A label a lane may draw: its box, centred on (x, y), and its rank: lower draws first.
export interface LabelBox {
  x: number;
  y: number;
  w: number;
  h: number;
  rank: number;
}

// Which labels to draw so no two touch: by rank, then left to right, each kept unless it comes
// within `gap` of one already kept. A label ranked Infinity is never drawn.
export function unclutteredLabels(boxes: readonly LabelBox[], gap: number): boolean[] {
  const kept: LabelBox[] = [];
  const shown = boxes.map(() => false);
  const order = boxes
    .map((b, i) => ({ b, i }))
    .filter(({ b }) => Number.isFinite(b.rank))
    .sort((p, q) => p.b.rank - q.b.rank || p.b.x - q.b.x);
  for (const { b, i } of order) {
    const clear = kept.every(
      (k) =>
        2 * Math.abs(k.x - b.x) >= k.w + b.w + 2 * gap ||
        2 * Math.abs(k.y - b.y) >= k.h + b.h + 2 * gap,
    );
    if (!clear) continue;
    kept.push(b);
    shown[i] = true;
  }
  return shown;
}

// The smallest step of 1, 2, 5, 10, 20, 50… at which the labels of every step-th ordinal clear their
// neighbours by `gap`. Labels come left to right, `x` the centre and `w` the width.
export function labelStep(labels: readonly { x: number; w: number; ordinal: number }[], gap: number): number {
  const top = Math.max(0, ...labels.map((l) => l.ordinal));
  const clearAt = (step: number): boolean => {
    let prev: { x: number; w: number } | null = null;
    for (const l of labels) {
      if (l.ordinal % step !== 0) continue;
      if (prev && l.x - prev.x < (l.w + prev.w) / 2 + gap) return false;
      prev = l;
    }
    return true;
  };
  for (let p = 1; ; p *= 10) {
    for (const m of [1, 2, 5]) {
      const step = m * p;
      if (step > top || clearAt(step)) return step;
    }
  }
}
