import { Fragment, type ReactNode } from "react";
import { PREFIX_STATE_TITLES, ROWS_RAN_LABELS, type NodeBlock, type PipelineViewNode, type ServedArm } from "@/lib/api/types";
import { armsBuiltBy } from "@/lib/derivations";
import { fmtSecs, fmtValue, PLACEHOLDER } from "@/lib/format";
import { useCandidate } from "@/lib/hooks/useCandidate";
import { useAgainst, type Against } from "@/lib/hooks/useComparables";
import { useRound } from "@/lib/hooks/useRound";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { useDashboard } from "@/lib/state/dashboard";
import { choose } from "@/lib/state/workspace";
import { SamplesPane } from "@/components/measurements/SamplesPane";
import { rowsOf, useDrawn } from "@/components/searchpoint/CandidateElements";
import { ElementBox } from "@/components/searchpoint/ElementBox";
import { Part } from "@/components/searchpoint/Part";
import { Empty, EstimateText, FailureLine, Loading, ReadState, Term } from "@/components/ui";

interface InRound {
  cycle: string;
  round: number;
}

// What came out of one node in a round, under what it was set to: a call's candidates or its reply, the scoring's figures,
// what its code decided. Nothing where the round files nothing of it.
export function StepOutput({ node, block, ...at }: { node: PipelineViewNode; block: NodeBlock | null } & InRound) {
  const { arms } = useRound(at.cycle, at.round);
  const ran = useDashboard(at.cycle).dash?.rounds.find((r) => r.round === at.round)?.rows_ran;
  let out: ReactNode;
  if (node.kind === "llm") out = <Called id={node.id} block={block} {...at} />;
  else if (node.kind === "measurement") out = <Scored {...at} />;
  else {
    const said = decided(node, arms);
    const asked = arms.flatMap(({ reading }) => reading.samples.expected ?? []).sort((a, b) => b - a)[0];
    if (node.kind === "sampler" && asked) out = <p className="text-dim-sm">{[`${asked} questions`, ran && ROWS_RAN_LABELS[ran]].filter(Boolean).join(", ")}</p>;
    else if (said.length > 0) out = said.map(({ arm, text }) => <ArmLine key={arm.address} arm={arm}>{text}</ArmLine>);
    else if (node.kind === "eliminator" && arms.length > 0 && arms.every(({ reading }) => reading.state === "measured")) out = <p className="text-dim-sm">It stopped no candidate early.</p>;
    else return null;
  }
  return (
    <section className="stack-6" aria-label="Output">
      <h3 className="text-title-xs">Output</h3>
      {out}
    </section>
  );
}

// What a node that calls no model decided of each candidate, as the round serves it.
function decided({ id, kind }: PipelineViewNode, arms: readonly ServedArm[]): { arm: ServedArm; text: string }[] {
  return arms.flatMap((arm) => {
    const { why, end, samples, changes_description: changes } = arm.reading;
    if (kind === "selector") return why ? [{ arm, text: why }] : [];
    if (kind === "eliminator") return end === "eliminated" || end === "locked_in" ? [{ arm, text: `stopped after ${samples.scored ?? "?"} of ${samples.expected ?? "?"} questions` }] : [];
    return arm.built_from.some((from) => from.node === id) ? [{ arm, text: changes }] : [];
  });
}

const ArmLine = ({ arm: { address, reading }, children }: { arm: ServedArm; children: ReactNode }) => (
  <p className="text-dim-sm">
    <button type="button" className="quiet-btn round-set" onClick={() => choose({ kind: "candidate", of: address })}>
      {reading.arm.label}
    </button>{" "}
    {children}
  </p>
);

// A closed round's call is read from its audit; the dashboard's own round (`audit` idle) serves its blocks live. A node
// absent from the round's audit made no call in it.
function Called({ id, block, ...at }: { id: string; block: NodeBlock | null } & InRound) {
  const { audit } = useRoundNodes(at.cycle, at.round);
  const inFlight = useDashboard(at.cycle).dash?.active?.node === id;
  const call = block ? <Answer block={block} inFlight={inFlight} {...at} /> : <Empty>{inFlight ? "No finished call yet." : "No call of it is on file."}</Empty>;
  return (
    <ReadState read={audit} subject={`round ${at.round}'s audit trail`} idle={call}>
      {() => call}
    </ReadState>
  );
}

function Answer({ block, cycle, round, inFlight }: { block: NodeBlock; inFlight: boolean } & InRound) {
  const { input, output, usage, prefix } = block;
  // The reply as read by its kind, else the reply as sent.
  const reply = output.reply ? output.reply.said : output.content;
  const built = armsBuiltBy(useRound(cycle, round).arms, block.call_id);
  const laid = built.length === 0 && typeof reply === "object";
  const facts = [
    ["took", fmtSecs(block.duration_s)],
    ["tokens", usage && block.tokens_total !== null ? `${usage.input}in / ${usage.output}out / ${block.tokens_total}t` : "not reported"],
    // The provider's cache, apart from OUR archive: null is a provider that said nothing.
    ["cache r/w", usage && `${usage.cache_read ?? "not reported"} / ${usage.cache_write ?? "not reported"}`],
    // Never labelled "cached": app-wide that means OUR archive answered, the opposite fact.
    ["prefix cached", prefix?.state === "unreported" ? "not reported" : prefix?.share != null && `${prefix.share_text} of prompt`],
    ["template", input.template_name],
    ["at", block.timestamp],
  ].filter((fact): fact is [string, string] => !!fact[1] && fact[1] !== PLACEHOLDER);
  return (
    <>
      {built.map((arm) => (
        <div key={arm.address}>
          <ArmLine arm={arm}>{arm.reading.changes_description}</ArmLine>
          <Written of={arm.address} />
        </div>
      ))}
      {reply == null ? (
        output.error ? (
          <FailureLine failure={{ message: output.error }} lead="The call failed:" />
        ) : inFlight ? (
          <Loading>In flight: its reply is not written yet.</Loading>
        ) : (
          <Empty>No reply is on file.</Empty>
        )
      ) : (
        laid && <Laid value={reply} />
      )}
      <div>
        {reply != null && <Part label="its whole reply" text={fmtValue(reply, { pretty: true })} opens={built.length === 0 && !laid} />}
        {output.reasoning && (
          <Part
            label="its thinking"
            text={output.reasoning}
            beside={
              <Term className="text-dim-xs" content="The model's own reasoning, recorded for analysis. It never feeds the optimizer's decisions — no score, gate or selection reads it.">
                analysis only
              </Term>
            }
          />
        )}
        <Part label="the call" beside={<span className="text-dim-xs">{fmtSecs(block.duration_s)}</span>}>
          <dl className="cell-facts">
            {facts.map(([name, value]) => (
              <Fragment key={name}>
                <dt>{name}</dt>
                <dd>{value}</dd>
              </Fragment>
            ))}
          </dl>
          <pre className="cell-pre">{fmtValue(block, { pretty: true })}</pre>
        </Part>
      </div>
    </>
  );
}

// The elements a call wrote, in the lines a prompt has, each with what it changed from the one it was made from.
function Written({ of }: { of: string }) {
  const { cycle, arm, parent } = useCandidate(of);
  const against = useAgainst(cycle, arm, parent);
  return cycle && arm && against ? <WrittenRows cycle={cycle} arm={arm} against={against} /> : null;
}

function WrittenRows({ cycle, arm, against }: { cycle: string; arm: ServedArm; against: Against }) {
  const drawn = useDrawn(cycle, arm);
  return rowsOf(drawn.run, arm.address, against.changes ?? []).map((row) => row.change && <ElementBox key={row.id} row={row} drawn={drawn} />);
}

// A structured reply, each of its fields by name.
function Laid({ value }: { value: unknown }) {
  if (Array.isArray(value)) {
    return value.some((v) => typeof v === "object") ? <div className="stack-10">{value.map((v, i) => <Laid key={i} value={v} />)}</div> : value.join(", ");
  }
  if (value === null || typeof value !== "object") return fmtValue(value);
  return (
    <dl className="cell-facts">
      {Object.entries(value).map(([name, held]) => (
        <Fragment key={name}>
          <dt>{name.replaceAll("_", " ")}</dt>
          <dd>
            <Laid value={held} />
          </dd>
        </Fragment>
      ))}
    </dl>
  );
}

// What the scoring found: each candidate's figure, what of it was refused, then every answer it took.
function Scored({ cycle, round }: InRound) {
  const { read, arms, unfiled } = useRound(cycle, round);
  return (
    <ReadState
      read={read}
      subject={`round ${round}`}
      empty={() => (arms.length > 0 ? null : <Empty>{unfiled ? "No candidate yet: this round is still running." : `Round ${round} carries no candidates.`}</Empty>)}
    >
      {() => (
        <>
          {arms.map((arm) => {
            const { own, samples } = arm.reading;
            return (
              <Fragment key={arm.address}>
                <ArmLine arm={arm}>
                  {own?.fitness ? <EstimateText estimate={own.fitness} /> : PLACEHOLDER} on {samples.scored ?? "?"} of {samples.expected ?? "?"} questions
                  {!!samples.cached && (
                    <>
                      {", "}
                      <Term content={PREFIX_STATE_TITLES.replayed}>{samples.cached_share === 1 ? "all replayed" : `${samples.cached} replayed`}</Term>
                    </>
                  )}
                </ArmLine>
                {arm.validation_failures.map((f, i) => (
                  <p key={`${f.reason}-${i}`} className="is-lower">
                    <Term content={f.allowed.length > 0 ? `${f.axis}: wanted ${f.allowed.join(", ")}` : f.axis}>{f.value}</Term>
                  </p>
                ))}
              </Fragment>
            );
          })}
          <Part label="every answer">
            <SamplesPane preset={{ address: cycle, round, scope: "cycle" }} />
          </Part>
        </>
      )}
    </ReadState>
  );
}
