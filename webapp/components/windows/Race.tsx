import { useViewedCycle } from "@/lib/state/lineage";
import { WinnerStanding } from "@/components/searchpoint/WinnerStanding";
import { lazy, memo, Suspense, useEffect, useMemo, useRef } from "react";
import { Details, Loading, NoRun, ReadState } from "@/components/ui";
import { ARM_END_INFO, type LineArm, type LiveCandidate, type ServedArm, SAMPLE_STATUS_LABELS } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { openWindow, pickCandidate, useKeys, usePick, useViewed } from "@/lib/state/workspace";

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
      <span className="lane-end">{end ? ARM_END_INFO[end].label : count.expected === null ? "" : `${count.scored ?? "?"} of ${count.expected}`}</span>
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

// Candidates one under another, each by its idea; a press opens it. The one list of candidates, whatever holds it.
export function CandidateRows({ arms, stand = null }: { arms: readonly (Pick<LineArm, "reading"> & Partial<Pick<ServedArm, "validation_failures">>)[]; stand?: string | null }) {
  const pick = usePick();
  return arms.map(({ reading: { arm, own, end, election, changes_description, samples }, validation_failures: refused }) => (
    <button key={arm.key} type="button" className={cx("race-row", end === "eliminated" && "is-cut")} aria-current={(arm.key === pick?.arm && arm.round === pick.round) || undefined} onClick={() => openCandidate(arm)}>
      <span className="lane-name">{arm.label}</span>
      <span className="race-idea">{changes_description || (arm.round === 0 ? "as you gave it" : "being written")}</span>
      <span className={cx("race-mark", arm.key === stand && "is-stand")}>{own?.fitness?.point ?? "?"}</span>
      <span className="race-end">
        {arm.key === stand ? "the best one" : end ? ARM_END_INFO[end].label : election.selected ? "won its round" : samples.scored !== null ? `on ${samples.scored}` : ""}
        {refused?.map((f) => ` · ${f.value}`)}
      </span>
    </button>
  ));
}

// The race whole: every bar, then every candidate by its idea, the newest round first; under it the same run on
// one scale, with every range, what each came from, every step and a scoring rule to try.
export function RaceWindow() {
  const { dash, read } = useViewedDashboard();
  const viewed = useViewed();
  const asked = usePlotAsked();
  const standing = useViewedCycle()?.facts.standing ?? null;
  if (viewed === null) return <NoRun />;
  const by = new Map<number, LineArm[]>();
  for (const a of dash?.line ?? []) by.set(a.reading.arm.round, [...(by.get(a.reading.arm.round) ?? []), a]);
  const stand = dash?.line.findLast((a) => a.reading.election.selected)?.reading.arm.key ?? null;
  return (
    <ReadState read={read} subject="the candidates">
      {() => (
        <div className="race-all">
          <RaceBars />
          {[...by].reverse().map(([round, arms]) => (
            <section key={round} className="race-list">
              <h3>{round === 0 ? "Your prompt" : `Round ${round}`}</h3>
              <CandidateRows arms={arms} stand={stand} />
            </section>
          ))}
          {standing && <WinnerStanding standing={standing} />}
          <Details key={String(asked)} open={asked} summary="All on one scale: ranges, what each came from, every step, another scoring rule" lazy={() => <Suspense fallback={<Loading />}><Plotted /></Suspense>} />
        </div>
      )}
    </ReadState>
  );
}

// A link that carries a scoring rule, a sample set or the bill opens on the plot that shows it.
function usePlotAsked() {
  const { lens, samples, costDocked } = useKeys();
  return lens !== null || samples !== null || costDocked;
}
const Plotted = lazy(() => import("@/components/candidates/CandidatesPane").then((m) => ({ default: m.CandidatesPane })));
