import { HOST_BEAT_MS } from "@/lib/cadence";
import { askMounted } from "@/lib/read-cache";
import { DeclinedError, toApiError, type Door, type FeedVersions } from "./client";

interface ToolResult {
  content: readonly { type: string; text?: string }[];
  isError?: boolean | undefined;
}

// The one method of the host's client this door calls.
interface ToolCaller {
  callServerTool(
    params: { name: string; arguments: Record<string, unknown> },
    options?: { signal?: AbortSignal },
  ): Promise<ToolResult>;
}

// What a tool answered, its text read as JSON. The server's refusal is thrown as an `ApiError`; text that is
// no JSON is the host's own.
export function answerOf<T>(asked: string, { content, isError }: ToolResult): T {
  const text = content.map((block) => block.text ?? "").join("");
  let body: unknown;
  try {
    body = JSON.parse(text);
  } catch (e) {
    if (e instanceof SyntaxError) throw new DeclinedError(asked, text);
    throw e;
  }
  if (isError) throw toApiError(null, asked, body);
  return body as T;
}

// No stream reaches the frame, so its reads are asked on a clock, which runs only while *page* is on the
// reader's screen: each call draws a new box and the old ones stay. Scrolled back to, it asks at once. Answers
// the wait every call takes first, so nothing is asked for a box no one sees, a failed read's retry included.
function whileSeen(page: Element): () => Promise<void> {
  let onScreen = false;
  let beat: ReturnType<typeof setInterval> | null = null;
  const waiting = new Set<() => void>();
  const sync = () => {
    const seen = onScreen && !document.hidden;
    if (seen === (beat !== null)) return;
    if (beat !== null) {
      clearInterval(beat);
      beat = null;
      return;
    }
    beat = setInterval(() => askMounted(false), HOST_BEAT_MS);
    for (const go of waiting) go();
    waiting.clear();
    askMounted(false);
  };
  new IntersectionObserver((entries) => {
    onScreen = entries.at(-1)?.isIntersecting ?? onScreen;
    sync();
  }).observe(page);
  document.addEventListener("visibilitychange", sync);
  for (const press of ["pointerdown", "keydown"]) document.addEventListener(press, () => askMounted(true));
  return () => (beat !== null ? Promise.resolve() : new Promise((go) => void waiting.add(go)));
}

// The door of a page in a host's frame: one tool, `read`, takes the address a tab would ask over HTTP and
// answers the row's envelope, its body null where *held* still stands.
export function hostDoor(host: ToolCaller, page: Element): Door {
  const seen = whileSeen(page);
  const read = async <T>(address: string, held: string | null, signal?: AbortSignal | null) => {
    await seen();
    let result: ToolResult;
    try {
      result = await host.callServerTool({ name: "read", arguments: { address, held } }, signal ? { signal } : {});
    } catch (e) {
      // A JSON-RPC error is numbered: the host answered, and said no. Any other is a call that never landed.
      if (e instanceof Error && "code" in e && typeof e.code === "number") throw new DeclinedError(address, e.message);
      throw e;
    }
    return answerOf<{ body: T | null; validator: string | null; stood: FeedVersions }>(address, result);
  };
  return {
    async ask<T>(address: string, held: string | null, signal: AbortSignal) {
      const { body, validator, stood } = await read<T>(address, held, signal);
      return body === null ? { kind: "not_modified", stood } : { kind: "ok", data: body, validator, stood };
    },
    // The page writes nothing, and the server says so: no write is a read's address.
    async send(address, init) {
      return { text: JSON.stringify((await read(address, null, init?.signal)).body) };
    },
    href: () => null,
    streams: () => false,
  };
}
