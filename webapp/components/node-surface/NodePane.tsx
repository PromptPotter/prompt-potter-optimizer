import { useMemo, useState } from "react";
import {
  type DraftPatch,
  type NodePrompt,
  type OptimizerNodePrompt,
  type NodeBlock,
  type RoundAudit,
  NODE_KIND_INFO,
  type PipelineViewNode,
} from "@/lib/api/types";
import { nodeOfKey, type ObserveState, type SelectedNode } from "@/lib/address";
import { useCheckinDraft, useIngest } from "@/lib/state/ingest-flow";
import { armsBuiltBy, draftPrompts, interiorNodes, type ObserveSubject } from "@/lib/derivations";
import { setViewKeys, useViewed } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import { useConnector } from "@/lib/hooks/useConnector";
import { shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useViewedDashboard } from "@/lib/state/poll";
import { useObserveSubject } from "@/lib/hooks/useObserveSubject";
import { useSearchpointRead, type SearchpointRead } from "@/lib/hooks/useSearchpointRead";
import { useRound } from "@/lib/hooks/useRound";
import { useRoundNodes } from "@/lib/hooks/useRoundNodes";
import { fmtSecs, fmtValue, PLACEHOLDER } from "@/lib/format";
import {
  CopyButton,
  Empty,
  FailureLine,
  Loading,
  Pane,
  ReadState,
  SegmentedControl,
  Select,
  Term,
  ToolbarSpacer,
} from "@/components/ui";
import { NodeSurface } from "./NodeSurface";
import type { EditSubject } from "./PromptFieldsEditor";
import { MeasurementRun } from "./MeasurementRun";
import { L1Variants } from "./L1Variants";

interface NodeAuthoring {
  overlay: Record<string, unknown>;
  prompts: Record<string, NodePrompt>;
}

// The optimizer's own prompt, as the one prompt node it is.
function startPrompts(id: string, origin: OptimizerNodePrompt | null): Record<string, NodePrompt> {
  return origin ? { [id]: { fields: origin.fields, shots: [] } } : {};
}

// The `node` view's pane, keyed by the node it reads.
export function NodePane({ nodeKey }: { nodeKey: string | null }) {
  const node = nodeKey === null ? null : nodeOfKey(nodeKey);
  if (node === null) {
    return (
      <Pane>
        <Empty>Pick a node in a pipeline graph.</Empty>
      </Pane>
    );
  }
  return <NodeDetail node={node} />;
}

// Under a check-in it authors the draft, under a run it reads what ran.
function NodeDetail({ node: selected }: { node: SelectedNode }) {
  const { id, scope } = selected;
  const isOptimizer = scope === "optimizer";
  const flow = useIngest();
  const draft = useCheckinDraft();
  const onPromptApply = draft ? flow.applyPatch : undefined;
  const writtenIn: EditSubject | null = draft ? { checkin: draft.draft_id } : null;
  const read = useConnector();
  const served = shownData(read);
  // A check-in's draft is the connector read's transport, so its params are the read's.
  const authoring = useMemo<NodeAuthoring | undefined>(
    () =>
      draft && !isOptimizer
        ? { overlay: served?.params ?? {}, prompts: draftPrompts(draft.origin_prompts) }
        : undefined,
    [draft, isOptimizer, served],
  );
  const { dash, isLive } = useViewedDashboard();
  const optimizer = served?.optimizer_setup ?? null;
  const subject = useObserveSubject();
  const observed = useSearchpointRead(!isOptimizer && !authoring ? subject.point : null, id);

  const view = isOptimizer ? optimizer?.view : served?.view;
  const node = interiorNodes(view).find((n) => n.id === id) ?? null;
  const servedKind = node?.kind ?? null;
  const modelCapabilities = isOptimizer
    ? (optimizer?.model_capabilities ?? {})
    : (served?.model_capabilities ?? {});

  const {
    nodes: roundNodes,
    round: viewedRound,
    showsCurrent: viewingLive,
    audit,
  } = useRoundNodes();
  // A node absent from the round's audit made no call in it.
  const calls: NodeBlock[] = (isOptimizer ? roundNodes[id] : undefined) ?? [];

  // Under the viewed config, its field edits laid on: what this node runs, not the bare template.
  const origin = (isOptimizer ? optimizer?.prompts[id] : undefined) ?? null;

  const identity = { id, scope, kind: servedKind };
  const program = isOptimizer
    ? { ...identity, prompts: startPrompts(id, origin) }
    : authoring
      ? {
          ...identity,
          resolved_params: authoring.overlay,
          prompts: authoring.prompts,
        }
      : observed.cfg
        ? {
            ...identity,
            searchpoint: observed.cfg.label,
            resolved_params: observed.cfg.config,
            prompts: observed.cfg.prompts,
          }
        : identity;
  const copyChoices = [
    { key: "program", label: "What this node runs", data: program },
    ...(calls.length > 0 ? [{ key: "run", label: `What it did in round ${viewedRound}`, data: calls }] : []),
  ];

  const active = dash?.active ?? null;
  const isLiveNow = active !== null && isOptimizer && active.node === id;

  const toolbar = (
    <>
      {servedKind && (
        <span className={cx("bnode-kind", `kind-${servedKind}`)}>{NODE_KIND_INFO[servedKind].label}</span>
      )}
      <code className="opt-detail-id">{id}</code>
      <ToolbarSpacer />
      {/* The round axis sets the round; the dot lights while this node is the one firing. */}
      <span className={cx("opt-detail-status", isLiveNow && "live")}>
        ●{" "}
        {isOptimizer && viewedRound != null
          ? `round ${viewedRound}${viewingLive ? " · live" : ""}`
          : scopeLabel(isOptimizer)}
      </span>
      <CopyButton choices={copyChoices} title="Copy this node as JSON" />
    </>
  );

  return (
    <Pane toolbar={toolbar}>
      <ReadState
        read={read}
        subject="this node's pipeline"
        idle={<Empty>No campaign or check-in is viewed, so no pipeline holds this node.</Empty>}
      >
        {() => (
      <section className={cx("bnode", isOptimizer && "bnode-wide")}>
        {node && <p className="bnode-role">{roleLine(node)}</p>}

        {isOptimizer ? (
          <OptimizerProgram
            id={id}
            node={node}
            origin={origin}
            modelCapabilities={modelCapabilities}
            onPromptApply={onPromptApply}
            writtenIn={writtenIn}
          />
        ) : (
          <TargetProgram
            node={node}
            authoring={authoring}
            subject={subject}
            observed={observed}
            modelCapabilities={modelCapabilities}
            isLive={isLive}
            onPromptApply={onPromptApply}
            writtenIn={writtenIn}
          />
        )}

        {/* `viewedRound == null` is no campaign (setup), not "did not fire this round". */}
        {isOptimizer && viewedRound != null && (
          <RunSection
            id={id}
            kind={servedKind}
            audit={audit}
            liveCalls={calls}
            round={viewedRound}
            inFlight={isLiveNow}
          />
        )}
      </section>
        )}
      </ReadState>
    </Pane>
  );
}

function scopeLabel(isOptimizer: boolean): string {
  return isOptimizer ? "the optimizer's own loop" : "this campaign's pipeline";
}

// What the manifest says this node does, else what its kind is.
function roleLine(node: PipelineViewNode): string {
  return node.description || NODE_KIND_INFO[node.kind].role;
}

function OptimizerProgram({
  id,
  node,
  origin,
  modelCapabilities,
  onPromptApply,
  writtenIn,
}: {
  id: string;
  node: Parameters<typeof NodeSurface>[0]["node"];
  origin: OptimizerNodePrompt | null;
  modelCapabilities: Parameters<typeof NodeSurface>[0]["modelCapabilities"];
  // A check-in's: its optimizer prompt is edited here, as `nodes.<node>.config.<field>`.
  onPromptApply: ((patch: DraftPatch) => void) | undefined;
  writtenIn: EditSubject | null;
}) {
  return (
    <>
      <NodeSurface
        node={node}
        point={{ origin_prompts: startPrompts(id, origin), pipeline_overlay: {} }}
        overlay={{}}
        modelCapabilities={modelCapabilities}
        mode="values"
        promptScope="optimizer"
        edited={origin?.edited}
        onApply={onPromptApply}
        writtenIn={writtenIn}
      />
      {origin && origin.versions_declared > 1 && (
        <p className="detail-note">
          Showing prompt {origin.version} of {origin.versions_declared} this node declares.
        </p>
      )}
    </>
  );
}

function TargetProgram({
  node,
  authoring,
  subject,
  observed,
  modelCapabilities,
  isLive,
  onPromptApply,
  writtenIn,
}: {
  node: Parameters<typeof NodeSurface>[0]["node"];
  authoring: NodeAuthoring | undefined;
  subject: ObserveSubject;
  observed: SearchpointRead;
  modelCapabilities: Parameters<typeof NodeSurface>[0]["modelCapabilities"];
  isLive: boolean;
  onPromptApply: ((patch: DraftPatch) => void) | undefined;
  writtenIn: EditSubject | null;
}) {
  const setObserve = (observe: ObserveState) => setViewKeys({ observe });
  if (authoring) {
    const scoped = node != null;
    return (
      <NodeSurface
        node={scoped ? node : null}
        point={{ origin_prompts: authoring.prompts, pipeline_overlay: {} }}
        overlay={scoped ? authoring.overlay : {}}
        modelCapabilities={modelCapabilities}
        mode={scoped ? "search-space" : "values"}
        onApply={scoped ? onPromptApply : undefined}
        writtenIn={writtenIn}
      />
    );
  }

  const cfg = observed.cfg;
  const unmeasured = (
    <p className="detail-note">
      {isLive
        ? "Scoring in progress — the resolved spec appears when the round closes."
        : "No measured searchpoint yet."}
    </p>
  );

  return (
    <>
      {subject.options.length > 1 && (
        <div className="observe-toggle">
          <span className="observe-toggle-label">Searchpoint</span>
          <SegmentedControl<ObserveState>
            options={subject.options}
            value={subject.state}
            onChange={setObserve}
            ariaLabel="Which searchpoint to show"
          />
        </div>
      )}
      <ReadState read={observed.read} subject="this searchpoint" className="detail-note" idle={unmeasured}>
        {() =>
          cfg ? (
            <>
              <NodeSurface
                node={node}
                point={{ origin_prompts: cfg.prompts, pipeline_overlay: {} }}
                overlay={cfg.config}
                modelCapabilities={modelCapabilities}
                label={cfg.label}
                mode="values"
              />
              {Object.keys(cfg.prompts).length === 0 && (
                <p className="detail-note">
                  The optimizer has not changed this node&apos;s prompt — it still runs the
                  one its dataset shipped.
                </p>
              )}
            </>
          ) : (
            unmeasured
          )
        }
      </ReadState>
    </>
  );
}

// Dispatch on the served `kind`, never block shape: an unfired LLM node has a measurement node's.
// Only an LLM call leaves an audit block, so any other kind has no run to show.
// The round on show is read from its audit; the dashboard's own round (`audit` idle) serves its blocks in `liveBlock`.
function RunSection({
  id,
  kind,
  audit,
  liveCalls,
  round,
  inFlight,
}: {
  id: string;
  kind: PipelineViewNode["kind"] | null;
  audit: ReadResult<RoundAudit | null>;
  liveCalls: NodeBlock[];
  round: number;
  inFlight: boolean;
}) {
  if (kind != null && kind !== "measurement" && kind !== "llm") return null;
  return (
    <>
      <hr className="setup-preview-divider" />
      {kind == null ? (
        <Empty className="opt-detail-empty">This node is not in the served pipeline.</Empty>
      ) : kind === "measurement" ? (
        <MeasurementRun round={round} />
      ) : (
        <ReadState
          read={audit}
          subject={`round ${round}'s audit trail`}
          className="opt-detail-empty"
          idle={<CallPick id={id} calls={liveCalls} round={round} inFlight={inFlight} />}
        >
          {/* A node absent from the round's audit made no call in it. */}
          {(doc) => <CallPick id={id} calls={doc.nodes[id] ?? []} round={round} inFlight={inFlight} />}
        </ReadState>
      )}
    </>
  );
}

// A node's calls in the round, one shown, newest first; a node called once shows no picker. The pick
// resets in the render phase when the node or the round changes.
function CallPick({
  id,
  calls,
  round,
  inFlight,
}: {
  id: string;
  calls: NodeBlock[];
  round: number;
  inFlight: boolean;
}) {
  const at = `${id}@${round}`;
  const [pickedAt, setPickedAt] = useState(at);
  const [picked, setPicked] = useState<string | null>(null);
  if (pickedAt !== at) {
    setPickedAt(at);
    setPicked(null);
  }
  const newest = calls.at(-1) ?? null;
  const block = (picked === null ? undefined : calls.find((c) => c.call_id === picked)) ?? newest;
  return (
    <>
      {calls.length > 1 && block && (
        <Select
          aria-label="Which call of this node to show"
          value={block.call_id}
          options={calls
            .map((c, i) => ({ value: c.call_id, label: `call ${i + 1} of ${calls.length}` }))
            .reverse()}
          onChange={setPicked}
        />
      )}
      <CallRun block={block} round={round} inFlight={inFlight} />
    </>
  );
}

function CallRun({
  block,
  round,
  inFlight,
}: {
  block: NodeBlock | null;
  round: number;
  inFlight: boolean;
}) {
  const templateFields = Object.entries(block?.input.template_fields ?? {});
  const reply = block?.output.reply ?? null;
  // The reply as read by its kind, else the reply as sent.
  const response = reply ? reply.said : block?.output.content;
  const reasoning = block?.output.reasoning;
  const usage = block?.usage;
  const l1 = reply?.kind === "potter.l1_generate" ? reply : null;
  const viewed = useViewed();
  // The round's own arms: the server lists no parent it re-read.
  const { arms } = useRound(block ? (viewed?.address ?? null) : null, round);
  const built = block ? armsBuiltBy(arms, block.call_id) : [];
  const prefix = block?.prefix;

  const chips = [
    // Served: the ask keeps the routing suffix an echo drops (`:nitro`).
    { label: "model", value: block?.asked_model ?? "" },
    { label: "dur", value: block ? fmtSecs(block.duration_s) : "" },
    {
      label: "tokens",
      value: !block
        ? ""
        : usage && block.tokens_total !== null
          ? `${usage.input}in / ${usage.output}out / ${block.tokens_total}t`
          : "not reported",
    },
    // The provider's cache, apart from OUR archive: null is a provider that said nothing.
    {
      label: "cache r/w",
      value: !usage ? "" : `${usage.cache_read ?? "not reported"} / ${usage.cache_write ?? "not reported"}`,
    },
    // Never labelled "cached": app-wide that means OUR archive answered, the opposite fact.
    {
      label: "prefix cached",
      value:
        prefix?.state === "unreported"
          ? "not reported"
          : prefix?.share != null
            ? `${prefix.share_text} of prompt`
            : "",
    },
    {
      label: "arms built this round",
      value: !block
        ? ""
        : built === null
          ? "not filed for this round"
          : built.length === 0
            ? "none"
            : [...new Set(built.map((b) => b.arm.reading.arm.label))].join(" "),
    },
    { label: "template", value: block?.input.template_name ?? "" },
    { label: "ts", value: block?.timestamp ?? "" },
  ].filter((c) => c.value !== "" && c.value !== PLACEHOLDER);

  return (
    <>
      {chips.length > 0 && (
        <div className="opt-detail-meta">
          {chips.map((c) => (
            <span key={c.label} className="opt-detail-chip">
              <span className="opt-detail-chip-label">{c.label}</span>
              <span className="opt-detail-chip-value">{c.value}</span>
            </span>
          ))}
        </div>
      )}

      {!block ? (
        <Empty className="opt-detail-empty">This node has not fired in any cached round yet.</Empty>
      ) : (
        <>
          {l1 && l1.said.variants.length > 0 && (
            <L1Variants said={l1.said} offered={l1.offered} arms={arms} callId={block.call_id} />
          )}

          <div className="opt-detail-cols">
            <section className="opt-detail-col opt-detail-col-fields" aria-label="Template fields">
              <div className="opt-detail-col-head">
                <span>Rendered input</span>
                {templateFields.length > 0 && (
                  <span className="opt-detail-col-count">{templateFields.length}</span>
                )}
              </div>
              <div className="opt-detail-col-body">
                {templateFields.length > 0 ? (
                  <dl className="opt-detail-fields">
                    {templateFields.map(([k, v]) => (
                      <div key={k} className="opt-detail-field">
                        <dt>{k}</dt>
                        <dd>
                          <pre>{fmtValue(v, { pretty: true })}</pre>
                        </dd>
                      </div>
                    ))}
                  </dl>
                ) : (
                  <Empty className="opt-detail-col-empty">No template fields on this block.</Empty>
                )}
              </div>
            </section>

            {!l1 && (
              <section className="opt-detail-col opt-detail-col-response" aria-label="Response">
                <div className="opt-detail-col-head">
                  <span>Response</span>
                </div>
                <div className="opt-detail-col-body">
                  {response != null ? (
                    <pre className="opt-detail-pre">{fmtValue(response, { pretty: true })}</pre>
                  ) : block.output.error ? (
                    <FailureLine
                      failure={{ message: block.output.error }}
                      lead="The call failed:"
                      className="opt-detail-col-empty"
                    />
                  ) : inFlight ? (
                    <Loading className="opt-detail-col-empty">
                      In flight — response not yet written.
                    </Loading>
                  ) : (
                    <Empty className="opt-detail-col-empty">No response on this block.</Empty>
                  )}
                </div>
              </section>
            )}

            {reasoning && (
              <section
                className="opt-detail-col opt-detail-col-reasoning"
                aria-label="Model thinking"
              >
                <div className="opt-detail-col-head">
                  <span>Thinking</span>
                  <Term
                    className="opt-detail-col-note"
                    content="The model's own reasoning, recorded for analysis. It never feeds the optimizer's decisions — no score, gate or selection reads it."
                  >
                    analysis only
                  </Term>
                </div>
                <div className="opt-detail-col-body">
                  <pre className="opt-detail-pre opt-detail-reasoning">{reasoning}</pre>
                </div>
              </section>
            )}
          </div>
          <footer className="opt-detail-footer">
            <details className="opt-detail-disclosure">
              <summary>raw block</summary>
              <pre className="opt-detail-pre">{fmtValue(block, { pretty: true })}</pre>
            </details>
          </footer>
        </>
      )}
    </>
  );
}
