import type { CSSProperties, ReactNode } from "react";
import type { Estimate } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import type { SheetId } from "@/lib/nav";
import { PLACEHOLDER } from "@/lib/format";
import { Line, Lines } from "./Line";

export interface TrackRow {
  key: string;
  label: ReactNode;
  sub?: ReactNode;
  /** Null is unknown: the row stands, its place on the axis does not. */
  est: Estimate | null;
  /** What to say where there is no number. */
  said?: string;
  /** What it is read against, a tick on the same axis. */
  from?: number | null;
  tone?: "gain" | "loss" | null;
  to?: readonly [SheetId, (string | null)?];
  side?: ReactNode;
  on?: boolean;
  faded?: boolean;
}

// Layout, no number: a share has its own ends, any other unit the ends of what is drawn; a lift keeps its zero in sight.
function ends(rows: readonly TrackRow[]): [number, number] {
  const ests = rows.flatMap((r) => (r.est ? [r.est] : []));
  if (ests.every((e) => e.unit === "rate" && e.form === "level")) return [0, 1];
  const all = ests.flatMap((e) => [e.value, e.ci_lo ?? e.value, e.ci_hi ?? e.value]);
  if (ests.some((e) => e.form === "lift")) all.push(0);
  const [lo, hi] = [Math.min(...all), Math.max(...all)];
  const pad = (hi - lo || 1) * 0.06;
  return [lo - pad, hi + pad];
}

const pct = (v: number, [lo, hi]: [number, number]): string => `${((Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo)) * 100}%`;

export function Axis({ est, from, tone, span }: { est: Estimate | null; from?: number | null; tone?: TrackRow["tone"]; span: [number, number] }) {
  const lift = est?.form === "lift";
  return (
    <span className={cx("track", tone === "gain" && "gain", tone === "loss" && "loss")} aria-hidden="true">
      {(lift || from != null) && <i className="track-from" style={{ left: pct(lift ? 0 : from!, span) }} />}
      {est !== null && est.ci_lo !== null && est.ci_hi !== null && (
        <i className="track-band" style={{ left: pct(est.ci_lo, span), right: `calc(100% - ${pct(est.ci_hi, span)})` }} />
      )}
      {est !== null && <i className="track-point" style={{ left: pct(est.value, span) } as CSSProperties} />}
    </span>
  );
}

/** The one chart: every row a value on one axis, with how far off it may be and what it is read against. */
export function Track({ rows, label }: { rows: readonly TrackRow[]; label: string }) {
  const span = ends(rows);
  return (
    <Lines label={label}>
      {rows.map((r) => (
        <Line
          key={r.key}
          title={r.label}
          sub={r.sub}
          value={r.est?.point ?? r.said ?? PLACEHOLDER}
          under={<Axis est={r.est} from={r.from ?? null} tone={r.tone ?? null} span={span} />}
          to={r.to}
          side={r.side}
          on={r.on ?? false}
          faded={r.faded ?? false}
        />
      ))}
    </Lines>
  );
}

export type Square = "right" | "wrong" | "failed" | "ungraded" | "now" | "out" | "waiting";
export const SQUARE: Record<"HIT" | "MISS" | "ERR" | "UNSC", Square> = { HIT: "right", MISS: "wrong", ERR: "failed", UNSC: "ungraded" };

/** Examples as squares, one order everywhere: filled is right, hollow wrong, a dot not asked yet. */
export function Strip({ squares, label }: { squares: readonly Square[]; label: string }) {
  return (
    <span className="strip" role="img" aria-label={label}>
      {squares.map((s, i) => (
        <i key={i} className={s} />
      ))}
    </span>
  );
}
