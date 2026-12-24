// One candidate: what it changed, on what evidence, what that fixed and what it broke.

import { ARM_END_INFO, LIFT_SIDE_INFO, type HierarchyCandidate, type PairedReading, type ServedArm } from "@/lib/api/types";
import { liftOf, readPaired, tagLabel } from "@/lib/derivations";
import { fmtValue } from "@/lib/format";
import { shownData } from "@/lib/hooks/useRead";
import { armKey, innerRunsOf, parseArm, useCells, useDash, useEvidence, useRound, useRun, useTree } from "@/lib/run";
import { hold, usePlace } from "@/lib/thread";
import { useOpen, type BoxDef, type BoxProps } from "../box";
import { Fig, Figs, Fold, Lift, List, Quiet, Reading, Say } from "../ui";
import { Level, Marks, PromptChange, rowName, verdictTone } from "./shared";

export function useCandidate(k: string | null): { candidate: HierarchyCandidate | null; arm: ServedArm | null; round: ReturnType<typeof useRound> } {
  const { cycle, byAddress } = useTree();
  const at = parseArm(k);
  const round = useRound(at?.round ?? null);
  // A box names an arm of the run it stands in, or, of a fork, one its line descends from.
  const candidate = (cycle && k ? byAddress.get(`${cycle.address}/${k}`) : null) ?? null;
  return { candidate, arm: at === null ? null : round.arm(at.arm), round };
}

function Ask({ k }: BoxProps) {
  const { candidate } = useCandidate(k);
  const label = candidate?.facts.reading.arm.label ?? "this one";
  return <>{candidate?.facts.reading.role === "origin" ? "How good is my own prompt?" : `Why ${label}?`}</>;
}

function Line({ k }: BoxProps) {
  const { candidate } = useCandidate(k);
  if (candidate === null) return <>…</>;
  const { reading } = candidate.facts;
  const lift = reading.vs_reference ? liftOf(reading.vs_reference) : null;
  const verdict = reading.role === "origin" ? null : tagLabel(candidate, "verdict");
  return (
    <>
      <Level candidate={candidate} /> right{verdict ? `, ${verdict}` : ""}
      {lift ? ` (${lift.estimate.point})` : ""}
    </>
  );
}

// The arm a decision was read against, as its own pair names it.
export const againstOf = (pair: PairedReading | null | undefined): string | null => {
  const arm = pair?.a?.address.arm;
  return arm ? armKey(arm) : null;
};

export function Turned({ was, now, wasName }: { was: string; now: string; wasName: string }) {
  const live = useDash().dash?.live === true;
  const open = useOpen();
  const evidence = useEvidence([was, now], live, { config: true, gradedBy: now });
  const cells = shownData(useCells({}));
  return (
    <Reading read={evidence} what="the examples it turned">
      {(e) => {
        const pair = e.metric.pairwise[0];
        if (!pair) return <Quiet>No example was answered by both.</Quiet>;
        const [fixed, broken] = pair.subject_b === now ? [pair.gained, pair.lost] : [pair.lost, pair.gained];
        const arms = new Map((cells?.candidates ?? []).map((c) => [c.candidate_id, c.key]));
        const said = (address: string, position: number) => cells?.cells.find((c) => c.position === position && c.candidate === arms.get(address.split("/").at(-1) ?? ""))?.predicted;
        const rows = (keys: string[], turned: "success" | "danger") =>
          keys.map((key) => {
            const s = cells?.samples.find((x) => x.sample_key === key);
            const [then, after] = s ? [said(was, s.position), said(now, s.position)] : [];
            return {
              key,
              tone: turned,
              lead: s ? rowName(s.position) : undefined,
              line: s?.query ?? key,
              sub: s ? `said ${then ?? "?"}, now says ${after ?? "?"}; right is ${s.ground_truth ?? "not on file"}` : null,
              onPress: s ? () => open("row", String(s.position)) : undefined,
            };
          });
        if (fixed.length + broken.length === 0) return <Quiet>{pair.hit.state === "read" ? `It turned no answer that ${wasName} gave.` : readPaired(pair.hit).read ? "" : "Too few examples were answered by both to say."}</Quiet>;
        return (
          <>
            {fixed.length > 0 ? <h4>Fixed {fixed.length}</h4> : null}
            <List name="Fixed" rows={rows(fixed, "success")} head={5} />
            {broken.length > 0 ? <h4>Broke {broken.length}</h4> : null}
            <List name="Broken" rows={rows(broken, "danger")} head={5} />
          </>
        );
      }}
    </Reading>
  );
}

function Body({ k }: BoxProps) {
  const { address } = useRun();
  const { dash } = useDash();
  const { byAddress, origin } = useTree();
  const { candidate, arm, round } = useCandidate(k);
  const parent = candidate?.facts.descends_from ? (byAddress.get(candidate.facts.descends_from) ?? null) : null;
  const parentArm = useRound(parent?.facts.reading.arm.round ?? null).arm(parent?.facts.reading.arm.key ?? "");
  const startArm = useRound(0).arm(origin?.facts.reading.arm.key ?? "");
  const open = useOpen();
  const { held } = usePlace();
  if (candidate === null || k === null) return <Reading read={round.read} what="this candidate">{() => <Quiet>This run holds no such candidate.</Quiet>}</Reading>;
  const { reading, donor_note } = candidate.facts;
  const live = dash?.current_round.candidates.find((c) => reading.state === "measuring" && c.reading.arm.key === reading.arm.key);
  const against = againstOf(reading.vs_reference);
  const againstName = against === null ? null : (byAddress.get(`${address}/${against}`)?.facts.reading.arm.label ?? null);
  const pair = reading.vs_reference ? readPaired(reading.vs_reference) : null;
  const params = arm?.resolved_params ?? {};
  const before = parentArm?.resolved_params ?? null;
  const moved = Object.entries(params).flatMap(([node, own]) =>
    Object.entries(own).flatMap(([name, value]) => (before && fmtValue(before[node]?.[name]) !== fmtValue(value) ? [{ key: `${node}.${name}`, name, was: before[node]?.[name], value }] : [])),
  );
  const inner = innerRunsOf(candidate);
  const isStart = reading.role === "origin";
  return (
    <>
      {isStart ? null : <p className="lede">{reading.changes_description}</p>}
      {reading.end ? <Say said={{ tone: verdictTone(reading), label: ARM_END_INFO[reading.end].sentence, detail: reading.refused_parameter }} /> : null}
      {live ? <Marks samples={live.samples} expected={reading.samples.expected} /> : null}
      {arm?.validation_failures.map((f) => <Say key={`${f.axis}${f.value}`} said={{ tone: "warn", label: `${f.axis ?? "A value"} was refused: ${f.value}`, sub: f.allowed.length > 0 ? `Allowed: ${f.allowed.join(", ")}` : null }} />)}

      <h3>{isStart ? "The prompt" : `What it changed${parent ? ` in ${parent.facts.reading.arm.label}` : ""}`}</h3>
      <Reading read={round.read} what="the prompt">
        {() => <PromptChange was={isStart ? null : (parentArm?.prompts ?? null)} now={arm?.prompts ?? null} />}
      </Reading>
      {moved.length > 0 ? (
        <Figs>
          {moved.map((m) => (
            <Fig key={m.key} name={m.name.replaceAll("_", " ")} value={`${fmtValue(m.was)} → ${fmtValue(m.value)}`} />
          ))}
        </Figs>
      ) : null}

      {isStart ? null : <h3>What that did to the answers</h3>}
      {pair?.read && againstName ? (
        <Say
          said={{
            tone: LIFT_SIDE_INFO[pair.lift.side].tone,
            label: `${pair.lift.rate_a_text} → ${pair.lift.rate_b_text} against ${againstName}, on the same ${pair.cells} examples.`,
            sub: LIFT_SIDE_INFO[pair.lift.side].sentence,
          }}
        />
      ) : pair && !pair.read && !isStart ? (
        <Quiet>{pair.sentence}</Quiet>
      ) : null}
      {against && !isStart && reading.state !== "proposed" && !live ? <Turned was={`${address}/${against}`} now={candidate.address} wasName={againstName ?? "the one before"} /> : null}

      {arm?.evidence_grounding ? (
        <>
          <h3>Why it was tried</h3>
          <p>The example it points to: “{arm.evidence_grounding.citation}”</p>
          {arm.evidence_grounding.row !== null ? (
            <button type="button" className="act" onClick={() => open("row", String(arm.evidence_grounding?.row))}>
              Example {rowName(arm.evidence_grounding.row)}
            </button>
          ) : null}
        </>
      ) : null}
      {donor_note ? <Quiet>{donor_note}</Quiet> : null}

      {inner.length > 0 ? (
        <>
          <h3>The runs it was tried on</h3>
          <List
            name="Runs inside this one"
            rows={inner.map((r) => ({ key: r.address, line: r.label, sub: r.facts.standing?.changes, fig: r.facts.standing ? <Lift pair={r.facts.standing.vs_origin} short /> : "?", onPress: () => open("inner", r.address) }))}
          />
        </>
      ) : null}

      <div className="acts">
        <button type="button" className="act" onClick={() => open("steer", k)}>
          Change it and go on from here
        </button>
        <button type="button" className="act" onClick={() => open("check", k)}>
          Check it on more examples
        </button>
        <button type="button" className="act" aria-pressed={held.includes(candidate.address)} onClick={() => hold(candidate.address)}>
          {held.includes(candidate.address) ? "Held to compare" : "Hold to compare"}
        </button>
      </div>
      <Fold name="Every word and setting">
        {isStart ? null : (
          <>
            <h4>Against your own prompt</h4>
            <PromptChange was={startArm?.prompts ?? null} now={arm?.prompts ?? null} all />
          </>
        )}
        {Object.entries(params).map(([node, own]) => (
          <Figs key={node}>
            {Object.entries(own).map(([name, value]) => (
              <Fig key={name} name={name.replaceAll("_", " ")} value={fmtValue(value)} note={node} />
            ))}
          </Figs>
        ))}
        <Figs>
          <Fig name="Examples answered" value={reading.samples.scored ?? "?"} note={reading.samples.expected === null ? null : `of ${reading.samples.expected}`} />
          <Fig name="From the archive" value={reading.samples.cached ?? "?"} />
          <Fig name="Cost" value={reading.spend?.reading ?? "?"} />
          {reading.bench?.level ? <Fig name="On unseen examples" value={reading.bench.level.point} note={reading.bench.level.band} /> : null}
          {reading.verify ? <Fig name="Checked again" value={reading.verify.fresh.fitness?.point ?? "?"} note={reading.verify.held === null ? null : reading.verify.held ? "it held up" : "it did not hold up"} /> : null}
        </Figs>
      </Fold>
    </>
  );
}

export const candidate: BoxDef = { Ask, Line, Body };
