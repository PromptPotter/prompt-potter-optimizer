// What you gave. Before a start it is where the open questions are answered; after one it says what the run was given.

import type { ReactNode } from "react";
import { commands, postBuildAnswerTermsFromColumn, postUploadAnswerTerms } from "@/lib/api";
import { backendHealthRead, machineStatusRead, optimizerRosterRead } from "@/lib/api/reads";
import { BACKEND_REACHABILITY_INFO, CAP_AXIS_INFO, LAUNCH_REFUSAL_LABELS, SETUP_STEP_TITLES, type DraftCampaignWire, type SetupStep } from "@/lib/api/types";
import { childOf, knobText, parseParam, promptField, stepAnswer, tagLabel, type FieldSchema, type RootDraft } from "@/lib/derivations";
import { fmtDuration, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { isCapAxis } from "@/lib/run-limits";
import { useDash, useTree } from "@/lib/run";
import { parseField, patchAt, setIn, useSetup, useSetupMaybe } from "@/lib/setup";
import { openThread } from "@/lib/thread";
import { useOpen, type BoxDef } from "../box";
import { Act, Copy, Failure, Field, Fig, Figs, Fold, List, Quiet, Reading, Say } from "../ui";
import { knobGroups, mainKnobs, OptimizerKnob, KnobField, Pools, words } from "./knobs";

const Ask = () => <>{useSetupMaybe() ? "What should the prompt do?" : "What did I give?"}</>;

function Line() {
  const setup = useSetupMaybe();
  return setup ? <DraftLine /> : <RunLine />;
}
function DraftLine() {
  const { draft, thinking } = useSetup();
  if (draft === null) return <>…</>;
  const open = draft.readiness.gaps.length;
  return (
    <>
      {unitCount(draft.held.n_samples, "example")} in {draft.held.slug}.{" "}
      {thinking ? "Potter is reading them" : open === 0 ? "Ready to start" : `${unitCount(open, "question")} left`}
    </>
  );
}
function RunLine() {
  const { cycle, campaign } = useTree();
  if (cycle === null) return <>…</>;
  const models = campaign?.facts.runs_with?.vendors.flatMap((v) => v.models) ?? [];
  return (
    <>
      {tagLabel(cycle, "dataset")}
      {models.length > 0 ? `, answered by ${models.join(", ")}` : ""}
    </>
  );
}

const Body = () => (useSetupMaybe() ? <DraftBody /> : <RunBody />);

function RunBody() {
  const { read, campaign, cycle } = useTree();
  const { dash } = useDash();
  const open = useOpen();
  const runs = campaign?.facts.runs_with ?? null;
  return (
    <Reading read={read} what="what it was given">
      {() => (
        <>
          <p className="text">{cycle?.facts.task}</p>
          <Figs>
            <Fig name="Examples" value={tagLabel(cycle, "dataset")} />
            {runs ? <Fig name="Models" value={runs.vendors.flatMap((v) => v.models).join(", ") || "?"} /> : null}
            {runs ? <Fig name="Optimizer" value={runs.optimizer} note={runs.budget_rounds === null ? null : `up to ${unitCount(runs.budget_rounds, "round")}`} /> : null}
          </Figs>
          <div className="acts">
            <button type="button" className="act" onClick={() => open("rows")}>
              The examples
            </button>
            <button type="button" className="act" onClick={() => open("nodes")}>
              The steps and their prompts
            </button>
          </div>
          <Fold name="Every setting it runs with">
            {dash?.composite_formula ? <Fig name="Scored by" value={<code>{dash.composite_formula}</code>} /> : null}
            <Figs>{runs?.params.map((p) => <Fig key={`${p.key}`} name={words(p.key)} value={String(p.value)} />)}</Figs>
          </Fold>
        </>
      )}
    </Reading>
  );
}

const TASK = "task_description";

function DraftBody() {
  const { read, draft, served, edit, resolve, thinking, failure } = useSetup();
  if (draft === null || served === null) return <Reading read={read} what="your examples">{() => null}</Reading>;
  const { held, readiness } = draft;
  const { last_resolution, raised, degraded_cause } = served.resolution;
  const proposals = [...draft.proposals, ...raised];
  const gaps = readiness.gaps;
  const asked = last_resolution?.questions ?? [];
  // A question the assistant put, or a proposal, stands for the gap it would close.
  const open = gaps.filter((g) => !asked.some((q) => q.field === g.field) && !proposals.some((p) => p.payload.patch[g.field as keyof typeof p.payload.patch] != null));
  const first = held.sample_preview[0];
  return (
    <>
      <Failure failure={failure} />
      {first ? (
        <figure className="sample">
          {held.headers.map((h) => (
            <p key={h}>
              <b>{h}</b> {first[h]}
            </p>
          ))}
          <figcaption className="quiet">The first of {unitCount(held.n_samples, "example")}.</figcaption>
        </figure>
      ) : null}
      <div aria-live="polite">
        {thinking ? <p className="quiet wait">Potter reads your examples</p> : last_resolution?.assessment ? <p>{last_resolution.assessment}</p> : null}
        {degraded_cause && !thinking ? (
          <Say said={{ tone: "warn", label: degraded_cause }}>
            <Act label="Ask again" onPress={() => resolve(true)} off={served.turn_refusal?.message} />
          </Say>
        ) : null}
      </div>
      {proposals.map(({ label, evidence, payload: { patch } }) => {
        // A yes proposed for an open question may as well be a no.
        const asks = gaps.find((g) => patch[g.field as keyof typeof patch] === true)?.field;
        return (
          <Say key={`${label}${evidence}`} said={{ tone: "attention", label, sub: evidence }}>
            <Act label={asks ? "Yes" : "Use this"} onPress={() => void edit(patch)} />
            {asks ? <Act label="No" onPress={() => void edit({ [asks]: false })} /> : null}
          </Say>
        );
      })}
      {asked.map((q) => (
        <Question key={q.field} prompt={q.prompt} options={q.options} onAnswer={(a) => void edit(patchAt(q.path, a))} />
      ))}
      {open.map((g) =>
        g.field === "column.query" ? (
          <Question key={g.field} prompt="Which column does the prompt read?" options={held.headers.filter((h) => h !== held.column_ground_truth)} onAnswer={(a) => void edit({ column_query: a })} />
        ) : g.field === "column.ground_truth" ? (
          <Question key={g.field} prompt="Which column holds the right answer?" options={held.headers.filter((h) => h !== held.column_query)} onAnswer={(a) => void edit({ column_ground_truth: a })} />
        ) : g.field === TASK ? null : (
          <Say key={g.field} said={{ tone: "attention", label: g.hint }} />
        ),
      )}
      <Task gap={open.some((g) => g.field === TASK)} />
      {readiness.complete ? <Say said={{ tone: "success", label: last_resolution?.recap || draft.recap }} /> : null}
      <Cost />
      <Steps draft={draft} />
      <Discard />
    </>
  );
}

function Discard() {
  const { id } = useSetup();
  const cmd = useCommand<"discard-draft">("setup", id);
  return (
    <Act
      label="Throw this away"
      busy={cmd.pending !== null && "Throwing it away"}
      ask="What you brought and every answer you gave here are gone for good."
      onPress={() => void cmd.run("discard-draft", () => commands["discard-draft"]({ draft_id: id }), () => openThread(null))}
      failure={cmd.failure}
    />
  );
}

function Question({ prompt, options, onAnswer }: { prompt: string; options: readonly string[]; onAnswer: (answer: string) => void }) {
  if (options.length === 0) return <Field name={prompt} value="" rows={2} onCommit={onAnswer} />;
  return (
    <div className="question" role="group" aria-label={prompt}>
      <p>{prompt}</p>
      <div className="acts">
        {options.map((o) => (
          <button key={o} type="button" className="act" onClick={() => onAnswer(o)}>
            {o}
          </button>
        ))}
      </div>
    </div>
  );
}

function Task({ gap }: { gap: boolean }) {
  const { draft, served, edit, resolve, thinking } = useSetup();
  const said = draft?.held.raw_task_description ?? "";
  // Unsaid, it is typed on the line below; said, it is changed here.
  if (said === "" && gap)
    return (
      <div className="question" role="group" aria-label="What it should do">
        <p>What should it do with each example? Say it in the line below, or let Potter read them.</p>
        <Act label="Work it out from the examples" busy={thinking && "Reading them"} onPress={() => resolve(false)} off={served?.turn_refusal?.message} />
      </div>
    );
  return <Field name="What it should do with each example" value={said} rows={3} onCommit={(t) => void edit({ raw_task_description: t.trim() === "" ? null : t })} />;
}

// What a start may cost, and what stands in its way.
function Cost() {
  const { draft, previewed, press } = useSetup();
  const machine = shownData(useRead(machineStatusRead()));
  const connector = draft?.pipeline.connector ?? null;
  const health = shownData(useRead(connector === null ? null : backendHealthRead(connector)));
  const refusal = draft?.launch_refusal ?? null;
  const reason = refusal?.details.reason;
  return (
    <>
      {health && health.status !== "live" ? <Say said={{ tone: "warn", label: BACKEND_REACHABILITY_INFO[health.status].label, sub: health.detail }} /> : null}
      {machine?.notice ? <Say said={machine.notice} /> : null}
      {refusal ? (
        <Say said={{ tone: "warn", label: typeof reason === "string" && reason in LAUNCH_REFUSAL_LABELS ? LAUNCH_REFUSAL_LABELS[reason as keyof typeof LAUNCH_REFUSAL_LABELS] : refusal.message, sub: refusal.message }}>
          {refusal.next_acts.flatMap((a) =>
            a.reads.startsWith("http") ? (
              <a key={a.reads} className="act" href={a.reads}>
                {a.field || a.reads}
              </a>
            ) : (
              []
            ),
          )}
        </Say>
      ) : null}
      {previewed?.refusal ? <Say said={{ tone: "warn", label: previewed.refusal.message }} /> : null}
      {previewed?.unsent.map((s) => <Say key={s.key} said={s} />)}
      {previewed?.unpriced ? <Say said={{ tone: "attention", label: "Price unknown", sub: previewed.unpriced.message }} /> : null}
      {previewed?.price ? <p>{[previewed.price.usd_text, previewed.price.wall_clock_s === null ? "time unknown" : fmtDuration(previewed.price.wall_clock_s)].filter(Boolean).join(", ")}</p> : null}
      {press !== null && previewed?.costs ? <p>{previewed.costs}</p> : null}
    </>
  );
}

const STEPS: readonly SetupStep[] = ["run", "data", "pipeline", "scoring", "optimizer"];

function Steps({ draft }: { draft: DraftCampaignWire }) {
  const { form } = useSetup();
  const edit = useEdit();
  const schema = (draft.setup_schema as FieldSchema).properties ?? {};
  const values: Partial<Record<SetupStep, unknown>> = { data: draft.held, scoring: draft, run: { ...draft, ...form?.launch } };
  const setup = draft.pipeline.optimizer_setup;
  const now = (step: SetupStep): string => {
    if (step === "optimizer") return [draft.pipeline.optimizer, form && form.compared.roots.length > 0 ? `${form.compared.roots.length} compared` : ""].filter(Boolean).join(", ");
    if (step === "pipeline") return `${draft.mode ?? "your own"}, ${unitCount(draft.active_steps.length, "step")}`;
    const own = schema[step];
    return own ? stepAnswer(own, values[step]) : "";
  };
  return STEPS.map((step) => (
    <Fold
      key={step}
      name={
        <span>
          {SETUP_STEP_TITLES[step]} <small className="quiet">{now(step)}</small>
        </span>
      }
    >
      {step === "data" ? <Preview draft={draft} /> : null}
      {step === "pipeline" ? <Pipeline draft={draft} /> : null}
      {step === "optimizer" ? <Optimizer draft={draft} /> : null}
      {schema[step] ? <SchemaFields schema={schema[step]} values={values[step]} path={[]} /> : null}
      {step === "optimizer" ? <Pools pools={setup.pools} edit={edit} /> : null}
    </Fold>
  ));
}

function useEdit() {
  const { edit } = useSetup();
  return (patch: Parameters<typeof edit>[0]) => void edit(patch);
}

function SchemaFields({ schema, values, path, writeOnly = false }: { schema: FieldSchema; values: unknown; path: readonly string[]; writeOnly?: boolean }): ReactNode {
  const { edit, editForm } = useSetup();
  return Object.entries(schema.properties ?? {}).map(([key, field]) => {
    const at = [...path, key];
    const own = childOf(values, key);
    const rides = writeOnly || field.writeOnly === true;
    if (field.type === "object") {
      const inner = <SchemaFields key={key} schema={field} values={own} path={at} writeOnly={rides} />;
      return field.title ? (
        <div key={key}>
          <h4>{field.title}</h4>
          {field.description ? <Quiet>{field.description}</Quiet> : null}
          {inner}
        </div>
      ) : (
        inner
      );
    }
    const cap = isCapAxis(key) ? CAP_AXIS_INFO[key] : null;
    const scale = cap?.scale ?? 1;
    const required = schema.required?.includes(key) ?? false;
    const commit = (text: string) => {
      const value = parseField(field, text, required, scale);
      if (rides) editForm((form) => ({ ...form, launch: setIn(form.launch, at, value) }));
      else void edit(patchAt(at, value));
    };
    const numeric = field.type === "integer" || field.type === "number";
    return (
      <Field
        key={key}
        name={`${field.title ?? words(key)}${cap ? ` (${cap.unit})` : ""}`}
        hint={field.description}
        kind={field.enum ? "choice" : numeric ? "number" : "text"}
        choices={field.enum?.map((value) => ({ value, label: value === "true" ? "Yes" : value === "false" ? "No" : value }))}
        value={own === undefined || own === null ? "" : typeof own === "number" ? String(own / scale) : String(own)}
        check={(t) => parseField(field, t, required, scale) !== undefined}
        onCommit={commit}
      />
    );
  });
}

function Preview({ draft }: { draft: DraftCampaignWire }) {
  const { headers, sample_preview } = draft.held;
  return (
    <List
      name="The first examples"
      head={3}
      rows={sample_preview.map((row, i) => ({
        key: String(i),
        lead: i + 1,
        line: row[draft.held.column_query ?? headers[0] ?? ""],
        sub: headers
          .filter((h) => h !== (draft.held.column_query ?? headers[0]))
          .map((h) => `${h}: ${row[h] ?? ""}`)
          .join(", "),
      }))}
    />
  );
}

function Pipeline({ draft }: { draft: DraftCampaignWire }) {
  const { edit, file, id } = useSetup();
  const open = useOpen();
  const { headers, column_ground_truth, origin_prompts } = draft.held;
  return (
    <>
      {draft.modes.length > 1 ? (
        <Field name="Which pipeline" kind="choice" value={draft.mode ?? ""} choices={draft.modes.filter((m) => m.pickable).map((m) => ({ value: m.name, label: `${m.name}, ${unitCount(m.steps.length, "step")}` }))} onCommit={(mode) => void edit({ mode })} />
      ) : null}
      <List
        name="The steps"
        rows={draft.active_steps.map((s) => ({
          key: s,
          line: words(s),
          sub: Object.keys(origin_prompts[s] ?? {}).map((f) => promptField(f).label).join(", ") || "no prompt written yet",
          onPress: () => open("node", `target.${s}`),
        }))}
      />
      {draft.dependencies.map((d) => (
        <div key={`${d.kind}${d.node}`}>
          <h4>{d.title}</h4>
          <Quiet>{d.fulfilled ? `${draft.answer_terms_size} on file. ${d.hint}` : d.hint}</Quiet>
          <Field name="Take them from a column" kind="choice" value="" choices={headers.map((h) => ({ value: h, label: h === column_ground_truth ? `${h}, the answers` : h }))} onCommit={(column) => void file(() => postBuildAnswerTermsFromColumn(id, column))} />
          <label className="act">
            Bring a file
            <input
              type="file"
              className="sr"
              accept=".txt,.csv,.tsv,.json,.jsonl,.ndjson,.xlsx"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) void file(() => postUploadAnswerTerms(id, f));
                e.target.value = "";
              }}
            />
          </label>
        </div>
      ))}
      <Copy label="Copy this start as data" text={JSON.stringify({ active_steps: draft.active_steps, resolved_params: draft.pipeline.params, prompts: origin_prompts }, null, 2)} />
    </>
  );
}

function Optimizer({ draft }: { draft: DraftCampaignWire }) {
  const { edit, form, editForm } = useSetup();
  const roster = useRead(optimizerRosterRead());
  const setup = draft.pipeline.optimizer_setup;
  const base = draft.pipeline.optimizer;
  const roots = form?.compared.roots ?? [];
  const lead = mainKnobs(setup);
  const isLead = (node: string, key: string) => lead.some((m) => m.node === node && m.knob.key === key);
  const send = (patch: Parameters<typeof edit>[0]) => void edit(patch);
  const setRoots = (next: RootDraft[]) => editForm((f) => ({ ...f, compared: { ...f.compared, roots: next } }));
  return (
    <Reading read={roster} what="the optimizers">
      {({ optimizers }) => {
        const entry = optimizers.find((o) => o.name === base);
        const choices = optimizers.map((o) => ({ value: o.name, label: o.paper ? `${o.name}, after ${o.paper}` : o.name }));
        return (
          <>
            <Field name="Which optimizer searches" kind="choice" value={base} choices={choices} hint={entry ? `Version ${entry.version}${entry.origin === null ? "" : `, installed from ${entry.origin}`}. Each starts at its own settings.` : null} onCommit={(optimizer) => void edit({ config: { optimization: { optimizer } } })} />
            <p>
              Each round it tries {unitCount(setup.arms_per_round, "new prompt")}: {setup.proposers.map((p) => p.makes).join(", ")}.
            </p>
            {lead.map(({ node, knob }) => (
              <OptimizerKnob key={`${node}.${knob.key}`} node={node} knob={knob} edit={send} />
            ))}
            <Fold name="Its other settings">
              {knobGroups(setup)
                .map((g) => ({ ...g, knobs: g.knobs.filter((k) => !isLead(g.node, k.key)) }))
                .filter((g) => g.knobs.length > 0)
                .map((g) => (
                  <Fold key={g.node} name={words(g.node)}>
                    {g.knobs.map((knob) => (
                      <OptimizerKnob key={knob.key} node={g.node} knob={knob} edit={send} />
                    ))}
                  </Fold>
                ))}
            </Fold>
            <Prompts draft={draft} />
            <Fold name="Compare several optimizers from this start" open={roots.length > 0}>
              {roots.length > 0 ? <Field name="Name of the comparison" value={form?.compared.into ?? ""} onCommit={(into) => editForm((f) => ({ ...f, compared: { ...f.compared, into } }))} /> : <Quiet>Each runs from this start with the same limits, so what they find can be compared.</Quiet>}
              {roots.map((root, i) => (
                <Root key={i} root={root} base={base} choices={choices} draft={draft} onChange={(next) => setRoots(next === null ? roots.filter((_, j) => j !== i) : roots.map((r, j) => (j === i ? next : r)))} />
              ))}
              <Act label="Add one" onPress={() => setRoots([...roots, { label: nextLabel(base, roots), optimizer: base, nodes: {} }])} />
            </Fold>
          </>
        );
      }}
    </Reading>
  );
}

function Prompts({ draft }: { draft: DraftCampaignWire }) {
  const open = useOpen();
  const prompts = Object.entries(draft.pipeline.optimizer_setup.prompts);
  return (
    <List
      name="The optimizer's own prompts"
      rows={prompts.map(([node, p]) => ({ key: node, line: `The prompt of ${words(node)}`, sub: p.edited.length > 0 ? `you changed ${p.edited.map((f) => promptField(f).label.toLowerCase()).join(", ")}` : `version ${p.version}`, onPress: () => open("node", `optimizer.${node}`) }))}
    />
  );
}

export function nextLabel(base: string, roots: readonly RootDraft[]): string {
  const taken = new Set(roots.map((r) => r.label));
  let label = base;
  for (let n = 2; taken.has(label); n += 1) label = `${base}_${n}`;
  return label;
}

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

// One of the compared starts: another optimizer, or this one with some of its settings moved. A setting put back to
// the setup's own leaves the start.
function Root({ root, base, choices, draft, onChange }: { root: RootDraft; base: string; choices: { value: string; label: string }[]; draft: DraftCampaignWire; onChange: (next: RootDraft | null) => void }) {
  const groups = knobGroups(draft.pipeline.optimizer_setup);
  const moved = Object.entries(root.nodes).flatMap(([node, { config }]) => Object.keys(config).map((k) => `${words(node)}: ${words(k)}`));
  const move = (node: string, key: string, value: unknown, setups: unknown) => {
    const config = Object.fromEntries(Object.entries({ ...root.nodes[node]?.config, [key]: value }).filter(([k, v]) => k !== key || !same(v, setups)));
    const rest = Object.entries(root.nodes).filter(([n]) => n !== node);
    onChange({ ...root, nodes: Object.fromEntries(Object.keys(config).length > 0 ? [...rest, [node, { config }]] : rest) });
  };
  return (
    <div className="root" role="group" aria-label={root.label}>
      <Field name="Name" value={root.label} check={(t) => /^[A-Za-z0-9_-]+$/.test(t)} onCommit={(label) => onChange({ ...root, label })} />
      <Field name="Optimizer" kind="choice" value={root.optimizer} choices={choices} onCommit={(optimizer) => onChange({ ...root, optimizer, nodes: {} })} />
      {moved.length > 0 ? <Quiet>Changed: {moved.join(", ")}</Quiet> : null}
      {root.optimizer === base ? (
        <Fold name="Change its settings">
          {groups.flatMap((g) =>
            g.knobs.map((knob) => {
              const own = root.nodes[g.node]?.config;
              const value = own !== undefined && knob.key in own ? own[knob.key] : knob.value;
              return <RootKnob key={`${g.node}.${knob.key}`} node={g.node} knob={{ ...knob, declared: knob.value, value, source: "unset" }} onValue={(v) => move(g.node, knob.key, v, knob.value)} />;
            }),
          )}
        </Fold>
      ) : null}
      <Act label="Leave it out" onPress={() => onChange(null)} />
    </div>
  );
}

function RootKnob({ node, knob, onValue }: { node: string; knob: Parameters<typeof KnobField>[0]["row"]; onValue: (value: unknown) => void }) {
  return <KnobField row={knob} name={`${words(node)}: ${words(knob.key)}`} text={knobText(knob.value)} onText={(t) => onValue(parseParam(knob, t))} />;
}

export const setup: BoxDef = { Ask, Line, Body };
