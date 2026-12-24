import { memo, useEffect, useMemo, useRef } from "react";
import { ARM_END_INFO, type LineArm, type LiveCandidate, SAMPLE_STATUS_LABELS } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { openWindow, pickCandidate, usePick } from "@/lib/state/workspace";

// A candidate is opened by one press wherever its name, bar or lane stands: the pick moves the desk, and its
// window comes to the front.
export function openCandidate({ round, key }: { round: number; key: string }): void {
  pickCandidate({ round, arm: key });
  openWindow("why");
}

// One candidate at work: its idea, every example it has answered as a square that lands in its order, those out
// now pulsing, and its share so far. Cut, it stands back; it never leaves.
const Lane = memo(function Lane({ arm: { reading, samples, open_cells }, leads }: { arm: LiveCandidate; leads: boolean }) {
  const { arm, own, end, samples: count } = reading;
  const waiting = count.expected === null ? 0 : Math.max(0, count.expected - samples.length - open_cells.length);
  const cut = end === "eliminated" || end === "skipped" || end === "invalid" || end === "broken" || end === "refused";
  return (
    <button type="button" className={cx("lane", cut && "is-cut", leads && "is-lead")} onClick={() => openCandidate(arm)}>
      <span className="lane-name">{arm.label}</span>
      <span className="lane-idea">{reading.changes_description || "being written"}</span>
      <span className="lane-value">{own?.fitness?.point ?? "–"}</span>
      <span className="lane-cells" role="img" aria-label={count.scored === null ? "No example answered yet" : `${count.scored} of ${count.expected ?? "?"} examples answered`}>
        {samples.map((s) => (
          <i key={s.sample_key} className={`cell is-${s.status.toLowerCase()}`} title={`${SAMPLE_STATUS_LABELS[s.status]}: ${s.query.slice(0, 80)}`} />
        ))}
        {open_cells.map((c) => <i key={`o${c}`} className="cell is-open" />)}
        {Array.from({ length: waiting }, (_, i) => <i key={`w${i}`} className="cell" />)}
      </span>
      <span className="lane-end">{end ? ARM_END_INFO[end].label : count.expected === null ? "" : `${count.scored ?? 0} of ${count.expected}`}</span>
    </button>
  );
});

export function Lanes() {
  const { dash } = useViewedDashboard();
  const arms = dash?.current_round.candidates ?? [];
  const leader = useMemo(() => dash?.line.find((a) => a.reading.election.leading && a.reading.arm.round === dash.current_round.round)?.reading.arm.key ?? null, [dash]);
  if (arms.length === 0) return null;
  return (
    <div className="lanes" role="group" aria-label="Candidates being measured">
      {arms.map((a) => <Lane key={a.reading.arm.key} arm={a} leads={a.reading.arm.key === leader} />)}
    </div>
  );
}

// Every candidate the run measured as one bar on its share of right answers, round by round; the band is a line
// over it, the one the run stands on is inked. A press opens it.
const Bar = memo(function Bar({ arm: { reading, in_flight }, stands, picked }: { arm: LineArm; stands: boolean; picked: boolean }) {
  const { arm, own, end } = reading;
  const f = own?.fitness ?? null;
  const pct = (v: number) => `${Math.min(100, Math.max(0, v * 100))}%`;
  const rate = f !== null && (f.unit === "rate" || f.unit === "score");
  return (
    <button
      type="button"
      className={cx("race-bar", stands && "is-stand", picked && "is-picked", in_flight && "is-live", end === "eliminated" && "is-cut")}
      aria-label={`${arm.label}: ${f?.text ?? "not measured"}${stands ? ", the one the run stands on" : ""}${end ? `, ${ARM_END_INFO[end].label}` : ""}`}
      aria-pressed={picked}
      title={`${arm.label} · ${f?.text ?? "not measured"}`}
      onClick={() => openCandidate(arm)}
    >
      <span className="race-room">
        {rate && <span className="race-fill" style={{ transform: `scaleY(${Math.min(1, Math.max(0, f.value))})` }} />}
        {rate && f.ci_lo !== null && f.ci_hi !== null && <span className="race-band" style={{ bottom: pct(f.ci_lo), top: `calc(100% - ${pct(f.ci_hi)})` }} />}
      </span>
      <span className="race-value">{f?.point ?? "?"}</span>
    </button>
  );
});

export function RaceBars() {
  const { dash } = useViewedDashboard();
  const pick = usePick();
  const row = useRef<HTMLDivElement>(null);
  const line = dash?.line;
  const rounds = useMemo(() => {
    const by = new Map<number, LineArm[]>();
    for (const a of line ?? []) by.set(a.reading.arm.round, [...(by.get(a.reading.arm.round) ?? []), a]);
    return [...by];
  }, [line]);
  const stand = useMemo(() => line?.findLast((a) => a.reading.election.selected)?.reading.arm.key ?? null, [line]);
  // The newest round is where the run is: a phone opens on it.
  const last = rounds.length;
  useEffect(() => {
    if (row.current) row.current.scrollLeft = row.current.scrollWidth;
  }, [last]);
  if (rounds.length === 0) return null;
  return (
    <div className="race" ref={row} role="group" aria-label="Every candidate, round by round">
      {rounds.map(([round, arms]) => (
        <div key={round} className="race-round">
          <div className="race-bars">
            {arms.map((a) => (
              <Bar key={a.address} arm={a} stands={a.reading.arm.key === stand} picked={a.reading.arm.key === pick?.arm && round === pick.round} />
            ))}
          </div>
          <span className="race-label">{round === 0 ? "Start" : `Round ${round}`}</span>
        </div>
      ))}
    </div>
  );
}
