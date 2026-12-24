import { useMemo, useState, type ReactNode } from "react";
import { Button, Choice, Facts, Failure, Field, Fold, Line, Lines, Reading, Said, Section, Select, Sheet, useOpen } from "@/components/ui";
import { optimizerRosterRead } from "@/lib/api";
import { postBuildAnswerTermsFromColumn, postUploadAnswerTerms } from "@/lib/api/ingest";
import {
  CAP_AXIS_INFO,
  LAUNCH_REFUSAL_LABELS,
  PROMPT_FIELD_INFO,
  type CheckinQuestion,
  type DraftCampaignWire,
  type LaunchRefusalReason,
  type NodeConfigParam,
  type Refusal,
} from "@/lib/api/types";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { refusalText } from "@/lib/refusal";
import { count, secs, words } from "@/lib/format";
import { EDITABLE, intentsWith, shapeOf } from "@/lib/knob";
import { leafSaid, leafText, leavesOf, parseLeaf, patchAt, readAt, rootLabel, seeded, setIn, type FieldSchema, type Leaf, type RootDraft } from "@/lib/setup";
import { useDraft, type DraftInHand, type StartAsk } from "@/lib/state/draft";
import { Columns, useCols } from "./Columns";
import { AnswerShape, Knobs, Path, Tries, Words, poolTurned } from "./Nodes";
import { HomeSheet } from "./Runs";

interface Form {
  launch: Record<string, unknown>;
  into: string;
  roots: RootDraft[];
}
interface Hand extends DraftInHand {
  draft: DraftCampaignWire;
  form: Form;
  setForm: (f: Form) => void;
}

const askOf = ({ launch, into, roots }: Form): StartAsk =>
  ({
    ...launch,
    ...(roots.length > 0 && {
      into,
      roots: roots.map((r) => ({
        label: r.label,
        patch: { config_overrides: { optimizer: r.optimizer, ...(Object.keys(r.nodes).length > 0 && { nodes: r.nodes }) } },
      })),
    }),
  }) as StartAsk;

// The rule every set-up starts with: the answer is the right one, or it is not.
const SAME = "clamp(label_match(predicted, ground_truth))";

const step = (draft: DraftCampaignWire, name: string): FieldSchema => (draft.setup_schema as FieldSchema).properties?.[name] ?? {};

/** A step's own fields, as the server describes them. */
function StepFields({ hand, name, skip = [] }: { hand: Hand; name: string; skip?: readonly string[] }) {
  const { draft, form, setForm, edit } = hand;
  const leaves = leavesOf(step(draft, name)).filter((l) => !skip.includes(l.path.join(".")));
  const held = (l: Leaf) => readAt(l.once ? form.launch : name === "data" ? draft.held : draft, l.path);
  const send = (l: Leaf, v: unknown) => (l.once ? setForm({ ...form, launch: setIn(form.launch, l.path, v) }) : void edit(patchAt(l.path, v)));
  const note = leaves.find((l) => l.once)?.group.description;
  return (
    <div className="stack">
      {leaves.map((l) => {
        const label = l.field.title ?? words(l.path.at(-1) ?? "");
        const now = held(l);
        const text = leafText(l, now);
        if (l.field.enum) {
          const yes = l.field.enum.join() === "true,false";
          return (
            <Select
              key={l.path.join(".")}
              label={label}
              hint={l.field.description === "unset" ? null : l.field.description}
              value={text}
              options={[...(text === "" ? [{ value: "", label: "not set" }] : []), ...l.field.enum.map((v) => ({ value: v, label: yes ? (v === "true" ? "yes" : "no") : v }))]}
              onPick={(v) => v !== "" && send(l, yes ? v === "true" : v)}
            />
          );
        }
        return (
          <Field
            key={l.path.join(".")}
            label={l.axis === null ? label : `${label}, in ${CAP_AXIS_INFO[l.axis].unit}`}
            hint={l.field.description}
            type={l.field.type === "number" || l.field.type === "integer" ? "number" : "text"}
            value={text}
            check={(t) => (parseLeaf(l, t) === undefined ? "It cannot hold that." : null)}
            onCommit={(t) => send(l, parseLeaf(l, t))}
          />
        );
      })}
      {note && <p className="quiet">{note}</p>}
    </div>
  );
}

function Question({ q, hand }: { q: CheckinQuestion; hand: Hand }) {
  const pick = (v: string) => void hand.edit(patchAt(q.path, v));
  return (
    <div className="ask">
      <p>{q.prompt}</p>
      {q.path.length > 0 &&
        (q.options.length > 0 ? (
          <Choice label={q.prompt} options={q.options.map((o) => ({ value: o, label: o }))} value={null} onPick={pick} disabled={hand.resolving} />
        ) : (
          <Field label="Your answer" value="" clears onCommit={pick} />
        ))}
    </div>
  );
}

const PART_OF: Record<string, string> = { data: "Your examples", scoring: "What counts as right", pipeline: "Your prompt", optimizer: "The search", run: "Limits" };

/** The columns: which one goes in, which one is the right answer, asked over the examples themselves. */
function ColumnsAsk({ hand: { draft, edit } }: { hand: Hand }) {
  const { headers, column_query: q, column_ground_truth: a, sample_preview } = draft.held;
  const row = sample_preview[0];
  if (headers.length === 0) return null;
  const ask = (label: string, now: string | null, put: (h: string) => void) => (
    <div className="ask">
      <p>{label}</p>
      <Choice label={label} options={headers.map((h) => ({ value: h, label: h }))} value={now} onPick={put} />
    </div>
  );
  return (
    <>
      {ask("Which column goes in?", q, (h) => void edit({ column_query: h }))}
      {ask("Which column is the right answer?", a, (h) => void edit({ column_ground_truth: h }))}
      {row && <Facts rows={headers.map((h) => [h, row[h]] as const)} />}
    </>
  );
}

/** Everything that still needs the reader, first; nothing where nothing does. */
function Needs({ hand }: { hand: Hand }) {
  const { draft, served, edit, resolve, resolving } = hand;
  const resolution = served?.resolution;
  const gaps = draft.readiness.gaps;
  const columns = gaps.some((g) => g.field.startsWith("column."));
  const others = gaps.filter((g) => !g.field.startsWith("column.") && g.field !== "raw_task_description");
  const raised = [...draft.proposals, ...(resolution?.raised ?? [])];
  const questions = resolution?.last_resolution?.questions ?? [];
  const degraded = resolution?.degraded_cause ?? null;
  if (resolving)
    return (
      <p className="waiting" role="status" aria-busy="true">
        Reading your examples against what you asked for…
      </p>
    );
  if (!columns && others.length === 0 && raised.length === 0 && questions.length === 0 && degraded === null) return null;
  return (
    <Section title="Needs you">
      <div className="stack">
        {columns && <ColumnsAsk hand={hand} />}
        {questions.filter((q) => !columns || !q.path.some((p) => p.startsWith("column_"))).map((q, i) => (
          <Question key={i} q={q} hand={hand} />
        ))}
        {raised.map((r, i) => (
          <Said key={i} tone="attention" label={r.label} detail={r.evidence}>
            <Button onClick={() => void edit(r.payload.patch)}>Do that</Button>
          </Said>
        ))}
        {others.map((g) => (
          <Said key={g.field} tone="attention" label={g.hint} sub={g.step && PART_OF[g.step] ? `Under “${PART_OF[g.step]}”.` : null} />
        ))}
        {degraded !== null && (
          <Said tone="warn" label={degraded}>
            <Button onClick={() => void resolve(true)}>Try again</Button>
          </Said>
        )}
      </div>
    </Section>
  );
}

/** The two things only the reader knows: what the prompt is for, and how it reads today. */
function Task({ hand }: { hand: Hand }) {
  const { draft, served, edit } = hand;
  const task = draft.held.raw_task_description;
  const prompted = Object.entries(draft.pipeline.node_config_schema).filter(([, ps]) => ps.some((p) => p.key === "instruction" && p.kind === "prompt"));
  const only = prompted.length === 1 ? prompted[0]![0] : null;
  const info = PROMPT_FIELD_INFO.instruction;
  const recap = served?.resolution.last_resolution?.recap;
  return (
    <div className="stack">
      <Field
        label="What should the prompt do?"
        rows={2}
        value={task ?? ""}
        placeholder="Sort each customer mail into the team that should answer it."
        hint={task === null ? "In your words. The search reads it before it changes anything." : null}
        onCommit={(t) => void edit({ raw_task_description: t.trim() })}
      />
      {task === null && <Button onClick={() => void edit({ raw_task_description: "" })}>Work it out from the examples</Button>}
      {only !== null && (
        <Field
          label="The prompt you use now"
          rows={3}
          value={draft.held.origin_prompts[only]?.instruction ?? ""}
          hint={info?.rows != null && !draft.held.origin_prompts[only]?.instruction ? "Leave it empty to start from none." : null}
          onCommit={(t) => void edit({ origin_prompts: { [only]: { instruction: t } } })}
        />
      )}
      {served?.turn_refusal && <Refused refusal={served.turn_refusal} />}
      {task !== null && recap && <p className="quiet">{recap}</p>}
    </div>
  );
}

/** A Start the account cannot pay or is not allowed, with the place that changes it. */
function Refused({ refusal }: { refusal: Refusal }) {
  const open = useOpen();
  const reason = refusal.details.reason;
  const known = typeof reason === "string" && reason in LAUNCH_REFUSAL_LABELS ? LAUNCH_REFUSAL_LABELS[reason as LaunchRefusalReason] : null;
  return (
    <Said tone="warn" label={known ?? refusalText(refusal)} detail={known ? refusalText(refusal) : null}>
      {(known !== null || refusal.code === "no_api_key") && (
        <a className="btn" {...open("account", "keys")}>
          Add a key
        </a>
      )}
    </Said>
  );
}

function Terms({ hand: { draft, put } }: { hand: Hand }) {
  const [column, setColumn] = useState(draft.held.column_ground_truth ?? draft.held.headers[0] ?? "");
  return draft.dependencies.map((d) => (
    <Section key={`${d.kind}${d.node}`} title={d.title} aside={d.fulfilled ? count(draft.answer_terms_size, "answer") : "none yet"}>
      <p className="quiet">{d.hint}</p>
      <div className="stack">
        {draft.held.headers.length > 0 && (
          <>
            <Select label="Take them from a column" value={column} options={draft.held.headers.map((h) => ({ value: h, label: h }))} onPick={setColumn} />
            <Button onClick={() => void put(() => postBuildAnswerTermsFromColumn(draft.draft_id, column))}>Take them</Button>
          </>
        )}
        <label className="btn">
          <input
            type="file"
            className="vh"
            accept=".txt,.csv,.tsv,.json,.jsonl,.ndjson,.xlsx"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void put(() => postUploadAnswerTerms(draft.draft_id, f));
              e.target.value = "";
            }}
          />
          Choose a file of them
        </label>
      </div>
    </Section>
  ));
}

function NodePart({ hand: { draft, edit }, node }: { hand: Hand; node: string }) {
  const p = draft.pipeline;
  const params = p.node_config_schema[node] ?? [];
  const shape = shapeOf(p.params, node);
  const prompt = params.some((x) => x.kind === "prompt");
  const intent = (next: Parameters<typeof intentsWith>[2]) =>
    void edit((d) => ({ node_narrowing: { [node]: intentsWith(d.pipeline.node_config_schema[node] ?? [], [], next) } }));
  return (
    <div className="stack">
      {prompt && (
        <Words
          fields={draft.held.origin_prompts[node] ?? {}}
          params={params}
          onField={(f, t) => void edit({ origin_prompts: { [node]: { [f]: t } } })}
          onIntent={intent}
        />
      )}
      <Knobs
        params={params}
        menu={p.model_capabilities}
        onValue={(key, v) => void edit({ config: { pipeline_overlay: { [node]: { [key]: v } } } } as never)}
        onIntent={intent}
      />
      {shape && (
        <Fold title="The shape of its answer">
          <AnswerShape
            schema={shape.schema}
            answers={shape.answers}
            types={EDITABLE(p.node_output_schema[node])}
            onChange={(schema, answers) => void edit({ node_output: { node, output_schema: schema, answer_fields: answers ?? shape.answers } })}
          />
        </Fold>
      )}
    </div>
  );
}

function PromptPart({ hand }: { hand: Hand }) {
  const { draft, edit } = hand;
  const view = draft.pipeline.view;
  const nodes = view?.nodes.filter((n) => n.kind !== "io") ?? [];
  const [at, setAt] = useState<string | null>(null);
  const node = nodes.length === 1 ? nodes[0]!.id : at;
  return (
    <div className="stack">
      {draft.modes.length > 1 && (
        <Select
          label="Which steps run"
          value={draft.mode ?? ""}
          options={draft.modes.map((m) => ({ value: m.name, label: `${m.name}, ${count(m.steps.length, "step")}`, disabled: !m.pickable }))}
          onPick={(mode) => void edit({ mode })}
        />
      )}
      {view && nodes.length > 1 && <Path view={view} active={null} ends={["An example goes in", "Its answer comes out"]} onPress={(n) => setAt(n === at ? null : n)} />}
      {node !== null && (
        <>
          {nodes.length > 1 && <h4>{words(node)}</h4>}
          <NodePart key={node} hand={hand} node={node} />
        </>
      )}
      <Terms hand={hand} />
    </div>
  );
}

function SearchPart({ hand: { draft, edit } }: { hand: Hand }) {
  const setup = draft.pipeline.optimizer_setup;
  const roster = readyData(useRead(optimizerRosterRead()));
  const entry = roster?.optimizers.find((o) => o.name === draft.pipeline.optimizer);
  const put = (node: string, key: string, v: unknown) => void edit({ config: { optimization: { nodes: { [node]: { config: { [key]: v } } } } } } as never);
  const main = setup.main.flatMap(([node, key]) => {
    const param = setup.node_config_schema[node]?.find((p) => p.key === key);
    return param ? [{ node, param }] : [];
  });
  const byNode = Map.groupBy(main, (m) => m.node);
  return (
    <div className="stack">
      <p className="quiet">The optimizer is what rewrites your prompt. Each is run and paid the same way, so their results compare.</p>
      {roster && (
        <Choice
          label="Optimizer"
          options={roster.optimizers.map((o) => ({ value: o.name, label: o.name }))}
          value={draft.pipeline.optimizer}
          onPick={(name) => name !== draft.pipeline.optimizer && void edit({ config: { optimization: { optimizer: name } } } as never)}
        />
      )}
      {entry && <p className="quiet">{entry.paper ? `As its paper sets it: ${entry.paper}.` : `${entry.name} ${entry.version}, ${entry.origin ?? "our own"}.`}</p>}
      {[...byNode].map(([node, rows]) => (
        <Knobs key={node} params={rows.map((r) => r.param)} onValue={(k, v) => put(node, k, v)} onReset={(k) => put(node, k, null)} />
      ))}
      <Tries
        setup={setup}
        onTurn={(pool, list, item) => void edit((d) => ({ config: { optimization: { nodes: poolTurned(d.pipeline.optimizer_setup, pool, list, item) } } }) as never)}
      />
      {setup.view && (
        <Fold title="Every step of it, and every setting">
          {setup.view.nodes
            .filter((n) => n.kind !== "io")
            .map((n) => (
              <Fold key={n.id} title={<span className="knob"><span>{words(n.id)}<span className="line-sub">{setup.does[n.id]}</span></span></span>}>
                <Knobs
                  params={setup.node_config_schema[n.id] ?? []}
                  menu={setup.model_capabilities}
                  onValue={(k, v) => put(n.id, k, v)}
                  onReset={(k) => put(n.id, k, null)}
                />
              </Fold>
            ))}
        </Fold>
      )}
    </div>
  );
}

function RootsPart({ hand: { draft, form, setForm } }: { hand: Hand }) {
  const roster = readyData(useRead(optimizerRosterRead()));
  const setup = draft.pipeline.optimizer_setup;
  const names = roster?.optimizers.map((o) => ({ value: o.name, label: o.name })) ?? [];
  const put = (i: number, r: RootDraft | null) => setForm({ ...form, roots: form.roots.flatMap((x, at) => (at !== i ? [x] : r ? [r] : [])) });
  const add = () => setForm({ ...form, roots: [...form.roots, { label: rootLabel(form.roots, draft.pipeline.optimizer), optimizer: draft.pipeline.optimizer, nodes: {} }] });
  return (
    <div className="stack">
      <p className="quiet">Run several optimizers, or one with several settings, on the same examples: all in one list, side by side.</p>
      {form.roots.map((r, i) => (
        <Fold key={i} open title={<strong>{r.label}</strong>}>
          <Field
            label="Name"
            value={r.label}
            check={(t) => (!/^[A-Za-z0-9_-]+$/.test(t) || form.roots.some((x, at) => at !== i && x.label === t) ? "Letters, digits, - and _, and not taken." : null)}
            onCommit={(label) => put(i, { ...r, label })}
          />
          <Select label="Optimizer" value={r.optimizer} options={names} onPick={(optimizer) => put(i, { ...r, optimizer, nodes: {} })} />
          {r.optimizer === draft.pipeline.optimizer ? (
            setup.main.map(([node, key]) => {
              const param = setup.node_config_schema[node]?.find((p: NodeConfigParam) => p.key === key);
              return (
                param && (
                  <Knobs
                    key={`${node}.${key}`}
                    params={[param]}
                    held={r.nodes[node]?.config}
                    onValue={(k, v) => put(i, { ...r, nodes: { ...r.nodes, [node]: { config: { ...r.nodes[node]?.config, [k]: v } } } })}
                  />
                )
              );
            })
          ) : (
            <p className="quiet">It runs with its own settings.</p>
          )}
          <Button onClick={() => put(i, null)}>Take it out</Button>
        </Fold>
      ))}
      {form.roots.length > 0 && (
        <Field
          label="Their list's name"
          value={form.into}
          check={(t) => (/^[A-Za-z0-9_-]+$/.test(t) ? null : "Letters, digits, - and _.")}
          onCommit={(into) => setForm({ ...form, into })}
        />
      )}
      <Button onClick={add}>Add one to compare</Button>
    </div>
  );
}

function ExamplesPart({ hand }: { hand: Hand }) {
  const { held } = hand.draft;
  const [q, a] = [held.column_query, held.column_ground_truth];
  return (
    <div className="stack">
      <StepFields hand={hand} name="data" />
      <Lines label="The first of them">
        {held.sample_preview.slice(0, 6).map((row, i) => (
          <Line
            key={i}
            title={<span className="clip">{q !== null ? row[q] : held.headers.map((h) => row[h]).join(" · ")}</span>}
            value={a !== null ? row[a] : null}
          />
        ))}
      </Lines>
      {hand.served?.resolution.last_resolution && (
        <Button disabled={hand.resolving} onClick={() => void hand.resolve(true)}>
          Have them read again
        </Button>
      )}
    </div>
  );
}

/** Every part of the set-up as a line that says its answer, and opens to change it. */
function Parts({ hand, wide = false }: { hand: Hand; wide?: boolean }) {
  const { draft, form } = hand;
  const p = draft.pipeline;
  const model = Object.values(p.node_config_schema).flatMap((ps) => ps.filter((k) => k.kind === "model").map((k) => String(k.value).split("/").at(-1)));
  const asked = new Set(draft.readiness.gaps.map((g) => g.step));
  const limits = leavesOf(step(draft, "run")).flatMap((l) => leafSaid(l, readAt(l.once ? form.launch : draft, l.path)) ?? []);
  const fitness = readAt(draft, ["config", "evaluator", "fitness"]);
  const part = (id: string, title: string, answer: ReactNode, body: ReactNode) => (
    <Fold
      key={id}
      open={id === "data" ? wide : asked.has(id as never)}
      title={
        <span className="knob">
          <span>{title}</span>
          <strong>{answer}</strong>
        </span>
      }
    >
      {body}
    </Fold>
  );
  return (
    <div className="knobs parts">
      {part("data", PART_OF.data!, draft.held.n_samples.toLocaleString(), <ExamplesPart hand={hand} />)}
      {part("pipeline", PART_OF.pipeline!, [...new Set(model)].join(", "), <PromptPart hand={hand} />)}
      {part("scoring", PART_OF.scoring!, fitness === SAME ? "the same answer" : "your own rule", <StepFields hand={hand} name="scoring" />)}
      {part("optimizer", PART_OF.optimizer!, p.optimizer, <SearchPart hand={hand} />)}
      {part("run", PART_OF.run!, limits.join(", ") || "yours by default", <StepFields hand={hand} name="run" />)}
      {part("roots", "Compare optimizers", form.roots.length > 0 ? `${form.roots.length}` : "no", <RootsPart hand={hand} />)}
    </div>
  );
}

/** What it may cost and how long it takes, then the one press that spends it. */
function Foot({ hand }: { hand: Hand }) {
  const { draft, preview, previewing, starting, saving, said, failure, launch } = hand;
  const price = preview?.price;
  const refusal = preview?.refusal ?? draft.launch_refusal;
  const ready = draft.readiness.complete;
  return (
    <>
      <Failure failure={failure} />
      {preview?.unsent.map(({ key, ...u }) => <Said key={key} {...u} />)}
      {refusal && <Refused refusal={refusal} />}
      {preview?.unpriced && <p className="quiet">{refusalText(preview.unpriced)}</p>}
      {starting ? (
        <p role="status">{said ?? "Starting…"}</p>
      ) : (
        <p className="price">
          {price?.usd_text ? (
            <>
              <strong>About {price.usd_text}</strong>
              {price.wall_clock_s !== null && `, ${secs(price.wall_clock_s)}`}
            </>
          ) : ready ? (
            previewing.status === "loading" ? "Working out the price…" : null
          ) : (
            count(draft.readiness.gaps.length, "question") + " left"
          )}
          {preview?.costs && <span className="quiet"> {preview.costs}</span>}
        </p>
      )}
      <Button main disabled={!ready || refusal !== null || starting} onClick={() => void launch()}>
        {starting ? "Starting…" : saving ? "Saving, then start" : "Start"}
      </Button>
    </>
  );
}

function Loaded({ hand, wide }: { hand: Hand; wide: boolean }) {
  return (
    <Sheet
      title={hand.draft.held.slug}
      aside={`${count(hand.draft.held.n_samples, "example")}`}
      back={
        <a className="icon" href="#/" aria-label="All runs">
          ←
        </a>
      }
      foot={<Foot hand={hand} />}
    >
      <Task hand={hand} />
      <Needs hand={hand} />
      {!wide && <Parts hand={hand} />}
    </Sheet>
  );
}

export function DraftPage({ id }: { id: string }) {
  const wide = useCols() > 1;
  const [form, setForm] = useState<Form | null>(null);
  const ask = useMemo(() => askOf(form ?? { launch: {}, into: "", roots: [] }), [form]);
  const inHand = useDraft(id, ask);
  const draft = inHand.served?.draft;
  // Seeded once, from the first answer: what is typed after it is the reader's.
  if (draft && form === null) setForm({ launch: seeded(draft.setup_schema as FieldSchema), into: draft.held.slug.replace(/[^A-Za-z0-9_-]/g, "-"), roots: [] });
  const hand = draft && form ? { ...inHand, draft, form, setForm } : null;
  if (hand === null)
    return (
      <Columns
        page={
          <Sheet
            title="A new search"
            back={
              <a className="icon" href="#/" aria-label="All runs">
                ←
              </a>
            }
          >
            <Reading read={inHand.read} what="your set-up">
              {() => null}
            </Reading>
          </Sheet>
        }
        beside={null}
        sheet={(at) => <HomeSheet at={at} />}
      />
    );
  return (
    <Columns
      page={<Loaded hand={hand} wide={wide} />}
      beside={
        <Sheet title="What it runs with">
          <Parts hand={hand} wide />
        </Sheet>
      }
      sheet={(at) => <HomeSheet at={at} />}
    />
  );
}
