import { InvalidInputError, door, failureKind, failurePasses } from "./client";
import { operatorMessage } from "./errors";
import { read, readUrl, type ReadInputs } from "./reads";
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
import type {
  NestedPipelineRef,
  ExportTier,
  DatasetPipelineResponse,
  HierarchyCampaign,
  HierarchyCandidate,
  HierarchyEntry,
  RunElements,
  RunEntry,
  ServedDashboard,
  WarmingDashboard,
  ReadAnswers,
  ReadQueries,
} from "./types";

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
  slice: Pick<ReadInputs<"dataset-cells">, "address" | "candidate_id" | "round">,
  // A null order is the dataset's `CampaignConfig.hard_sample_order`; label from the echo.
  { scope, order }: Required<Pick<ReadInputs<"dataset-cells">, "scope" | "order">>,
): ReadDescriptor<ReadAnswers["dataset-cells"]> {
  const asked = { name, limit: 1000, ...slice };
  return {
    ...read("dataset-cells", { ...asked, scope, order }),
    // A re-ranked or re-scoped slice still in flight dims this one rather than blanking.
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
  const asked = held ? `${url}${url.includes("?") ? "&" : "?"}series=${encodeURIComponent(held.version)}` : url;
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

// `samples` the picked ones (`Candidate.overlap`).
export function dashboardRead(
  address: string,
  samples: readonly number[] | null,
): ReadDescriptor<ServedDashboard, DashboardBody> {
  const asked = { address, samples: samples?.join(",") || null };
  const url = readUrl("cycle-dashboard", asked);
  return {
    ...read("cycle-dashboard", asked),
    load: (signal, etag) => loadDashboard(url, etag, signal),
    // A warming cycle has no dashboard yet.
    accept: (body): body is ServedDashboard => "series_version" in body,
    // Moving the picked samples keeps the unit's last snapshot rather than blanking the page.
    keep: readUrl("cycle-dashboard", { address }),
  };
}

// The address an entry is read as evidence at, a line's its leader's (`facts.live_cycle`): a campaign's own
// reads its origin. Null where it has none.
export function servedSubject(entry: HierarchyEntry | undefined): string | null {
  if (entry?.entry_kind === "campaign") return entry.facts.live_cycle;
  return entry?.entry_kind === "cycle" || entry?.entry_kind === "candidate" ? entry.address : null;
}

// A pin's evidence subject, byte-exact with the served `SubjectReading.key`.
export function pinSubject(subject: string, { samples }: Pin): string {
  return samples?.length ? `${subject};samples=${sampleSet(samples).join(",")}` : subject;
}

// What a pinned address serves as its subject and is called, or the sentence its read refused it with.
export type PinnedEntry = { subject: string | null; label: string | null; refused: string | null };

// One answer of several addresses, each `ask`ed on its own: what it `told`, or what `refused` makes of one refused for
// good; one that may pass fails the whole.
function eachRead<D, T>(
  kind: string,
  addresses: readonly string[],
  ask: (address: string) => ReadDescriptor<D>,
  told: (data: D) => T,
  refused: (sentence: string) => T,
): ReadDescriptor<ReadonlyMap<string, T>> {
  const sorted = [...new Set(addresses)].sort();
  return {
    kind,
    id: `${kind}\x1f${sorted.join("\x1e")}`,
    keep: kind,
    load: async (signal) => {
      const load = async (address: string): Promise<Answer<[string, T]>> => {
        try {
          const { data, stood } = await answerThrough(ask(address), signal);
          return { data: [address, told(data)], stood };
        } catch (e) {
          const failed = failureKind(e);
          if (signal.aborted || failurePasses(failed)) throw e;
          reportIncident(e, { surface: kind, address });
          return { data: [address, refused(operatorMessage(e, failed))], stood: null };
        }
      };
      const parts = await Promise.all(sorted.map(load));
      const stood = stoodOnAll(parts.map((part) => part.stood));
      return { kind: "ok", data: new Map(parts.map((part) => part.data)), validator: null, ...(stood && { stood }) };
    },
  };
}

// The pinned entries no tree on screen holds, by address: a line's follows its leader, any other never moves.
export function pinnedRead(addresses: readonly string[]): ReadDescriptor<ReadonlyMap<string, PinnedEntry>> {
  const isPinned = (e: HierarchyEntry): e is RunEntry | HierarchyCandidate => isRun(e) || e.entry_kind === "candidate";
  return {
    ...eachRead<RunEntry | HierarchyCandidate, PinnedEntry>(
      "pinned",
      addresses,
      (address) => entryAt({ address }, isPinned),
      (entry) => ({ subject: servedSubject(entry), label: entry.label, refused: null }),
      (refused) => ({ subject: null, label: null, refused }),
    ),
    final: () => addresses.every(namesCycle),
  };
}

// What the candidates of each cycle are made of, by the cycle's address; null where its read is refused.
export const elementsRead = (cycles: readonly string[]): ReadDescriptor<ReadonlyMap<string, RunElements | null>> =>
  eachRead<RunElements, RunElements | null>("elements", cycles, (address) => read("cycle-elements", { address }), (run) => run, () => null);

// What is known of each subject, a column each in the order asked; the last answer stands until the next one's.
export const factsRead = (subject: readonly string[]): ReadDescriptor<ReadAnswers["subject-facts"]> => ({
  ...read("subject-facts", { subject: [...subject] }),
  keep: "subject-facts",
});

// Subjects are sorted into the id, so one selection is one read whatever order it was picked in.
// Built whole on each ask, so it follows its moves only while a measured cycle is live (`live`).
export function evidenceRead(
  subjects: readonly string[],
  // `graded_by`: the subject whose evaluator grades the read; another evaluator's subject reads unread.
  opts: Pick<ReadQueries["evidence"], "ranking" | "winner_chain" | "metric" | "grid" | "graded_by">,
  live: boolean,
): ReadDescriptor<ReadAnswers["evidence"]> {
  const subject = [...subjects].sort();
  return {
    ...read("evidence", { subject, ...opts, metric: opts.metric || null }),
    ...(live ? {} : { final: () => true }),
    // A refused metric or grid keeps the same subjects' last reading.
    keep: readUrl("evidence", { subject }),
  };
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

// The campaign at `address` with every level under it; `lens` is `evaluator:<name>=<expression>`.
export function subtreeRead(address: string, lens: string | null): ReadDescriptor<HierarchyCampaign> {
  return {
    ...entryAt({ address, lens }, isCampaign),
    // A lens re-keys the read; the campaign's last tree stands meanwhile.
    keep: readUrl("hierarchy-subtree", { address }),
  };
}
