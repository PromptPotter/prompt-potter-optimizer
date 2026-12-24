// What the optimizer did between two rounds: each call it made, what it was handed, what it answered and
// which candidates came of it.

import type { L1CritiqueOutput, L1Edit, NodeBlock, ServedArm } from "@/lib/api/types";
import { promptFieldLabel } from "@/lib/derivations";
import { fmtSampleTag, fmtSecs, fmtValue } from "@/lib/format";
import { useRound } from "@/lib/hooks/useRound";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { openDoc, pickCandidate, setViewKeys } from "@/lib/state/workspace";
import { Button, Copy, Empty, Fold, ReadState, Rows } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { nodeKey } from "@/lib/address";
import { Doc, Part } from "./parts";

const locus = (at: string) => promptFieldLabel(at.slice(at.lastIndexOf(".") + 1));

function Edit({ edit }: { edit: L1Edit }) {
  return (
    <div className="part">
      <h4>{locus(edit.at)}{edit.op === "delete" ? ", taken out" : edit.op === "insert_after" ? ", added after a line" : ", rewritten"}</h4>
      <p className="prose">
        {edit.anchor && (edit.op === "insert_after" ? <span className="quiet">{edit.anchor}{"\n"}</span> : <del>{edit.anchor}{"\n"}</del>)}
        {edit.text && <ins>{edit.text}</ins>}
      </p>
    </div>
  );
}

function Became({ arms, item }: { arms: { arm: ServedArm; item: string }[]; item: string }) {
  const own = arms.filter((a) => a.item === item).map((a) => a.arm);
  if (own.length === 0) return <span className="quiet">became no candidate</span>;
  return own.map((a) => (
    <span key={a.reading.arm.key}>
      <Button variant="plain" onClick={() => pickCandidate({ round: a.reading.arm.round, arm: a.reading.arm.key })}>{a.reading.arm.label}</Button>{" "}
      {a.reading.own?.fitness?.point ?? ""}
      {a.validation_failures.map((f, i) => <small key={i} className="is-wrong"> {f.reason.replaceAll("_", " ")}</small>)}
    </span>
  ));
}

// What it read as going wrong, and the one change it asks for.
function Critique({ said }: { said: L1CritiqueOutput }) {
  return (
    <>
      <p className="prose"><b>{said.priority_fix}</b></p>
      <p className="quiet">To change: {locus(said.fix_axis)}{said.suggested_axes.length > 0 ? `, or ${said.suggested_axes.map(locus).join(", ")}` : ""}</p>
      {said.failure_highlights.map((f, i) => (
        <p key={i}>
          {f.claim} <span className="quiet">({f.mechanism})</span>{" "}
          {f.sample_ids.map((id) => <span key={id}><Button variant="plain" onClick={() => openDoc("row", String(id))}>{fmtSampleTag(id)}</Button> </span>)}
        </p>
      ))}
    </>
  );
}

function Call({ block, arms, open }: { block: NodeBlock; arms: ServedArm[]; open: boolean }) {
  const { reply, reasoning, error, content } = block.output;
  // A lookup on two served keys (`ServedArm.built_from`, `NodeBlock.call_id`).
  const built = arms.flatMap((arm) => arm.built_from.filter((from) => from.call_id === block.call_id).map((from) => ({ arm, item: from.item })));
  const wrote = reply?.kind === "potter.l1_generate" ? reply.said : null;
  const usage = block.usage;
  const fields = Object.entries(block.input.template_fields);
  return (
    <div>
      {error && <p className="note-failure">The call failed: {error}</p>}
      {wrote ? (
        <>
          {wrote.variants.map((v, i) => (
            <Fold key={i} title={v.mechanism || `Candidate ${i + 1}`} glance="" open={open && i === 0}>
              <p><Became arms={built} item={`variants.${i}`} /></p>
              {v.evidence_grounding?.citation && <p className="quiet">Because of “{v.evidence_grounding.citation}”{v.evidence_grounding.row != null ? <> (<Button variant="plain" onClick={() => openDoc("row", String(v.evidence_grounding!.row))}>{fmtSampleTag(v.evidence_grounding.row)}</Button>)</> : null}</p>}
              {v.targets_rows.length > 0 && <p className="quiet">Aimed at {v.targets_rows.map((r) => fmtSampleTag(r)).join(", ")}</p>}
              {v.edits.map((e, j) => <Edit key={j} edit={e} />)}
              <Rows items={[...Object.entries(v.pipeline_overlay), ...Object.entries(v.shots).map(([n, s]) => [n, { "worked examples": s }] as const)].flatMap(([n, own]) => Object.entries(own).map(([k, to]) => ({ key: `${n}.${k}`, label: k.replaceAll("_", " "), value: fmtValue(to), note: n })))} />
            </Fold>
          ))}
          {wrote.recombinations.map((r, i) => (
            <p key={i}>{r.main} with {r.from_donor.map(locus).join(", ")} out of {r.donor}: {r.changes_description} <Became arms={built} item={`recombinations.${i}`} /></p>
          ))}
        </>
      ) : reply?.kind === "potter.l1_critique" ? (
        <Critique said={reply.said} />
      ) : (
        <Answer said={reply ? reply.said : content} />
      )}
      {reasoning && <Fold title="What it was thinking"><p className="quiet">Kept to read. No score or choice in the run looks at it.</p><p className="prose">{reasoning}</p></Fold>}
      <Fold title="What it was handed" glance={fields.length > 0 ? `${fields.length} parts` : ""}>
        {fields.map(([k, v]) => <Fold key={k} title={k.replaceAll("_", " ")}><pre className="raw">{fmtValue(v, { pretty: true })}</pre></Fold>)}
        {fields.length === 0 && <pre className="raw">{fmtValue(block.input.messages, { pretty: true })}</pre>}
      </Fold>
      <Fold title="The call" glance={[fmtSecs(block.duration_s), block.tokens_total === null ? "" : `${block.tokens_total} tokens`].filter(Boolean).join(" · ")}>
        <Rows
          items={[
            { key: "model", label: "Model", value: block.asked_model },
            { key: "tok", label: "Tokens", value: usage ? `${usage.input} in · ${usage.output} out` : "not reported" },
            { key: "cache", label: "Read from the provider's cache", value: usage?.cache_read ?? "not reported" },
            { key: "at", label: "Sent", value: block.timestamp },
          ]}
        />
        <Copy data={block}>Copy the whole call</Copy>
      </Fold>
    </div>
  );
}

// An answer as a document: a sentence as prose, a list as its lines, anything else under its own name.
function Answer({ said }: { said: unknown }) {
  if (said == null || said === "") return <p className="quiet">No answer is on record.</p>;
  if (typeof said === "string") return <p className="prose">{said}</p>;
  if (Array.isArray(said)) {
    if (said.length > 0 && said.every((x) => typeof x === "number" || (typeof x === "string" && x.length < 24))) return <p>{said.join(", ")}</p>;
    return said.length === 0 ? <p className="quiet">none</p> : <ul>{said.map((x, i) => <li key={i} className="part"><Answer said={x} /></li>)}</ul>;
  }
  if (typeof said !== "object") return <p>{fmtValue(said)}</p>;
  const all = Object.entries(said).filter(([, v]) => v !== null && v !== "" && !(Array.isArray(v) && v.length === 0));
  // Its short facts share one line, under its texts.
  const short = all.filter(([, v]) => typeof v !== "object" && String(v).length < 24);
  return (
    <>
      {all.filter((e) => !short.includes(e)).map(([k, v]) => (
        <div key={k} className="part"><h4>{k.replaceAll("_", " ")}</h4><Answer said={v} /></div>
      ))}
      {short.length > 0 && <p className="quiet">{short.map(([k, v]) => `${k.replaceAll("_", " ")}: ${String(v)}`).join(" · ")}</p>}
    </>
  );
}

// The calls of one round, in the order they were made.
export function StepsDoc({ scene, round: asked }: { scene: Scene; round: number | null }) {
  const last = Math.max(0, ...scene.columns.map((c) => c.round));
  const round = asked ?? scene.picked?.round ?? last;
  const { nodes, audit, showsCurrent } = useRoundNodes(round);
  const { arms } = useRound(scene.address, round);
  const calls = Object.entries(nodes).flatMap(([node, own]) => own.map((block, i) => ({ node, block, n: own.length > 1 ? i + 1 : null })));
  calls.sort((a, b) => a.block.timestamp.localeCompare(b.block.timestamp));
  const active = showsCurrent ? (scene.dash?.active ?? null) : null;
  const go = (to: number) => {
    setViewKeys({ round: to });
    openDoc("steps", String(to));
  };
  const body = () => (
    <>
      {calls.length === 0 && !active && (
        <Empty>{round === 0 ? "Round 0 only measures the start, so the optimizer had nothing to do." : "This optimizer made no call to a model in this round: it wrote its candidates by its own rules."}</Empty>
      )}
      {calls.map(({ node, block, n }) => (
        <Part key={block.call_id} title={<>{node.replaceAll("_", " ")}{n ? `, call ${n}` : ""} <Button variant="plain" onClick={() => openDoc("node", nodeKey({ id: node, scope: "optimizer" }))}>its instructions</Button></>}>
          <Call block={block} arms={arms} open={calls.length < 4} />
        </Part>
      ))}
      {active && <p role="status">{active.node.replaceAll("_", " ")} is at work now.</p>}
    </>
  );
  return (
    <Doc
      title={round === 0 ? "Before the first round" : `How round ${round}'s candidates came to be`}
      lead={calls.length > 0 && <p className="quiet">{calls.length} call{calls.length === 1 ? "" : "s"} to a model, in the order they were made.</p>}
    >
      {showsCurrent ? body() : <ReadState read={audit} subject={`round ${round}'s calls`}>{body}</ReadState>}
      <nav className="doc-nav" aria-label="Rounds">
        <Button variant="plain" disabled={round <= 0} onClick={() => go(round - 1)}>‹ Round {Math.max(0, round - 1)}</Button>
        <Button variant="plain" disabled={round >= last} onClick={() => go(round + 1)}>Round {round + 1} ›</Button>
      </nav>
    </Doc>
  );
}
