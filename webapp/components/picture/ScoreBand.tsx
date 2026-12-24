// The levels on one axis, each with its band of doubt, and who came from whom. A strip in the list is this band
// alone.

import { memo, useMemo, useRef } from "react";
import { cx } from "@/lib/cx";
import { fmtPlotted } from "@/lib/format";
import { useBox } from "@/lib/hooks/useBox";
import { domainOf, type Column, type Layout } from "./columns";

const mid = (s: { x: number; w: number }) => s.x + s.w / 2;

export const ScoreBand = memo(function ScoreBand({
  columns,
  layout,
  picked = null,
  domain,
  strip = false,
}: {
  columns: readonly Column[];
  layout: Layout;
  picked?: Column | null;
  // The one axis of strips laid over one another.
  domain?: [number, number] | undefined;
  strip?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const { height } = useBox(ref);
  const [lo, hi] = useMemo(() => domain ?? domainOf(columns.flatMap((c) => [c.level, c.bench])), [columns, domain]);
  const foot = strip ? 3 : 18;
  const y = (v: number) => 6 + (1 - (v - lo) / (hi - lo || 1)) * Math.max(0, height - foot - 10);
  const at = new Map(columns.map((c, i) => [c.address, i]));
  const start = columns.find((c) => c.round === 0 && c.level) ?? null;
  const unit = start?.level?.unit ?? null;
  const ticks = unit === "rate" && !strip ? [0.25, 0.5, 0.75, 1].filter((v) => v > lo && v < hi) : [];

  // The lines of descent fade in at their new place: the marks slide there meanwhile.
  const lines = columns.flatMap((c, i) => {
    const from = c.parent === null ? undefined : at.get(c.parent);
    const p = from === undefined ? undefined : columns[from];
    if (from === undefined || !p?.level || !c.level) return [];
    const [x1, x2] = [mid(layout.slots[from]!), mid(layout.slots[i]!)];
    const [y1, y2] = [y(p.level.value), y(c.level.value)];
    const bend = (x2 - x1) * 0.55;
    const on = c.spine || c === picked;
    return [{ key: c.address, on, d: `M${x1} ${y1}C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}` }];
  });

  return (
    <div className={cx("pic-score", strip && "is-strip")} ref={ref}>
      {height > 0 && layout.width > 0 && (
        <svg width={layout.width} height={height} aria-hidden="true">
          {ticks.map((v) => (
            <g key={v} className="tick">
              <line x1={0} x2={layout.width} y1={y(v)} y2={y(v)} />
              <text x={2} y={y(v) - 3}>{fmtPlotted("rate", v)}</text>
            </g>
          ))}
          <g key={`${layout.width}:${layout.slots.map((s) => Math.round(s.x)).join()}`} className="descent">
            {lines.filter((l) => !l.on).map((l) => <path key={l.key} d={l.d} />)}
            {lines.filter((l) => l.on).map((l) => <path key={l.key} className="is-spine" d={l.d} />)}
          </g>
          {columns.map((c, i) => {
            const s = layout.slots[i]!;
            const r = strip ? 2 : Math.min(5, Math.max(1.4, s.w * 0.26));
            if (!c.level) return c.live ? <circle key={c.address} className="dot is-live" cx={mid(s)} cy={y(lo)} r={r} /> : null;
            const quiet = !(c.spine || c === picked);
            return (
              <g key={c.address} className={cx("mark", c.lead && "is-lead", quiet && "is-quiet", c.live && "is-live", c.reading.state === "cut" && "is-cut")} style={{ transform: `translateX(${mid(s)}px)` }}>
                {!strip && c.level.ci_lo !== null && c.level.ci_hi !== null && (
                  <line className="band" y1={y(c.level.ci_lo)} y2={y(c.level.ci_hi)} style={{ strokeWidth: Math.min(6, Math.max(1, s.w * 0.4)) }} />
                )}
                <circle className="dot" r={c.lead ? r + 1 : r} style={{ transform: `translateY(${y(c.level.value)}px)` }} />
                {c.bench && !strip && s.w > 5 && (
                  <path className="held" d="M0-5 5 0 0 5-5 0z" style={{ transform: `translate(${s.w > 24 ? 9 : 0}px,${y(c.bench.value)}px)` }} />
                )}
              </g>
            );
          })}
        </svg>
      )}
      {!strip &&
        columns.map((c, i) => {
          const s = layout.slots[i]!;
          const say = c.lead || c === start || s.w >= 34 || c === picked;
          if (!say) return null;
          return (
            <span
              key={c.address}
              className={cx("pic-name", c.lead && "is-lead", c === picked && "is-picked")}
              style={{ transform: `translateX(${mid(s)}px) translateX(-50%)` }}
            >
              {s.w >= 34 || c === picked ? c.label : (c.level?.point ?? "")}
            </span>
          );
        })}
      {!strip &&
        columns.map((c, i) => {
          const s = layout.slots[i]!;
          if (!c.level || !(s.w >= 34 || c === picked)) return null;
          return (
            <span key={c.address} className="pic-value" style={{ transform: `translate(${mid(s) + 9}px,${y(c.level.value) - 8}px)` }}>
              {c.level.point}
            </span>
          );
        })}
    </div>
  );
});
