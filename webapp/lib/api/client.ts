import {
  FAILURE_KINDS,
  FEED_VERSIONS_HEADER,
  SERVED_CONTRACT,
  type ErrorEnvelope,
  type FailureKind,
  type FeedVersion,
  type NextAct,
  type Refusal,
} from "@/lib/api/types";

export const API = "/api/v1";

let serverMovedOn = false;

export function buildIsStale(): boolean {
  return serverMovedOn;
}

// Every answer and every stream frame names the contract it was served under; one other than this
// tab's is only noted, never acted on here: a reload would drop an ingest draft or a command in flight.
export function noteServedContract(serving: string | null): void {
  if (serving && serving !== SERVED_CONTRACT) serverMovedOn = true;
}

// The HTTP door's one request: every call is uncached, and every answer is checked against the
// contract this tab was built against.
async function send(url: string, init: RequestInit = {}): Promise<Response> {
  const r = await fetch(url, { cache: "no-store", ...init });
  noteServedContract(r.headers.get("X-Served-Contract"));
  return r;
}

// `status` is null where the door that refused speaks no HTTP; `errorId` greps the server log line (`main.py::_error_response`).
export class ApiError extends Error {
  constructor(
    readonly status: number | null,
    readonly url: string,
    readonly code: string | null = null,
    readonly errorId: string | null = null,
    readonly details: Record<string, unknown> | null = null,
    readonly serverMessage: string | null = null,
    readonly nextActs: readonly NextAct[] = [],
    readonly notes: readonly string[] = [],
  ) {
    super(serverMessage ?? `${status ?? "refused"} ${url}`);
    this.name = "ApiError";
  }
}

export type { FailureKind };

// A read refused client-side because the answer is not the kind it serves: no server said it.
export class InvalidInputError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "InvalidInputError";
  }
}

// The words of a host that let no call through: no server said them, and asking again meets them again.
export class DeclinedError extends ApiError {
  constructor(url: string, words: string) {
    super(null, url, null, null, null, words || null);
    this.name = "DeclinedError";
  }
}

export function failureKind(e: unknown): FailureKind {
  if (e instanceof DeclinedError) return "refused";
  if (e instanceof InvalidInputError) return "invalid";
  // An answer carrying no code is no answer of this server (`toApiError`): a proxy's, unreachable.
  if (!(e instanceof ApiError) || e.code === null) return "transient";
  const kind = FAILURE_KINDS[e.code];
  // A code this bundle was not built with: the server moved on (`buildIsStale`), and its no passes
  // to the reload that knows it.
  if (kind === undefined) return "transient";
  return kind;
}

// The failures that pass, saying nothing of the address or the session: the server unreachable,
// its throttle. Any other kind the server would repeat; a 404 the cache alone re-asks, until its
// gone verdict (`read-cache.ts::GONE_CONFIRM_LIMIT`).
export function failurePasses(kind: FailureKind): boolean {
  return kind === "transient" || kind === "throttled";
}

// The ONE envelope parser, reads and writes alike, over the refusal's body. A proxy 502 or a
// missing-page 404 answers something else, which carries no `next_acts`; HTTP alone stamps an `error_id`.
export function toApiError(status: number | null, url: string, body: unknown): ApiError {
  if (typeof body !== "object" || body === null || !("next_acts" in body)) return new ApiError(status, url);
  const { code, error_id = null, details, message, next_acts, notes } = body as Refusal & Partial<Pick<ErrorEnvelope, "error_id">>;
  // An empty sentence is no sentence: `operatorMessage` falls back to the kind's.
  return new ApiError(status, url, code, error_id, details, message || null, next_acts, notes);
}

// Each feed subject a read's answer stood on, or a command's write produced, at its version
// (`FEED_VERSIONS_HEADER`).
export type FeedVersions = Readonly<Record<string, FeedVersion>>;

// `stood` is absent where the answer said none: unknown, never "stands on nothing" (`{}`).
export type Conditional<T> =
  | { kind: "ok"; data: T; validator: string | null; stood?: FeedVersions }
  // No validator on purpose: a caller storing a proxy-stripped `null` would go unconditional forever.
  | { kind: "not_modified"; stood?: FeedVersions };

// How this page reaches the server, by address: a served route with its slots filled (`reads.ts::readUrl`),
// a command's or the logout's. A refusal is thrown as an `ApiError`.
export interface Door {
  // *held* is the validator of the body the caller keeps; *body* a read's whose subject will not fit in an
  // address: posted, it mints no `Idempotency-Key`.
  ask<T>(address: string, held: string | null, signal: AbortSignal, body?: unknown): Promise<Conditional<T>>;
  // What is no conditional read: a command, an export's text.
  send(address: string, init?: RequestInit): Promise<{ text: string; stood?: FeedVersions }>;
  // The URL a link may open, null where no link can leave the page.
  href(address: string): string | null;
  // Whether a live stream reaches this page.
  streams(): boolean;
}

async function refused(r: Response): Promise<ApiError> {
  return toApiError(r.status, r.url, await r.json().catch(() => null));
}

function stoodOn(r: Response): { stood?: FeedVersions } {
  const said = r.headers.get(FEED_VERSIONS_HEADER);
  return said === null ? {} : { stood: JSON.parse(said) as FeedVersions };
}

const httpDoor: Door = {
  async ask<T>(address: string, held: string | null, signal: AbortSignal, body?: unknown): Promise<Conditional<T>> {
    const headers: Record<string, string> = {};
    if (held) headers["If-None-Match"] = held;
    if (body !== undefined) headers["Content-Type"] = "application/json";
    const posted = body === undefined ? {} : { method: "POST", body: JSON.stringify(body) };
    const r = await send(API + address, { ...posted, headers, signal });
    if (r.status === 304) return { kind: "not_modified", ...stoodOn(r) };
    if (!r.ok) throw await refused(r);
    return { kind: "ok", data: (await r.json()) as T, validator: r.headers.get("ETag"), ...stoodOn(r) };
  },
  async send(address, init) {
    const r = await send(API + address, init);
    if (!r.ok) throw await refused(r);
    return { text: await r.text(), ...stoodOn(r) };
  },
  href: (address) => API + address,
  streams: () => typeof EventSource !== "undefined",
};

// The ONE door this page reads and writes through: HTTP, unless a host's page sets its own before
// anything reads.
export let door: Door = httpDoor;

export function setDoor(own: Door): void {
  door = own;
}
