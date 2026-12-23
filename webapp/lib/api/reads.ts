import { InvalidInputError, door, failureKind, failurePasses } from "./client";
import { operatorMessage } from "./errors";
import { reportIncident } from "../diagnostics";
import { namesCycle, type Pin } from "../address";
import { heldRead, readThrough, type ReadDescriptor, type ReadResult } from "../read-cache";
import {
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
  type HierarchyCandidate,
  type HierarchyEntry,
  type ActivityWindow,
  type ActivityGroupBy,
  type HierarchySteps,
  type RunEntry,
  type ServedDashboard,
  type WarmingDashboard,
  READ_ROUTES,
  VALIDATED_READS,
  type CommandPayloads,
  type ReadAnswers,
  type ReadKind,
} from "./types";


const SEP = "\x1f";
const enc = encodeURIComponent;

// The `{slot}` names a served route declares (`{name:path}` names `name`).
type SlotsOf<R extends string> = R extends `${string}{${infer S}}${infer Rest}`
  ? (S extends `${infer N}:path` ? N : S) | SlotsOf<Rest>
  : never;

// A read's address: its served route with each slot percent-encoded whole, then its query sorted by name, a
// list repeated in the order given; a slot it lacks fails to compile.
export function readUrl<K extends ReadKind>(
  kind: K,
  slots: Record<SlotsOf<(typeof READ_ROUTES)[K]>, string>,
  query: Record<string, string> | URLSearchParams = {},
): string {
  const filled: Record<string, string> = slots;
  const route = READ_ROUTES[kind].replace(/\{(\w+)(?::path)?\}/g, (_, slot: string) => enc(filled[slot]!));
  const q = new URLSearchParams(query);
  q.sort();
  return `${route}${q.size > 0 ? `?${q}` : ""}`;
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
    id: url,
    kind,
    load: async (signal, etag, subject) => {
      const res = await door.ask<T>(url, tagged ? etag : null, signal, subject);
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

// The run to follow, by the server's one rule (`cycle_addressing.py::followed_cycle`).
export function activeRead(): ReadDescriptor<ReadAnswers["active-session"]> {
  return { ...read("active-session", readUrl("active-session", {})), auth: true, subject: STORES_AND_ACCOUNT };
}

export function healthRead(): ReadDescriptor<HealthResponse> {
  // No session row serves the public probe: asked once, answered whole.
  const url = "/health";
  return {
    id: url,
    kind: "health",
    load: async (signal, _etag, subject) => {
      const res = await door.ask<HealthResponse>(url, null, signal, subject);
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

// The account's tokens and the scopes a new one may carry; a mint's and a revoke's ack name the account.
export function apiTokensRead(): ReadDescriptor<ReadAnswers["api-tokens"] | null> {
  return {
    ...read<"api-tokens", ReadAnswers["api-tokens"] | null>("api-tokens", readUrl("api-tokens", {})),
    // A 404 is an honest empty, answered null: its reader holds no `account.tokens`.
    expects: "gone",
    auth: true,
    subject: ACCOUNT,
  };
}

// Its own draft, and Start's refusal tracks the wallet, which every ledger moves.
export function draftRead(draftId: string): ReadDescriptor<ReadAnswers["draft"]> {
  return { ...read("draft", readUrl("draft", { draft_id: draftId })), subject: ACCOUNT };
}

// A command as every door reads it: a queued launch's job names its cycle once a slot mints it, the
// minted run's appends move its store, and a job refused before it minted ends on the machine's log alone.
export function commandRead(commandId: string): ReadDescriptor<ReadAnswers["command"]> {
  return {
    ...read("command", readUrl("command", { command_id: commandId })),
    auth: true,
    subject: [...STORES_AND_ACCOUNT, MACHINE],
  };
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

// *campaign* is its address, at any depth; `at` takes the `Subject.parse` grammar (absent = campaign root),
// and the server refuses a mask there.
export function campaignPipelineRead(
  campaign: string,
  at: string | null,
): ReadDescriptor<ReadAnswers["campaign-pipeline"]> {
  const q = new URLSearchParams(at ? { at } : {});
  // A filed edit moves it; a run's appends do not.
  return { ...read("campaign-pipeline", readUrl("campaign-pipeline", { campaign_id: campaign }, q)), subject: ACCOUNT };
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
    kind: "nested-pipelines",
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

// One reading of the cycle per tier, serialized by the server for every surface.
const exportAddress = (address: string, tier: ExportTier) => readUrl("cycle-export", { address }, { tier });

// Null where no link can leave this page.
export function exportUrl(address: string, tier: ExportTier): string | null {
  return door.href(exportAddress(address, tier));
}

export async function exportText(address: string, tier: ExportTier): Promise<string> {
  return (await door.send(exportAddress(address, tier))).text;
}

// `dashboard.json` is not a cycle file — read it through `dashboardRead`.
export function cycleFileRead(
  address: string,
  scope: string,
  filePath: string,
): ReadDescriptor<ReadAnswers["cycle-file"]> {
  return read("cycle-file", readUrl("cycle-file", { address }, { scope, path: filePath }));
}

export function roundRead(address: string, round: number, at: number | null = null): ReadDescriptor<ReadAnswers["cycle-round"]> {
  const url = readUrl("cycle-round", { address, round_num: String(round) }, at == null ? {} : { at: String(at) });
  // In flight it moves with its store. Filed, it is final: its rows re-read the archive
  // (`closed_rounds.py::walked_rows`), so no close stamps it, and a live store's version moves per tick.
  return { ...read("cycle-round", url), auth: true, subject: STORES, final: (view) => !view.unfiled };
}

export function roundAuditRead(address: string, round: number): ReadDescriptor<ReadAnswers["cycle-round-audit"]> {
  return read("cycle-round-audit", readUrl("cycle-round-audit", { address, round_num: String(round) }));
}

// A TOP-LEVEL cycle's files: an inner one's live under its `.inner/`.
export function filesRead(address: string): ReadDescriptor<ReadAnswers["cycle-files"]> {
  return read("cycle-files", readUrl("cycle-files", { address }));
}

export interface CellsFilter {
  candidateId?: string | undefined;
  round?: number | undefined;
  status?: CellStatus | undefined;
}

export function cellsRead(
  name: string,
  address: string,
  scope: HardSamplesScope,
  // Null is the dataset's `CampaignConfig.hard_sample_order`; label from the echo.
  order: HardSampleOrder | null,
  filter: CellsFilter = {},
  // The server replays the CYCLE scope alone and refuses `at` elsewhere.
  at: number | null,
): ReadDescriptor<ReadAnswers["dataset-cells"] | null> {
  const params = new URLSearchParams({ limit: "1000", address });
  if (filter.candidateId) params.set("candidate_id", filter.candidateId);
  if (filter.round != null) params.set("round", String(filter.round));
  if (filter.status) params.set("status", filter.status);
  // A re-ranked, re-scoped or replayed slice still in flight dims this one rather than blanking.
  const keep = readUrl("dataset-cells", { name }, params);
  params.set("scope", scope);
  if (order) params.set("order", order);
  if (at != null && scope === "cycle") params.set("at", String(at));
  return {
    ...read<"dataset-cells", ReadAnswers["dataset-cells"] | null>("dataset-cells", readUrl("dataset-cells", { name }, params)),
    // A 404 is an honest empty, answered null: no pooled slice exists before the first round closes.
    expects: "gone",
    subject: STORES,
    keep,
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
  const res = await door.ask<DashboardBody>(asked, etag, signal, subject);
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
    return door.ask<DashboardBody>(url, null, signal, subject);
  }
  return { ...res, data: { ...dash, rounds: held.rounds, line: [...held.line, ...dash.line] } };
}

// `at` is a leaf-cycle ledger offset (`StepFacts.offset`); `samples` the pinned sample set each
// arm's served overlap is read on (`LineArm.overlap`).
export function dashboardRead(
  address: string,
  at: number | null,
  samples: readonly number[] | null,
): ReadDescriptor<ServedDashboard, DashboardBody> {
  const query: Record<string, string> = {};
  if (at != null) query.at = String(at);
  if (samples && samples.length > 0) query.samples = samples.join(",");
  const url = readUrl("cycle-dashboard", { address }, query);
  return {
    ...read("cycle-dashboard", url),
    load: (signal, etag, subject) => loadDashboard(url, etag, signal, subject),
    auth: true,
    // A warming cycle has no dashboard yet.
    accept: (body): body is ServedDashboard => "series_version" in body,
    // Moving the viewed moment keeps the unit's last snapshot rather than blanking the page.
    keep: readUrl("cycle-dashboard", { address }),
    // Its run state reads the account's inbox (a pause asked).
    subject: [STORES, ACCOUNT],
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

// A READ whose subject will not fit in a URL, so it mints no `Idempotency-Key`.
async function readByPost<T>(address: string, body: unknown, signal: AbortSignal): Promise<T> {
  const init = { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal };
  return JSON.parse((await door.send(address, init)).text) as T;
}

export type ForkAsk = Omit<CommandPayloads["fork-cycle"], "address">;

// A read despite the POST: its subject is a fork asked as the editor holds it, which exists nowhere on disk yet.
export function forkPreviewRead(address: string, ask: ForkAsk): ReadDescriptor<ReadAnswers["cycle-fork-preview"]> {
  const url = readUrl("cycle-fork-preview", { address });
  return {
    kind: "cycle-fork-preview",
    id: `${url}${SEP}${JSON.stringify(ask)}`,
    load: async (signal) => ({
      kind: "ok",
      data: await readByPost<ReadAnswers["cycle-fork-preview"]>(url, ask, signal),
      validator: null,
    }),
  };
}

// `read_params.py::StartPreviewParams`'s body: the launch's own fields, and the arms it starts in place of one campaign.
export type StartAsk = Omit<CommandPayloads["start-checkin"], "draft_id" | "head_to_head"> & {
  arms: NonNullable<CommandPayloads["start-checkin"]["head_to_head"]>["arms"];
  head_to_head_id?: string;
};

// A read despite the POST: the press a draft's Start posts and its price, nothing started; the draft moves it.
export function startPreviewRead(draftId: string, ask: StartAsk): ReadDescriptor<ReadAnswers["draft-start-preview"]> {
  const url = readUrl("draft-start-preview", { draft_id: draftId });
  return {
    kind: "draft-start-preview",
    id: `${url}${SEP}${JSON.stringify(ask)}`,
    subject: ACCOUNT,
    load: async (signal) => ({
      kind: "ok",
      data: await readByPost<ReadAnswers["draft-start-preview"]>(url, ask, signal),
      validator: null,
    }),
  };
}

// The evidence subject an entry serves, a line's its leader's (`facts.live_cycle`): never the campaign's
// origin, which is what a `campaign:` subject reads. Null where it serves none.
export function servedSubject(entry: HierarchyEntry | undefined): string | null {
  if (entry?.entry_kind === "campaign") return servedSubject(entry.children.find((c) => c.address === entry.facts.live_cycle));
  return entry?.entry_kind === "cycle" || entry?.entry_kind === "candidate" ? entry.facts.subject : null;
}

// A pin's evidence subject, byte-exact with the served `SubjectReading.key`: its entry's, then its mask,
// `;lens=` before `;samples=`.
export function pinSubject(subject: string, { lens, samples }: Pin): string {
  const mask = [lens ? `${LENS}=${lens}` : "", samples?.length ? `samples=${[...samples].sort((a, b) => a - b).join(",")}` : ""];
  return [subject, ...mask.filter(Boolean)].join(";");
}

// What a pinned address serves as its subject, or the sentence its read refused it with.
export type PinnedEntry = { subject: string | null; refused: string | null };

// The pinned entries no tree on screen holds, by address: a line's follows its leader, any other never moves.
export function pinnedRead(addresses: readonly string[]): ReadDescriptor<ReadonlyMap<string, PinnedEntry>> {
  const sorted = [...addresses].sort();
  const isPinned = (e: HierarchyEntry): e is RunEntry | HierarchyCandidate => isRun(e) || e.entry_kind === "candidate";
  return {
    kind: "pinned",
    id: `pinned\x1f${sorted.join("\x1e")}`,
    auth: true,
    subject: STORES,
    final: () => sorted.every(namesCycle),
    keep: "pinned",
    load: async (signal) => {
      const load = async (address: string): Promise<[string, PinnedEntry]> => {
        try {
          const entry = await readThrough(entryAt(address, new URLSearchParams(), isPinned), signal);
          return [address, { subject: servedSubject(entry), refused: null }];
        } catch (e) {
          const kind = failureKind(e);
          if (signal.aborted || failurePasses(kind)) throw e;
          reportIncident(e, { surface: "pinned", address });
          return [address, { subject: null, refused: operatorMessage(e, kind) }];
        }
      };
      return { kind: "ok", data: new Map(await Promise.all(sorted.map(load))), validator: null };
    },
  };
}

// The lens's one name on the wire: a subject's `;lens=` segment and a tree read's `?lens=`.
const LENS = "lens";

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
    // The subject whose evaluator grades the read; another evaluator's subject reads unread.
    gradedBy?: string;
  },
  live: boolean,
): ReadDescriptor<ReadAnswers["evidence"]> {
  const qs = new URLSearchParams([...subjects].sort().map((s) => ["subject", s]));
  // A refused metric or grid keeps the same subjects' last reading.
  const keep = readUrl("evidence", {}, qs);
  if (opts.gradedBy) qs.set("graded_by", opts.gradedBy);
  if (opts.ranking) qs.set("ranking", "true");
  if (opts.winnerChain) qs.set("winner_chain", "true");
  if (opts.config) qs.set("config", "true");
  if (opts.metric) qs.set("metric", opts.metric);
  if (opts.grid) qs.set("grid", opts.grid);
  return {
    ...read("evidence", readUrl("evidence", {}, qs)),
    // Only while a measured cycle is attached: a settled one's answer stands.
    ...(live ? { subject: STORES } : {}),
    keep,
  };
}

// `lens` is `evaluator:<name>=<expression>` or `abort:<variant>`; `samples` is ignored under `abort:`.
export interface SubtreeMask {
  lens: string | null;
  samples: readonly number[] | null;
}

// `cycle` owns the ledger `at` is an offset into: the viewed leaf, not the campaign's root.
export interface SubtreeMoment {
  at: number;
  cycle: string;
}

// The entry at `address` with every level under it, as *is* takes it; any other level there is a failed read.
function entryAt<E extends HierarchyEntry>(
  address: string,
  params: URLSearchParams,
  is: (entry: HierarchyEntry) => entry is E,
): ReadDescriptor<E> {
  const entry = read("hierarchy-subtree", readUrl("hierarchy-subtree", { address }, params));
  return {
    id: entry.id,
    kind: entry.kind,
    auth: true,
    // Its family spans the inner stores under it; its run states read the account's inbox.
    subject: STORES_AND_ACCOUNT,
    load: async (signal, validator, subject) => {
      const res = await entry.load(signal, validator, subject);
      if (res.kind === "not_modified") return res;
      // The address named a level this read does not serve: a verdict, never a retried outage.
      if (!is(res.data)) throw new InvalidInputError(`not what this address was read for: ${res.data.entry_kind}`);
      return { ...res, data: res.data };
    },
  };
}

const isRun = (e: HierarchyEntry): e is RunEntry => e.entry_kind === "campaign" || e.entry_kind === "cycle";
const isCampaign = (e: HierarchyEntry): e is HierarchyCampaign => e.entry_kind === "campaign";

// A campaign or a cycle no listing of the caller's holds; a cycle is asked once, for the places it was minted
// under, which never move.
export function entryRead(address: string): ReadDescriptor<RunEntry> {
  return { ...entryAt(address, new URLSearchParams(), isRun), final: (entry) => entry.entry_kind === "cycle" };
}

// The campaign at `address` with every level under it.
export function subtreeRead(
  address: string,
  mask: SubtreeMask | null,
  moment: SubtreeMoment | null,
): ReadDescriptor<HierarchyCampaign> {
  const params = new URLSearchParams();
  if (mask?.lens) params.set(LENS, mask.lens);
  if (mask?.samples && mask.samples.length > 0) params.set("samples", mask.samples.join(","));
  if (moment) {
    params.set("at", String(moment.at));
    params.set("at_cycle", moment.cycle);
  }
  // A mask or moment re-keys the read; the campaign's last tree stands meanwhile.
  return { ...entryAt(address, params, isCampaign), keep: readUrl("hierarchy-subtree", { address }) };
}

// A cycle's steps, windowed newest-first, delivered oldest-first; `before` is a prior `cursor_prev`.
// The head window moves with the cycle's family; a page never moves and reads once.
export function stepsRead(address: string, limit: number, before: string | null): ReadDescriptor<HierarchySteps> {
  const params = new URLSearchParams({ limit: String(limit) });
  if (before) params.set("before", before);
  return {
    ...read("hierarchy-steps", readUrl("hierarchy-steps", { address }, params)),
    auth: true,
    ...(before === null ? { subject: STORES } : {}),
  };
}

// The windows before `anchor` (a served `cursor_prev`), as one body oldest-first, each page its own
// `stepsRead`: `pages` of them, or back to the step (`newerThan`, an address) a page already shows,
// which it leaves out — so a moved head meets the pages without moving them.
export function earlierStepsRead(
  address: string,
  limit: number,
  anchor: string,
  upTo: { pages: number } | { newerThan: string },
): ReadDescriptor<HierarchySteps> {
  const newerThan = "newerThan" in upTo ? upTo.newerThan : null;
  const pages = "pages" in upTo ? upTo.pages : Infinity;
  return {
    kind: "earlier-steps",
    id: `earlier-steps${SEP}${address}${SEP}${anchor}${SEP}${newerThan ?? pages}`,
    auth: true,
    // One more page asked keeps the pages shown; a moved head keeps the bridge to the same step.
    keep: `earlier-steps${SEP}${address}${SEP}${newerThan === null ? anchor : `to${SEP}${newerThan}`}`,
    load: async (signal) => {
      let steps: HierarchySteps["steps"] = [];
      let cursor: string | null = anchor;
      for (let page = 0; page < pages && cursor !== null; page++) {
        const window: HierarchySteps = await readThrough(stepsRead(address, limit, cursor), signal);
        const met = window.steps.findIndex((s) => s.address === newerThan);
        steps = [...window.steps.slice(met + 1), ...steps];
        cursor = met >= 0 ? null : window.cursor_prev;
      }
      return { kind: "ok", data: { steps, cursor_prev: cursor }, validator: null };
    },
  };
}
