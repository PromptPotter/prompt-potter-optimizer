import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { commands, draftRead, startPreviewRead } from "@/lib/api";
import type { CommandPayloads, DraftCampaignWire, DraftReopenResponse } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { go } from "@/lib/nav";
import { readResult, readThrough, reaskRead, retireRead } from "@/lib/read-cache";

export type DraftPatch = Partial<CommandPayloads["edit-draft-campaign"]["patch"]>;
/** A patch, or one built on the draft as it stands when its turn in the queue comes. */
export type DraftEdit = DraftPatch | ((draft: DraftCampaignWire) => DraftPatch);
/** What a Start sends beside its draft: typed here, stored nowhere. */
export type StartAsk = Omit<CommandPayloads["start-checkin"], "draft_id">;

const now = (id: string): DraftReopenResponse | null => shownData(readResult(draftRead(id)));

// Nothing to send and nothing went wrong: what stands in the way is already on the page.
const nothing = () => new DOMException("nothing to send", "AbortError");

/** One set-up in hand: its edits land one after another, and Start waits for the last of them. */
export function useDraft(id: string, ask: StartAsk) {
  const read = useRead(draftRead(id));
  const served = shownData(read);
  const edits = useCommand<"edit" | "resolve">("setup", id);
  const start = useLaunch<"start">("checkin-start", id, (address) => go({ run: address }));
  const queue = useRef<Promise<boolean>>(Promise.resolve(true));
  const [left, setLeft] = useState(0);
  const [pressed, setPressed] = useState(false);
  const running = useRef(edits.run);
  const latest = useRef(ask);
  useEffect(() => {
    running.current = edits.run;
    latest.current = ask;
  });

  const send = useCallback((verb: "edit" | "resolve", post: () => Promise<unknown>) => {
    setLeft((n) => n + 1);
    const turn = queue.current.then(async () => (await running.current(verb, post)).ok);
    queue.current = turn;
    void turn.then(() => setLeft((n) => n - 1));
    return turn;
  }, []);
  const edit = (change: DraftEdit) =>
    send("edit", () => {
      const at = now(id);
      if (at === null) throw nothing();
      return commands["edit-draft-campaign"]({ draft_id: id, patch: typeof change === "function" ? change(at.draft) : change });
    });
  /** A write that builds its own patch: a file's bytes. */
  const put = (post: () => Promise<unknown>) => send("edit", post);
  const resolve = (rerun: boolean) => send("resolve", () => commands["resolve-origin"]({ draft_id: id, rerun }));

  // The task is on file and nobody has read the examples against it yet: the server says a turn is owed. Asked once a
  // task, so a refused one waits for the reader.
  const task = served?.draft.held.raw_task_description ?? null;
  const owed = served?.turn_owed === true && task !== null && served.turn_refusal === null;
  const asked = useRef<string | null>(null);
  useEffect(() => {
    if (!owed || asked.current === task) return;
    asked.current = task;
    void send("resolve", () => commands["resolve-origin"]({ draft_id: id, rerun: false }));
  }, [owed, task, id, send]);

  // A Start sent from another tab, or before a reload, is followed as this one's.
  const held = served?.start?.command_id ?? null;
  const { follow, following, ended } = start;
  useEffect(() => {
    if (held !== null && following === null) follow(held);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [held, following]);

  // Starting, its job consumes the draft: nothing asks for it again until the Start ends without a run.
  const consumed = held !== null && held === following && served?.start?.stage === "starting";
  const unstarted = ended && start.endedRefused;
  useEffect(() => {
    if (unstarted) reaskRead(draftRead(id).id);
    else if (consumed) retireRead(draftRead(id).id);
  }, [consumed, unstarted, id]);

  const ready = served?.draft.readiness.complete === true;
  const previewing = useRead(useMemo(() => (ready ? startPreviewRead(id, ask) : null), [ready, id, ask]));

  /** Posts what the server's own preview of this Start says to post, once every edit has landed on the draft. */
  const launch = async () => {
    if (pressed) return;
    setPressed(true);
    try {
      let last;
      do {
        last = queue.current;
        // An edit that was refused is still on the page: the draft is not what the reader sees, so nothing starts.
        if (!(await last)) return;
      } while (last !== queue.current);
      await start.send("start", async () => {
        const { press } = await readThrough(startPreviewRead(id, latest.current), new AbortController().signal);
        if (press === null || !("draft_id" in press)) throw nothing();
        return commands["start-checkin"](press);
      });
    } finally {
      setPressed(false);
    }
  };

  return {
    read,
    served,
    preview: readyData(previewing),
    previewing,
    edit,
    put,
    resolve,
    launch,
    resolving: edits.pending === "resolve",
    saving: left > 0,
    starting: pressed || start.sending !== null || start.waiting,
    said: start.said,
    failure: edits.failure ?? start.failure,
  };
}
export type DraftInHand = ReturnType<typeof useDraft>;
