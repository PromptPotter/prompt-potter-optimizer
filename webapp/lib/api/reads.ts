import { door } from "./client";
import type { ReadDescriptor } from "../read-cache";
import {
  type HealthResponse,
  READ_ROUTES,
  type CommandPayloads,
  type ReadAnswers,
  type ReadKind,
  type ReadQueries,
} from "./types";

const enc = encodeURIComponent;

// The `{slot}` names a served route declares (`{name:path}` names `name`).
type SlotsOf<R extends string> = R extends `${string}{${infer S}}${infer Rest}`
  ? (S extends `${infer N}:path` ? N : S) | SlotsOf<Rest>
  : never;

type QueryOf<K> = K extends keyof ReadQueries ? ReadQueries[K] : unknown;

// What a read is asked with: its route's slots and its query, an omittable one null where it is not asked.
export type ReadInputs<K extends ReadKind> = Record<SlotsOf<(typeof READ_ROUTES)[K]>, string | number> & {
  [F in keyof QueryOf<K>]: QueryOf<K>[F] | (object extends Pick<QueryOf<K>, F> ? null | undefined : never);
};

// The body of each read whose subject exists nowhere on disk yet: a press asked as its form holds it, nothing started.
interface ReadAsks {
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
  // In flight it moves with its store. Filed, it is final: its rows re-read the archive
  // (`closed_rounds.py::walked_rows`), so no close stamps it, and a live store's version moves per tick.
  "cycle-round": { final: (view) => !view.unfiled },
  "cycle-round-audit": once,
  "cycle-file": once,
  "cycle-files": once,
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
    id: ask === undefined ? url : `${url}\x1f${JSON.stringify(ask)}`,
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
