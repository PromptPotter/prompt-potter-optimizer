import { API, door, noteServedContract } from "@/lib/api/client";
import { READ_ROUTES, type FeedVersion, type StampedEnvelope, type StampedFeedFrame } from "@/lib/api/types";
import { RECONNECT_POLL_MS } from "@/lib/cadence";
import { reportIncident } from "@/lib/diagnostics";
import { createModuleStore } from "@/lib/state/module-store";

type Frame = StampedFeedFrame | StampedEnvelope;

// A frame under this tab's contract IS its generated type: the stamp is what the shape is checked by.
function stamped(raw: unknown): raw is Frame {
  return typeof raw === "object" && raw !== null && "contract" in raw && typeof raw.contract === "string";
}

interface Followed {
  address: string;
  line(env: StampedEnvelope): void;
  // The newest line's `sequence`, sent back as read.
  since: number | null;
}

// The page's one stream (`GET /feed`): what the account moved, and the lines of the one cycle a pane follows. A browser
// gives an HTTP/1.1 origin six connections, so a page holds one: following another cycle moves it, a new request with
// both cursors. A dropped or refused stream (a 401, a 5xx) is closed and reopened on the reconnect beat, never by the
// browser's own retry, and a hidden tab holds none: every reopen asks only what came after the last frame read.
let onMoved: ((move: StampedFeedFrame) => void) | null = null;
let stood: FeedVersion | null = null;
let followed: Followed | null = null;
let es: EventSource | null = null;
let beat: ReturnType<typeof setTimeout> | undefined;
// Whether it is open, and whether its last reopen was answered by none: from there on the page may be behind.
const stream = createModuleStore({ open: false, lost: false });
export const useStream = stream.useStore;

function url(): string {
  const query = new URLSearchParams();
  if (stood) query.set("stood", `${stood.process}:${stood.n}`);
  if (followed) query.set("address", followed.address);
  if (followed && followed.since !== null) query.set("since", String(followed.since));
  return `${API}${READ_ROUTES.feed}${query.size > 0 ? `?${query}` : ""}`;
}

function read(frame: Frame): void {
  if ("subject" in frame) {
    stood = frame.version;
    onMoved?.(frame);
  } else if (followed?.address === frame.address) {
    followed.since = frame.sequence;
    followed.line(frame);
  }
}

function open(): void {
  es = new EventSource(url(), { withCredentials: true });
  es.onopen = () => stream.set({ open: true, lost: false });
  es.onmessage = (ev: MessageEvent<string>) => {
    let frame: unknown;
    try {
      frame = JSON.parse(ev.data);
    } catch (e) {
      // The server serializes and stamps every frame, so one that does not parse is an incident.
      reportIncident(e, { surface: "feed" });
      return;
    }
    if (!stamped(frame)) {
      reportIncident(new Error("a stream frame carries no served contract"), { surface: "feed" });
      return;
    }
    noteServedContract(frame.contract);
    read(frame);
  };
  es.onerror = () => {
    if (!stream.get().open) stream.set({ lost: true });
    move(RECONNECT_POLL_MS);
  };
}

// Closed now and opened once after: one pane letting go as the next takes hold is one request.
function move(after = 0): void {
  clearTimeout(beat);
  es?.close();
  es = null;
  stream.set({ open: false });
  if (onMoved === null || !door.streams() || (typeof document !== "undefined" && document.hidden)) return;
  beat = setTimeout(open, after);
}

if (typeof document !== "undefined") document.addEventListener("visibilitychange", () => move());

// The signed-in identity's moves, from its first: an anon page (null) opens no stream (I5).
export function followFeed(moved: typeof onMoved): void {
  onMoved = moved;
  stood = null;
  stream.set({ lost: false });
  move();
}

// The one cycle whose lines ride the stream, from a snapshot on, until the returned close.
export function followCycle(cycle: Omit<Followed, "since">): () => void {
  const mine = (followed = { ...cycle, since: null });
  move();
  return () => {
    if (followed !== mine) return;
    followed = null;
    move();
  };
}
