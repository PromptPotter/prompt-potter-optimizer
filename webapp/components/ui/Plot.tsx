import { useRef, useState, type CSSProperties, type KeyboardEvent, type MouseEvent, type ReactNode } from "react";
import { AHEAD_LABELS } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { cssPct } from "@/lib/format";
import { useWidth } from "@/lib/hooks/useWidth";
import {
  domainTicks,
  labelStep,
  roundBand,
  roundLabel,
  slotAt,
  unclutteredLabels,
  unitDomain,
  type LabelBox,
  type PlotAxis,
  type PlotDomain,
} from "@/lib/derivations";
import { HoverCard } from "./HoverCard";
import { ownPress } from "./press";
import s from "./Plot.module.css";

// The closed set of marks. `bar`, `stack`, `line` and `point` are a series' own; a ribbon is a dense
// bar's interval, a whisker a roomy one's; `tick` draws a lane's own stops, `cell` its tiles, `link`
// a tree's descent (`PlotLinks`).
export type PlotMark = "bar" | "stack" | "line" | "point" | "ribbon" | "tick" | "cell" | "link";

export interface PlotSeries<U extends string = string> {
  key: string;
  // served words, drawn in the one legend; `named: false` where a control beside the plot says them.
  label: ReactNode;
  named?: boolean | undefined;
  hint?: ReactNode | undefined;
  // A `var(--token)` reference, never a resolved colour: a theme change re-inks with no render.
  ink: string;
  unit: U;
  // `round`: one value per `axis.rounds` row, drawn across its round's band.
  grain: "slot" | "round";
  mark: "bar" | "stack" | "line" | "point";
  // A null draws blank, never 0: no reading is not a reading of nothing.
  values: readonly (number | null)[];
  lo?: readonly (number | null)[] | undefined;
  hi?: readonly (number | null)[] | undefined;
  // A point: filled or open. A line: dashed, and then it wears no dots.
  filled?: boolean | undefined;
  dashed?: boolean | undefined;
  // A bar drawn as its outline: a round's own beside its slots' bars, never mistaken for one of them.
  outline?: boolean | undefined;
  // A value read on fewer rows than its panel holds draws an open hexagon.
  hollow?: readonly boolean[] | undefined;
  // Measured, and nobody knows the value: drawn as its own mark, never as a 0.
  unknown?: readonly boolean[] | undefined;
}

export interface PlotStop {
  key: string;
  x: number;
  // A stop of its round's band (a dot), not of one slot (a tick).
  band?: boolean | undefined;
  tone?: string | undefined;
  quiet?: boolean | undefined;
}

export interface PlotLane {
  key: string;
  label: string;
  sub?: string | undefined;
  // A control the lane's label carries.
  control?: ReactNode | undefined;
  series?: readonly PlotSeries[] | undefined;
  domains?: Readonly<Record<string, PlotDomain>> | undefined;
  // Over a series lane: a count over each slot, the crowned slot, the slots still measuring, and
  // the slot a danger rule is drawn before.
  captions?: readonly (string | null)[] | undefined;
  crown?: number | null | undefined;
  pulse?: readonly number[] | undefined;
  rule?: number | null | undefined;
  axisLabels?: boolean | undefined;
  // The lane's own stops, drawn as ticks; without them its stops are the axis's slots.
  stops?: readonly PlotStop[] | undefined;
  // The fraction of the lane before which nothing was read: unread, never absent.
  unreadBefore?: number | null | undefined;
  // Marks drawn on the axis in percent (a tree), and the lane's height in px.
  body?: ReactNode | undefined;
  height?: number | undefined;
  // The cell mark: one tile per slot.
  cell?: (slot: number) => ReactNode | undefined;
  // The address's cursor on this lane's stops, and the press that moves it.
  current: number | null;
  onPick?: (stop: number) => void | undefined;
  // A stop in words: the control's value, and the lane's part of the reading line.
  said: (stop: number) => string;
  reading?: (stop: number) => ReactNode | undefined;
  // What stands in for the lane while it has nothing to draw.
  instead?: ReactNode | undefined;
}

// The bars turn to lines past this many slots.
const DENSE_ABOVE = 12;
// A point's own mark needs a dot's width of axis; narrower, the line alone carries the reading.
const MARK_ROOM_PX = 4;
const MAX_BAR_PX = 28;
// Before the plot is measured it is a phone's: 390 less the card's gutters.
const UNMEASURED_PX = 320;
// The value axis in px, for label clearance only: the drawn height is CSS (`--chart-h`).
const NOMINAL_H_PX = 180;
const CH_PX = 6.6;
const LABEL_GAP = 6;
export const CROWN = "♛";
// A slot ahead of the viewed moment: its outline's dash, in the legend's key and on the axis alike.
const AHEAD_DASH = "2 3";
const KEYS: Record<string, number> = { ArrowLeft: -1, ArrowRight: 1, Home: -Infinity, End: Infinity };

const ink = (ref: string) => ({ "--ink": ref }) as CSSProperties;
const num = (v: number) => +v.toFixed(5);
const fmtTick = (v: number) => String(+v.toPrecision(3));

interface Frame {
  axis: PlotAxis;
  domain: PlotDomain;
  widthPx: number;
}

const yOf = ({ domain: [d0, d1] }: Frame, v: number) => 1 - (v - d0) / (d1 - d0);

// Where a series' i-th value sits: its slot, or its round's band.
function span(f: Frame, sr: PlotSeries, i: number): readonly [number, number] | null {
  if (sr.grain === "slot") return [i * f.axis.step, (i + 1) * f.axis.step];
  const round = f.axis.rounds[i];
  return round ? roundBand(f.axis, round) : null;
}

const rect = (x0: number, x1: number, y0: number, y1: number) =>
  `M${num(x0)} ${num(y0)}V${num(y1)}H${num(x1)}V${num(y0)}Z`;

// Each of a unit's bar series, side by side in its slot; each stack series, on the ones before it.
// `zero` holds a stack measured at nothing: a dash on the baseline, never a blank and never a bar.
export function barPaths(f: Frame, series: readonly PlotSeries[]): Map<string, string> & { zero: string } {
  const out = Object.assign(new Map<string, string>(), { zero: "" });
  const base = yOf(f, Math.max(f.domain[0], 0));
  const minLen = 2 / NOMINAL_H_PX;
  const bars = series.filter((sr) => sr.mark === "bar");
  const cat = bars.length <= 1 ? 0.55 : bars.length === 2 ? 0.75 : bars.length === 3 ? 0.9 : 0.95;
  bars.forEach((sr, j) => {
    let d = "";
    sr.values.forEach((v, i) => {
      const at = span(f, sr, i);
      if (v === null || !at) return;
      const room = ((at[1] - at[0]) * cat) / bars.length;
      const w = Math.min(room * 0.95, sr.grain === "slot" ? MAX_BAR_PX / f.widthPx : room);
      const x = (at[0] + at[1]) / 2 + (j - bars.length / 2 + 0.5) * room - w / 2;
      const y = yOf(f, v);
      d += rect(x, x + w, base, Math.abs(base - y) < minLen ? base - minLen : y);
    });
    out.set(sr.key, d);
  });
  const stacked = series.filter((sr) => sr.mark === "stack");
  const tops = new Map<string, { top: number; at: readonly [number, number] }>();
  for (const sr of stacked) {
    let d = "";
    sr.values.forEach((v, i) => {
      const at = span(f, sr, i);
      if (v === null || !at) return;
      const from = tops.get(`${sr.grain}${i}`)?.top ?? 0;
      tops.set(`${sr.grain}${i}`, { top: from + v, at });
      const pad = Math.min((at[1] - at[0]) * 0.1, 2 / f.widthPx);
      if (v > 0) d += rect(at[0] + pad, at[1] - pad, yOf(f, from), yOf(f, from + v));
    });
    out.set(sr.key, d);
  }
  for (const { top, at } of tops.values()) {
    const w = (at[1] - at[0]) * 0.3;
    if (top === 0) out.zero += `M${num((at[0] + at[1]) / 2 - w / 2)} ${num(base)}h${num(w)}`;
  }
  return out;
}

// A line joins its measurements straight: a curve between two would draw values nobody measured.
function linePath(f: Frame, sr: PlotSeries): { line: string; dots: string } {
  let line = "";
  let dots = "";
  const room = f.axis.step * f.widthPx >= MARK_ROOM_PX;
  sr.values.forEach((v, i) => {
    const at = span(f, sr, i);
    if (v === null || !at) return;
    const p = `${num((at[0] + at[1]) / 2)} ${num(yOf(f, v))}`;
    const joined = sr.values[i - 1] != null;
    line += `${joined ? "L" : "M"}${p}`;
    // A value between nulls joins no segment: its dot is its only mark, room or not.
    const lone = !joined && sr.values[i + 1] == null;
    if (lone || (room && !sr.dashed && !sr.hollow?.[i])) dots += `M${p}h0`;
  });
  return { line, dots };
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

function UnitMarks({ f, series, dense }: { f: Frame; series: readonly PlotSeries[]; dense: boolean }) {
  const drawn = barPaths(f, dense ? series.filter((sr) => sr.mark === "stack" || sr.outline) : series);
  // Measured, value unknown: one mark a place, whichever series say so.
  const unknown = new Map(
    series.flatMap((sr) => sr.values.flatMap((_, i) => (sr.unknown?.[i] ? [[`${sr.grain}|${i}`, { sr, i }] as const] : []))),
  );
  const centre = (sr: PlotSeries) => (i: number) => {
    const at = span(f, sr, i);
    return at ? (at[0] + at[1]) / 2 : null;
  };
  const room = f.axis.step * f.widthPx >= MARK_ROOM_PX;
  const ticks = domainTicks(f.domain);
  return (
    <>
      <svg viewBox="0 0 1 1" preserveAspectRatio="none" className={s.unitSpace}>
        <path className={s.grid} d={ticks.map((t) => `M0 ${num(yOf(f, t))}H1`).join("")} />
        {series.map((sr) => {
          const asLine = sr.mark === "line" || (sr.mark === "bar" && dense && !sr.outline);
          const joined = asLine ? linePath(f, sr) : null;
          return (
            <g key={sr.key} style={ink(sr.ink)} data-series={sr.key}>
              {asLine && sr.mark === "bar" && <path className={s.ribbon} d={ribbonPath(f, sr)} />}
              {sr.mark === "stack" && <path className={s.bar} d={drawn.get(sr.key)} />}
              {sr.mark === "bar" && (!dense || sr.outline) && <path className={sr.outline ? s.outline : s.bar} d={drawn.get(sr.key)} />}
              {joined && <path className={cx(s.line, sr.dashed && s.dashed)} d={joined.line} />}
              {joined && <path className={s.dots} d={joined.dots} />}
              {(sr.mark === "point" || (sr.mark === "bar" && !dense && !sr.outline)) && (
                <path className={s.whisker} d={whiskerPath(f, sr, centre(sr))} />
              )}
            </g>
          );
        })}
        {drawn.zero && <path className={s.zero} data-mark="zero" d={drawn.zero} />}
      </svg>
      {[...unknown.values()].map(({ sr, i }) => {
        const x = centre(sr)(i);
        return x === null ? null : (
          <text key={`?${sr.grain}|${i}`} className={s.unknown} data-mark="unknown" x={cssPct(x)} y="100%" dy={-4}>
            ?
          </text>
        );
      })}
      {series.flatMap((sr) =>
        sr.values.map((v, i) => {
          const x = centre(sr)(i);
          if (x === null) return null;
          if (v === null) return null;
          if (sr.mark === "point") {
            return (
              <Glyph key={`${sr.key}|${i}`} x={x} y={yOf(f, v)} d={DIAMOND} token={sr.ink} className={cx(s.point, sr.filled && s.filled)} />
            );
          }
          return dense && room && sr.mark === "bar" && sr.hollow?.[i] ? (
            <Glyph key={`${sr.key}|${i}`} x={x} y={yOf(f, v)} d={HEXAGON} token={sr.ink} className={s.point} />
          ) : null;
        }),
      )}
    </>
  );
}

// The highest drawn bar value on a slot: where its caption sits and its pulse ends.
function slotTop(series: readonly PlotSeries[], i: number): number | null {
  const tops = series.flatMap((sr) => (sr.mark === "bar" && sr.grain === "slot" && sr.values[i] != null ? [sr.values[i]] : []));
  return tops.length ? Math.max(...tops) : null;
}

function Decorations({ f, lane, series, dense }: { f: Frame; lane: PlotLane; series: readonly PlotSeries[]; dense: boolean }) {
  const { step, centers } = f.axis;
  const room = step * f.widthPx >= MARK_ROOM_PX;
  type Caption = LabelBox & { text: string; className: string | undefined; i: number; dy: number };
  const captions: Caption[] = [];
  const caption = (i: number, text: string, rank: number, dy: number, className?: string) => {
    const top = slotTop(series, i);
    const x = centers[i];
    if (top === null || x === undefined) return;
    const w = text.length * CH_PX;
    captions.push({ text, className, i, dy, rank, w, h: 11, x: x * f.widthPx, y: yOf(f, top) * NOMINAL_H_PX + dy });
  };
  // The crown alone: a lift names its floor (I8), which the reading below the lanes does.
  if (lane.crown != null) caption(lane.crown, CROWN, 0, lane.captions?.[lane.crown] != null ? -15 : -4, s.crown);
  if (room) lane.captions?.forEach((text, i) => text != null && caption(i, text, 1, -4));
  const shown = unclutteredLabels(captions, 1);
  return (
    <>
      {lane.rule != null && lane.rule >= 0 && (
        <line className={s.rule} x1={cssPct(lane.rule * step)} x2={cssPct(lane.rule * step)} y1="0" y2="100%" />
      )}
      {lane.pulse?.map((i) => {
        const top = slotTop(series, i);
        const y = top === null ? 0 : yOf(f, top);
        const pad = dense ? 0.1 : 0.2;
        return (
          <rect
            key={`p${i}`}
            className={cx(s.pulse, "tone-live")}
            x={cssPct((i + pad) * step)}
            width={cssPct((1 - 2 * pad) * step)}
            y={cssPct(y)}
            height={cssPct(yOf(f, Math.max(f.domain[0], 0)) - y)}
          />
        );
      })}
      {captions.map((c, k) => {
        const top = slotTop(series, c.i);
        return shown[k] && top !== null ? (
          <text key={`c${k}`} className={cx(s.caption, c.className)} x={cssPct(centers[c.i]!)} y={cssPct(yOf(f, top))} dy={c.dy}>
            {c.text}
          </text>
        ) : null;
      })}
    </>
  );
}

// A tree's descent on the axis: each link a beam at its row and the stubs that reach it.
export function PlotLinks({
  beams,
  stubs,
}: {
  beams: readonly { key: string; x1f: number; x2f: number; y: number; variant: string }[];
  stubs: readonly { xf: number; y1: number; y2: number; variant: string }[];
}) {
  return (
    <>
      {beams.map((b) => (
        <line key={b.key} className={cx(s.link, s[b.variant])} x1={cssPct(b.x1f)} y1={b.y} x2={cssPct(b.x2f)} y2={b.y} />
      ))}
      {stubs.map((t, i) => (
        <line key={i} className={cx(s.link, s[t.variant])} x1={cssPct(t.xf)} y1={t.y1} x2={cssPct(t.xf)} y2={t.y2} />
      ))}
    </>
  );
}

const TICK_LANE_PX = 44;

function Ticks({ lane, at }: { lane: PlotLane; at: number | null }) {
  const stops = lane.stops ?? [];
  return (
    <svg className={s.svg} height={TICK_LANE_PX}>
      {lane.unreadBefore != null && <rect className={s.unread} x={0} y={0} width={cssPct(lane.unreadBefore)} height="100%" />}
      {stops.map((stop, i) => {
        const mark = cx(s.tick, stop.tone && `tone-${stop.tone}`, stop.quiet && s.quiet, i === at && s.at);
        return stop.band ? (
          <circle key={stop.key} className={mark} cx={cssPct(stop.x)} cy={32} r={2} />
        ) : (
          <line key={stop.key} className={mark} x1={cssPct(stop.x)} x2={cssPct(stop.x)} y1={10} y2={24} />
        );
      })}
    </svg>
  );
}

function AxisLabels({ axis, widthPx }: { axis: PlotAxis; widthPx: number }) {
  // A round is labelled under its middle; a slot of no round under itself.
  const labels = [
    ...axis.rounds.map((r) => ({ x: (roundBand(axis, r)[0] + roundBand(axis, r)[1]) / 2, text: roundLabel(r.round), ordinal: r.round })),
    // Slots of no round thin by their place: every k-th is labelled.
    ...axis.slots.flatMap((slot, i) => (slot.round === null ? [{ x: axis.centers[i]!, text: slot.label, ordinal: axis.rounds.length > 0 ? 0 : i }] : [])),
  ].sort((a, b) => a.x - b.x);
  const step = labelStep(labels.map((l) => ({ x: l.x * widthPx, w: l.text.length * CH_PX, ordinal: l.ordinal })), LABEL_GAP);
  return (
    <div className={s.xaxis} aria-hidden="true">
      {labels.map((l) => (l.ordinal % step === 0 ? <span key={`${l.text}|${l.x}`} style={{ left: cssPct(l.x) }}>{l.text}</span> : null))}
    </div>
  );
}

interface Cursor {
  lane: string | null;
  i: number;
}

// Lanes on one derived x-axis: every lane inset to the same gutters, so a fraction is one place in
// each, and one playhead crosses them all. One key map (a focus stop per lane, ← → Home End inside
// it, Enter picks, Escape lets go), one reading line of each lane's words at the cursor, one legend.
// The cursor a pointer or a key moves is the plot's own until a press hands it to the address.
export function Plot({
  axis,
  lanes,
  playhead = null,
  hint,
  keys = [],
  compact = false,
}: {
  axis: PlotAxis;
  lanes: readonly PlotLane[];
  playhead?: number | null;
  hint: string;
  // What the one legend names beside the series: a cell lane's tones.
  keys?: readonly { key: string; mark: ReactNode; label: ReactNode }[];
  // Many short lanes (a cell matrix): each label stays beside its lane at every width.
  compact?: boolean;
}) {
  const root = useRef<HTMLDivElement>(null);
  const measured = useWidth(root);
  const [cursor, setCursor] = useState<Cursor | null>(null);
  // A lane of its own stops keeps its own cursor; every other shares the slots'.
  const setOf = (lane: PlotLane) => (lane.stops ? lane.key : null);
  const countOf = (lane: PlotLane) => lane.stops?.length ?? axis.slots.length;
  const atOf = (lane: PlotLane) => {
    const i = cursor?.lane === setOf(lane) ? cursor.i : lane.current;
    return i !== null && i < countOf(lane) ? i : null;
  };
  const twoUnits = lanes.some((lane) => new Set(lane.series?.map((sr) => sr.unit)).size > 1);
  const legend = [...new Map(lanes.flatMap((lane) => lane.series ?? []).map((sr) => [sr.key, sr])).values()].filter(
    (sr) => sr.named !== false,
  );
  // The gutters are CSS: the plot's width is its box less them, read once per resize for labels alone.
  const widthPx = Math.max(1, (measured ?? UNMEASURED_PX) - (twoUnits ? 78 : 52));
  const dense = axis.slots.length > DENSE_ABOVE;

  const nearest = (lane: PlotLane, e: MouseEvent<HTMLElement>): number => {
    const box = e.currentTarget.getBoundingClientRect();
    const f = box.width ? (e.clientX - box.left) / box.width : 0;
    if (!lane.stops) return slotAt(axis, f);
    return lane.stops.reduce((best, stop, i) => (Math.abs(stop.x - f) < Math.abs(lane.stops![best]!.x - f) ? i : best), 0);
  };
  // A slot ahead of the moment holds no value in any lane: Plot says it, in the server's word, and no
  // lane is asked. A press there picks nothing and moves the cursor, so a tap reads it as a hover does.
  const aheadOf = (lane: PlotLane, i: number | null) => {
    const slot = lane.stops || i === null ? undefined : axis.slots[i];
    return slot?.ahead ? `${slot.label} · ${AHEAD_LABELS.ahead}` : null;
  };
  const press = (lane: PlotLane, i: number) => {
    if (aheadOf(lane, i) === null) lane.onPick?.(i);
    else setCursor({ lane: setOf(lane), i });
  };
  const onKeyDown = (lane: PlotLane) => (e: KeyboardEvent) => {
    if (!ownPress(e.currentTarget, e.target)) return;
    const at = atOf(lane);
    if (e.key === "Escape") setCursor(null);
    else if (e.key === "Enter" || e.key === " ") {
      if (at !== null) press(lane, at);
    } else {
      const by = KEYS[e.key];
      if (by === undefined) return;
      const from = at ?? (by > 0 ? -1 : countOf(lane));
      setCursor({ lane: setOf(lane), i: Math.min(countOf(lane) - 1, Math.max(0, from + by)) });
    }
    e.preventDefault();
  };

  const aheadAt = lanes.map((lane) => aheadOf(lane, atOf(lane))).find((said) => said !== null);
  const readings = aheadAt
    ? [<span key="ahead">{aheadAt}</span>]
    : lanes.flatMap((lane) => {
        const at = atOf(lane);
        const words = at === null ? null : lane.reading?.(at);
        return words == null ? [] : [<span key={lane.key}>{words}</span>];
      });
  const ahead = axis.slots.flatMap((slot, i) => (slot.ahead ? [i] : []));
  const keyed = ahead.length
    ? [
        ...keys,
        {
          key: "ahead",
          mark: (
            <svg className={s.aheadKey} aria-hidden="true">
              <rect x={0.5} y={0.5} width={11} height={9} strokeDasharray={AHEAD_DASH} />
            </svg>
          ),
          label: AHEAD_LABELS.ahead,
        },
      ]
    : keys;

  return (
    <div ref={root} className={cx(s.plot, twoUnits && s.two, compact && s.compact)}>
      {legend.length + keyed.length > 0 && (
        <div className={s.legend}>
          {legend.map((sr) => {
            const item = (
              <>
                <span className={cx(s.swatch, s[`of-${sr.mark}`], sr.filled && s.filled, sr.dashed && s.dashed, sr.outline && s.outlined)} style={ink(sr.ink)} />
                {sr.label}
              </>
            );
            return sr.hint ? (
              <HoverCard key={sr.key} content={sr.hint} focusable>
                {item}
              </HoverCard>
            ) : (
              <span key={sr.key}>{item}</span>
            );
          })}
          {keyed.map((k) => (
            <span key={k.key} className={s.keyed}>
              {k.mark}
              {k.label}
            </span>
          ))}
        </div>
      )}
      <div className={s.lanes}>
      {lanes.map((lane) => {
        const at = atOf(lane);
        const count = countOf(lane);
        const units = [...new Set(lane.series?.map((sr) => sr.unit))].slice(0, 2);
        // A lane nothing picks on or reads from is no stop: its marks answer for themselves.
        const control =
          count > 0 && (lane.onPick || lane.reading)
            ? {
                role: "slider",
                tabIndex: 0,
                "aria-label": lane.label,
                "aria-valuemin": 0,
                "aria-valuemax": count - 1,
                "aria-valuenow": at ?? undefined,
                "aria-valuetext": at === null ? undefined : (aheadOf(lane, at) ?? lane.said(at)),
                "aria-keyshortcuts": "ArrowLeft ArrowRight Home End Enter Escape",
                onKeyDown: onKeyDown(lane),
                onClick: (e: MouseEvent<HTMLElement>) => {
                  if (ownPress(e.currentTarget, e.target)) press(lane, nearest(lane, e));
                },
                onPointerMove: (e: React.PointerEvent<HTMLElement>) => {
                  // A finger's drag scrolls the page: only a mouse hovers.
                  if (e.pointerType === "mouse") setCursor({ lane: setOf(lane), i: nearest(lane, e) });
                },
                onPointerLeave: () => setCursor(null),
              }
            : {};
        return (
          <section key={lane.key} className={s.lane} aria-label={lane.label}>
            <div className={s.label}>
              <strong>{lane.label}</strong>
              {lane.sub && <span>{lane.sub}</span>}
              {lane.control}
            </div>
            {lane.instead ?? (
              <div className={s.track} {...control}>
                {ahead.length > 0 && (
                  <svg className={s.ahead} aria-hidden="true">
                    {ahead.map((i) => (
                      <rect key={i} data-ahead={i} x={cssPct(i * axis.step)} width={cssPct(axis.step)} y={0} height="100%" strokeDasharray={AHEAD_DASH} />
                    ))}
                  </svg>
                )}
                {units.map((unit, u) => {
                  const series = lane.series!.filter((sr) => sr.unit === unit);
                  const stackTops = new Map<string, number>();
                  for (const sr of series) {
                    if (sr.mark === "stack") {
                      // A null value adds no height: the stack's top stays as the values before it left it.
                      sr.values.forEach((v, i) => {
                        if (v !== null) stackTops.set(`${sr.grain}${i}`, (stackTops.get(`${sr.grain}${i}`) ?? 0) + v);
                      });
                    }
                  }
                  const domain =
                    lane.domains?.[unit] ??
                    unitDomain(unit, [
                      ...stackTops.values(),
                      ...series.flatMap((sr) => (sr.mark === "stack" ? [] : [...sr.values, ...(sr.lo ?? []), ...(sr.hi ?? [])].filter((v) => v != null))),
                    ]);
                  if (domain === null) return <div key={unit} className={s.unit} />;
                  const f: Frame = { axis, domain, widthPx };
                  return (
                    <div key={unit} className={cx(s.unit, u > 0 && s.second)} style={lane.height ? { height: lane.height } : undefined}>
                      <div className={s.yaxis} aria-hidden="true">
                        {units.length > 1 && <em>{unit}</em>}
                        {domainTicks(domain).map((t) => (
                          <span key={t} style={{ top: cssPct(yOf(f, t)) }}>
                            {fmtTick(t)}
                          </span>
                        ))}
                      </div>
                      <svg className={s.svg}>
                        {u === 0 && at !== null && <rect className={cx(s.column, at === lane.current && s.picked)} x={cssPct(at * axis.step)} width={cssPct(axis.step)} y={0} height="100%" />}
                        <UnitMarks f={f} series={series} dense={dense} />
                        {u === 0 && <Decorations f={f} lane={lane} series={series} dense={dense} />}
                      </svg>
                    </div>
                  );
                })}
                {lane.body && (
                  <svg className={s.svg} height={lane.height}>
                    {lane.body}
                  </svg>
                )}
                {lane.stops && <Ticks lane={lane} at={at} />}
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
            )}
          </section>
        );
      })}
      {playhead !== null && <span className={s.playhead} style={{ "--at": playhead } as CSSProperties} aria-hidden="true" />}
      </div>
      {/* Quieter than the data: a footnote under the lanes, holding its height while nothing is read. */}
      <div className={s.reading} role="status">
        {readings.length > 0 ? readings : <span className={s.hint}>{hint}</span>}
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
  className,
}: {
  rows: readonly PlotRow[];
  domain: PlotDomain;
  reference?: number;
  className?: string;
}) {
  const at = (v: number) => cssPct((v - domain[0]) / (domain[1] - domain[0]));
  return (
    <div className={cx(s.rows, className)}>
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
