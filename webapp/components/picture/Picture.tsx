// The one picture: a run's candidates are its columns, and every band reads on the same axis. A press, a pinch,
// the wheel and the keys go closer or farther, each step an address.

import { memo, useCallback, useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from "react";
import type { CellRow, DatasetItem, ServedDashboard } from "@/lib/api/types";
import { SAMPLE_STATUS_LABELS } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { fmtSampleTag } from "@/lib/format";
import { useBox } from "@/lib/hooks/useBox";
import { openDoc, pickCandidate, setAt, setViewKeys, useAt, useOpenDoc } from "@/lib/state/workspace";
import { columnAt, groupsOf, layoutOf, moveOf, cellPath, type Column, type Field, type Ink, type Layout } from "./columns";
import { stepOut } from "./steps";
import { Gap } from "./Gap";
import { ScoreBand } from "./ScoreBand";
import { useMoments } from "./useMoments";
import type { Scene } from "./useScene";

// A row tall enough to read its answer in.
const READABLE = 30;
const AXIS = 28;

const EMPTY: Ink = { hit: "", miss: "", err: "" };
const segments = (d: string): string[] => d.split("M").filter(Boolean).map((s) => `M${s}`);

// One column of answers. What landed since the last paint is drawn once more, fading in.
const Cells = memo(function Cells({ ink, live }: { ink: Ink; live: boolean }) {
  const [held, setHeld] = useState({ ink, fresh: "" });
  if (held.ink.hit !== ink.hit || held.ink.miss !== ink.miss) {
    const was = new Set([...segments(held.ink.hit), ...segments(held.ink.miss)]);
    const fresh = live ? [...segments(ink.hit), ...segments(ink.miss)].filter((s) => !was.has(s)) : [];
    setHeld({ ink, fresh: fresh.length < 40 ? fresh.join("") : "" });
  }
  return (
    <>
      {ink.hit && <path className="c-hit" d={ink.hit} />}
      {ink.miss && <path className="c-miss" d={ink.miss} />}
      {ink.err && <path className="c-err" d={ink.err} />}
      {held.fresh && <path key={held.fresh} className="c-fresh" d={held.fresh} />}
    </>
  );
});

const place = (x: number, w: number) => ({ transform: `translateX(${x}px)`, width: w });

function openCells(dash: ServedDashboard | null): Map<string, readonly number[]> {
  const out = new Map<string, readonly number[]>();
  if (dash?.live) for (const c of dash.current_round.candidates) if (c.open_cells.length > 0) out.set(c.reading.arm.key, c.open_cells);
  return out;
}

const moved = (field: Field, own: ReadonlyMap<number, CellRow>, before: ReadonlyMap<number, CellRow>) => {
  const d = { gained: "", lost: "" };
  for (const [position, cell] of own) {
    const move = moveOf(cell, before.get(position));
    const row = field.rowOf.get(position);
    if (move && row !== undefined) d[move] += cellPath(row);
  }
  return d;
};

const Costs = memo(function Costs({ dash, layout, columns }: { dash: ServedDashboard; layout: Layout; columns: readonly Column[] }) {
  const { rounds, series } = dash.spend_by_round;
  // Stacked from the served amounts of one round; the tallest fills the band.
  const bars = useMemo(() => {
    const own = rounds.map((round, i) => {
      const parts = series.map((s) => ({ label: s.label, usd: s.billed_usd[i] })).filter((p): p is { label: string; usd: number } => !!p.usd);
      return { round, parts, sum: parts.reduce((n, p) => n + p.usd, 0) };
    });
    return { own, most: Math.max(...own.map((b) => b.sum), 1e-12) };
  }, [rounds, series]);
  const groups = groupsOf(columns);
  return (
    <>
      {groups.map((g) => {
        const bar = bars.own.find((b) => b.round === g.round);
        const from = layout.slots[g.from]!;
        const to = layout.slots[g.to - 1]!;
        if (!bar) return null;
        return (
          <button
            key={g.round}
            type="button"
            tabIndex={-1}
            className="pic-bill"
            style={place(from.x, to.x + to.w - from.x)}
            aria-label={`What round ${g.round} cost`}
            onClick={() => openDoc("bill", String(g.round))}
          >
            {bar.parts.map((p) => (
              <i key={p.label} data-kind={p.label.toLowerCase()} style={{ height: `${(p.usd / bars.most) * 100}%` }} />
            ))}
          </button>
        );
      })}
    </>
  );
});

const statusGlyph = { HIT: "✓", MISS: "✕", ERR: "!", UNSC: "?" } as const;

export function answerLine(sample: DatasetItem | undefined, cell: CellRow | undefined, position: number): ReactNode {
  return (
    <>
      <b>{fmtSampleTag(position)}</b> {cell ? `${SAMPLE_STATUS_LABELS[cell.status]}: ${cell.predicted.replaceAll("**", "")}` : "not asked"}
      {sample?.ground_truth ? ` · wanted ${sample.ground_truth}` : ""}
      {sample ? <span className="quiet"> · {sample.query.replace(/\s+/g, " ")}</span> : null}
    </>
  );
}

export function Picture({ scene, still = false }: { scene: Scene; still?: boolean }) {
  const { columns, field, focus, dash, picked, parent, cells } = scene;
  const box = useRef<HTMLDivElement>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const { width } = useBox(box);
  const { height: fieldHeight } = useBox(scroller);
  const at = useAt();
  const open = useOpenDoc();
  const moments = useMoments(scene.address, columns, dash?.live === true);
  const [cursor, setCursor] = useState<{ col: number; row: number | null } | null>(null);
  const [top, setTop] = useState(0);

  const layout = useMemo(() => layoutOf(columns, width, focus, AXIS), [columns, width, focus]);
  const groups = useMemo(() => groupsOf(columns), [columns]);
  const rows = field?.rows.length ?? null;
  const reading = picked !== null && !focus?.gap;
  const fit = rows ? fieldHeight / rows : 0;
  const rowH = reading ? Math.max(READABLE, fit) : fit;
  const asking = useMemo(() => openCells(dash), [dash]);
  const samples = useMemo(() => new Map(cells?.samples.map((s) => [s.position, s])), [cells]);
  const ownCells = picked ? field?.byColumn.get(picked.arm) : undefined;
  const diff = useMemo(() => {
    const before = parent ? field?.byColumn.get(parent.arm) : undefined;
    return field && ownCells && before ? moved(field, ownCells, before) : null;
  }, [field, ownCells, parent]);

  const spot = (e: { clientX: number; clientY: number }): { col: number; row: number | null } | null => {
    const frame = box.current?.getBoundingClientRect();
    const lines = scroller.current;
    if (!frame || !lines || columns.length === 0) return null;
    const inner = lines.getBoundingClientRect();
    const col = columnAt(layout, e.clientX - frame.left);
    const y = e.clientY - inner.top;
    const row = field && y >= 0 && y < inner.height ? Math.floor((y + lines.scrollTop) / rowH) : null;
    return { col, row: row !== null && rows !== null && row < rows ? row : null };
  };

  const closer = useCallback(
    (to: { col: number; row: number | null } | null) => {
      const column = columns[to?.col ?? -1] ?? scene.lead ?? columns.at(-1);
      if (!column) return;
      if (picked && column.address === picked.address) {
        const position = to?.row == null ? undefined : field?.rows[to.row];
        const cell = position === undefined ? undefined : field?.byColumn.get(column.arm)?.get(position);
        if (cell) openDoc("cell", cell.answer);
        else if (position !== undefined) openDoc("row", String(position));
        return;
      }
      pickCandidate({ round: column.round, arm: column.arm });
    },
    [columns, scene.lead, picked, field],
  );

  // Two fingers or ctrl and the wheel: one step a gesture.
  const fingers = useRef(new Map<number, { x: number; y: number }>());
  const spread = useRef<number | null>(null);
  const drag = useRef<{ x: number; y: number; far: boolean } | null>(null);
  const apart = () => {
    const [a, b] = [...fingers.current.values()];
    return a && b ? Math.hypot(a.x - b.x, a.y - b.y) : null;
  };
  const onDown = (e: PointerEvent) => {
    fingers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag.current = { x: e.clientX, y: e.clientY, far: false };
    if (fingers.current.size === 2) spread.current = apart();
  };
  const onMove = (e: PointerEvent) => {
    if (fingers.current.has(e.pointerId)) fingers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const now = apart();
    if (spread.current !== null && now !== null) {
      const ratio = now / spread.current;
      if (ratio > 1.35 || ratio < 0.74) {
        spread.current = null;
        if (drag.current) drag.current.far = true;
        if (ratio > 1) closer(spot(e));
        else stepOut();
      }
      return;
    }
    if (drag.current && Math.abs(e.clientX - drag.current.x) > 8) drag.current.far = true;
    setCursor(spot(e));
  };
  const onLeave = (e: PointerEvent) => {
    fingers.current.delete(e.pointerId);
    if (fingers.current.size < 2) spread.current = null;
  };
  // A press is a finger let go where it came down; one that scrolled was cancelled before this.
  const onUp = (e: PointerEvent) => {
    onLeave(e);
    const pressed = drag.current !== null && !drag.current.far && e.button === 0;
    drag.current = null;
    if (pressed && !(e.target as HTMLElement).closest("button,.pic-when,.pic-gap")) closer(spot(e));
  };
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    let quiet = 0;
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey) return;
      e.preventDefault();
      if (e.timeStamp - quiet < 350) return;
      quiet = e.timeStamp;
      if (e.deltaY < 0) closer(cursor);
      else stepOut();
    };
    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel);
  }, [closer, cursor]);

  const onKey = (e: KeyboardEvent) => {
    const col = cursor?.col ?? columns.findIndex((c) => c === (picked ?? scene.lead));
    const row = cursor?.row ?? null;
    const last = (field?.rows.length ?? 1) - 1;
    const go = (c: number, r: number | null) => {
      const next = { col: Math.min(columns.length - 1, Math.max(0, c)), row: r === null ? null : Math.min(last, Math.max(0, r)) };
      setCursor(next);
      const el = scroller.current;
      if (el && next.row !== null) {
        const y = next.row * rowH;
        if (y < el.scrollTop) el.scrollTop = y;
        else if (y + rowH > el.scrollTop + el.clientHeight) el.scrollTop = y + rowH - el.clientHeight;
      }
    };
    if (e.key === "ArrowRight") go(col + 1, row);
    else if (e.key === "ArrowLeft") go(col - 1, row);
    else if (e.key === "ArrowDown") go(col, row === null ? 0 : row + 1);
    else if (e.key === "ArrowUp") go(col, row === null || row === 0 ? null : row - 1);
    else if (e.key === "Enter" || e.key === " " || e.key === "+" || e.key === "=") closer({ col, row });
    else if (e.key === "-") stepOut();
    else return;
    e.preventDefault();
  };

  const under = cursor === null ? null : (columns[cursor.col] ?? null);
  const position = cursor?.row == null ? undefined : field?.rows[cursor.row];
  const shown = reading ? layout.slots[columns.indexOf(picked)] : undefined;
  const at_ = cursor === null ? undefined : layout.slots[cursor.col];
  const gap = focus?.gap ? layout.gaps.get(focus.round) : undefined;
  const first = Math.max(0, Math.floor(top / rowH) - 2);
  const seen = reading && field ? field.rows.slice(first, first + Math.ceil(fieldHeight / rowH) + 5) : [];
  const playhead = at === null ? -1 : moments.columnOf(at);
  // The example a document is open on stays marked across every candidate.
  const openAt = open?.kind === "row" ? Number(open.key) : open?.kind === "cell" ? cells?.cells.find((c) => c.answer === open.key)?.position : undefined;
  const openRow = openAt === undefined ? undefined : field?.rowOf.get(openAt);
  const head = layout.slots[playhead];
  const thin = layout.slots.some((s) => s.w < 3);
  // Held apart from the cursor: moving it over two hundred columns draws none of them again.
  const options = useMemo(
    () => columns.map((c) => <span key={c.address} id={`col-${c.address}`} role="option" className="sr-only" aria-selected={c === picked}>{c.label}, {c.level?.text ?? "no score yet"}</span>),
    [columns, picked],
  );
  const drawn = useMemo(
    () =>
      field &&
      columns.map((c, i) => {
        const s = layout.slots[i]!;
        const out = asking.get(c.arm);
        return (
          <g key={c.address} className={cx("col", c.reading.state === "cut" && "is-cut", reading && c === picked && "is-open")} style={{ transform: `translate(${s.x}px,0) scale(${s.w},${rowH})` }}>
            <Cells ink={field.ink.get(c.arm) ?? EMPTY} live={c.live} />
            {c === picked && diff?.gained && <path className="c-gained" d={diff.gained} />}
            {c === picked && diff?.lost && <path className="c-lost" d={diff.lost} />}
            {out && <path className="c-asking" d={out.map((p) => field.rowOf.get(p)).filter((r) => r !== undefined).map(cellPath).join("")} />}
          </g>
        );
      }),
    [field, columns, layout, asking, reading, picked, rowH, diff],
  );

  return (
    <div className={cx("pic", still && "is-still", picked && "is-picked")}>
      <div
        ref={box}
        className="pic-bands"
        onPointerDown={onDown}
        onPointerMove={onMove}
        onPointerUp={onUp}
        onPointerCancel={onLeave}
        onPointerLeave={(e) => {
          onLeave(e);
          if (e.pointerType === "mouse") setCursor(null);
        }}
      >
        <div
          className="pic-cursor"
          tabIndex={0}
          role="listbox"
          aria-label="The candidates, in the order they were made. Arrow keys move, Enter goes closer, Escape goes back out"
          aria-activedescendant={under ? `col-${under.address}` : undefined}
          onKeyDown={onKey}
        >
          {options}
        </div>
        {at_ && <div className="pic-under" style={place(at_.x, at_.w)} />}
        {shown && <div className="pic-chosen" style={place(shown.x, shown.w)} />}
        <div className="pic-rounds">
          {groups.map((g) => {
            const from = layout.slots[g.from]!;
            const to = layout.slots[g.to - 1]!;
            const w = to.x + to.w - from.x;
            const on = focus?.round === g.round;
            return (
              <button
                key={g.round}
                type="button"
                className={cx("pic-round", on && "is-on")}
                style={place(from.x, w)}
                aria-pressed={on}
                aria-label={g.round === 0 ? "The start" : `Round ${g.round}`}
                onClick={() => setViewKeys({ round: g.round })}
              >
                {w > 74 ? (g.round === 0 ? "Start" : `Round ${g.round}`) : w > 13 ? (g.round === 0 ? "0" : g.round) : ""}
              </button>
            );
          })}
        </div>
        <ScoreBand columns={columns} layout={layout} picked={picked} />
        <div
          ref={scroller}
          className={cx("pic-field", reading && "is-reading")}
          onScroll={(e) => setTop(e.currentTarget.scrollTop)}
        >
          {field && rows !== null && width > 0 && (
            <svg width={width} height={rows * rowH} aria-hidden="true" shapeRendering={thin || rowH < 3 ? "crispEdges" : undefined}>
              {drawn}
              {field.breaks.map((b) => (
                <line key={b.label} className="pic-break" x1={0} x2={width} y1={b.row * rowH} y2={b.row * rowH} />
              ))}
            </svg>
          )}
          {/* Over the drawing, never in it: a line that moves must not repaint sixty thousand cells. */}
          {openRow !== undefined && <i className="pic-row is-open" style={{ transform: `translateY(${openRow * rowH - 1}px)`, height: Math.max(rowH + 2, 4) }} />}
          {cursor?.row != null && <i className="pic-row" style={{ transform: `translateY(${cursor.row * rowH}px)`, height: Math.max(rowH, 2) }} />}
          {field && !reading && field.breaks.map((b) => (
            <span key={b.label} className="pic-breakname" style={{ transform: `translateY(${b.row * rowH}px)` }}>{b.label}</span>
          ))}
          {shown && ownCells && (
            <div className="pic-text" style={{ ...place(shown.x, shown.w) }} aria-hidden="true">
              {seen.map((p, i) => {
                const cell = ownCells.get(p);
                const sample = samples.get(p);
                return (
                  <p key={p} className={cx("pic-line", cell ? `is-${cell.status}` : "is-none")} style={{ transform: `translateY(${(first + i) * rowH}px)`, height: rowH }}>
                    <b>{cell ? statusGlyph[cell.status] : "·"}</b>
                    <span>{sample?.query.replace(/^Subject:\s*/, "").replace(/\s+/g, " ")}</span>
                    <em>{cell?.predicted.replaceAll("**", "") ?? ""}</em>
                  </p>
                );
              })}
            </div>
          )}
          {focus && gap && <div className="pic-gap" style={place(gap.x, gap.w)}><Gap scene={scene} round={focus.round} /></div>}
          {field === null && <p className="pic-wait">{scene.cellsRead.status === "failed" ? scene.cellsRead.failure.message : "Reading every answer…"}</p>}
          {rows === 0 && <p className="pic-wait">Every answer lands here as a small square, right or wrong.</p>}
        </div>
        <div className="pic-cost">{dash && <Costs dash={dash} layout={layout} columns={columns} />}</div>
        <div
          className="pic-when"
          role="slider"
          tabIndex={0}
          aria-label="When: drag to see the run as it stood"
          aria-valuemin={0}
          aria-valuemax={columns.length - 1}
          aria-valuenow={playhead < 0 ? columns.length - 1 : playhead}
          aria-valuetext={playhead < 0 ? "now" : `as it stood after ${columns[playhead]?.label}`}
          onKeyDown={(e) => {
            const from = playhead < 0 ? columns.length - 1 : playhead;
            const to = e.key === "ArrowLeft" ? from - 1 : e.key === "ArrowRight" ? from + 1 : null;
            if (to === null) return;
            e.preventDefault();
            setAt(to >= columns.length - 1 ? null : moments.offsetOf(columns[Math.max(0, to)]!));
          }}
          onClick={(e) => {
            const s = spot(e);
            const c = s && columns[s.col];
            if (c) setAt(s.col === columns.length - 1 ? null : moments.offsetOf(c));
          }}
        >
          {groups.map((g) => {
            const from = layout.slots[g.from]!;
            const to = layout.slots[g.to - 1]!;
            const text = moments.clockOf(columns[g.from]!);
            return to.x + to.w - from.x > 46 && text ? <span key={g.round} style={{ transform: `translateX(${from.x}px)` }}>{text}</span> : null;
          })}
          {head && <i className="pic-head" style={{ transform: `translateX(${head.x + head.w}px)` }} />}
        </div>
      </div>
      <p className="pic-says" role="status">
        {under ? (
          <>
            <b>{under.label}</b> {under.level?.text ?? "no score yet"}
            {position !== undefined && field ? <> · {answerLine(samples.get(position), field.byColumn.get(under.arm)?.get(position), position)}</> : <span className="quiet"> · {under.reading.changes_description || "where the run started"}</span>}
          </>
        ) : (
          <span className="pic-key">
            <i className="k-hit" /> right <i className="k-miss" /> wrong <i className="k-none" /> not asked
            <span className="quiet"> · a column is a candidate, a line {columns.some((c) => c.inner.length > 0) ? "a whole run" : "an example"}</span>
          </span>
        )}
      </p>
    </div>
  );
}
