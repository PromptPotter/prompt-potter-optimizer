// The steps an example goes through and the loop around them, and one step opened: what it is for, its prompt, its
// settings, what it was sent and what it answered.

import { useState, type ReactNode } from "react";
import { backendHealthRead, backendsRead, configMapRead, roundAuditRead } from "@/lib/api/reads";
import { BACKEND_REACHABILITY_INFO, COUPLING_SEVERITY_TONE, NODE_KIND_INFO, type CampaignPipelineResponse, type NodeBlock, type NodeReach, type OptimizerSetup, type PipelineView, type PipelineViewNode } from "@/lib/api/types";
import { authoredAnswerFields, authoredOutputSchema, configRows, draftPrompts, nodeOverlayPatch, pickedRoute, promptFieldsPatch, type NodeScope } from "@/lib/derivations";
import { fmtDuration, fmtValue, unitCount } from "@/lib/format";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { armKey, useDash, usePipeline, useRun, useTree } from "@/lib/run";
import { useSetup, useSetupMaybe } from "@/lib/setup";
import { asks, useOpen, type BoxDef, type BoxProps } from "../box";
import { Act, Copy, Field, Figs, Fold, List, Pre, Quiet, Reading, Say, type Row } from "../ui";
import { knobGroups, NodeRows, OptimizerKnob, PromptFields, words } from "./knobs";

export const inOrder = (view: PipelineView | null): PipelineViewNode[] => (view?.nodes ?? []).filter((n) => n.kind !== "io").sort((a, b) => a.tier - b.tier || a.rank - b.rank);

const reachWords = (r: NodeReach | undefined): string | null =>
  r === undefined || r.state === "nothing" || r.open === 0 ? null : `the search may change ${r.open} of its ${r.openable} settings`;

// What a step is made of, short: the model it asks, or that it asks none.
const madeOf = (from: Pick<OptimizerSetup, "node_config_schema">, n: PipelineViewNode): string => {
  const model = from.node_config_schema[n.id]?.find((r) => r.kind === "model")?.value;
  return typeof model === "string" ? `asks ${model}` : n.kind === "llm" ? "asks a model" : "code, no prompt";
};

// One line for a step: what it does and what it is made of.
function useStepRow(served: CampaignPipelineResponse, active: string | null) {
  const open = useOpen();
  return (scope: NodeScope, n: PipelineViewNode, i: number): Row => {
    const from = scope === "target" ? served : served.optimizer_setup;
    return {
      key: `${scope}.${n.id}`,
      lead: i + 1,
      line: words(n.id),
      sub: [n.description.replace(/\.$/, ""), madeOf(from, n), reachWords(from.reach[n.id])].filter(Boolean).join(" · "),
      tone: active === n.id ? "live" : undefined,
      fig: active === n.id ? "working" : undefined,
      onPress: () => open("node", `${scope}.${n.id}`),
    };
  };
}

function Steps({ served, active = null }: { served: CampaignPipelineResponse; active?: string | null }) {
  const row = useStepRow(served, active);
  const { optimizer_setup: loop } = served;
  return (
    <>
      <h3>What every example goes through</h3>
      <List name="Your pipeline" rows={inOrder(served.view).map((n, i) => row("target", n, i))} empty="This pipeline names no step." />
      {served.nests.map((n) => (
        <Quiet key={n.node}>
          {words(n.node)} runs a whole pipeline of its own, {n.dataset}.
        </Quiet>
      ))}
      <h3>How {served.optimizer} looks for a better prompt</h3>
      <p>
        One round after another: {unitCount(loop.arms_per_round, "new prompt")} each, from {loop.proposers.map((p) => p.makes).join(" and ") || "its own rules"}.
      </p>
      <List name="The optimizer's loop" head={16} rows={inOrder(loop.view).map((n, i) => row("optimizer", n, i))} />
    </>
  );
}

function RunSteps() {
  const { read } = usePipeline();
  const { dash } = useDash();
  return (
    <Reading read={read} what="the steps">
      {(served) => (
        <>
          <Clashes />
          <Steps served={served} active={dash?.live ? (dash.active?.node ?? null) : null} />
          <Backend id={served.connector} />
          {dash && dash.recent_backend_warnings.length > 0 ? (
            <Fold name={`${unitCount(dash.recent_backend_warnings.length, "call")} had to be repeated`}>
              <List name="Repeated calls" rows={dash.recent_backend_warnings.map((w, i) => ({ key: String(i), line: w.detail || w.kind, sub: `try ${w.attempt} of ${w.max_attempts}, waited ${w.wait_s_text}`, tone: w.final ? "danger" : "warn" }))} />
            </Fold>
          ) : null}
          {dash?.backend_revision ? <Quiet>{dash.backend_revision.unread ?? `The backend is at ${dash.backend_revision.reported ?? "an unknown version"}; this run was written for ${dash.backend_revision.expected}.`}</Quiet> : null}
        </>
      )}
    </Reading>
  );
}

function DraftSteps() {
  const { read, draft } = useSetup();
  return (
    <Reading read={read} what="the steps">
      {() =>
        draft ? (
          <>
            <Steps served={draft.pipeline} />
            <Backend id={draft.pipeline.connector} />
          </>
        ) : null
      }
    </Reading>
  );
}

// Settings that fight each other, worst first, as the server reads them.
function Clashes() {
  const map = shownData(useRead(configMapRead(useRun().campaign)));
  return map?.couplings
    .filter((c) => map.active.includes(c.name))
    .map((c) => <Say key={c.name} said={{ tone: COUPLING_SEVERITY_TONE[c.severity], label: c.relation, sub: c.consequence, detail: c.knobs.join(", ") }} />);
}

function Backend({ id }: { id: string }) {
  const health = shownData(useRead(backendHealthRead(id)));
  const backend = shownData(useRead(backendsRead()))?.find((b) => b.id === id);
  if (health === null) return null;
  const info = BACKEND_REACHABILITY_INFO[health.status];
  return (
    <Say said={{ tone: info.tone, label: `${info.label}: ${id}`, sub: health.detail }}>
      {backend && Object.keys(backend.endpoints).length > 0 ? (
        <Quiet>
          {Object.entries(backend.endpoints)
            .map(([name, url]) => `${name} ${url}`)
            .join(", ")}
          {backend.auth_header ? `, signed with ${backend.auth_header}` : ""}
        </Quiet>
      ) : null}
    </Say>
  );
}

function NodesLine() {
  const setup = useSetupMaybe();
  return setup ? <>{setup.draft ? unitCount(setup.draft.active_steps.length, "step") : "…"}</> : <RunNodesLine />;
}
function RunNodesLine() {
  const { served } = usePipeline();
  const { dash } = useDash();
  if (served === null) return <>…</>;
  if (dash?.live && dash.active) return <>At work now: {words(dash.active.node)}</>;
  const steps = inOrder(served.view).map((n) => words(n.id));
  return (
    <>
      {steps.length === 1 ? "One step: " : ""}
      {steps.join(", then ")}, improved by {served.optimizer}
    </>
  );
}

export const nodes: BoxDef = { Ask: asks("Which steps does it go through?"), Line: NodesLine, Body: () => (useSetupMaybe() ? <DraftSteps /> : <RunSteps />) };

function parseNode(k: string | null): { scope: NodeScope; id: string } {
  const [scope, ...rest] = (k ?? "").split(".");
  return { scope: scope === "optimizer" ? "optimizer" : "target", id: rest.join(".") };
}

const viewNode = (served: CampaignPipelineResponse | null, scope: NodeScope, id: string) => (scope === "target" ? served?.view : served?.optimizer_setup.view)?.nodes.find((n) => n.id === id);

const NodeAsk = ({ k }: BoxProps) => <>What does {words(parseNode(k).id)} do?</>;

function NodeLine({ k }: BoxProps) {
  const setup = useSetupMaybe();
  return setup ? <RoleOf k={k} served={setup.draft?.pipeline ?? null} /> : <RunNodeLine k={k} />;
}
const RunNodeLine = ({ k }: BoxProps) => <RoleOf k={k} served={usePipeline().served} />;
function RoleOf({ k, served }: BoxProps & { served: CampaignPipelineResponse | null }) {
  const { scope, id } = parseNode(k);
  const n = viewNode(served, scope, id);
  if (served === null) return <>…</>;
  if (!n) return <>This pipeline has no such step</>;
  const made = madeOf(scope === "target" ? served : served.optimizer_setup, n);
  return <>{made.charAt(0).toUpperCase() + made.slice(1)}</>;
}
// What it is for, whole, over what it holds.
function Purpose({ k, served }: BoxProps & { served: CampaignPipelineResponse }) {
  const { scope, id } = parseNode(k);
  const n = viewNode(served, scope, id);
  return n ? <p className="lede">{n.description || NODE_KIND_INFO[n.kind].role}</p> : null;
}

const NodeBody = ({ k }: BoxProps) => (useSetupMaybe() ? <DraftNode k={k} /> : <RunNode k={k} />);

const promptText = (rows: CampaignPipelineResponse["node_config_schema"][string] | undefined): Record<string, string> =>
  Object.fromEntries((rows ?? []).flatMap((r) => (r.kind === "prompt" && typeof r.value === "string" ? [[r.key, r.value]] : [])));

function RunNode({ k }: BoxProps) {
  const { scope, id } = parseNode(k);
  const { address, at } = useRun();
  const { cycle, candidates } = useTree();
  const { dash } = useDash();
  const selection = cycle?.facts.standing?.selection ?? null;
  const [whose, setWhose] = useState<string | null>(null);
  // A step of yours is read as the pick runs it, until another candidate is asked for.
  const shown = whose ?? (selection ? armKey(selection) : null);
  const { read } = usePipeline(scope === "target" && shown ? `${address}/${shown}` : null);
  return (
    <Reading read={read} what="this step">
      {(served) => {
        const setup = served.optimizer_setup;
        const from = scope === "target" ? served : setup;
        const rows = configRows(from.node_config_schema, {}, "values", id);
        const fields = scope === "target" ? promptText(served.node_config_schema[id]) : (setup.prompts[id]?.fields ?? {});
        return (
          <>
            <Purpose k={k} served={served} />
            {scope === "target" && candidates.length > 1 ? (
              <Field
                name="As run by"
                kind="choice"
                value={shown ?? ""}
                choices={candidates.map((c) => ({ value: armKey(c.facts.reading.arm), label: `${c.facts.reading.arm.label}${c.facts.reading.role === "origin" ? ", your own" : selection && armKey(selection) === armKey(c.facts.reading.arm) ? ", the best so far" : ""}` }))}
                onCommit={setWhose}
              />
            ) : null}
            {scope === "optimizer" && setup.prompts[id] ? <Quiet>{setup.prompts[id].edited.length > 0 ? `Its prompt was changed for this run: ${setup.prompts[id].edited.map(words).join(", ")}.` : `Its prompt as ${served.optimizer} ships it, version ${setup.prompts[id].version}.`}</Quiet> : null}
            {viewNode(served, scope, id)?.kind === "llm" ? <PromptFields fields={fields} names={Object.keys(fields)} onField={null} /> : null}
            <h3>Settings</h3>
            {scope === "optimizer" && knobGroups(setup).some((g) => g.node === id) ? (
              <Figs>
                {knobGroups(setup)
                  .filter((g) => g.node === id)
                  .flatMap((g) => g.knobs)
                  .map((knob) => (
                    <OptimizerKnob key={knob.key} node={id} knob={knob} edit={null} />
                  ))}
              </Figs>
            ) : (
              <Figs>
                <NodeRows rows={rows} caps={pickedRoute(rows, from.model_capabilities).caps} onRow={null} />
              </Figs>
            )}
            <Contract from={from} id={id} />
            {scope === "optimizer" ? <Calls id={id} newest={at === null ? (dash?.round ?? null) : (cycle?.facts.rounds_closed ?? null)} /> : null}
          </>
        );
      }}
    </Reading>
  );
}

// The shape its answer must have, field by field.
function Contract({ from, id }: { from: Pick<OptimizerSetup, "node_output_schema">; id: string }) {
  const schema = from.node_output_schema[id];
  if (!schema || schema.contract.length === 0) return null;
  return (
    <Fold name="The shape of its answer">
      <List
        name="Fields"
        rows={schema.contract.map((c) => ({ key: c.path, line: `${" ".repeat(c.depth * 2)}${c.name}`, sub: [c.description, c.limit, c.enums.join(", ")].filter(Boolean).join(" · "), fig: `${c.type}${c.required ? "" : ", optional"}` }))}
      />
    </Fold>
  );
}

// What a step of the optimizer was sent and answered, call by call, in the round picked.
function Calls({ id, newest }: { id: string; newest: number | null }) {
  const { address } = useRun();
  const [picked, setPicked] = useState<number | null>(null);
  const round = picked ?? newest;
  const read = useRead(round === null ? null : roundAuditRead(address, round));
  if (round === null || newest === null) return null;
  return (
    <>
      <h3>What it was asked, and what it said</h3>
      <Field name="In round" kind="choice" value={String(round)} choices={Array.from({ length: newest + 1 }, (_, n) => ({ value: String(n), label: n === 0 ? "the start" : String(n) }))} onCommit={(n) => setPicked(Number(n))} />
      <Reading read={read} what="its calls">
        {(audit) => {
          const calls = audit?.nodes[id] ?? [];
          if (calls.length === 0) return <Quiet>It called no model in this round.</Quiet>;
          return calls.map((c, i) => <Call key={c.call_id} call={c} name={calls.length > 1 ? `Call ${i + 1}` : "Its call"} />);
        }}
      </Reading>
    </>
  );
}

const messageText = (m: Record<string, unknown>): string => (typeof m.content === "string" ? m.content : fmtValue(m.content));

function Call({ call, name }: { call: NodeBlock; name: string }) {
  const { output, usage } = call;
  const facts = [call.model ?? call.asked_model, call.duration_s === null ? null : fmtDuration(call.duration_s), usage ? `${usage.input_text} in, ${usage.output_text} out` : null].filter(Boolean).join(", ");
  return (
    <Fold name={<span>{name} <small className="quiet">{facts}</small></span>} open>
      {output.error ? <Say said={{ tone: "danger", label: output.error }} /> : null}
      <Said reply={output.reply?.said ?? null} text={output.content} />
      {output.reasoning ? (
        <Fold name="What it thought">
          <p className="text">{output.reasoning}</p>
        </Fold>
      ) : null}
      <Fold name="What it was sent">
        {call.input.messages.map((m, i) => (
          <div key={i}>
            <h4>{String(m.role)}</h4>
            <Pre>{messageText(m)}</Pre>
          </div>
        ))}
      </Fold>
      {call.schema_repair_errors.map((r, i) => (
        <Quiet key={i}>Asked again: {r.broke}</Quiet>
      ))}
      <Copy text={JSON.stringify(call, null, 2)} label="Copy this call as data" />
    </Fold>
  );
}

// A reply drawn by its own shape: names over texts, lists as lists, an empty one left out.
function Said({ reply, text }: { reply: unknown; text: string | null }): ReactNode {
  if (reply === null || typeof reply !== "object") return text ? <p className="text">{text}</p> : <Quiet>Nothing came back.</Quiet>;
  return <Tree value={reply} />;
}
export function Tree({ value }: { value: unknown }): ReactNode {
  if (Array.isArray(value)) {
    if (value.every((v) => typeof v !== "object")) return <p>{value.map(String).join(", ")}</p>;
    return (
      <ol className="tree">
        {value.map((v, i) => (
          <li key={i}>
            <Tree value={v} />
          </li>
        ))}
      </ol>
    );
  }
  if (value !== null && typeof value === "object")
    return Object.entries(value)
      .filter(([, v]) => v !== null && v !== "" && !(typeof v === "object" && Object.keys(v as object).length === 0))
      .map(([key, v]) => (
        <div key={key}>
          <h4>{words(key)}</h4>
          <Tree value={v} />
        </div>
      ));
  return <p className="text">{fmtValue(value)}</p>;
}

function DraftNode({ k }: BoxProps) {
  const { scope, id } = parseNode(k);
  const { read, draft, edit } = useSetup();
  if (draft === null) return <Reading read={read} what="this step">{() => null}</Reading>;
  const served = draft.pipeline;
  const setup = served.optimizer_setup;
  const node = viewNode(served, scope, id);
  const from = scope === "target" ? served : setup;
  const rows = configRows(from.node_config_schema, {}, "search-space", id);
  const names = scope === "target" ? rows.filter((r) => r.kind === "prompt").map((r) => r.key) : Object.keys(setup.prompts[id]?.fields ?? {});
  const fields = scope === "target" ? (draft.held.origin_prompts[id] ?? promptText(served.node_config_schema[id])) : (setup.prompts[id]?.fields ?? {});
  return (
    <>
      <Purpose k={k} served={served} />
      {node?.kind === "llm" ? (
        <PromptFields
          fields={fields}
          names={names}
          onField={(name, text) =>
            void edit((now) => {
              const prompts = scope === "target" ? draftPrompts(now.held.origin_prompts) : Object.fromEntries(Object.entries(now.pipeline.optimizer_setup.prompts).map(([n, p]) => [n, { fields: p.fields, shots: [] }]));
              return promptFieldsPatch(scope, id, prompts, { ...(prompts[id]?.fields ?? (scope === "target" ? promptText(now.pipeline.node_config_schema[id]) : {})), [name]: text === "" ? null : text });
            })
          }
        />
      ) : null}
      <h3>Settings</h3>
      {scope === "optimizer" ? (
        knobGroups(setup)
          .filter((g) => g.node === id)
          .flatMap((g) => g.knobs)
          .map((knob) => <OptimizerKnob key={knob.key} node={id} knob={knob} edit={(patch) => void edit(patch)} />)
      ) : (
        <NodeRows
          rows={rows}
          caps={pickedRoute(rows, served.model_capabilities).caps}
          narrows
          // Built on the rows the draft holds at the write's turn, so a second press keeps the first.
          onRow={(key, change) => void edit((now) => nodeOverlayPatch(id, configRows(now.pipeline.node_config_schema, {}, "search-space", id).map((r) => (r.key === key ? { ...r, ...change } : r))))}
        />
      )}
      {scope === "target" && node?.kind === "llm" && !rows.some((r) => r.role === "schema_family") ? <Shape id={id} params={served.params} onShape={(output_schema, answer_fields) => void edit({ node_output: { node: id, output_schema, answer_fields } })} /> : <Contract from={from} id={id} />}
    </>
  );
}

const STARTER = { type: "object", properties: { reasoning: { type: "string" }, answer: { type: "string" } }, required: ["reasoning", "answer"] };

const parsed = (text: string): Record<string, unknown> | null => {
  try {
    const v: unknown = JSON.parse(text);
    return v !== null && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : null;
  } catch {
    return null;
  }
};

// The shape a step must answer in, and which of its fields is graded.
function Shape({ id, params, onShape }: { id: string; params: Record<string, unknown>; onShape: (schema: Record<string, unknown>, graded: string[] | null) => void }) {
  const schema = authoredOutputSchema(params, id);
  const graded = authoredAnswerFields(params, id) ?? null;
  return (
    <Fold name="The shape of its answer">
      {schema ? (
        <>
          <Field name="As a JSON schema" rows={8} value={JSON.stringify(schema, null, 2)} check={(t) => parsed(t) !== null} onCommit={(t) => onShape(parsed(t) ?? schema, graded)} />
          <Field name="The field that is graded" kind="choice" value={graded?.[0] ?? ""} choices={Object.keys(schema.properties ?? {}).map((v) => ({ value: v, label: v }))} onCommit={(f) => onShape(schema, [f])} />
        </>
      ) : (
        <>
          <Quiet>It answers in free text.</Quiet>
          <Act label="Make it answer in named fields" onPress={() => onShape(STARTER, ["answer"])} />
        </>
      )}
    </Fold>
  );
}

export const node: BoxDef = { Ask: NodeAsk, Line: NodeLine, Body: NodeBody };
