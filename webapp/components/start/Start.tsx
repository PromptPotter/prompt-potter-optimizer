// Beginning: hand over examples, say the task, read what will run and what it costs, press start.

import { useEffect, useRef, useState, type ReactNode } from "react";
import { ACCOUNT, commands } from "@/lib/api";
import { backendHealthRead, datasetIndexRead, originsRead, startPreviewRead } from "@/lib/api/reads";
import { BACKEND_REACHABILITY_INFO, LAUNCH_REFUSAL_LABELS, SETUP_STEP_TITLES, START_BLOCK_WORDS, type CheckinQuestion, type DraftCampaignWire, type DraftDependency, type DraftPatch, type HeldDraft, type Refusal, type SetupStep } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { draftPrompts, interiorNodes, refusalText, startAsk, stepAnswer, type FieldSchema } from "@/lib/derivations";
import { fmtAgo, fmtDuration } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useConnector } from "@/lib/hooks/useConnector";
import type { IngestFlow } from "@/lib/hooks/useIngestFlow";
import { useMachineStatus } from "@/lib/hooks/useMachineStatus";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useAuth } from "@/lib/state/auth";
import { checkinThreadKey, useThreads } from "@/lib/state/chat-thread";
import { useIngest } from "@/lib/state/ingest-flow";
import { navigate } from "@/lib/state/workspace";
import { Button, Copy, FailureLine, Fold, Loading, ReadState, RefusedProvider, Rows, Said, Select, SignInPrompt, refusedLine, useRefusedFields } from "@/components/ui";
import { Path } from "@/components/doc/Node";
import { NodeEditor } from "@/components/node/NodeEditor";
import { Roots, SchemaFields, patchAt, setIn, type Commit } from "./Fields";
import { OptimizerSetup_ } from "./Knobs";

const ACCEPT = ".csv,.tsv,.tab,.txt,.json,.jsonl,.ndjson,.xlsx,.xlsm,.xls,.ods,text/csv,application/json";

function Drop({ flow, small = false }: { flow: IngestFlow; small?: boolean }) {
  return (
    <label
      className="drop"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        const f = e.dataTransfer.files[0];
        if (f) flow.attachFile(f);
      }}
    >
      <b>{small ? "Use another table" : "Hand over a table of examples"}</b>
      <span className="quiet">Each row a question and its right answer. CSV, Excel, JSON; any column names.</span>
      <input
        type="file"
        className="sr-only"
        accept={ACCEPT}
        disabled={flow.busy}
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) flow.attachFile(f);
          e.target.value = "";
        }}
      />
    </label>
  );
}

// What a run can begin from beside a new table: one half set up, a start used before, a dataset here.
function Shelves({ flow }: { flow: IngestFlow }) {
  const drafts = useRegistry().unstarted;
  const discard = useCommand<"discard">("checkin-picklist", ACCOUNT);
  return (
    <>
      {drafts.length > 0 && (
        <section>
          <h2>Half set up</h2>
          <Rows
            items={drafts.map((d) => ({
              key: d.address,
              label: d.label,
              note: fmtAgo(d.span.last_at),
              onPress: () => navigate({ draftId: d.address }),
              act: <Button variant="plain" disabled={flow.busy || discard.pending !== null} aria-label={`Discard ${d.label}`} onClick={() => void discard.run("discard", () => commands["discard-draft"]({ draft_id: d.address }), () => flow.discarded(d.address))}>Discard</Button>,
            }))}
          />
          <FailureLine failure={discard.failure} />
        </section>
      )}
      <ReadState read={useRead(originsRead())} subject="your earlier starts">
        {({ origins }) =>
          origins.length > 0 && (
            <Fold title="Begin where an earlier run began" glance={String(origins.length)}>
              <Rows items={origins.map((o) => ({ key: `${o.origin_id}:${o.dataset_name}`, label: o.label ? `${o.dataset_name}: ${o.label}` : o.dataset_name, value: o.origin_fitness_text ?? undefined, note: `${o.n_campaigns} ${o.n_campaigns === 1 ? "run" : "runs"}`, onPress: flow.busy ? undefined : () => flow.openOrigin(o) }))} />
            </Fold>
          )
        }
      </ReadState>
      <ReadState read={useRead(datasetIndexRead())} subject="the datasets here">
        {({ datasets }) =>
          datasets.length > 0 && (
            <Fold title="Use a dataset that is here" glance={String(datasets.length)}>
              <Rows
                items={datasets.map((d) => ({
                  key: d.name,
                  label: d.title || d.name,
                  value: d.n_samples === null ? undefined : `${d.n_samples.toLocaleString()} rows`,
                  note: d.start_block === null ? d.summary : <>{d.summary} <span className="is-wrong">{refusalText(d.refusal) ?? START_BLOCK_WORDS[d.start_block]}</span></>,
                  onPress: flow.busy || d.start_block !== null ? undefined : () => flow.pickDataset(d),
                }))}
              />
            </Fold>
          )
        }
      </ReadState>
    </>
  );
}

// The pages a refusal's acts read, each a link.
function Refused({ refusal }: { refusal: Refusal | null }) {
  if (refusal === null) return null;
  const reason = wordKeys(LAUNCH_REFUSAL_LABELS).find((r) => r === refusal.details.reason);
  return (
    <p className="said tone-warn">
      {reason ? <><b>{LAUNCH_REFUSAL_LABELS[reason]}</b><span className="said-detail">{refusal.message}</span></> : refusal.message}
      {refusal.next_acts.filter((a) => /^https?:\/\//.test(a.reads)).map((a) => <a key={a.reads} href={a.reads} target="_blank" rel="noreferrer"> {a.reads}</a>)}
    </p>
  );
}

function Told({ draftId }: { draftId: string | null }) {
  const items = useThreads().of(checkinThreadKey(draftId));
  if (items.length === 0) return null;
  return (
    <div className="told" aria-live="polite">
      {items.map((m) => (m.kind === "message" ? <p key={m.id} className={m.role === "user" ? "is-mine" : m.tone === "warn" ? "said tone-warn" : "quiet"}>{m.text}</p> : m.kind === "file" ? <p key={m.id} className="is-mine">{m.name}{m.detail ? `, ${m.detail}` : ""}</p> : null))}
    </div>
  );
}

function Task({ flow }: { flow: IngestFlow }) {
  const propose = flow.phase.stage === "awaiting-context" && !flow.inputText.trim();
  return (
    <form className="form" onSubmit={(e) => { e.preventDefault(); if (flow.inputText.trim()) flow.submitContext(); }}>
      <div className="field">
        <label htmlFor="task"><h1>What should it do with each row?</h1></label>
        <textarea id="task" rows={5} value={flow.inputText} placeholder="Say what a row means, what counts as right, and any rule it must keep." onChange={(e) => flow.setInputText(e.target.value)} />
        <small>A few sentences are plenty.</small>
      </div>
      <div className="acts">
        <Button variant="primary" type="submit" disabled={flow.busy || !flow.inputText.trim()}>That is the task</Button>
        {propose && <Button disabled={flow.turnRefusal !== null} onClick={flow.submitContext}>Propose it from the rows</Button>}
      </div>
      {propose && <Refused refusal={flow.turnRefusal} />}
    </form>
  );
}

function Preview({ held }: { held: HeldDraft }) {
  const { sample_preview: rows, headers } = held;
  if (rows.length === 0 || headers.length === 0) return null;
  const role = (h: string) => (h === held.column_query ? " (the question)" : h === held.column_ground_truth ? " (the right answer)" : "");
  return (
    <>
      <p className="quiet">The first {rows.length} of {held.n_samples.toLocaleString()} rows.</p>
      <div className="grid-scroll">
        <table className="table">
          <thead><tr>{headers.map((h, i) => <th key={i}>{h}{role(h)}</th>)}</tr></thead>
          {/* A ragged row lacks trailing keys: a missing cell is not an empty value. */}
          <tbody>{rows.map((r, i) => <tr key={i}>{headers.map((h, j) => <td key={j}>{r[h] ?? <i className="quiet">no value</i>}</td>)}</tr>)}</tbody>
        </table>
      </div>
    </>
  );
}

function Question({ question, onApply }: { question: CheckinQuestion; onApply: (patch: DraftPatch) => void }) {
  const [text, setText] = useState("");
  const answer = (v: string) => v.trim() && onApply(patchAt(question.path, v.trim()));
  return (
    <div className="field">
      <span>{question.prompt}</span>
      {question.options.length > 0 ? (
        <Select aria-label={question.prompt} value={text} placeholder="Pick one" options={question.options.map((o) => ({ value: o, label: o }))} onChange={(o) => { setText(o); answer(o); }} />
      ) : (
        <div className="field-row">
          <input value={text} aria-label={question.prompt} onChange={(e) => setText(e.target.value)} />
          <Button disabled={!text.trim()} onClick={() => answer(text)}>Answer</Button>
        </div>
      )}
    </div>
  );
}

// Soft: the answers already in the data are a runnable pool, so it never holds Start.
function Dependency({ dep, draft, flow }: { dep: DraftDependency; draft: DraftCampaignWire; flow: IngestFlow }) {
  const { headers, column_ground_truth: truth } = draft.held;
  const [column, setColumn] = useState(truth !== null && headers.includes(truth) ? truth : (headers[0] ?? ""));
  const file = useRef<HTMLInputElement>(null);
  return (
    <fieldset>
      <legend><b>{dep.title}</b>: {dep.fulfilled ? `${draft.answer_terms_size} answers` : "missing"}</legend>
      <p className="quiet">{dep.hint}</p>
      <div className="field-row">
        {headers.length > 0 && <Select aria-label="Column to take the answers from" value={column} disabled={flow.busy} options={headers.map((h) => ({ value: h, label: h }))} onChange={setColumn} />}
        {headers.length > 0 && <Button disabled={flow.busy || !column} onClick={() => flow.buildAnswerTermsFromColumn(column)}>Take them from this column</Button>}
        <Button disabled={flow.busy} onClick={() => file.current?.click()}>{dep.fulfilled ? "Replace with a file" : "Use a file"}</Button>
        <input ref={file} type="file" hidden accept=".txt,.csv,.tsv,.json,.jsonl,.ndjson,.xlsx" onChange={(e) => { const f = e.target.files?.[0]; if (f) flow.uploadAnswerTerms(f); e.target.value = ""; }} />
      </div>
    </fieldset>
  );
}

function PipelineSetup({ draft, flow }: { draft: DraftCampaignWire; flow: IngestFlow }) {
  const read = useConnector();
  const [node, setNode] = useState<string | null>(null);
  return (
    <ReadState read={read} subject="this run's pipeline">
      {(p) => {
        const active = interiorNodes(p.view).filter((n) => draft.active_steps.includes(n.id));
        const on = active.find((n) => n.id === node) ?? active.find((n) => n.kind === "llm") ?? null;
        return (
          <div className="form">
            {draft.modes.length > 0 && (
              <div className="field">
                <span>Which steps an example goes through</span>
                <Select aria-label="Mode" value={draft.mode ?? ""} options={draft.modes.map((m) => ({ value: m.name, label: `${m.name}: ${m.steps.length} ${m.steps.length === 1 ? "step" : "steps"}`, disabled: !m.pickable }))} onChange={(mode) => flow.applyPatch({ mode })} />
              </div>
            )}
            {draft.dependencies.map((d) => <Dependency key={`${d.kind}:${d.node}`} dep={d} draft={draft} flow={flow} />)}
            {active.length > 1 && <Path view={p.view} scope="target" on={on?.id ?? null} onPick={setNode} />}
            {on && <NodeEditor key={on.id} node={on} prompts={draftPrompts(draft.held.origin_prompts)} overlay={p.params} mode="search-space" capabilities={p.model_capabilities} banks onApply={flow.applyPatch} />}
            <Copy data={{ active_steps: draft.active_steps, resolved_params: p.params, prompts: draft.held.origin_prompts }}>Copy this start</Copy>
          </div>
        );
      }}
    </ReadState>
  );
}

function Ready({ flow, draft }: { flow: IngestFlow; draft: DraftCampaignWire }) {
  const phase = flow.phase.stage === "ready" ? flow.phase : null;
  const [refusedFields, setRefusedField] = useRefusedFields();
  const notice = readyData(useMachineStatus())?.notice ?? null;
  const pipeline = shownData(useConnector());
  const health = readyData(useRead(backendHealthRead(draft.pipeline.connector)));
  const form = flow.startForm(draft);
  const { complete, gaps } = draft.readiness;
  // What Start posts is the press served for the form as it stands; a setup with gaps mints nothing, so none is asked.
  const previewed = useRead(complete ? startPreviewRead(draft.draft_id, startAsk(form)) : null);
  const start = readyData(previewed);
  const press = start?.press ?? null;
  const bar = useRef<HTMLDivElement>(null);
  const { failure } = flow;
  useEffect(() => {
    if (failure) bar.current?.scrollIntoView({ block: "nearest" });
  }, [failure]);
  const refusedText = refusedLine(refusedFields);
  const blocked = !complete || draft.launch_refusal !== null || refusedText !== null;
  const [gapped] = useState(() => new Set<SetupStep | null>(gaps.map((g) => g.step)));
  const steps = (draft.setup_schema as FieldSchema).properties ?? {};
  const { roots } = form.compared;
  const runValues = { ...draft, ...form.launch };
  const commit: Commit = (path, value, writeOnly) => {
    if (writeOnly) flow.editStartForm(draft, (f) => ({ ...f, launch: setIn(f.launch, path, value) }));
    else flow.applyPatch(patchAt(path, value));
  };
  const raised = [...draft.proposals, ...(phase?.raised ?? [])];
  const asked = complete && draft.proposals.length === 0 ? null : (phase?.resolution ?? null);
  const backend = health === null || health.status === "live" ? null : BACKEND_REACHABILITY_INFO[health.status];
  const optimizer = roots.length > 0 ? roots.map((r) => r.label).join(" against ") : (pipeline?.optimizer ?? "");
  const step = (key: SetupStep, answer: string, body: ReactNode) => <Fold title={SETUP_STEP_TITLES[key]} glance={answer} open={gapped.has(key)}>{body}</Fold>;
  const price = start?.price;
  return (
    <RefusedProvider value={setRefusedField}>
      <div>
        <h1>{complete ? "Ready to start" : "Nearly there"}</h1>
        <p>{complete ? draft.recap : `${draft.held.n_samples.toLocaleString()} examples from ${draft.held.slug}. What is still open stands above the button.`}</p>
      </div>
      {phase?.degradedCause && (
        <div>
          <p className="said tone-warn">The setup came back incomplete: {phase.degradedCause}. Ask again, or finish it by hand below.</p>
          <Button disabled={flow.busy || flow.turnRefusal !== null} onClick={flow.rerunCheckin}>Ask again</Button>
          <Refused refusal={flow.turnRefusal} />
        </div>
      )}
      {(asked !== null || raised.length > 0) && (
        <section className="form">
          {asked?.assessment && <p>{asked.assessment}</p>}
          <Rows items={(complete && draft.proposals.length === 0 ? [] : raised).map((c, i) => ({ key: String(i), label: c.label, note: c.evidence, act: <Button onClick={() => flow.applyPatch(c.payload.patch)}>Use it</Button> }))} />
          {asked?.questions.map((q, i) => <Question key={i} question={q} onApply={flow.applyPatch} />)}
        </section>
      )}
      {draft.held.raw_task_description === null && <Task flow={flow} />}
      <div>
        {step("data", steps.data ? stepAnswer(steps.data, draft.held) : "", <div className="form">{steps.data && <SchemaFields schema={steps.data} values={draft.held} onCommit={commit} />}{start?.refusal?.code === "roots_hold_out_none" && <Refused refusal={start.refusal} />}<Preview held={draft.held} /></div>)}
        {step("pipeline", `${draft.mode ?? "custom"}, ${draft.active_steps.length} ${draft.active_steps.length === 1 ? "step" : "steps"}`, <PipelineSetup draft={draft} flow={flow} />)}
        {steps.scoring && step("scoring", stepAnswer(steps.scoring, draft), <div className="form"><SchemaFields schema={steps.scoring} values={draft} onCommit={commit} /></div>)}
        {step("optimizer", optimizer, <><OptimizerSetup_ onApply={flow.applyPatch} />{pipeline && <Fold title="Compare several runs" glance={roots.length > 0 ? `${roots.length} runs` : "one run"} open={roots.length > 0}><Roots value={form.compared} base={pipeline.optimizer} setup={pipeline.optimizer_setup} onChange={(compared) => flow.editStartForm(draft, (f) => ({ ...f, compared }))} /></Fold>}</>)}
        {steps.run && step("run", stepAnswer(steps.run, runValues), <div className="form"><SchemaFields schema={steps.run} values={runValues} onCommit={commit} /></div>)}
      </div>
      <div className="press-bar" ref={bar}>
        {gaps.map((g) => <p key={g.field}>{g.hint}</p>)}
        {refusedText !== null && <p className="said tone-warn">{refusedText}</p>}
        <Refused refusal={draft.launch_refusal} />
        {notice && <Said said={notice} full />}
        {backend && <p className={`said tone-${backend.tone}`}>{backend.label}</p>}
        {!blocked && start?.refusal && <Refused refusal={start.refusal} />}
        {start?.unsent.map((s) => <Said key={s.key} said={s} full />)}
        {start?.unpriced && <p className="said tone-warn"><b>The price is unknown.</b> {start.unpriced.message}</p>}
        {start?.costs && <p>{start.costs}</p>}
        {price && <p>{price.usd_text ?? "Unpriced"}{price.wall_clock_s === null ? "" : `, about ${fmtDuration(price.wall_clock_s)}`}</p>}
        <FailureLine failure={failure} />
        {/* `saving` never disables Start: that would eat the tap whose blur committed the field. */}
        <Button variant="primary" disabled={blocked || flow.busy || press === null} onClick={() => press !== null && flow.startFromReady(press)}>
          {flow.busy ? "Starting…" : flow.saving ? "Saving…" : roots.length > 1 ? `Start ${roots.length} runs` : "Start"}
        </Button>
      </div>
    </RefusedProvider>
  );
}

export function Start() {
  const flow = useIngest();
  const { status } = useAuth();
  const { phase } = flow;
  if (status === "unauthed") return <div className="start"><h1>Make a prompt better by measuring it</h1><SignInPrompt message="Bring a table of examples; you need an account to start." /></div>;
  return (
    <div className="start">
      {phase.stage === "idle" && (
        <>
          <div>
            <h1>Make a prompt better by measuring it</h1>
            <p>Give it examples with their right answers. It writes new prompts, tries each on your examples, and keeps what holds.</p>
          </div>
          <Drop flow={flow} />
          <FailureLine failure={flow.failure} />
          <Shelves flow={flow} />
        </>
      )}
      {phase.stage !== "idle" && phase.stage !== "ready" && <Told draftId={flow.draftId} />}
      {phase.stage === "uploading" && <Loading>Reading your table…</Loading>}
      {phase.stage === "reopening" && flow.readFailure === null && <Loading>Reading your setup…</Loading>}
      <FailureLine failure={flow.readFailure} lead="This setup could not be read." />
      {phase.stage === "checkin" && <Loading>Setting it up from your rows and your task. This can take a minute or two.</Loading>}
      {phase.stage === "collision" && (
        <div className="form">
          <h1>You already have “{phase.existingSlug}”</h1>
          <div className="acts">
            <Button variant="primary" onClick={flow.useExistingFromCollision}>Use the one that is here</Button>
            <Button onClick={flow.saveAsNew}>Keep both, this one as {phase.suggestedSlug}</Button>
            <Button variant="plain" onClick={flow.cancelCollision}>Cancel</Button>
          </div>
        </div>
      )}
      {(phase.stage === "queued" || phase.stage === "starting") && <Loading>{phase.stage === "queued" ? "It waits for a free slot on this machine and then starts by itself." : "Starting. The picture opens as soon as it runs."}</Loading>}
      {phase.stage === "awaiting-context" && <Task flow={flow} />}
      {phase.stage === "ready" ? (
        <>
          <Ready key={phase.draft.draft_id} flow={flow} draft={phase.draft} />
          <Fold title="What was said while setting it up"><Told draftId={flow.draftId} /></Fold>
        </>
      ) : (
        phase.stage !== "idle" && <FailureLine failure={flow.failure} />
      )}
    </div>
  );
}
