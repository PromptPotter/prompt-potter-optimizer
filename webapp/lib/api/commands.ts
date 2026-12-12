import { encodeDescend, pathRoot, type CyclePath } from "../ids";
import { reached } from "@/lib/read-cache";
import { API, send, toApiError, versionsSaid } from "./client";
import { mintIdempotencyKey } from "./errors";
import {
  BROWSER_BODIES,
  type BrowserKind,
  type CommandForms,
  type CommandPayloads,
  type CommandResponses,
  type VerifyReading,
} from "@/lib/api/types";

export type VerifyStrategy = VerifyReading["strategy"];

// The id a send files under, minted before it, so its `cancel` can name it while it acts.
export function mintCommandId(): string {
  return crypto.randomUUID();
}

// A command is answered once the reads it moved stand where its write left them: so "applied"
// renders the served state, and a second press meets a send still in flight, never a second filing.
async function acked<T>(r: Response): Promise<T> {
  if (!r.ok) throw await toApiError(r);
  const body = (await r.json()) as T;
  const produced = versionsSaid(r);
  if (produced !== undefined) await reached(produced);
  return body;
}

async function post(kind: string, body: BodyInit, headers: Record<string, string> = {}): Promise<unknown> {
  const r = await send(`${API}/commands/${kind}`, {
    method: "POST",
    headers: { "Idempotency-Key": mintIdempotencyKey(), ...headers },
    body,
  });
  return acked(r);
}

type BodyForm = (typeof BROWSER_BODIES)[BrowserKind];

// One sender per way a route reads its body: the kind's payload model as JSON, or the form its
// route's params name (a file rides it). tsc fails a body form the table names with none here.
const SENDERS: { [B in BodyForm]: (kind: string) => (...sent: never[]) => Promise<unknown> } = {
  json: (kind) => (payload: unknown, commandId?: string) =>
    post(kind, JSON.stringify(payload), {
      "Content-Type": "application/json",
      ...(commandId ? { "Command-Id": commandId } : {}),
    }),
  form: (kind) => (fields: Record<string, Blob | string | null>) => {
    const form = new FormData();
    // An absent or empty field is the route's default, so it is not sent.
    for (const [name, value] of Object.entries(fields)) if (value) form.append(name, value);
    return post(kind, form);
  },
};

// The body and the answer are the kind's generated types; neither is declared here.
type Senders = {
  [K in BrowserKind]: (typeof BROWSER_BODIES)[K] extends "form"
    ? (form: CommandForms[K & keyof CommandForms]) => Promise<CommandResponses[K]>
    : (payload: CommandPayloads[K & keyof CommandPayloads], commandId?: string) => Promise<CommandResponses[K]>;
};

// Every kind whose `Press` claims the browser door, each by the sender its body form names, folded
// from the generated table: a newly claimed kind needs no row, an unclaimed one has none to call.
export const commands = Object.fromEntries(
  Object.entries(BROWSER_BODIES).map(([kind, body]) => [kind, SENDERS[body](kind)]),
  // `Object.fromEntries` forgets which key holds which sender; the generated table fixes both.
) as Senders;
// A command is addressed like a read: the root hop, plus the `descend` tail below it.
export function cycleAddress(path: CyclePath): {
  campaign_id: string;
  cycle_id: string;
  descend?: string;
} {
  const root = pathRoot(path);
  const descend = encodeDescend(path);
  return {
    campaign_id: root.campaignId,
    cycle_id: root.cycleId,
    ...(descend ? { descend } : {}),
  };
}
// The fork's start as sent (`CommandSent`): absent inherits the parent, a present value is ABSOLUTE.
export type CycleStart = NonNullable<CommandPayloads["fork-cycle"]["start"]>;
// The reconcile dialog's subset: the policy knobs break search comparability, so it sets none.
export type RunLimitOverrides = Pick<NonNullable<CycleStart["config_overrides"]>, "budget" | "nodes">;
// Per press, never draft state: a reopened check-in must not show a budget nobody re-entered.
export type StartCheckinOptions = Omit<CommandPayloads["start-checkin"], "draft_id">;
