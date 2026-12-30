import { ACT_WORDS, CAP_AXIS_INFO, type NextAct, type Refusal } from "./types";
import { isCapAxis } from "../setting";
import { ApiError, type FailureKind } from "./client";

export function mintIdempotencyKey(): string {
  return crypto.randomUUID();
}

// True of a read and a write alike; what a dropped write may have done is `commandMessage`'s to say.
const KIND_SENTENCE: Record<FailureKind, string> = {
  transient: "Could not reach the server.",
  throttled: "Too many requests from this account — try again shortly.",
  auth: "Your session has ended — sign in again.",
  denied: "This account is not allowed to do that.",
  gone: "What this acts on no longer exists.",
  invalid: "The server refused the request as malformed.",
  refused: "The server declined the request.",
};

/** An act past a stop in the page's words: what pressing its kind does and the field it fills, or the file read. */
function actText(act: NextAct): string {
  if (act.reads) return `read ${act.reads}`;
  const leaf = act.field.split(".").at(-1) ?? "";
  const name = isCapAxis(leaf) ? CAP_AXIS_INFO[leaf].title.toLowerCase() : leaf.replaceAll("_", " ");
  const field = name && (act.value !== "" ? `${name} (${act.value})` : name);
  return [act.kind && ACT_WORDS[act.kind], field].filter(Boolean).join(": ");
}

/** *said*, then the acts past it in the browser's words: a stop's or a refusal's. */
export function withActs(said: string, acts: readonly NextAct[]): string {
  const spelled = [...new Set(acts.map(actText))];
  return spelled.length > 0 ? `${said} Next: ${spelled.join("; ")}.`.trim() : said;
}

type RefusalSaid = Readonly<{
  message: Refusal["message"];
  next_acts: readonly NextAct[];
  notes: readonly string[];
}>;

/** A served refusal in the browser's words: its sentence, its acts, then its notes; null where
 * none stands. */
export function refusalText(refusal: RefusalSaid): string;
export function refusalText(refusal: RefusalSaid | null): string | null;
export function refusalText(refusal: RefusalSaid | null): string | null {
  if (refusal === null) return null;
  return [withActs(refusal.message, refusal.next_acts), ...refusal.notes].join(" ");
}

// Never rebuild a sentence from the envelope's details: only the server knows a refusal's remedy,
// its sentence and its served acts.
export function operatorMessage(e: unknown, kind: FailureKind): string {
  if (!(e instanceof ApiError) || e.serverMessage === null) return KIND_SENTENCE[kind];
  return refusalText({ message: e.serverMessage, next_acts: e.nextActs, notes: e.notes });
}

// A write no answer of the server came back for may have landed, and a resend mints a fresh
// idempotency key: never claim nothing changed.
export function commandMessage(e: unknown, kind: FailureKind): string {
  const said = operatorMessage(e, kind);
  const answered = e instanceof ApiError && e.code !== null;
  return kind === "transient" && !answered ? `${said} Anything you sent may not have been applied.` : said;
}
