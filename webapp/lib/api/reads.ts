import { InvalidInputError, door, failureKind, failurePasses } from "./client";
import { operatorMessage } from "./errors";
import { reportIncident } from "../diagnostics";
import { namesCycle, sampleSet, type Pin } from "../address";
import {
  answerThrough,
  heldRead,
  readThrough,
  stoodOnAll,
  type Answer,
  type ReadDescriptor,
  type ReadResult,
} from "../read-cache";
import type { StartCheckinOptions } from "./commands";
import {
  type NestedPipelineRef,
  type ExportTier,
  type HealthResponse,
  type DatasetPipelineResponse,
  type HierarchyCampaign,
  type HierarchyCandidate,
  type HierarchyEntry,
  type HierarchySteps,
  type RunEntry,
  type ServedDashboard,
  type WarmingDashboard,
  READ_ROUTES,
  type CommandPayloads,
  type ReadAnswers,
  type ReadKind,
  type ReadQueries,
} from "./types";

const SEP = "\x1f";
const enc = encodeURIComponent;

// The `{slot}` names a served route declares (`{name:path}` names `name`).
type SlotsOf<R extends string> = R extends `${string}{${infer S}}${infer Rest}`
  ? (S extends `${infer N}:path` ? N : S) | SlotsOf<Rest>
  : never;

type QueryOf<K> = K extends keyof ReadQueries ? ReadQueries[K] : unknown;

// What a read is asked with: its route's slots and its query, an omittable one null where it is not asked.
type ReadInputs<K extends ReadKind> = Record<SlotsOf<(typeof READ_ROUTES)[K]>, string | number> & {
  [F in keyof QueryOf<K>]: QueryOf<K>[F] | (object extends Pick<QueryOf<K>, F> ? null | undefined : never);
};

export type ForkAsk = Omit<CommandPayloads["fork-cycle"], "address">;

// The body of each read whose subject exists nowhere on disk yet: a press asked as its form holds it, nothing started.
interface ReadAsks {
  "cycle-fork-preview": ForkAsk;
  "draft-start-preview": StartCheckinOptions;
  "start-preview": CommandPayloads["mint-campaign"];
}

type ReadArgs<K extends ReadKind> = K extends keyof ReadAsks
  ? [inputs: ReadInputs<K>, ask: ReadAsks[K]]
  : object extends ReadInputs<K>
    ? [inputs?: ReadInputs<K>]
    : [inputs: ReadInputs<K>];

// A read's address: its served route with each slot percent-encoded whole, then its query sorted by name, a
// list repeated in the order given.
export function readUrl<K extends ReadKind>(kind: K, inputs: ReadInputs<K>): string {
  const query = new Map<string, unknown>(Object.entries(inputs));
  const route = READ_ROUTES[kind].replace(/\{(\w+)(?::path)?\}/g, (_, slot: string) => {
    const filled = enc(String(query.get(slot)));
    query.delete(slot);
    return filled;
  });
  const q = new URLSearchParams([...query].flatMap(([name, value]) => [value ?? []].flat().map((one) => [name, String(one)])));
  q.sort();
  return `${route}${q.size > 0 ? `?${q}` : ""}`;
}

// A pane that reads once a mount, whatever moves.
const once = { final: () => true };
// A 404 is an honest empty, answered null.
const gone = { expects: "gone" } as const;

// What a kind has of its own.
const KINDS = {
  me: { open: true },
  // Its reader holds no `account.tokens`.
  "api-tokens": gone,
  // Its cells are not there, or another account's.
  "dataset-cells": gone,
  // In flight it moves with its store. Filed, it is final: its rows re-read the archive
  // (`closed_rounds.py::walked_rows`), so no close stamps it, and a live store's version moves per tick.
  "cycle-round": { final: (view) => !view.unfiled },
  "cycle-round-audit": once,
  "cycle-file": once,
  "cycle-files": once,
  "cycle-fork-preview": once,
  answer: once,
  "campaign-storage": once,
  "workspace-storage": once,
} satisfies { [K in keyof ReadAnswers]?: Pick<ReadDescriptor<ReadAnswers[K]>, "open" | "final"> & Partial<typeof gone> };

type AnswerOf<K extends keyof ReadAnswers> =
  | ReadAnswers[K]
  | (K extends keyof typeof KINDS ? ((typeof KINDS)[K] extends typeof gone ? null : never) : never);

// A served read by its kind: revalidated by the ETag its last answer carried, and standing on what that answer
// said it folded, which no line here names. A `POST` row's body is a part of its id.
export function read<K extends keyof ReadAnswers>(kind: K, ...args: ReadArgs<K>): ReadDescriptor<AnswerOf<K>> {
  const [inputs = {} as ReadInputs<K>, ask] = args as [ReadInputs<K>?, object?];
  const url = readUrl(kind, inputs);
  const own: Partial<Record<ReadKind, object>> = KINDS;
  return {
    id: ask === undefined ? url : `${url}${SEP}${JSON.stringify(ask)}`,
    kind,
    load: (signal, etag) => door.ask(url, etag, signal, ask),
    ...own[kind],
  };
}

// An account-level command's scope (`useCommand`).
export const ACCOUNT = "account";

export function healthRead(): ReadDescriptor<HealthResponse> {
  // No session row serves the public probe: asked once, answered whole.
  const url = "/health";
  return {
    id: url,
    kind: "health",
    open: true,
    load: async (signal) => {
      const res = await door.ask<HealthResponse>(url, null, signal);
      return res.kind === "ok" ? { ...res, validator: null, stood: {} } : res;
    },
  };
}

// Each root's own answer, in the order named: one that failed carries its failure, what it nests unknown.
export function nestedPipelinesRead(
  roots: NestedPipelineRef[],
): ReadDescriptor<ReadResult<DatasetPipelineResponse>[]> {
  return {
    kind: "nested-pipelines",
    id: `nested-pipelines\x1f${roots.map((r) => `${r.node}>${r.dataset}`).join("\x1e")}`,
    load: async (signal) => {
      const data: ReadResult<DatasetPipelineResponse>[] = [];
      for (const { dataset } of roots) {
        try {
          data.push(heldRead(await readThrough(read("dataset-pipeline", { name: dataset }), signal)));
        } catch (e) {
          if (signal.aborted) throw e;
          const kind = failureKind(e);
          reportIncident(e, { surface: "nested-pipelines", address: dataset });
          data.push({ status: "failed", failure: { kind, message: operatorMessage(e, kind) }, kept: null });
        }
      }
      return { kind: "ok", data, validator: null, stood: {} };
    },
  };
}

// One reading of the cycle per tier, serialized by the server for every surface.
// Null where no link can leave this page.
export function exportUrl(address: string, tier: ExportTier): string | null {
  return door.href(readUrl("cycle-export", { address, tier }));
}

export async function exportText(address: string, tier: ExportTier): Promise<string> {
  return (await door.send(readUrl("cycle-export", { address, tier }))).text;
}

export function cellsRead(
  name: string,
  slice: Pick<ReadInputs<"dataset-cells">, "address" | "candidate_id" | "round" | "status">,
  // A null order is the dataset's `CampaignConfig.hard_sample_order`; label from the echo.
  { scope, order, at }: Required<Pick<ReadInputs<"dataset-cells">, "scope" | "order" | "at">>,
): ReadDescriptor<ReadAnswers["dataset-cells"] | null> {
  const asked = { name, limit: 1000, ...slice };
  return {
    // The server replays the CYCLE scope alone and refuses `at` elsewhere.
    ...read("dataset-cells", { ...asked, scope, order, at: scope === "cycle" ? at : null }),
    // A re-ranked, re-scoped or replayed slice still in flight dims this one rather than blanking.
    keep: readUrl("dataset-cells", asked),
  };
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

async function loadDashboard(url: string, etag: string | null, signal: AbortSignal) {
  const held = heldSeries.get(url);
  const asked = held ? `${url}${url.includes("?") ? "&" : "?"}series=${enc(held.version)}` : url;
  const res = await door.ask<DashboardBody>(asked, etag, signal);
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
    return door.ask<DashboardBody>(url, null, signal);
  }
  return { ...res, data: { ...dash, rounds: held.rounds, line: [...held.line, ...dash.line] } };
}

// `at` is a leaf-cycle ledger offset (`StepFacts.offset`); `samples` the picked ones
// (`ServedDashboard.compared`).
export function dashboardRead(
  address: string,
  at: number | null,
  samples: readonly number[] | null,
): ReadDescriptor<ServedDashboard, DashboardBody> {
  const asked = { address, at, samples: samples?.join(",") || null };
  const url = readUrl("cycle-dashboard", asked);
  return {
    ...read("cycle-dashboard", asked),
    load: (signal, etag) => loadDashboard(url, etag, signal),
    // A warming cycle has no dashboard yet.
    accept: (body): body is ServedDashboard => "series_version" in body,
    // Moving the viewed moment keeps the unit's last snapshot rather than blanking the page.
    keep: readUrl("cycle-dashboard", { address }),
  };
}

// The address an entry is read as evidence at, a line's its leader's (`facts.live_cycle`): a campaign's own
// reads its origin. Null where it has none.
export function servedSubject(entry: HierarchyEntry | undefined): string | null {
  if (entry?.entry_kind === "campaign") return entry.facts.live_cycle;
  return entry?.entry_kind === "cycle" || entry?.entry_kind === "candidate" ? entry.address : null;
}

// A pin's evidence subject, byte-exact with the served `SubjectReading.key`: its address, then its mask,
// `;lens=` before `;samples=`.
export function pinSubject(subject: string, { lens, samples }: Pin): string {
  const mask = [lens ? `lens=${lens}` : "", samples?.length ? `samples=${sampleSet(samples).join(",")}` : ""];
  return [subject, ...mask.filter(Boolean)].join(";");
}

// What a pinned address serves as its subject and is called, or the sentence its read refused it with.
export type PinnedEntry = { subject: string | null; label: string | null; refused: string | null };

// The pinned entries no tree on screen holds, by address: a line's follows its leader, any other never moves.
export function pinnedRead(addresses: readonly string[]): ReadDescriptor<ReadonlyMap<string, PinnedEntry>> {
  const sorted = [...addresses].sort();
  const isPinned = (e: HierarchyEntry): e is RunEntry | HierarchyCandidate => isRun(e) || e.entry_kind === "candidate";
  return {
    kind: "pinned",
    id: `pinned\x1f${sorted.join("\x1e")}`,
    final: () => sorted.every(namesCycle),
    keep: "pinned",
    load: async (signal) => {
      const load = async (address: string): Promise<Answer<[string, PinnedEntry]>> => {
        try {
          const { data, stood } = await answerThrough(entryAt({ address }, isPinned), signal);
          return { data: [address, { subject: servedSubject(data), label: data.label, refused: null }], stood };
        } catch (e) {
          const kind = failureKind(e);
          if (signal.aborted || failurePasses(kind)) throw e;
          reportIncident(e, { surface: "pinned", address });
          return { data: [address, { subject: null, label: null, refused: operatorMessage(e, kind) }], stood: null };
        }
      };
      const parts = await Promise.all(sorted.map(load));
      const stood = stoodOnAll(parts.map((part) => part.stood));
      return { kind: "ok", data: new Map(parts.map((part) => part.data)), validator: null, ...(stood && { stood }) };
    },
  };
}

// Subjects are sorted into the id, so one selection is one read whatever order it was picked in.
// Built whole on each ask, so it follows its moves only while a measured cycle is live (`live`).
export function evidenceRead(
  subjects: readonly string[],
  // `graded_by`: the subject whose evaluator grades the read; another evaluator's subject reads unread.
  opts: Pick<ReadQueries["evidence"], "ranking" | "winner_chain" | "config" | "metric" | "grid" | "graded_by">,
  live: boolean,
): ReadDescriptor<ReadAnswers["evidence"]> {
  const subject = [...subjects].sort();
  return {
    ...read("evidence", { subject, ...opts, metric: opts.metric || null }),
    ...(live ? {} : once),
    // A refused metric or grid keeps the same subjects' last reading.
    keep: readUrl("evidence", { subject }),
  };
}

// `cycle` owns the ledger `at` is an offset into: the viewed leaf, not the campaign's root.
export interface SubtreeMoment {
  at: number;
  cycle: string;
}

// The entry *asked* for with every level under it, as *is* takes it; any other level there is a failed read.
function entryAt<E extends HierarchyEntry>(
  asked: ReadInputs<"hierarchy-subtree">,
  is: (entry: HierarchyEntry) => entry is E,
): ReadDescriptor<E> {
  const entry = read("hierarchy-subtree", asked);
  return {
    id: entry.id,
    kind: entry.kind,
    load: async (signal, validator) => {
      const res = await entry.load(signal, validator);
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
  return { ...entryAt({ address }, isRun), final: (entry) => entry.entry_kind === "cycle" };
}

// The campaign at `address` with every level under it; `lens` is `evaluator:<name>=<expression>` or `abort:<variant>`.
export function subtreeRead(
  address: string,
  lens: string | null,
  moment: SubtreeMoment | null,
): ReadDescriptor<HierarchyCampaign> {
  return {
    ...entryAt({ address, lens, at: moment?.at, at_cycle: moment?.cycle }, isCampaign),
    // A lens or moment re-keys the read; the campaign's last tree stands meanwhile.
    keep: readUrl("hierarchy-subtree", { address }),
  };
}

// The windows before `anchor` (a served `cursor_prev`), as one body oldest-first, each page its own
// `hierarchy-steps` read: `pages` of them, or back to the step (`newerThan`, an address) a page already shows,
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
    // One more page asked keeps the pages shown; a moved head keeps the bridge to the same step.
    keep: `earlier-steps${SEP}${address}${SEP}${newerThan === null ? anchor : `to${SEP}${newerThan}`}`,
    load: async (signal) => {
      let steps: HierarchySteps["steps"] = [];
      let cursor: string | null = anchor;
      let unreadable_inner: HierarchySteps["unreadable_inner"] = [];
      for (let page = 0; page < pages && cursor !== null; page++) {
        const window: HierarchySteps = await readThrough(read("hierarchy-steps", { address, limit, before: cursor }), signal);
        const met = window.steps.findIndex((s) => s.address === newerThan);
        steps = [...window.steps.slice(met + 1), ...steps];
        cursor = met >= 0 ? null : window.cursor_prev;
        ({ unreadable_inner } = window);
      }
      return { kind: "ok", data: { steps, cursor_prev: cursor, unreadable_inner }, validator: null, stood: {} };
    },
  };
}
