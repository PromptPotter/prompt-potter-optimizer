// What came out: the pick, how much better, how sure, and what to do with it.

import { COST_ABSENCE_WORDS, LIFT_SIDE_INFO, READING_STATE_INFO } from "@/lib/api/types";
import { figureOf, liftOf } from "@/lib/derivations";
import { armKey, useDash, useRound, useTree } from "@/lib/run";
import { asks, useOpen, type BoxDef } from "../box";
import { Diff, Fig, Figs, Quiet, Reading, Say } from "../ui";

// The lift the answer stands on: over examples the search never saw where they were scored, else the search's own.
export function useAnswer() {
  const { read, cycle, origin, byAddress } = useTree();
  const facts = cycle?.facts ?? null;
  const picked = facts?.standing?.selection ?? null;
  const pick = picked?.round === 0 ? null : picked;
  const held = facts?.bench ? liftOf(facts.bench.vs_origin) : null;
  const search = facts?.standing ? liftOf(facts.standing.vs_origin) : null;
  const candidate = pick === null || cycle === null ? null : (byAddress.get(`${cycle.address}/${armKey(pick)}`) ?? null);
  return { read, cycle, facts, pick, candidate, held, search, lift: held ?? search, origin };
}

function Line({ open = false }: { open?: boolean | undefined }) {
  const { cycle, facts, pick, lift, held } = useAnswer();
  const live = useDash().dash?.live === true;
  if (cycle === null) return <>…</>;
  if (pick === null) {
    const start = facts?.bench?.origin?.level?.point;
    if (live) return <>Nothing better yet{start ? `. Yours gets ${start} right` : ""}</>;
    return <>Your own prompt is still the best one</>;
  }
  if (lift === null) return <>{pick.label} leads so far</>;
  const what = { above: "A better prompt", spans: "Perhaps a better prompt", below: "No better prompt" }[lift.side];
  // Open, the numbers stand under it large.
  if (open) return <>{what}</>;
  return (
    <>
      {what}: {lift.rate_a_text} → {lift.rate_b_text} right{held === null && !live ? ", not checked yet" : ""}
    </>
  );
}

function Body() {
  const { read, cycle, facts, pick, candidate, held, search, lift, origin } = useAnswer();
  const live = useDash().dash?.live === true;
  const round = useRound(pick?.round ?? null);
  const start = useRound(pick === null ? null : 0);
  const open = useOpen();
  if (facts === null || cycle === null || pick === null) {
    return (
      <Reading read={read} what="the answer">
        {() => <Quiet>{live ? "The first better prompt shows up here as soon as a round finds one." : cycle?.facts.rounds_closed === 0 ? "It stopped before a round was done, so nothing was compared with it yet." : "No round found a prompt that beats the one you gave."}</Quiet>}
      </Reading>
    );
  }
  const { bench, standing } = facts;
  const prompts = round.arm(pick.key)?.prompts ?? null;
  const before = origin === null ? null : (start.arm(origin.facts.reading.arm.key)?.prompts ?? null);
  const side = lift === null ? null : LIFT_SIDE_INFO[lift.side];
  return (
    <>
      {lift === null || side === null ? (
        <Quiet>{READING_STATE_INFO[standing?.vs_origin.state ?? "not_asked"].sentence}</Quiet>
      ) : (
        <div className="result">
          <p className="result-num">
            <span>{lift.rate_a_text}</span> <span aria-label="to">→</span> <strong>{lift.rate_b_text}</strong>
          </p>
          <p>
            right answers on {lift.estimate.n} examples {held ? "the search never saw" : "the search itself used"}
          </p>
          <Say said={{ tone: side.tone, label: side.sentence, sub: held || bench === null ? null : READING_STATE_INFO[bench.vs_origin.state].sentence }} />
        </div>
      )}
      <h3>What changed</h3>
      <p>{standing?.changes ?? candidate?.facts.reading.changes_description}</p>
      <Reading read={round.read} what="the prompt">
        {() =>
          Object.entries(prompts ?? {}).map(([node, { fields }]) => (
            <div key={node} className="prompt">
              {Object.entries(fields).map(([name, text]) => (
                <Diff key={name} was={before?.[node] === undefined ? text : (before[node].fields[name] ?? "")} now={text} />
              ))}
            </div>
          ))
        }
      </Reading>
      <div className="acts">
        <button type="button" className="act" onClick={() => open("take")}>
          Take this prompt
        </button>
        <button type="button" className="act" onClick={() => open("candidate", armKey(pick))}>
          Why {pick.label}
        </button>
      </div>
      <Figs>
        {lift ? <Fig name="Difference" value={lift.estimate.point} note={lift.estimate.band ? `could be ${lift.estimate.band}` : null} /> : null}
        {lift ? <Fig name="Answers fixed" value={lift.flips.gained} note={`${lift.flips.lost} broken, ${lift.flips.unchanged} the same`} /> : null}
        {held && search ? <Fig name="On the search's own examples" value={`${search.rate_a_text} → ${search.rate_b_text}`} note={LIFT_SIDE_INFO[search.side].sentence} /> : null}
        <Fig
          name="Cost"
          value={figureOf(cycle, "spend")?.value ?? "?"}
          note={bench?.lift_per_usd_text ? `${bench.lift_per_usd_text} per dollar` : bench?.cost.absent ? COST_ABSENCE_WORDS[bench.cost.absent] : null}
        />
      </Figs>
    </>
  );
}

export const answer: BoxDef = { Ask: asks("What came out?"), Line, Body };
