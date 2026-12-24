import { Button, Choice, Copy, Facts, Fold, Line, Lines, Plain, Reading, Said, Section, Sheet, useDepth, Text, useOpen, Data } from "@/components/ui";
import { backendHealthRead, campaignPipelineRead, configMapRead, nestedPipelinesRead, optimizerRosterRead, roundAuditRead } from "@/lib/api";
import {
  BACKEND_REACHABILITY_INFO,
  NODE_KIND_INFO,
  PROMPT_FIELD_INFO,
  type CampaignPipelineResponse,
  type NodeBlock,
} from "@/lib/api/types";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { turn } from "@/lib/nav";
import { clock, count, secs, value, versionName, words } from "@/lib/format";
import { shapeOf } from "@/lib/knob";
import { fieldsOf, useAlong } from "@/lib/prompt";
import { leaderOf, useRun } from "@/lib/state/run";
import { AnswerShape, Knobs, Path, Tries } from "./Nodes";

const usePipeline = (version: string | null) => {
  const run = useRun();
  const at = (version === null ? leaderOf(run) : run.versions.get(version))?.address ?? run.address;
  return useRead(campaignPipelineRead(run.campaign.address, at));
};

const modelOf = (p: Pick<CampaignPipelineResponse, "node_config_schema">, node: string): string | undefined => {
  const v = p.node_config_schema[node]?.find((k) => k.kind === "model")?.value;
  return typeof v === "string" ? v.split("/").at(-1) : undefined;
};

/** Settings that stand elsewhere than the optimizer's own or its paper's. */
const movedKnobs = (setup: CampaignPipelineResponse["optimizer_setup"], node: string) =>
  (setup.node_config_schema[node] ?? []).filter((k) => k.kind !== "prompt" && k.declared !== null && JSON.stringify(k.value) !== JSON.stringify(k.declared));

/** Settings of this run that work against each other, in the check's own words. */
function Clashes() {
  const map = readyData(useRead(configMapRead(useRun().campaign.address)));
  const clashing = map?.couplings.filter((c) => map.active.includes(c.name)) ?? [];
  if (clashing.length === 0) return null;
  return (
    <Section title="Settings that work against each other">
      {clashing.map((c) => (
        <Said key={c.name} tone={c.severity === "refused" ? "danger" : "warn"} label={c.consequence} detail={`${c.knobs.join(" and ")}: ${c.relation}`} />
      ))}
    </Section>
  );
}

function Nested({ pipeline }: { pipeline: CampaignPipelineResponse }) {
  const read = useRead(pipeline.nests.length > 0 ? nestedPipelinesRead(pipeline.nests) : null);
  if (pipeline.nests.length === 0) return null;
  return (
    <Reading read={read} what="what runs inside">
      {(nested) => (
        <>
          {nested.layers.map((l) => (
            <Section key={l.key} title={`Inside it: ${l.dataset}`} aside={l.depth > 0 ? `${l.depth + 1} deep` : undefined}>
              {l.view ? <Path view={l.view} ends={["A question", "An answer"]} about={(n) => ({ value: l.schema ? modelOf({ node_config_schema: l.schema }, n) : undefined })} /> : <Reading read={l.read} what="this one">{() => null}</Reading>}
            </Section>
          ))}
          {nested.unread && <Said tone="warn" label={nested.unread} />}
        </>
      )}
    </Reading>
  );
}

/** Everything that runs, drawn as the two paths it is: what answers your examples, and what rewrites it. */
export function PipelineSheet({ version }: { version: string | null }) {
  const run = useRun();
  const read = usePipeline(version);
  const drift = run.dash?.defaults_drift;
  const revision = run.dash?.backend_revision;
  const name = shownData(read)?.connector ?? null;
  const health = readyData(useRead(name === null ? null : backendHealthRead(name)));
  const roster = readyData(useRead(optimizerRosterRead()));
  const round = run.dash?.round ?? null;
  return (
    <Sheet title="How it works">
      <Reading read={read} what="the steps">
        {(p) => {
          const setup = p.optimizer_setup;
          const entry = roster?.optimizers.find((o) => o.name === p.optimizer);
          const at = (n: string) => ["step", version === null ? n : `${n}@${version}`] as const;
          const running = run.dash?.live === true && run.dash.phase === "measure";
          return (
            <>
              <Section title="What answers" aside={version === null ? "your pipeline" : `as ${versionName(run.versions.get(version)?.label ?? "")} runs it`}>
                {p.view && (
                  <Path
                    view={p.view}
                    ends={["An example goes in", "Its answer comes out"]}
                    active={running && p.is_single_node ? p.view.nodes.find((n) => n.kind !== "io")?.id : null}
                    to={at}
                    about={(n) => ({ value: modelOf(p, n) })}
                  />
                )}
              </Section>
              <Nested pipeline={p} />
              <Section title="What rewrites it" aside={entry?.paper ? `${p.optimizer}, from ${entry.paper}` : p.optimizer}>
                {setup.view && (
                  <Path
                    view={setup.view}
                    ends={["The prompt you gave", "The best one"]}
                    active={run.dash?.live === true ? run.dash.active?.node : null}
                    to={(n) => ["step", round !== null && round > 0 && setup.prompts[n] ? `${n}@${round}` : n]}
                    about={(n) => {
                      const moved = movedKnobs(setup, n).length;
                      return {
                        sub: [setup.does[n] ?? NODE_KIND_INFO[setup.view!.nodes.find((v) => v.id === n)!.kind].role, moved > 0 && `${count(moved, "setting")} changed.`].filter(Boolean).join(" "),
                        value: modelOf(setup, n),
                      };
                    }}
                  />
                )}
              </Section>
              <Clashes />
              <Tries setup={setup} />
              <Fold title="The service that answers, and where it stands">
                <Facts
                  rows={[
                    ["Name", p.connector],
                    health && ["Now", BACKEND_REACHABILITY_INFO[health.status].label],
                    entry && ["Optimizer", `${entry.name} ${entry.version}`],
                  ]}
                />
                {revision && revision.reported !== revision.expected && (
                  <Said
                    tone="warn"
                    label={revision.unread === null ? `It says it is version ${revision.reported ?? "unknown"}; this app was made for ${revision.expected}.` : "Its version could not be read."}
                    detail={revision.unread}
                  />
                )}
                {drift && <Said tone="attention" label="The defaults moved since this run began; it keeps the ones it started with." detail={drift.parts.join(" ")} />}
                {run.dash?.recent_backend_warnings.map((w, i) => (
                  <p key={i} className="quiet">
                    {clock(w.timestamp)}: {w.detail}
                  </p>
                ))}
              </Fold>
            </>
          );
        }}
      </Reading>
    </Sheet>
  );
}

/** *opened*: the reader came for this very call, so its answer stands open. */
function Call({ call, opened }: { call: NodeBlock; opened: boolean }) {
  const fields = Object.entries(call.input.template_fields);
  const said = call.output.content ?? call.output.reply;
  return (
    <>
      <p className="quiet num">{[call.model ?? call.asked_model, secs(call.duration_s), call.tokens_total !== null && `${call.tokens_total.toLocaleString()} tokens`, call.finish_reason].filter(Boolean).join(" · ")}</p>
      {call.output.error && <Said tone="danger" label={value(call.output.error)} />}
      <Fold title="What it answered" open={opened}>
        <Data of={said} />
      </Fold>
      {call.output.reasoning && (
        <Fold title="What it thought first">
          <Plain text={call.output.reasoning} />
        </Fold>
      )}
      <Fold title="What it was asked">
        {fields.length > 0
          ? fields.map(([k, v]) => (
              <div key={k}>
                <h4 className="quiet">{PROMPT_FIELD_INFO[k]?.label ?? words(k)}</h4>
                <Data of={v} />
              </div>
            ))
          : call.input.messages.map((m, i) => <Plain key={i} text={value(m)} />)}
      </Fold>
      {call.schema_repair_errors.length > 0 && <p className="quiet">Asked again {count(call.schema_repair_errors.length, "time")}: its answer did not have the right shape.</p>}
      <Fold title="Settings of this call">
        <Facts rows={Object.entries(call.config).map(([k, v]) => [words(k), value(v)] as const)} />
        <Copy text={JSON.stringify(call, null, 2)}>Copy the whole call as data</Copy>
      </Fold>
    </>
  );
}

/** What a step of the optimizer was asked and said, round by round, call by call. */
function Calls({ node, round, call }: { node: string; round: number; call: string | null }) {
  const run = useRun();
  const depth = useDepth();
  const flying = run.dash?.live === true && run.dash.current_round.round === round;
  const read = useRead(flying ? null : roundAuditRead(run.address, round));
  const rounds = run.cycle.children.flatMap((c) => (c.entry_kind === "round" && c.facts.round > 0 ? [c.facts.round] : []));
  const all = [...new Set([...rounds, ...(run.dash?.live === true && run.dash.round > 0 ? [run.dash.round] : [])])].sort((a, b) => a - b);
  const body = (calls: readonly NodeBlock[]) => {
    const at = calls.find((c) => c.call_id === call) ?? calls.at(-1);
    return (
      <>
        {calls.length > 1 && (
          <Choice
            label="Which call"
            options={calls.map((c, i) => ({ value: c.call_id, label: `Call ${i + 1}` }))}
            value={at?.call_id ?? null}
            onPick={(id) => turn(depth, `${node}@${round}:${id}`)}
          />
        )}
        {at ? <Call key={at.call_id} call={at} opened={call !== null} /> : <p className="quiet">It was not asked anything in this round{flying ? " yet" : ""}.</p>}
      </>
    );
  };
  return (
    <Section title={`Round ${round}`} aside={flying ? "now" : undefined}>
      {all.length > 1 && <Choice label="Round" options={all.map((r) => ({ value: String(r), label: String(r) }))} value={String(round)} onPick={(r) => turn(depth, `${node}@${r}`)} />}
      {flying ? body(run.dash!.current_round.nodes[node] ?? []) : <Reading read={read} what="this round's calls">{(audit) => body(audit?.nodes[node] ?? [])}</Reading>}
    </Section>
  );
}

function Prompted({ node, version }: { node: string; version: string | null }) {
  const run = useRun();
  const { along, read } = useAlong(run, (version === null ? null : run.versions.get(version)) ?? leaderOf(run));
  if (along === null) return <Reading read={read} what="its prompt">{() => null}</Reading>;
  const fields = fieldsOf(along).filter((f) => f.node === node);
  if (fields.length === 0) return null;
  return (
    <Section title="Its prompt">
      <div className="stack doc">
        {fields.map((f) => (
          <div key={f.id}>
            <h4 className="quiet">{f.label}</h4>
            {f.field === "shots" ? <Plain text={f.steps.at(-1)?.text ?? ""} /> : <Text steps={f.steps} />}
          </div>
        ))}
      </div>
    </Section>
  );
}

/** One step, of your pipeline or of the optimizer: what it is for, its words, its settings, and for the optimizer's what
 *  it was asked and said. *at* is `node`, `node@round`, `node@round:call` or `node@r4/<version>`. */
export function StepSheet({ at }: { at: string }) {
  const run = useRun();
  const open = useOpen();
  const [node = "", place = null] = at.split("@") as [string?, string?];
  const version = place?.includes("/") ? place : null;
  const [r = null, call = null] = place === null || version !== null ? [] : place.split(":");
  const read = usePipeline(version);
  return (
    <Sheet title={words(node)}>
      <Reading read={read} what="this step">
        {(p) => {
          const target = p.view?.nodes.find((n) => n.id === node && n.kind !== "io");
          if (target) {
            const shape = shapeOf(p.params, node);
            const writable = version ?? leaderOf(run)?.address.split("/").slice(-2).join("/") ?? null;
            return (
              <>
                <p>{target.description || NODE_KIND_INFO[target.kind].role}</p>
                <Prompted node={node} version={version} />
                <Section title="Its settings">
                  <Knobs params={p.node_config_schema[node] ?? []} menu={p.model_capabilities} />
                </Section>
                {shape && (
                  <Section title="The shape of its answer">
                    <AnswerShape schema={shape.schema} answers={shape.answers} types={[]} />
                  </Section>
                )}
                {writable && (
                  <a className="btn" {...open("write", writable)}>
                    Change it and run
                  </a>
                )}
                <a className="btn" {...open("examples", version)}>
                  See what it answered
                </a>
              </>
            );
          }
          const setup = p.optimizer_setup;
          const own = setup.view?.nodes.find((n) => n.id === node);
          const params = setup.node_config_schema[node];
          if (!own && !params) return <p>This run has no such step.</p>;
          const prompt = setup.prompts[node];
          const round = r !== null ? Number(r) : null;
          const moved = movedKnobs(setup, node);
          const read = round ?? run.dash?.round ?? null;
          return (
            <>
              <p>{setup.does[node] ?? (own ? NODE_KIND_INFO[own.kind].role : "It is called when the others get stuck.")}</p>
              {own?.kind === "measurement" && (
                <Lines>
                  <Line title="Every version it measured" to={["versions"]} />
                  <Line title="Every answer it got" to={["examples"]} />
                </Lines>
              )}
              {prompt && read !== null && read > 0 && <Calls node={node} round={read} call={call} />}
              {moved.length > 0 && (
                <Section title="Changed from how it comes">
                  <Facts rows={moved.map((k) => [words(k.key), `${value(k.declared)} → ${value(k.value)}`] as const)} />
                </Section>
              )}
              {prompt && (
                <Fold title={`Its own prompt, version ${prompt.version}${prompt.edited.length > 0 ? `, ${count(prompt.edited.length, "part")} rewritten` : ""}`}>
                  {Object.entries(prompt.fields)
                    .filter(([, t]) => t !== "")
                    .map(([f, t]) => (
                      <div key={f}>
                        <h4 className="quiet">
                          {PROMPT_FIELD_INFO[f]?.label ?? f}
                          {prompt.edited.includes(f) && " (rewritten)"}
                        </h4>
                        <Plain text={t} />
                      </div>
                    ))}
                </Fold>
              )}
              <Section title="Its settings">
                <Knobs params={params ?? []} menu={setup.model_capabilities} />
              </Section>
              {prompt && round === null && run.dash?.round === 0 && <Button disabled>No round has run yet</Button>}
            </>
          );
        }}
      </Reading>
    </Sheet>
  );
}
