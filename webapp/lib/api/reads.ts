import { API, InvalidInputError, failureKind, jgetIfNoneMatch, jpost, send, toApiError } from "./client";
import { operatorMessage } from "./errors";
import { reportIncident } from "../diagnostics";
import { parsePick } from "../address";
import {
  cycleAddressOf,
  decodeCyclePath,
  encodeCyclePath,
  encodeDescend,
  pathLeaf,
  pathOfAddress,
  pathRoot,
  type CyclePath,
} from "../ids";
import { heldRead, readThrough, type ReadDescriptor, type ReadResult } from "../read-cache";
import {
  type Budget,
  type ManifestNodeOverlay,
  type NestedPipelineRef,
  type NodeConfigParam,
  type NodeReach,
  type PipelineView,
  type CellStatus,
  type ExportTier,
  type HardSampleOrder,
  type HealthResponse,
  type DatasetPipelineResponse,
  type HardSamplesScope,
  type HierarchyCampaign,
  type ActivityWindow,
  type ActivityGroupBy,
  type HierarchySteps,
  type ServedDashboard,
  type SubjectReading,
  type WarmingDashboard,
  READ_ROUTES,
  VALIDATED_READS,
  type ReadAnswers,
  type ReadKind,
} from "./types";


const SEP = "\x1f";
const enc = encodeURIComponent;

// The `{slot}` names a served route declares (`{name:path}` names `name`).
type SlotsOf<R extends string> = R extends `${string}{${infer S}}${infer Rest}`
  ? (S extends `${infer N}:path` ? N : S) | SlotsOf<Rest>
  : never;

// A read's URL: its served route with each slot filled, then its query; a slot it lacks fails to compile.
function readUrl<K extends ReadKind>(
  kind: K,
  slots: Record<SlotsOf<(typeof READ_ROUTES)[K]>, string>,
  query: URLSearchParams = new URLSearchParams(),
): string {
  const filled: Record<string, string> = slots;
  const route = READ_ROUTES[kind].replace(/\{(\w+)(?::path)?\}/g, (_, slot: string) => enc(filled[slot]!));
  const q = query.toString();
  return `${API}${route}${q ? `?${q}` : ""}`;
}

// A read at *url*, answered as its row serves it: revalidated by its ETag where the row stamps one
// (`VALIDATED_READS`), else asked unconditionally and answered whole, its ETag never kept.
// A `gone` read may widen its answer to null: its 404 is an honest empty.
function read<K extends keyof ReadAnswers, T extends ReadAnswers[K] | null = ReadAnswers[K]>(
  kind: K,
  url: string,
): ReadDescriptor<T> {
  const tagged = VALIDATED_READS.has(kind);
  return {
    id: `${kind}${SEP}${url}`,
    load: async (signal, etag, subject) => {
      const res = await jgetIfNoneMatch<T>(url, tagged ? etag : null, signal, subject);
      return res.kind === "ok" && !tagged ? { ...res, validator: null } : res;
    },
  };
}

// The feed's subjects (`StampedFeedFrame.subject`), matched by prefix: what the account filed (`account`:
// its commands, drafts and workspace state), a store's campaigns, cycles and ledgers (`store:` and the
// hops above it; bare, every store, and `store:exhibit`, the host's exhibit a follower reads), the
// machine's slots. A read naming none reads once; one standing on
// both names both. `ACCOUNT` is also an account-level command's scope.
export const ACCOUNT = "account";
const STORES = "store:";
const MACHINE = "machine";
const STORES_AND_ACCOUNT = [STORES, ACCOUNT];

// The store holding the path's leaf cycle: an inner run's moves are its sandbox's.
function storeOf(path: CyclePath): string {
  return `${STORES}${encodeCyclePath(path.slice(0, -1))}`;
}

// The run to follow, by the server's one rule (`cycle_addressing.py::followed_cycle`).
export function activeRead(): ReadDescriptor<ReadAnswers["active-session"]> {
  return { ...read("active-session", readUrl("active-session", {})), auth: true, subject: STORES_AND_ACCOUNT };
}

export function healthRead(): ReadDescriptor<HealthResponse> {
  // No session row serves the public probe: asked once, answered whole.
  const url = `${API}/health`;
  return {
    id: `health${SEP}${url}`,
    load: async (signal, _etag, subject) => {
      const res = await jgetIfNoneMatch<HealthResponse>(url, null, signal, subject);
      return res.kind === "ok" ? { ...res, validator: null } : res;
    },
  };
}

export function meRead(): ReadDescriptor<ReadAnswers["me"]> {
  return { ...read("me", readUrl("me", {})), subject: ACCOUNT };
}

// The host's word to every account; this account's dismissals move it.
export function bulletinsRead(): ReadDescriptor<ReadAnswers["bulletins"]> {
  return { ...read("bulletins", readUrl("bulletins", {})), auth: true, subject: ACCOUNT };
}

export function userSettingsRead(): ReadDescriptor<ReadAnswers["user-settings"]> {
  return { ...read("user-settings", readUrl("user-settings", {})), subject: ACCOUNT };
}

export function quotaRead(): ReadDescriptor<ReadAnswers["quota-status"]> {
  return { ...read("quota-status", readUrl("quota-status", {})), auth: true, subject: STORES };
}

// The account's money: the host's allowance, what each wallet paid, and the keys it holds; every
// ledger's spend moves it.
export function couponRead(): ReadDescriptor<ReadAnswers["coupon"]> {
  return { ...read("coupon", readUrl("coupon", {})), auth: true, subject: STORES };
}

// Its own draft, and Start's refusal tracks the wallet, which every ledger moves.
export function draftRead(draftId: string): ReadDescriptor<ReadAnswers["draft"]> {
  return { ...read("draft", readUrl("draft", { draft_id: draftId })), subject: ACCOUNT };
}

// A command as every door reads it: a queued launch's job names its cycle once a slot mints it, and
// the minted run's appends move its store.
export function commandRead(commandId: string): ReadDescriptor<ReadAnswers["command"]> {
  return { ...read("command", readUrl("command", { command_id: commandId })), auth: true, subject: STORES_AND_ACCOUNT };
}

export function activityRead(
  window: ActivityWindow,
  groupBy: ActivityGroupBy,
): ReadDescriptor<ReadAnswers["activity"]> {
  return {
    ...read("activity", readUrl("activity", {}, new URLSearchParams({ window, group_by: groupBy }))),
    subject: STORES_AND_ACCOUNT,
  };
}

export function datasetIndexRead(): ReadDescriptor<ReadAnswers["datasets"]> {
  return { ...read("datasets", readUrl("datasets", {})), auth: true, subject: ACCOUNT };
}

export function originsRead(): ReadDescriptor<ReadAnswers["origins"]> {
  return { ...read("origins", readUrl("origins", {})), auth: true, subject: STORES_AND_ACCOUNT };
}

export function optimizerRosterRead(): ReadDescriptor<ReadAnswers["optimizers"]> {
  return read("optimizers", readUrl("optimizers", {}));
}

// `at` takes the `Subject.parse` grammar (absent = campaign root); the server refuses a mask there.
export function campaignPipelineRead(
  campaignId: string,
  at: string | null,
): ReadDescriptor<ReadAnswers["campaign-pipeline"]> {
  const q = new URLSearchParams(at ? { at } : {});
  // A filed edit moves it; a run's appends do not.
  return { ...read("campaign-pipeline", readUrl("campaign-pipeline", { campaign_id: campaignId }, q)), subject: ACCOUNT };
}

// One-shot: topology is bound into the cycle identity hash and never changes mid-loop.
export function datasetPipelineRead(name: string): ReadDescriptor<DatasetPipelineResponse> {
  return read("dataset-pipeline", readUrl("dataset-pipeline", { name }));
}

// One per dataset a level's cells measure, so a level holds several; `parent` is the enclosing layer's `key`.
export interface NestedLayer {
  key: string;
  parent: string;
  depth: number;
  dataset: string;
  connector: string | null;
  view: PipelineView | null;
  schema: Record<string, NodeConfigParam[]> | null;
  // Null is UNKNOWN, never shut.
  reach: Record<string, NodeReach> | null;
  nestsNode: string | null;
  read: ReadResult<unknown>;
}

export interface NestedPipelines {
  // Every layer after the one it nests in.
  layers: NestedLayer[];
  // The served reasons a nest was not read, joined; null where every one was.
  unread: string | null;
}

// The `parent` of every layer the campaign's own pipeline nests.
export const CAMPAIGN_LAYER = "campaign";

function collect(
  dataset: string,
  resp: DatasetPipelineResponse,
  parent: string,
  depth: number,
  out: { layers: NestedLayer[]; unread: string[] },
): void {
  const key = `${parent}>${dataset}`;
  out.layers.push({
    key,
    parent,
    depth,
    dataset,
    connector: resp.connector,
    view: resp.view,
    schema: resp.node_config_schema,
    reach: resp.reach,
    nestsNode: resp.nests[0]?.node ?? null,
    read: heldRead(resp),
  });
  for (const n of resp.nests) {
    if (n.pipeline !== null) collect(n.dataset, n.pipeline, key, depth + 1, out);
    else if (n.unread !== null) out.unread.push(n.unread);
  }
}

export function unread(ref: NestedPipelineRef): NestedLayer {
  return {
    key: `${CAMPAIGN_LAYER}>${ref.dataset}`,
    parent: CAMPAIGN_LAYER,
    depth: 0,
    dataset: ref.dataset,
    connector: null,
    view: null,
    schema: null,
    reach: null,
    nestsNode: null,
    read: { status: "loading", kept: null },
  };
}

export function nestedPipelinesRead(roots: NestedPipelineRef[]): ReadDescriptor<NestedPipelines> {
  return {
    id: `nested-pipelines\x1f${roots.map((r) => `${r.node}>${r.dataset}`).join("\x1e")}`,
    load: async (signal) => {
      const out = { layers: [] as NestedLayer[], unread: [] as string[] };
      for (const ref of roots) {
        let resp: DatasetPipelineResponse;
        try {
          resp = await readThrough(datasetPipelineRead(ref.dataset), signal);
        } catch (e) {
          if (signal.aborted) throw e;
          // The level stays in the stack, carrying its failure; what it nests is unknown.
          const kind = failureKind(e);
          reportIncident(e, { surface: "nested-pipelines", address: ref.dataset });
          out.layers.push({
            ...unread(ref),
            read: { status: "failed", failure: { kind, message: operatorMessage(e, kind) }, kept: null },
          });
          continue;
        }
        collect(ref.dataset, resp, CAMPAIGN_LAYER, 0, out);
      }
      const data = { layers: out.layers, unread: out.unread.length > 0 ? out.unread.join("; ") : null };
      return { kind: "ok", data, validator: null };
    },
  };
}

export function backendsRead(): ReadDescriptor<ReadAnswers["backends"]> {
  return { ...read("backends", readUrl("backends", {})), auth: true };
}

export function backendHealthRead(backendId: string): ReadDescriptor<ReadAnswers["backend-health"]> {
  return {
    ...read("backend-health", readUrl("backend-health", { backend_id: backendId })),
    auth: true,
    subject: MACHINE,
  };
}

export function machineStatusRead(): ReadDescriptor<ReadAnswers["machine-status"]> {
  return {
    ...read("machine-status", readUrl("machine-status", {})),
    auth: true,
    subject: MACHINE,
  };
}

type CycleKind = Extract<ReadKind, `cycle-${string}`>;

// A cycle read: the ROOT hop in the route, the hops under it as `descend`.
export function cyclePathUrl<K extends CycleKind>(
  kind: K,
  path: CyclePath,
  slots: Omit<Record<SlotsOf<(typeof READ_ROUTES)[K]>, string>, "campaign_id" | "cycle_id">,
  query: Record<string, string> = {},
): string {
  const root = pathRoot(path);
  const params = new URLSearchParams(query);
  const descend = encodeDescend(path);
  if (descend) params.set("descend", descend);
  return readUrl(kind, { ...slots, campaign_id: root.campaignId, cycle_id: root.cycleId } as Record<SlotsOf<(typeof READ_ROUTES)[K]>, string>, params);
}

// One reading of the cycle per tier, serialized by the server for every surface.
export function exportUrl(path: CyclePath, tier: ExportTier): string {
  return cyclePathUrl("cycle-export", path, {}, { tier });
}

export async function exportText(path: CyclePath, tier: ExportTier): Promise<string> {
  const r = await send(exportUrl(path, tier));
  if (!r.ok) throw await toApiError(r);
  return r.text();
}

// `dashboard.json` is not a cycle file — read it through `dashboardRead`.
export function cycleFileRead(
  path: CyclePath,
  scope: string,
  filePath: string,
): ReadDescriptor<ReadAnswers["cycle-file"]> {
  return read("cycle-file", cyclePathUrl("cycle-file", path, {}, { scope, path: filePath }));
}

export function roundRead(path: CyclePath, round: number, at: number | null = null): ReadDescriptor<ReadAnswers["cycle-round"]> {
  const url = cyclePathUrl("cycle-round", path, { round_num: String(round) }, at == null ? {} : { at: String(at) });
  // In flight it moves with its store. Filed, it is final: its rows re-read the archive
  // (`closed_rounds.py::walked_rows`), so no close stamps it, and a live store's version moves per tick.
  return { ...read("cycle-round", url), auth: true, subject: storeOf(path), final: (view) => !view.unfiled };
}

export function roundAuditRead(path: CyclePath, round: number): ReadDescriptor<ReadAnswers["cycle-round-audit"]> {
  return read("cycle-round-audit", cyclePathUrl("cycle-round-audit", path, { round_num: String(round) }));
}

export function filesRead(campaignId: string, cycleId: string): ReadDescriptor<ReadAnswers["cycle-files"]> {
  // The ROOT hop's files: a drilled-in leaf's live under its `.inner/`.
  return read("cycle-files", cyclePathUrl("cycle-files", [{ campaignId, cycleId }], {}));
}

export interface CellsFilter {
  candidateId?: string | undefined;
  round?: number | undefined;
  status?: CellStatus | undefined;
}

// The server walks `descend` from the ROOT hop, so both root ids ride along whatever the scope.
export function cellsRead(
  name: string,
  path: CyclePath,
  scope: HardSamplesScope,
  // Null is the dataset's `CampaignConfig.hard_sample_order`; label from the echo.
  order: HardSampleOrder | null,
  filter: CellsFilter = {},
  // The server replays the CYCLE scope alone and refuses `at` elsewhere.
  at: number | null,
): ReadDescriptor<ReadAnswers["dataset-cells"] | null> {
  const root = pathRoot(path);
  const descend = encodeDescend(path);
  const params = new URLSearchParams({ limit: "1000", scope });
  if (order) params.set("order", order);
  if (scope === "campaign" || scope === "cycle" || descend) {
    params.set("campaign_id", root.campaignId);
  }
  if (scope === "cycle" || descend) params.set("cycle_id", root.cycleId);
  if (descend) params.set("descend", descend);
  if (filter.candidateId) params.set("candidate_id", filter.candidateId);
  if (filter.round != null) params.set("round", String(filter.round));
  if (filter.status) params.set("status", filter.status);
  if (at != null && scope === "cycle") params.set("at", String(at));
  return {
    ...read<"dataset-cells", ReadAnswers["dataset-cells"] | null>("dataset-cells", readUrl("dataset-cells", { name }, params)),
    // A 404 is an honest empty, answered null: no pooled slice exists before the first round closes.
    expects: "gone",
    subject: STORES,
    // A re-ranked, re-scoped or replayed slice still in flight dims this one rather than blanking.
    keep: `cells${SEP}${name}${SEP}${encodeCyclePath(path)}${SEP}${JSON.stringify(filter)}`,
  };
}

export function cellRead(answer: string): ReadDescriptor<ReadAnswers["answer"]> {
  return read("answer", readUrl("answer", { answer }));
}

type DashboardBody = ServedDashboard | WarmingDashboard;

interface ClosedSeries {
  version: string;
  rounds: ServedDashboard["rounds"];
  line: ServedDashboard["line"];
}

// Each dashboard's closed series as its last whole answer served it, kept until its version moves:
// a frame naming it held re-sends no closed round (`ServedDashboard.series_held`).
const heldSeries = new Map<string, ClosedSeries>();
const HELD_SERIES_MAX = 16;

async function loadDashboard(url: string, etag: string | null, signal: AbortSignal, subject?: string) {
  const held = heldSeries.get(url);
  const asked = held ? `${url}${url.includes("?") ? "&" : "?"}series=${enc(held.version)}` : url;
  const res = await jgetIfNoneMatch<DashboardBody>(asked, etag, signal, subject);
  if (res.kind !== "ok" || !("series_version" in res.data)) return res;
  const dash = res.data;
  if (!dash.series_held) {
    const closed = new Set(dash.rounds.map((r) => r.round));
    heldSeries.delete(url);
    heldSeries.set(url, { version: dash.series_version, rounds: dash.rounds, line: dash.line.filter((a) => closed.has(a.reading.arm.round)) });
    for (const stale of [...heldSeries.keys()].slice(0, Math.max(0, heldSeries.size - HELD_SERIES_MAX))) heldSeries.delete(stale);
    return res;
  }
  // Held is the version the frame was asked with; one dropped meanwhile is asked whole again.
  if (held?.version !== dash.series_version) {
    heldSeries.delete(url);
    return jgetIfNoneMatch<DashboardBody>(url, null, signal, subject);
  }
  return { ...res, data: { ...dash, rounds: held.rounds, line: [...held.line, ...dash.line] } };
}

// `at` is a leaf-cycle ledger offset (`StepFacts.offset`); `samples` the pinned sample set each
// arm's served overlap is read on (`LineArm.overlap`).
export function dashboardRead(
  path: CyclePath,
  at: number | null,
  samples: readonly number[] | null,
): ReadDescriptor<ServedDashboard, DashboardBody> {
  const query: Record<string, string> = {};
  if (at != null) query.at = String(at);
  if (samples && samples.length > 0) query.samples = samples.join(",");
  const url = cyclePathUrl("cycle-dashboard", path, {}, query);
  return {
    ...read("cycle-dashboard", url),
    load: (signal, etag, subject) => loadDashboard(url, etag, signal, subject),
    auth: true,
    // A warming cycle has no dashboard yet.
    accept: (body): body is ServedDashboard => "series_version" in body,
    // Moving the viewed moment keeps the unit's last snapshot rather than blanking the page.
    keep: `dashboard${SEP}${encodeCyclePath(path)}`,
    // Its run state reads the account's inbox (a pause asked).
    subject: [storeOf(path), ACCOUNT],
  };
}

// Every lifecycle: an address resolves whether or not the sidebar's filter lists it.
export function hierarchyRead(): ReadDescriptor<ReadAnswers["hierarchy"]> {
  return {
    ...read("hierarchy", readUrl("hierarchy", {}, new URLSearchParams({ depth: "1", lifecycle: "all" }))),
    auth: true,
    subject: STORES_AND_ACCOUNT,
  };
}

export function campaignStorageRead(campaignId: string): ReadDescriptor<ReadAnswers["campaign-storage"]> {
  return read("campaign-storage", readUrl("campaign-storage", { campaign_id: campaignId }));
}

export function workspaceStorageRead(): ReadDescriptor<ReadAnswers["workspace-storage"]> {
  return read("workspace-storage", readUrl("workspace-storage", {}));
}

// A reclaim or a scoped pass files on the account, which re-asks it.
export function archiveDatasetsRead(): ReadDescriptor<ReadAnswers["archive-datasets"]> {
  return { ...read("archive-datasets", readUrl("archive-datasets", {})), subject: ACCOUNT };
}

export function libraryRead(): ReadDescriptor<ReadAnswers["library"]> {
  return { ...read("library", readUrl("library", {})), subject: ACCOUNT };
}

export function configMapRead(campaignId: string): ReadDescriptor<ReadAnswers["config-map"]> {
  return { ...read("config-map", readUrl("config-map", { campaign_id: campaignId })), subject: ACCOUNT };
}

// A read despite the POST: its subject is an overlay that exists nowhere on disk yet.
export function forkPreviewRead(
  path: CyclePath,
  pipelineOverlay: Record<string, unknown>,
): ReadDescriptor<ReadAnswers["cycle-fork-preview"]> {
  const url = cyclePathUrl("cycle-fork-preview", path, {});
  return {
    id: `fork-preview${SEP}${url}${SEP}${JSON.stringify(pipelineOverlay)}`,
    load: async (signal) => ({
      kind: "ok",
      data: await jpost<ReadAnswers["cycle-fork-preview"]>(url, { pipeline_overlay: pipelineOverlay }, signal),
      validator: null,
    }),
  };
}

// `domain/head_to_head_plan.py::HeadToHeadPlan`, the body a request-only schema the contract types
// no answer by: each arm's `{optimizer, nodes}`, each budget point one head-to-head's budget.
export interface HeadToHeadPlan {
  head_to_head_id: string;
  dataset_name: string;
  arms: Record<string, { optimizer: string; nodes?: Record<string, ManifestNodeOverlay> }>;
  replicates: number;
  budgets: Record<string, Budget>;
}

// A read despite the POST: it prices what the archive and the catalogue say, minting nothing; a
// draft edit is a new plan, so no store moves it.
export function headToHeadPriceRead(plan: HeadToHeadPlan): ReadDescriptor<ReadAnswers["head-to-head-price"]> {
  const url = readUrl("head-to-head-price", {});
  return {
    id: `head-to-head-price${SEP}${JSON.stringify(plan)}`,
    load: async (signal) => ({
      kind: "ok",
      data: await jpost<ReadAnswers["head-to-head-price"]>(url, { plan }, signal),
      validator: null,
    }),
  };
}

// The browser's only spelling of the subject grammar; `inside` is the hops ABOVE the leaf.
export function subjectKey(
  kind: SubjectReading["kind"],
  ids: readonly string[],
  inside: CyclePath = [],
): string {
  const address = `${kind}:${ids.join("/")}`;
  return inside.length > 0 ? `${address};in=${encodeCyclePath(inside)}` : address;
}

export function readingPath(reading: SubjectReading): CyclePath {
  return [
    ...reading.inside.map((h) => ({ campaignId: h.campaign_id, cycleId: h.cycle_id })),
    { campaignId: reading.campaign_id, cycleId: reading.cycle_id },
  ];
}

// A candidate's evidence subject, from its hierarchy address (`<cycle path>/r{round}/{arm}`),
// whose round it keeps: one arm re-measured in two rounds is two subjects.
export function candidateSubject(address: string): string {
  const cycle = cycleAddressOf(address);
  const pick = parsePick(address.slice(cycle.length + 1));
  if (!pick) throw new Error(`not a candidate address: ${address}`);
  const path = pathOfAddress(cycle);
  const leaf = pathLeaf(path);
  return subjectKey(
    "candidate",
    [leaf.campaignId, leaf.cycleId, `r${pick.round}`, pick.arm],
    path.slice(0, -1),
  );
}

// The top-level campaign a subject sits under: its `;in=` chain's first hop, else its own.
export function subjectRoot(subject: string): string {
  const [address = "", ...segments] = subject.split(";");
  const chain = segments.find((s) => s.startsWith("in="));
  const own = address.slice(address.indexOf(":") + 1).split("/")[0];
  const root = chain ? decodeCyclePath(chain.slice("in=".length))?.[0]?.campaignId : own;
  if (!root) throw new Error(`undecodable subject ${subject}`);
  return root;
}

// `;` separates because it cannot appear in a safe-AST formula; the server splits on it.
export function withMask(
  address: string,
  mask: { lens?: string | null; samples?: string | null },
): string {
  const segments = [
    mask.lens ? `lens=${mask.lens}` : "",
    mask.samples ? `samples=${mask.samples}` : "",
  ].filter(Boolean);
  return [address, ...segments].join(";");
}

export function maskedSubject(
  subject: SubjectReading,
  mask: { lens?: string | null; samples?: string | null },
): string {
  return withMask(
    subjectKey(
      subject.kind,
      [
        subject.campaign_id,
        ...(subject.kind === "campaign" ? [] : [subject.cycle_id]),
        ...(subject.kind === "candidate" ? [`r${subject.round}`, subject.candidate_id] : []),
      ],
      readingPath(subject).slice(0, -1),
    ),
    mask,
  );
}

// Subjects are sorted into the id, so one selection is one read whatever order it was picked in.
// Built whole on each ask, so only a live measured cycle (`live`) is moved by the feed.
export function evidenceRead(
  subjects: readonly string[],
  opts: {
    ranking?: boolean;
    winnerChain?: boolean;
    config?: boolean;
    metric?: string;
    grid?: string;
  },
  live: boolean,
): ReadDescriptor<ReadAnswers["evidence"]> {
  const named = [...subjects].sort().map((s) => `subject=${enc(s)}`);
  const qs = new URLSearchParams(named.join("&"));
  if (opts.ranking) qs.set("ranking", "true");
  if (opts.winnerChain) qs.set("winner_chain", "true");
  if (opts.config) qs.set("config", "true");
  if (opts.metric) qs.set("metric", opts.metric);
  if (opts.grid) qs.set("grid", opts.grid);
  return {
    ...read("evidence", readUrl("evidence", {}, qs)),
    // Only while a measured cycle is attached: a settled one's answer stands.
    ...(live ? { subject: STORES } : {}),
    // A refused metric or grid keeps the same subjects' last reading.
    keep: `evidence${SEP}${named.join("&")}`,
  };
}

// `lens` is `score:<formula>` or `abort:<variant>`; `samples` is ignored under `abort:`.
export interface SubtreeMask {
  lens: string | null;
  samples: readonly number[] | null;
}

// `cycle` owns the ledger `at` is an offset into: the viewed leaf, not the campaign's root.
export interface SubtreeMoment {
  at: number;
  cycle: CyclePath;
}

// The campaign at `address` with every level under it; any other level there is a failed read.
// `"seeding"`: the mask is the viewed cycle's own seed, not landed yet — the read waits on its
// keep body rather than sending a tree under another cycle's mask.
export function subtreeRead(
  address: string,
  mask: SubtreeMask | "seeding" | null,
  moment: SubtreeMoment | null,
): ReadDescriptor<HierarchyCampaign> {
  const keep = `subtree${SEP}${address}`;
  if (mask === "seeding") {
    return {
      id: `subtree${SEP}${address}${SEP}seeding`,
      auth: true,
      held: true,
      keep,
      load: () => Promise.reject(new Error(`a seeding tree asks nothing: ${address}`)),
    };
  }
  const params = new URLSearchParams();
  if (mask?.lens) params.set("lens", mask.lens);
  if (mask?.samples && mask.samples.length > 0) params.set("samples", mask.samples.join(","));
  if (moment) {
    params.set("at", String(moment.at));
    params.set("at_cycle", encodeCyclePath(moment.cycle));
  }
  const entry = read("hierarchy-subtree", readUrl("hierarchy-subtree", { address }, params));
  return {
    id: entry.id,
    auth: true,
    // A mask or moment re-keys the read; the campaign's last tree stands meanwhile.
    keep,
    // Its family spans the inner stores under it; its run states read the account's inbox.
    subject: STORES_AND_ACCOUNT,
    load: async (signal, validator, subject) => {
      const res = await entry.load(signal, validator, subject);
      if (res.kind === "not_modified") return res;
      if (res.data.entry_kind !== "campaign") {
        // The address named a level this read does not serve: a verdict, never a retried outage.
        throw new InvalidInputError(`not a campaign: ${res.data.entry_kind}`);
      }
      return { ...res, data: res.data };
    },
  };
}

// A cycle's steps, windowed newest-first, delivered oldest-first; `before` is a prior `cursor_prev`.
// The head window moves with the cycle's family; a page never moves and reads once.
export function stepsRead(path: CyclePath, limit: number, before: string | null): ReadDescriptor<HierarchySteps> {
  const params = new URLSearchParams({ limit: String(limit) });
  if (before) params.set("before", before);
  return {
    ...read("hierarchy-steps", readUrl("hierarchy-steps", { address: encodeCyclePath(path) }, params)),
    auth: true,
    ...(before === null ? { subject: STORES } : {}),
  };
}

// The windows before `anchor` (a served `cursor_prev`), as one body oldest-first, each page its own
// `stepsRead`: `pages` of them, or back to the step (`newerThan`, an address) a page already shows,
// which it leaves out — so a moved head meets the pages without moving them.
export function earlierStepsRead(
  path: CyclePath,
  limit: number,
  anchor: string,
  upTo: { pages: number } | { newerThan: string },
): ReadDescriptor<HierarchySteps> {
  const unit = encodeCyclePath(path);
  const newerThan = "newerThan" in upTo ? upTo.newerThan : null;
  const pages = "pages" in upTo ? upTo.pages : Infinity;
  return {
    id: `earlier-steps${SEP}${unit}${SEP}${anchor}${SEP}${newerThan ?? pages}`,
    auth: true,
    // One more page asked keeps the pages shown; a moved head keeps the bridge to the same step.
    keep: `earlier-steps${SEP}${unit}${SEP}${newerThan === null ? anchor : `to${SEP}${newerThan}`}`,
    load: async (signal) => {
      let steps: HierarchySteps["steps"] = [];
      let cursor: string | null = anchor;
      for (let page = 0; page < pages && cursor !== null; page++) {
        const window: HierarchySteps = await readThrough(stepsRead(path, limit, cursor), signal);
        const met = window.steps.findIndex((s) => s.address === newerThan);
        steps = [...window.steps.slice(met + 1), ...steps];
        cursor = met >= 0 ? null : window.cursor_prev;
      }
      return { kind: "ok", data: { steps, cursor_prev: cursor }, validator: null };
    },
  };
}
