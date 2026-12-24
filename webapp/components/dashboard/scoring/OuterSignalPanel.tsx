import { memo, useId, useMemo } from "react";
import { useViewedDashboard } from "@/lib/state/poll";
import {
  type MeasuredLift,
  type RoundAdvance,
  type ServedRound,
  PRECISION_VERDICT_ADVICE,
  ROUND_ADVANCE_INFO,
  THETA_CAVEAT_INFO,
} from "@/lib/api/types";
import { Badge, EstimateText, PlotRows, Term, type PlotRow } from "@/components/ui";
import { cx } from "@/lib/cx";
import { paddedDomain, readPaired } from "@/lib/derivations";
import { fmtLogits, sideTone } from "@/lib/format";

type Crown = {
  round: number;
  label: string | null;
  advance: RoundAdvance;
  // Null where the crown went unread: `unread` says why, in its state's words.
  lift: MeasuredLift | null;
  unread: string | null;
};

// served (I8): `crown` is the round's leader over the ADOPTED on its own draw, which `advance` reads.
function crownsOf(rounds: ServedRound[]): Crown[] {
  const out: Crown[] = [];
  for (const r of rounds) {
    if (r.round === 0 || r.crown === null || r.advance === null) continue;
    const pair = readPaired(r.crown);
    out.push({
      round: r.round,
      label: r.leading?.label ?? null,
      advance: r.advance,
      lift: pair.read ? pair.lift : null,
      unread: pair.read ? null : pair.label,
    });
  }
  return out;
}


function AdvanceBadge({ advance }: { advance: RoundAdvance }) {
  const { label, sentence } = ROUND_ADVANCE_INFO[advance];
  return (
    <Term content={sentence}>
      <Badge tone={advance === "advanced" ? "success" : "attention"}>{label}</Badge>
    </Term>
  );
}

// A round's crown as one lane of the rotated plot: its lift and interval, toned by its side.
function crownRow(d: Crown, latest: boolean): PlotRow {
  const { lift } = d;
  return {
    key: String(d.round),
    className: cx(lift && sideTone(lift.side), latest && "ov-latest"),
    label: `r${d.round}`,
    title: `${d.label ?? "no leader"} — round ${d.round}`,
    value: lift ? <EstimateText estimate={lift.estimate} /> : d.unread,
    point: lift?.estimate.value ?? null,
    lo: lift?.estimate.ci_lo ?? null,
    hi: lift?.estimate.ci_hi ?? null,
    said: `Round ${d.round}: ${lift ? lift.estimate.text : d.unread}, ${ROUND_ADVANCE_INFO[d.advance].label}`,
  };
}

export const OuterSignalPanel = memo(function OuterSignalPanel() {
  const headId = useId();
  const { dash } = useViewedDashboard();
  const rounds = useMemo(() => dash?.rounds ?? [], [dash?.rounds]);
  const crowns = useMemo(() => crownsOf(rounds), [rounds]);

  // ONE axis across rounds, zero on it: per-round auto-scaling hides the tightening.
  const domain = useMemo(
    () =>
      paddedDomain([
        0,
        ...crowns.flatMap(({ lift }) =>
          lift ? [lift.estimate.ci_lo ?? lift.estimate.value, lift.estimate.ci_hi ?? lift.estimate.value] : [],
        ),
      ]),
    [crowns],
  );

  const latest = crowns.at(-1) ?? null;
  const precise = useMemo(
    () => rounds.filter((r) => r.round > 0 && r.panel_precision).at(-1) ?? null,
    [rounds],
  );
  const precision = precise?.panel_precision ?? null;
  const advice = precise?.panel_precision_verdict;
  const seated = rounds.filter((r) => r.candidates.some((c) => c.reading.seats_said !== null)).at(-1) ?? null;
  const held = rounds.filter((r) => r.hold_up !== null || r.hold_withheld !== null).at(-1) ?? null;

  // Before a round completes there is no signal to show, and the time-ray already says a round runs.
  if (!rounds.some((r) => r.round > 0)) return null;

  return (
    <section aria-labelledby={headId}>
      <h3 id={headId} className="ov-head">
        Outer signal
      </h3>
      {latest && domain && (
        <>
          <p className="note-lede">
            <AdvanceBadge advance={latest.advance} /> Round {latest.round}&rsquo;s leader{" "}
            {latest.label ?? "(none)"}{" "}
            {latest.lift ? (
              <>
                lifts <strong><EstimateText estimate={latest.lift.estimate} /></strong> over the adopted, on its round&rsquo;s
                draw.
              </>
            ) : (
              <>was not read over the adopted on its round&rsquo;s draw: {latest.unread}.</>
            )}
          </p>
          <PlotRows className="ov-interval-rows" domain={domain} reference={0} rows={crowns.map((d) => crownRow(d, d === latest))} />
          {precision ? (
            <p className="note-lede">
              Each cell was measured to ±{fmtLogits(precision.estimation_sd)}; the cells landed ±
              {fmtLogits(precision.observed_sd)} apart across {precision.n_cells}.
              {advice ? ` ${PRECISION_VERDICT_ADVICE[advice]}` : ""}
            </p>
          ) : null}
        </>
      )}
      {seated?.candidates.map(({ reading }) =>
        reading.seats_said ? (
          <p key={reading.arm.key} className="note-lede">
            Round {seated.round}&rsquo;s {reading.arm.label} over the origin: {reading.seats_said}.
          </p>
        ) : null,
      )}
      {held?.hold_up ? (
        <p className="note-lede">
          Round {held.round}&rsquo;s promotion holds <EstimateText estimate={held.hold_up} /> over the adopted
          pick.
        </p>
      ) : held?.hold_withheld ? (
        <p className="note-lede">
          Round {held.round}&rsquo;s promotion reads no hold over the adopted pick:{" "}
          {THETA_CAVEAT_INFO[held.hold_withheld].label}.
        </p>
      ) : null}
    </section>
  );
});
