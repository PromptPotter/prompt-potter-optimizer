// The run as one message that redraws in place: where it stands, every candidate it tried, the round picked.

import { useState } from "react";
import { PHASE_PAUSE_WORDS, ROUND_ADVANCE_INFO, STOP_REASON_INFO, type LineArm, type ServedDashboard } from "@/lib/api/types";
import { figureOf, refusalText, stopSaid } from "@/lib/derivations";
import { fmtDuration, unitCount } from "@/lib/format";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import { armKey, useDash, useRun, useTree } from "@/lib/run";
import { asks, useOpen, type BoxDef } from "../box";
import { Bars, Fig, Figs, level, List, Quiet, Reading, Say, type BarGroup } from "../ui";
import { levelOf, Marks, usdCap, useCandidateRow, verdictTone } from "./shared";

const roundName = (n: number) => (n === 0 ? "Start" : `Round ${n}`);

export function liveSentence(dash: ServedDashboard): string {
  const out = dash.current_round.candidates.flatMap((c) => (typeof c.reading.samples.expected === "number" && typeof c.reading.samples.scored === "number" ? [c.reading.samples as { scored: number; expected: number }] : []));
  const scored = out.reduce((n, s) => n + s.scored, 0);
  const expected = out.reduce((n, s) => n + s.expected, 0);
  const at = dash.phase === "measure" && expected > 0 ? `, ${scored} of ${expected} answers in` : "";
  return `${roundName(dash.round)}: ${PHASE_PAUSE_WORDS[dash.phase]}${at}`;
}

function Line({ open = false }: { open?: boolean | undefined }) {
  const { dash } = useDash();
  const { cycle } = useTree();
  if (cycle === null) return <>…</>;
  if (dash?.live) return <>{liveSentence(dash)}</>;
  const { stop, status } = cycle.state;
  // Open, the reason stands right under it with what to do.
  if (open && stop !== null && stop.stop_reason !== null) return <>{STOP_REASON_INFO[stop.stop_reason].outcome === "success" ? "It is done" : "It stopped"}</>;
  const rounds = cycle.facts.rounds_closed;
  const how = stop?.stop_reason ? STOP_REASON_INFO[stop.stop_reason].label : status.label;
  return (
    <>
      {how}
      {rounds > 0 ? ` (${unitCount(rounds, "round")})` : ""}
    </>
  );
}

const isOf = (a: LineArm): "lead" | "start" | "live" | "cut" | undefined =>
  a.reading.role === "origin" ? "start" : a.in_flight ? "live" : a.reading.election.crown ? "lead" : a.reading.state === "cut" ? "cut" : undefined;

function barsOf(dash: ServedDashboard): BarGroup[] {
  const groups = new Map<number, LineArm[]>();
  for (const a of dash.line) groups.set(a.reading.arm.round, [...(groups.get(a.reading.arm.round) ?? []), a]);
  return [...groups].map(([round, arms]) => ({
    key: String(round),
    label: round === 0 ? "Start" : String(round),
    bars: arms.map((a) => {
      const own = levelOf(a.reading, dash.display_metric);
      return {
        key: a.address,
        value: own?.value ?? null,
        lo: own?.ci_lo,
        hi: own?.ci_hi,
        is: isOf(a),
        text: `${a.reading.arm.label}, ${own ? own.text : "no answer in yet"}`,
      };
    }),
  }));
}

function Body() {
  const { read } = useDash();
  return (
    <Reading read={read} what="the run">
      {(dash) => <Drawn dash={dash} />}
    </Reading>
  );
}

function Drawn({ dash }: { dash: ServedDashboard }) {
  const { address, at } = useRun();
  const { cycle, byAddress } = useTree();
  const events = useCycleEvents(dash.live && at === null ? address : null);
  const open = useOpen();
  const rowOf = useCandidateRow();
  const [pressed, setPressed] = useState<string | null>(null);
  const groups = barsOf(dash);
  const live = dash.live ? dash.line.filter((a) => a.in_flight) : [];
  const tried = cycle?.facts.standing ?? null;
  const selection = tried?.selection ?? null;
  // While it runs the newest round stands open; once it is over, the round of its pick.
  const standing = live.at(-1) ?? (dash.live || selection?.round === 0 ? undefined : dash.line.find((a) => selection !== null && armKey(a.reading.arm) === armKey(selection))) ?? dash.line.at(-1);
  const picked = dash.line.find((a) => a.address === pressed) ?? standing ?? null;
  const round = picked?.reading.arm.round ?? null;
  const filed = dash.rounds.find((r) => r.round === round) ?? null;
  const inRound = dash.line.filter((a) => a.reading.arm.round === round);
  const start = dash.line.find((a) => a.reading.role === "origin");
  const own = start ? levelOf(start.reading, dash.display_metric) : null;
  const stop = cycle?.state.stop ?? null;
  const ended = !dash.live && cycle && stop !== null && stop.stop_reason !== null ? stopSaid(stop, cycle.state.status.tone) : null;
  const refused = cycle?.state.admission.refused_with ?? null;
  const health = filed?.health.reading;
  const cap = usdCap(dash);

  return (
    <>
      {ended ? <Say said={ended} /> : null}
      {refused ? <Say said={{ tone: "warn", label: `The last start was refused: ${refusalText(refused)}` }} /> : null}
      {dash.successor ? <Say said={dash.successor} /> : null}
      {dash.held_call ? <Say said={dash.held_call} /> : null}
      <div aria-live="polite" className="notices">
        {events.notices
          .filter((n) => n.tone !== "quiet")
          .map((n) => (
            <Say key={n.key} said={n} />
          ))}
      </div>
      {dash.backpressure ? <Say said={{ tone: "attention", label: dash.backpressure.detail }} /> : null}

      <Bars
        name="Every candidate's share of right answers, round by round"
        groups={groups}
        mark={own?.value ?? null}
        picked={picked?.address ?? null}
        onPick={setPressed}
      />
      {own ? <Quiet>Right answers on the examples each round asked. The dashed line is your own prompt, {own.point}.</Quiet> : null}
      {ended === null && dash.said ? <Say said={dash.said} /> : null}

      {round !== null ? (
        <section aria-label={roundName(round)}>
          <h3>{roundName(round)}</h3>
          {filed?.advance && round > 0 ? <p>{ROUND_ADVANCE_INFO[filed.advance].sentence}</p> : null}
          {health ? <Say said={{ tone: "warn", label: health.title, sub: health.advice }} /> : null}
          <List
            name={`Candidates of ${roundName(round)}`}
            rows={inRound.map((a) => {
              const tree = byAddress.get(a.address);
              const now = dash.current_round.round === round ? dash.current_round.candidates.find((c) => c.reading.arm.key === a.reading.arm.key) : undefined;
              if (tree && !a.in_flight) return rowOf(tree, a.address === picked?.address);
              return {
                key: a.address,
                lead: a.reading.arm.label,
                line: a.reading.changes_description || "Being written",
                sub: now ? <Marks samples={now.samples} expected={a.reading.samples.expected} /> : null,
                fig: level(levelOf(a.reading, dash.display_metric)),
                tone: verdictTone(a.reading),
                on: a.address === picked?.address,
                onPress: () => open("candidate", armKey(a.reading.arm)),
              };
            })}
          />
        </section>
      ) : (
        <Quiet>The first numbers come in once your own prompt has answered.</Quiet>
      )}
      {dash.live && dash.current_query_payload ? (
        <section aria-label="Being asked now">
          <h3>Being asked now</h3>
          <p className="text now">{dash.current_query_payload}</p>
        </section>
      ) : null}
      <Figs>
        <Fig name="Rounds" value={cycle?.facts.rounds_closed ?? "?"} note={roundsOf(dash)} />
        {tried ? <Fig name="Rounds with a new best" value={tried.improved} note={`${tried.advanced} by more than luck, ${unitCount(tried.candidates_tested, "candidate")} tried`} /> : null}
        <Fig name="Spent" value={figureOf(cycle, "spend")?.value ?? "?"} note={cap ? `of ${cap}` : null} />
        <Fig name="Time" value={fmtDuration(cycle?.facts.standing?.worked_s ?? null)} />
      </Figs>
      {cycle?.state.intervened ? <Quiet>Steered by hand along the way, so running it again may not repeat it.</Quiet> : null}
    </>
  );
}

function roundsOf(dash: ServedDashboard): string | undefined {
  const asked = dash.caps.caps.find((c) => c.axis === "rounds")?.armed;
  return typeof asked === "number" ? `of ${asked}` : undefined;
}

export const run: BoxDef = { Ask: asks("How is it going?"), Line, Body };
