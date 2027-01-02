import { useRef, useState, type CSSProperties, type KeyboardEvent, type MouseEvent, type PointerEvent, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import type { MeasurandUnit } from "@/lib/api/types";
import { cssPct, fmtTick } from "@/lib/format";
import { useWidth } from "@/lib/hooks/useWidth";
import {
  bandEdges,
  domainTicks,
  labelStep,
  slotAt,
  unclutteredLabels,
  unitDomain,
  type LabelBox,
  type PlotAxis,
  type PlotDomain,
} from "@/lib/plot-axis";
import { HoverCard } from "./HoverCard";
import { ownPress } from "./press";
import s from "./Plot.module.css";

export interface PlotSeries {
  key: string;
  // served words, drawn in the one legend; `named: false` where a control beside the plot says them.
  label: ReactNode;
  named?: boolean | undefined;
  hint?: ReactNode | undefined;
  // A `var(--token)` reference, never a resolved colour: a theme change re-inks with no render.
  ink: string;
  unit: MeasurandUnit;
  // `band`: one value per `axis.bands` row, drawn across it.
  grain: "slot" | "band";
  // A tick: a level ruled across its slot's bars, what each is read against.
  mark: "bar" | "stack" | "line" | "point" | "tick";
  // A null draws blank, never 0: no reading is not a reading of nothing.
  values: readonly (number | null)[];
  // Each value in its served words, written beside a bar that stands alone in a slot with the room.
  texts?: readonly (string | null)[] | undefined;
  // The values in light ink, the others in full.
  light?: readonly boolean[] | undefined;
  // A point's side of its slot's bars, where it is a check on them.
  beside?: "before" | "after" | undefined;
  lo?: readonly (number | null)[] | undefined;
  hi?: readonly (number | null)[] | undefined;
  // A point: filled or open. A line: dashed, and then it wears no dots.
  filled?: boolean | undefined;
  dashed?: boolean | undefined;
  // A bar drawn as its outline: a band's own beside its slots' bars, never mistaken for one of them.
  outline?: boolean | undefined;
  // A value read on fewer rows than its panel holds draws an open hexagon.
  hollow?: readonly boolean[] | undefined;
  // Measured, and nobody knows the value: drawn as its own mark, never as a 0.
  unknown?: readonly boolean[] | undefined;
}

interface Caption {
  text: string;
  hint: ReactNode;
}

export interface PlotLane {
  key: string;
  label: string;
  // Drawn without its label: what stands round the plot names it.
  named?: boolean | undefined;
  sub?: string | undefined;
  // A control the lane's label carries.
  control?: ReactNode | undefined;
  series?: readonly PlotSeries[] | undefined;
  // What a series lane says while none of its series holds a value.
  empty?: string | undefined;
  // Over a series lane: a count over each slot and the one slot marked with a glyph, each explained on a hover, the
  // slots still measuring, and the slot a danger rule is drawn before, in the legend's words.
  captions?: readonly (Caption | null)[] | undefined;
  badge?: (Caption & { slot: number }) | null | undefined;
  pulse?: readonly number[] | undefined;
  rule?: { slot: number; label: string } | null | undefined;
  axisLabels?: boolean | undefined;
  // A series lane's part of the plot's height (`--chart-h`).
  share?: number | undefined;
  // Marks drawn on the axis in percent (a tree), and the lane's height in px.
  body?: ReactNode | undefined;
  height?: number | undefined;
  // The cell mark: one tile per slot.
  cell?: (slot: number) => ReactNode | undefined;
  // The address's cursor on this lane's slots, and the press that moves it.
  current: number | null;
  onPick?: (slot: number) => void | undefined;
  // A slot in words: the control's value, and the lane's part of the reading line.
  said: (slot: number) => string;
  reading?: (slot: number) => ReactNode | undefined;
}

// The bars turn to lines past this many slots.
const DENSE_ABOVE = 12;
// A point's own mark needs a dot's width of axis; narrower, the line alone carries the reading.
const MARK_ROOM_PX = 4;
const MAX_BAR_PX = 28;
// What is drawn beside a bar stands this far from it, and a bar's own value asks a slot this wide.
const BESIDE_PX = 8;
const TEXT_ROOM_PX = 96;
// Before the plot is measured it is a phone's: 390 less the card's gutters.
const UNMEASURED_PX = 320;
// The value axis in px, for label clearance only: the drawn height is CSS (`--chart-h`).
const NOMINAL_H_PX = 180;
const CH_PX = 6.6;
const LABEL_GAP = 6;
const KEYS: Record<string, number> = { ArrowLeft: -1, ArrowRight: 1, Home: -Infinity, End: Infinity };

const ink = (ref: string) => ({ "--ink": ref }) as CSSProperties;
const num = (v: number) => +v.toFixed(5);

interface Frame {
  axis: PlotAxis;
  domain: PlotDomain;
  ticks: readonly number[];
  widthPx: number;
}

const isDense = (axis: PlotAxis) => axis.slots.length > DENSE_ABOVE;
const yOf = ({ domain: [d0, d1] }: Frame, v: number) => 1 - (v - d0) / (d1 - d0);

// Where a series' i-th value sits: its slot, or its band.
function span(f: Frame, sr: PlotSeries, i: number): readonly [number, number] | null {
  if (sr.grain === "slot") return [i * f.axis.step, (i + 1) * f.axis.step];
  const band = f.axis.bands[i];
  return band ? bandEdges(f.axis, band) : null;
}

const rect = (x0: number, x1: number, y0: number, y1: number) =>
  `M${num(x0)} ${num(y0)}V${num(y1)}H${num(x1)}V${num(y0)}Z`;

// One bar's room among the *n* standing side by side about a slot's middle, in the plot's own fraction.
const barRoom = (f: Frame, n: number): number =>
  Math.min((f.axis.step * ([0, 0.55, 0.75, 0.9][n] ?? 0.95)) / n, MAX_BAR_PX / 0.95 / f.widthPx);

// Half of such a bar; a band's reaches from its first slot's to its last's.
const barHalf = (f: Frame, n: number, [from, to]: readonly [number, number]): number =>
  (barRoom(f, n) * 0.95 + to - from - f.axis.step) / 2;

// How far a slot's *bars* reach from its middle, or one bar's room where none stands, and *past* px beyond.
function reach(f: Frame, bars: number, past: number): number {
  const n = Math.max(1, bars);
  return (n * barRoom(f, n)) / 2 + past / f.widthPx;
}

// Where a value's mark stands in its span, among the *bars* drawn there: a bar in its own room, a check beside them
// all, any other in the middle.
function markAt(f: Frame, bars: readonly PlotSeries[], sr: PlotSeries, i: number): number | null {
  const at = span(f, sr, i);
  if (!at) return null;
  const middle = (at[0] + at[1]) / 2;
  const j = bars.indexOf(sr);
  if (j >= 0) return middle + (j - bars.length / 2 + 0.5) * barRoom(f, bars.length);
  if (!sr.beside || bars.length === 0) return middle;
  const off = reach(f, bars.length, BESIDE_PX);
  return sr.beside === "before" ? Math.max(at[0], middle - off) : Math.min(at[1], middle + off);
}

// The *bars* of a unit, in full ink and in light; each stack series, on the ones before it. `zero` holds a stack
// measured at nothing: a dash on the baseline, never a blank and never a bar.
function barPaths(f: Frame, series: readonly PlotSeries[], bars: readonly PlotSeries[]) {
  const full = new Map<string, string>();
  const light = new Map<string, string>();
  const draw = (into: Map<string, string>, key: string, d: string) => into.set(key, (into.get(key) ?? "") + d);
  const base = yOf(f, Math.max(f.domain[0], 0));
  const minLen = 2 / NOMINAL_H_PX;
  for (const sr of bars) {
    sr.values.forEach((v, i) => {
      const at = span(f, sr, i);
      const x = markAt(f, bars, sr, i);
      if (v === null || !at || x === null) return;
      const half = barHalf(f, bars.length, at);
      const y = yOf(f, v);
      draw(sr.light?.[i] ? light : full, sr.key, rect(x - half, x + half, base, Math.abs(base - y) < minLen ? base - minLen : y));
    });
  }
  const tops = new Map<string, { top: number; at: readonly [number, number] }>();
  for (const sr of series.filter((s) => s.mark === "stack")) {
    sr.values.forEach((v, i) => {
      const at = span(f, sr, i);
      if (v === null || !at) return;
      const from = tops.get(`${sr.grain}${i}`)?.top ?? 0;
      tops.set(`${sr.grain}${i}`, { top: from + v, at });
      const [middle, half] = [(at[0] + at[1]) / 2, barHalf(f, 1, at)];
      if (v > 0) draw(full, sr.key, rect(middle - half, middle + half, yOf(f, from), yOf(f, from + v)));
    });
  }
  let zero = "";
  for (const { top, at } of tops.values()) {
    const half = barHalf(f, 1, at);
    if (top === 0) zero += `M${num((at[0] + at[1]) / 2 - half)} ${num(base)}h${num(2 * half)}`;
  }
  return { full, light, zero };
}

// A level ruled across its slot's bars and a little past them.
function tickPath(f: Frame, bars: readonly PlotSeries[], sr: PlotSeries): string {
  const d = sr.values.map((v, i) => {
    const at = span(f, sr, i);
    if (v === null || !at) return "";
    const half = reach(f, bars.length, 5);
    return `M${num((at[0] + at[1]) / 2 - half)} ${num(yOf(f, v))}h${num(2 * half)}`;
  });
  return d.join("");
}

// A line joins its measurements straight: a curve between two would draw values nobody measured.
function linePath(f: Frame, sr: PlotSeries): { line: string; dots: string; light: string } {
  let line = "";
  let dots = "";
  let light = "";
  const room = f.axis.step * f.widthPx >= MARK_ROOM_PX;
  sr.values.forEach((v, i) => {
    const at = span(f, sr, i);
    if (v === null || !at) return;
    const p = `${num((at[0] + at[1]) / 2)} ${num(yOf(f, v))}`;
    const joined = sr.values[i - 1] != null;
    line += `${joined ? "L" : "M"}${p}`;
    // A value between nulls joins no segment: its dot is its only mark, room or not.
    const lone = !joined && sr.values[i + 1] == null;
    if (!lone && (!room || sr.dashed || sr.hollow?.[i])) return;
    dots += `M${p}h0`;
    if (sr.light?.[i]) light += `M${p}h0`;
  });
  return { line, dots, light };
}

function ribbonPath(f: Frame, sr: PlotSeries): string {
  let d = "";
  let run: [number, number, number][] = [];
  const close = () => {
    if (run.length > 1) {
      d += `M${run.map(([x, , hi]) => `${num(x)} ${num(hi)}`).join("L")}`;
      d += `L${run.reverse().map(([x, lo]) => `${num(x)} ${num(lo)}`).join("L")}Z`;
    }
    run = [];
  };
  sr.values.forEach((_, i) => {
    const lo = sr.lo?.[i];
    const hi = sr.hi?.[i];
    const at = span(f, sr, i);
    if (lo == null || hi == null || !at) close();
    else run.push([(at[0] + at[1]) / 2, yOf(f, lo), yOf(f, hi)]);
  });
  close();
  return d;
}

function whiskerPath(f: Frame, sr: PlotSeries, xOf: (i: number) => number | null): string {
  const cap = Math.min(4 / f.widthPx, f.axis.step * 0.3);
  let d = "";
  sr.values.forEach((_, i) => {
    const lo = sr.lo?.[i];
    const hi = sr.hi?.[i];
    const x = xOf(i);
    if (lo == null || hi == null || x === null) return;
    // No clamp: the server bounds a band to its measurand's range.
    const [y0, y1] = [num(yOf(f, lo)), num(yOf(f, hi))];
    d += `M${num(x)} ${y0}V${y1}M${num(x - cap)} ${y0}h${num(2 * cap)}M${num(x - cap)} ${y1}h${num(2 * cap)}`;
  });
  return d;
}

const DIAMOND = "M0-6L6 0 0 6-6 0Z";
const HEXAGON = "M0-4L3.5-2V2L0 4-3.5 2V-2Z";

// A glyph of fixed px at a place in percent.
function Glyph({ x, y, d, className, token }: { x: number; y: number; d: string; className: string | undefined; token: string }) {
  return (
    <svg x={cssPct(x)} y={cssPct(y)} className={s.glyph} style={ink(token)}>
      <path d={d} className={className} />
    </svg>
  );
}

function UnitMarks({ f, series }: { f: Frame; series: readonly PlotSeries[] }) {
  const dense = isDense(f.axis);
  const bars = series.filter((sr) => sr.mark === "bar" && (!dense || sr.outline));
  const drawn = barPaths(f, series, bars);
  // Measured, value unknown: one mark a place, whichever series say so.
  const unknown = new Map(
    series.flatMap((sr) => sr.values.flatMap((_, i) => (sr.unknown?.[i] ? [[`${sr.grain}|${i}`, { sr, i }] as const] : []))),
  );
  const slotPx = f.axis.step * f.widthPx;
  return (
    <>
      <svg viewBox="0 0 1 1" preserveAspectRatio="none" className={s.unitSpace}>
        <path className={s.grid} d={f.ticks.map((t) => `M0 ${num(yOf(f, t))}H1`).join("")} />
        {series.map((sr) => {
          const asLine = sr.mark === "line" || (sr.mark === "bar" && !bars.includes(sr));
          const joined = asLine ? linePath(f, sr) : null;
          return (
            <g key={sr.key} style={ink(sr.ink)} data-series={sr.key}>
              {asLine && <path className={s.ribbon} d={ribbonPath(f, sr)} />}
              <path className={sr.outline ? s.outline : s.bar} d={drawn.full.get(sr.key)} />
              <path className={cx(s.bar, s.light)} d={drawn.light.get(sr.key)} />
              {joined && <path className={cx(s.line, sr.dashed && s.dashed)} d={joined.line} />}
              {joined && <path className={s.dots} d={joined.dots} />}
              {joined && <path className={cx(s.dots, s.light)} d={joined.light} />}
              {!asLine && !dense && <path className={s.whisker} d={whiskerPath(f, sr, (i) => markAt(f, bars, sr, i))} />}
              {sr.mark === "tick" && !dense && <path className={s.tick} d={tickPath(f, bars, sr)} />}
            </g>
          );
        })}
        {drawn.zero && <path className={s.zero} data-mark="zero" d={drawn.zero} />}
      </svg>
      {[...unknown.values()].map(({ sr, i }) => {
        const x = markAt(f, bars, sr, i);
        return x === null ? null : (
          <text key={`?${sr.grain}|${i}`} className={s.unknown} data-mark="unknown" x={cssPct(x)} y="100%" dy={-4}>
            ?
          </text>
        );
      })}
      {series.flatMap((sr) =>
        sr.values.map((v, i) => {
          const x = markAt(f, bars, sr, i);
          if (x === null || v === null) return null;
          const key = `${sr.key}|${i}`;
          if (sr.mark === "point") {
            return <Glyph key={key} x={x} y={yOf(f, v)} d={DIAMOND} token={sr.ink} className={cx(s.point, sr.filled && s.filled)} />;
          }
          if (sr.mark !== "bar") return null;
          if (dense) {
            return slotPx >= MARK_ROOM_PX && sr.hollow?.[i] ? (
              <Glyph key={key} x={x} y={yOf(f, v)} d={HEXAGON} token={sr.ink} className={s.point} />
            ) : null;
          }
          // Past the bar's edge, and past a check that stands there.
          const checked = series.some((c) => c.beside === "after" && c.values[i] != null);
          const edge = MAX_BAR_PX / 2 + BESIDE_PX * (checked ? 2 : 1);
          return bars.length === 1 && slotPx >= TEXT_ROOM_PX && sr.texts?.[i] ? (
            <text key={key} className={s.value} x={cssPct(x)} dx={edge} y={cssPct(yOf(f, v))} dy={4}>
              {sr.texts[i]}
            </text>
          ) : null;
        }),
      )}
    </>
  );
}

// The top of a slot's bars, and of every mark over them: where its pulse ends and its caption sits.
function slotTop(series: readonly PlotSeries[], i: number, marked = false): number | null {
  const bars = series.filter((sr) => sr.grain === "slot" && (sr.mark === "bar" || (marked && sr.mark === "tick")));
  const tops = bars.flatMap((sr) => (marked ? [sr.values[i], sr.hi?.[i]] : [sr.values[i]])).filter((v) => v != null);
  return tops.length ? Math.max(...tops) : null;
}

function Decorations({ f, lane, series }: { f: Frame; lane: PlotLane; series: readonly PlotSeries[] }) {
  const { step, centers } = f.axis;
  // The live frame closes round the bars, inside what is written beside them.
  const half = reach(f, series.filter((sr) => sr.mark === "bar").length, 4);
  return (
    <>
      {lane.rule && <line className={s.rule} x1={cssPct(lane.rule.slot * step)} x2={cssPct(lane.rule.slot * step)} y1="0" y2="100%" />}
      {lane.pulse?.map((i) => {
        const top = slotTop(series, i);
        const y = top === null ? 0 : yOf(f, top);
        return (
          <rect
            key={`p${i}`}
            className={cx(s.pulse, "tone-live")}
            x={cssPct(centers[i]! - half)}
            width={cssPct(2 * half)}
            y={cssPct(y)}
            height={cssPct(yOf(f, Math.max(f.domain[0], 0)) - y)}
          />
        );
      })}
    </>
  );
}

// What stands over a slot's highest mark: its count, and over that the one glyph.
function Captions({ f, lane: { captions, badge }, series }: { f: Frame; lane: PlotLane; series: readonly PlotSeries[] }) {
  const { step, centers } = f.axis;
  const boxes: (LabelBox & Caption & { at: CSSProperties; className?: string | undefined })[] = [];
  const over = (i: number, caption: Caption, rank: number, lift: number, className?: string) => {
    const top = slotTop(series, i, true);
    if (top === null) return;
    const [x, y] = [centers[i]!, yOf(f, top)];
    const at = { left: cssPct(x), bottom: `calc(${cssPct(1 - y)} + ${lift}px)` };
    boxes.push({ ...caption, at, className, rank, w: caption.text.length * CH_PX, h: 11, x: x * f.widthPx, y: y * NOMINAL_H_PX - lift });
  };
  if (badge) over(badge.slot, badge, 0, captions?.[badge.slot] ? 18 : 2, s.badge);
  if (step * f.widthPx >= MARK_ROOM_PX) captions?.forEach((caption, i) => caption && over(i, caption, 1, 4));
  const shown = unclutteredLabels(boxes, 1);
  return boxes.map(({ text, hint, at, className }, k) =>
    shown[k] ? (
      <span key={k} className={cx(s.caption, className)} style={at}>
        <HoverCard content={hint}>{text}</HoverCard>
      </span>
    ) : null,
  );
}

function AxisLabels({ axis, widthPx }: { axis: PlotAxis; widthPx: number }) {
  // A band is labelled under its middle; a slot of none under itself.
  const labels = [
    ...axis.bands.map((b) => ({ x: (bandEdges(axis, b)[0] + bandEdges(axis, b)[1]) / 2, text: b.label, ordinal: b.band })),
    // Slots of no band thin by their place: every k-th is labelled.
    ...axis.slots.flatMap((slot, i) => (slot.band == null ? [{ x: axis.centers[i]!, text: slot.label, ordinal: axis.bands.length > 0 ? 0 : i }] : [])),
  ].sort((a, b) => a.x - b.x);
  const step = labelStep(labels.map((l) => ({ x: l.x * widthPx, w: l.text.length * CH_PX, ordinal: l.ordinal })), LABEL_GAP);
  return (
    <div className={s.xaxis} aria-hidden="true">
      {labels.map((l) => (l.ordinal % step === 0 ? <span key={`${l.text}|${l.x}`} style={{ left: cssPct(l.x) }}>{l.text}</span> : null))}
    </div>
  );
}

// A lane's units, two at most, each with its series and the frame they are drawn in.
function unitsOf(lane: PlotLane, axis: PlotAxis, widthPx: number) {
  const units = [...new Set(lane.series?.map((sr) => sr.unit))].slice(0, 2);
  return units.flatMap((unit) => {
    const series = lane.series!.filter((sr) => sr.unit === unit);
    // A null value adds no height: the stack's top stays as the values before it left it.
    const stackTops = new Map<string, number>();
    for (const sr of series.filter((of) => of.mark === "stack")) {
      sr.values.forEach((v, i) => {
        if (v !== null) stackTops.set(`${sr.grain}${i}`, (stackTops.get(`${sr.grain}${i}`) ?? 0) + v);
      });
    }
    const marks = series.flatMap((sr) => (sr.mark === "stack" ? [] : [...sr.values, ...(sr.lo ?? []), ...(sr.hi ?? [])]));
    const domain = unitDomain(unit, [...stackTops.values(), ...marks.filter((v) => v != null)]);
    // A lane of a smaller share is a low one: fewer steps keep its labels apart.
    const ticks = domain && domainTicks(domain, (lane.share ?? 1) < 1 ? 3 : 5);
    return ticks === null ? [] : [{ unit, series, f: { axis, domain: domain!, ticks, widthPx } }];
  });
}

// A lane on the plot's axis, the slot its cursor stands on, and what moves the cursor.
interface LaneCursor {
  lane: PlotLane;
  axis: PlotAxis;
  at: number | null;
  onCursor: (slot: string | null) => void;
}

// What a lane's track is to a hand: one slider over its slots, ← → Home End inside it, Enter picks, Escape lets go. A
// lane nothing picks on or reads from is no stop: its marks answer for themselves.
function trackControl({ lane, axis, at, onCursor }: LaneCursor) {
  const count = axis.slots.length;
  if (count === 0 || !(lane.onPick || lane.reading)) return {};
  const nearest = (e: MouseEvent<HTMLElement>): number => {
    const box = e.currentTarget.getBoundingClientRect();
    return slotAt(axis, box.width ? (e.clientX - box.left) / box.width : 0);
  };
  return {
    role: "slider",
    tabIndex: 0,
    "aria-label": lane.label,
    "aria-valuemin": 0,
    "aria-valuemax": count - 1,
    "aria-valuenow": at ?? undefined,
    "aria-valuetext": at === null ? undefined : lane.said(at),
    "aria-keyshortcuts": "ArrowLeft ArrowRight Home End Enter Escape",
    onKeyDown: (e: KeyboardEvent) => {
      if (!ownPress(e.currentTarget, e.target)) return;
      if (e.key === "Escape") {
        // On what is chosen already, the key is its chooser's.
        if (at === lane.current) return;
        onCursor(null);
      } else if (e.key === "Enter" || e.key === " ") {
        if (at !== null) lane.onPick?.(at);
      } else {
        const by = KEYS[e.key];
        if (by === undefined) return;
        const from = at ?? (by > 0 ? -1 : count);
        onCursor(axis.slots[Math.min(count - 1, Math.max(0, from + by))]!.key);
      }
      e.preventDefault();
    },
    onClick: (e: MouseEvent<HTMLElement>) => {
      if (ownPress(e.currentTarget, e.target)) lane.onPick?.(nearest(e));
    },
    onPointerMove: (e: PointerEvent<HTMLElement>) => {
      // A finger's drag scrolls the page: only a mouse hovers.
      if (e.pointerType === "mouse") onCursor(axis.slots[nearest(e)]!.key);
    },
    onPointerLeave: () => onCursor(null),
  };
}

// One lane on the plot's axis: its label, then its track, where the shaded band and the slot being read lie under its
// marks: its series, a drawn body, or a row of cells.
function Lane({ widthPx, shaded, ...on }: LaneCursor & { widthPx: number; shaded: readonly [number, number] | undefined }) {
  const { lane, axis, at } = on;
  const units = unitsOf(lane, axis, widthPx);
  return (
    <section
      className={s.lane}
      style={lane.share === undefined ? undefined : ({ "--share": lane.share } as CSSProperties)}
      aria-label={lane.label}
    >
      <div className={s.label}>
        {lane.named !== false && <strong>{lane.label}</strong>}
        {lane.sub && <span>{lane.sub}</span>}
        {lane.control}
      </div>
      <div className={s.track} {...trackControl(on)}>
        {shaded && <span className={s.shade} style={{ left: cssPct(shaded[0]), width: cssPct(shaded[1] - shaded[0]) }} />}
        {at !== null && !lane.cell && (
          <span className={cx(s.column, at === lane.current && s.picked)} style={{ left: cssPct(at * axis.step), width: cssPct(axis.step) }} />
        )}
        {lane.series && units.length === 0 && <p className={cx(s.unit, s.empty)}>{lane.empty}</p>}
        {units.map(({ unit, series, f }, u) => (
          <div key={unit} data-unit="" className={cx(s.unit, u > 0 && s.second)} style={lane.height ? { height: lane.height } : undefined}>
            <div className={s.yaxis} aria-hidden="true">
              {f.ticks.map((t) => (
                <span key={t} style={{ top: cssPct(yOf(f, t)) }}>
                  {fmtTick(unit, t)}
                </span>
              ))}
            </div>
            <svg className={s.svg}>
              <UnitMarks f={f} series={series} />
              {u === 0 && <Decorations f={f} lane={lane} series={series} />}
            </svg>
            {u === 0 && <Captions f={f} lane={lane} series={series} />}
          </div>
        ))}
        {lane.body && (
          <svg className={s.svg} height={lane.height}>
            {lane.body}
          </svg>
        )}
        {lane.cell && (
          <div className={s.cells} style={{ gridTemplateColumns: `repeat(${axis.slots.length}, minmax(0, 1fr))` }}>
            {axis.slots.map((slot, i) => (
              <span key={slot.key} className={cx(s.cell, i === at && s.at)}>
                {lane.cell!(i)}
              </span>
            ))}
          </div>
        )}
        {lane.axisLabels && <AxisLabels axis={axis} widthPx={widthPx} />}
      </div>
    </section>
  );
}

// Lanes on one derived x-axis: every lane inset to the same gutters, so a fraction is one place in
// each, a focus stop per lane, one reading line of each lane's words at the cursor, one legend.
// The cursor a pointer or a key moves is the plot's own until a press hands it to the address.
export function Plot({
  axis,
  lanes,
  hint = null,
  keys = [],
  compact = false,
  shade = null,
}: {
  axis: PlotAxis;
  lanes: readonly PlotLane[];
  // What the reading line says while nothing is read.
  hint?: string | null;
  // What the one legend names beside the series: a cell lane's tones.
  keys?: readonly { key: string; mark: ReactNode; label: ReactNode }[];
  // Many short lanes (a cell matrix): each label stays beside its lane at every width.
  compact?: boolean;
  // The band the address stands on, shaded through every lane.
  shade?: number | null;
}) {
  const root = useRef<HTMLDivElement>(null);
  const measured = useWidth(root);
  // The key of the slot the cursor is on: with none, a lane stands on its own `current`.
  const [cursor, setCursor] = useState<string | null>(null);
  const under = axis.slots.findIndex((slot) => slot.key === cursor);
  const atOf = (lane: PlotLane) => (under < 0 ? lane.current : under);
  const twoUnits = lanes.some((lane) => new Set(lane.series?.map((sr) => sr.unit)).size > 1);
  // The gutters are CSS: the plot's width is its box less them, read once per resize for labels alone.
  const widthPx = Math.max(1, (measured ?? UNMEASURED_PX) - (twoUnits ? 78 : 52));
  const dense = isDense(axis);
  const drawn = lanes.flatMap((lane) => lane.series ?? []).filter((sr) => !dense || sr.mark !== "tick");
  const ruled = lanes.find((lane) => lane.rule)?.rule;
  const legend: { key: string; swatch: string; label: ReactNode; ink?: string; hint?: ReactNode }[] = [
    ...[...new Map(drawn.map((sr) => [sr.key, sr])).values()]
      // A part of a stack that adds to none of them has no mark to name.
      .filter((sr) => sr.named !== false && (sr.mark !== "stack" || sr.values.some((v) => v)))
      .map((sr) => ({
        ...sr,
        swatch: cx(s[`of-${sr.mark}`], sr.filled && s.filled, sr.dashed && s.dashed, sr.outline && s.outlined),
      })),
    ...(drawn.some((sr) => sr.hi?.some((v) => v !== null))
      ? [{ key: "range", swatch: cx(dense ? s["of-ribbon"] : s["of-whisker"]), label: "range", hint: "Its 95% interval." }]
      : []),
    ...(ruled ? [{ key: "rule", swatch: cx(s["of-rule"]), label: ruled.label }] : []),
  ];
  const band = axis.bands.find((b) => b.band === shade);
  const shaded = band && bandEdges(axis, band);

  const readings = lanes.flatMap((lane) => {
    const words = under < 0 ? null : lane.reading?.(under);
    return words == null ? [] : [<span key={lane.key}>{words}</span>];
  });

  return (
    <div
      ref={root}
      className={cx(s.plot, twoUnits && s.two, compact && s.compact)}
    >
      {legend.length + keys.length > 0 && (
        <div className={s.legend}>
          {legend.map(({ key, swatch, label, ink: token, hint: says }) => {
            const item = (
              <>
                <span className={cx(s.swatch, swatch)} style={token ? ink(token) : undefined} />
                {label}
              </>
            );
            return says ? (
              <HoverCard key={key} content={says} focusable>
                {item}
              </HoverCard>
            ) : (
              <span key={key}>{item}</span>
            );
          })}
          {keys.map((k) => (
            <span key={k.key} className={s.keyed}>
              {k.mark}
              {k.label}
            </span>
          ))}
        </div>
      )}
      <div className={s.lanes}>
        {lanes.map((lane) => (
          <Lane key={lane.key} lane={lane} axis={axis} widthPx={widthPx} at={atOf(lane)} shaded={shaded} onCursor={setCursor} />
        ))}
      </div>
      {/* Quieter than the data: a footnote under the lanes, holding its height while nothing is read. */}
      <div className={s.reading} role="status">
        {readings.length > 0 ? readings : hint && <span className={s.hint}>{hint}</span>}
      </div>
    </div>
  );
}

// The cell mark: one tile, toned by its caller's own reading of the cell (a `tone-*` class), blank
// where the lane holds nothing there.
export function PlotCell({
  tone,
  absent = false,
  bare = false,
  children,
  ...rest
}: { tone?: string | undefined; absent?: boolean; bare?: boolean; children?: ReactNode } & React.HTMLAttributes<HTMLSpanElement>) {
  return (
    // `bare`: a lane's header over its column, no cell of it.
    <span className={cx(s.tile, tone && `tone-${tone}`, absent && s.absent, bare && s.bare)} {...rest}>
      {children}
    </span>
  );
}

export interface PlotRow {
  key: string;
  label: ReactNode;
  // The subject's own id, where its label abbreviates it.
  title?: string | undefined;
  // The reading in words, beside its marks.
  value: ReactNode;
  said: string;
  point: number | null;
  lo: number | null;
  hi: number | null;
  ink?: string | undefined;
  className?: string | undefined;
}

// The Plot rotated: one lane per subject, the value axis across. ONE domain over every row (a
// per-row scale hides how they differ), a point and its interval on it, and the value a reading is
// judged against ruled through every lane (a lift's zero).
export function PlotRows({
  rows,
  domain,
  reference,
}: {
  rows: readonly PlotRow[];
  domain: PlotDomain;
  reference?: number;
}) {
  const at = (v: number) => cssPct((v - domain[0]) / (domain[1] - domain[0]));
  return (
    <div className={s.rows}>
      {rows.map((row) => (
        <div key={row.key} className={cx(s.row, row.className)} style={row.ink ? ink(row.ink) : undefined}>
          <span className={s.rowLabel} title={row.title}>
            {row.label}
          </span>
          <svg className={s.rowAxis} role="img" aria-label={row.said}>
            {reference !== undefined && <line className={s.reference} x1={at(reference)} x2={at(reference)} y1="10%" y2="90%" />}
            {row.lo !== null && row.hi !== null && <line className={s.interval} x1={at(row.lo)} x2={at(row.hi)} y1="50%" y2="50%" />}
            {row.point !== null && <circle className={s.rowPoint} cx={at(row.point)} cy="50%" r={3.5} />}
          </svg>
          <span className={s.rowValue}>{row.value}</span>
        </div>
      ))}
    </div>
  );
}
