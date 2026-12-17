// @vitest-environment jsdom
import { createElement, type ReactNode } from "react";
import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  FEED_VERSIONS_HEADER,
  type CommandReading,
  type CycleHop,
  type DraftCampaignWire,
  type DraftReopenResponse,
} from "@/lib/api/types";
import { FakeStream, feedVersion } from "@/lib/__tests__/fake-stream";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { useIngestFlow } from "@/lib/hooks/useIngestFlow";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { clearReadCache } from "@/lib/read-cache";
import { AuthProvider } from "@/lib/state/auth";

const wrapper = ({ children }: { children: ReactNode }) => createElement(AuthProvider, null, children);
const settle = () => act(() => vi.advanceTimersByTimeAsync(0));

describe("a launch follows its whole command reading on the feed", () => {
  const run: CycleHop = { campaign_id: "camp_new", cycle_id: "cyc_1" };
  type Standing = CommandReading["standings"][number];
  let served: Pick<CommandReading, "status" | "said"> & {
    hop: CycleHop | null;
    started: boolean;
    refusal: Standing["refusal"];
  };
  let asked: number;
  // The account's store at the version the server reads it at, which the command's answer stood on.
  let store: number;
  const queued = () => ({
    status: "working" as const,
    said: "the check-in's run: queued",
    hop: null,
    started: false,
    refusal: null,
  });

  const reading = (): CommandReading => ({
    command_id: "cmd_1",
    kind: "start-checkin",
    subject: "draft:d1",
    token_id: null,
    status: served.status,
    said: served.said,
    next_acts: [],
    created_at: "2026-11-11T00:00:00Z",
    last_updated_at: "2026-11-11T00:00:00Z",
    launches: [{ job_id: "job_1", hop: served.hop, what: "the check-in's run", arm: null }],
    holds: [],
    standings: [{ job_id: "job_1", started: served.started, refusal: served.refusal }],
  });

  const followed = async () => {
    const onStarted = vi.fn();
    const view = renderHook(({ scope }) => useLaunch<"start">("test", scope, onStarted), {
      wrapper,
      initialProps: { scope: "A" },
    });
    act(() => view.result.current.follow("cmd_1"));
    await settle();
    expect(asked).toBe(1);
    expect(view.result.current).toMatchObject({ waiting: true, failure: null });
    const [feed] = FakeStream.opened;
    if (!feed) throw new Error("no feed opened");
    act(() => feed.frame("store:", store));
    // Nothing asks on a clock: a launch waits on the feed alone.
    await act(() => vi.advanceTimersByTimeAsync(60_000));
    expect(asked).toBe(1);
    return { view, feed, onStarted };
  };

  beforeEach(() => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    clearReadCache(true);
    vi.useFakeTimers();
    served = queued();
    asked = 0;
    store = 1;
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/commands/cmd_1")) {
        asked += 1;
        return Response.json(reading(), {
          headers: { [FEED_VERSIONS_HEADER]: JSON.stringify({ "store:": feedVersion(store) }) },
        });
      }
      throw new Error(`unrouted: ${url}`);
    });
  });
  afterEach(() => {
    cleanup();
    clearReadCache(true);
    vi.unstubAllGlobals();
    vi.useRealTimers();
  });

  it("lands on its job's cycle once that job STARTs, never on a cycle it only names", async () => {
    const { view, feed, onStarted } = await followed();
    // A resume's job names its cycle at its ask: no run of it yet.
    served = { ...queued(), said: "camp_new/cyc_1: held", hop: run };
    store = 2;
    act(() => feed.frame("store:", store));
    await settle();
    expect(asked).toBe(2);
    expect(view.result.current.waiting).toBe(true);
    expect(onStarted).not.toHaveBeenCalled();
    served = { ...served, said: "camp_new/cyc_1: running", started: true };
    store = 3;
    act(() => feed.frame("store:", store));
    await settle();
    expect(view.result.current).toMatchObject({ waiting: false, failure: null });
    expect(onStarted).toHaveBeenCalledWith(run);
  });

  it("reads a hop AND a failed status as refused, by the code and details its job's END line filed", async () => {
    const { view, feed, onStarted } = await followed();
    const refusal: Standing["refusal"] = {
      code: "campaign_ceiling_held",
      message: "This campaign's ceiling is held whole by its running cycles.",
      details: { ceiling_usd: 1 },
      next_acts: [],
      notes: [],
    };
    served = {
      status: "failed",
      said: `camp_new/cyc_1: ${refusal.code}: ${refusal.message}`,
      hop: run,
      started: false,
      refusal,
    };
    store = 2;
    act(() => feed.frame("store:", store));
    await settle();
    expect(view.result.current.waiting).toBe(false);
    expect(view.result.current.failure).toEqual({
      kind: "refused",
      message: refusal.message,
      errorId: null,
      code: refusal.code,
      details: refusal.details,
    });
    expect(view.result.current.endedRefused).toBe(true);
    // On the subject it was sent on alone.
    view.rerender({ scope: "B" });
    expect(view.result.current.failure).toBeNull();
    expect(onStarted).not.toHaveBeenCalled();
  });

  it("ends in the served words where its command was withdrawn on no refusal", async () => {
    const { view, feed } = await followed();
    served = { ...queued(), status: "cancelled", said: "the check-in's run: withdrawn" };
    store = 2;
    act(() => feed.frame("store:", store));
    await settle();
    expect(view.result.current.failure).toMatchObject({ message: served.said, code: null });
  });
});

describe("a reopened queued Start follows the Start's own command, as the tab that tapped it does", () => {
  const minted: CycleHop = { campaign_id: "camp_new", cycle_id: "cyc_1" };
  const draft = {
    draft_id: "d1",
    slug: "rows",
    n_samples: 3,
    raw_task_description: "label each row",
    answer_terms_size: 0,
  } as DraftCampaignWire;
  let command: Pick<CommandReading, "status" | "said"> & { hop: CycleHop | null };
  // The Start holding the draft as its reopen serves it; past the mint the draft is closed (404).
  let held: DraftReopenResponse["start"] | "closed";
  let store: number;
  const stood = () => ({ [FEED_VERSIONS_HEADER]: JSON.stringify({ "store:": feedVersion(store) }) });
  const flowWrapper = ({ children }: { children: ReactNode }) =>
    createElement(AuthProvider, null, createElement(ThreadProvider, null, children));

  // A reload onto the draft: nothing of the Start lives in this tab but what the reopen serves.
  const reopened = async (onMint: () => void) => {
    const view = renderHook(
      () =>
        useIngestFlow({
          subject: "d1",
          onMint,
          onDraft: () => {},
          onDiscarded: () => {},
          onCompose: () => {},
        }),
      { wrapper: flowWrapper },
    );
    for (let i = 0; i < 4; i += 1) await settle();
    expect(view.result.current.phase).toEqual({ stage: "queued" });
    const [feed] = FakeStream.opened;
    if (!feed) throw new Error("no feed opened");
    return { view, feed };
  };

  beforeEach(() => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    clearReadCache(true);
    vi.useFakeTimers();
    command = { status: "working", said: "the check-in's run: queued", hop: null };
    held = { stage: "queued", command_id: "cmd_1" };
    store = 1;
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/drafts/d1")) {
        if (held === "closed") {
          const gone = { code: "not_found", message: "no draft d1", details: {}, error_id: "e1" };
          return Response.json(gone, { status: 404, headers: stood() });
        }
        const body: DraftReopenResponse = {
          draft,
          resolution: { last_resolution: null, raised: [], degraded_cause: null },
          turn_owed: false,
          turn_refusal: null,
          start: held,
        };
        return Response.json(body, { headers: stood() });
      }
      if (path.endsWith("/commands/cmd_1")) {
        const body: CommandReading = {
          command_id: "cmd_1",
          kind: "start-checkin",
          subject: "draft:d1",
          token_id: null,
          status: command.status,
          said: command.said,
          next_acts: [],
          created_at: "2026-11-11T00:00:00Z",
          last_updated_at: "2026-11-11T00:00:00Z",
          launches: [{ job_id: "job_1", hop: command.hop, what: "the check-in's run", arm: null }],
          holds: [],
          standings: [{ job_id: "job_1", started: command.hop !== null, refusal: null }],
        };
        return Response.json(body, { headers: stood() });
      }
      throw new Error(`unrouted: ${url}`);
    });
  });
  afterEach(() => {
    cleanup();
    clearReadCache(true);
    vi.unstubAllGlobals();
    vi.useRealTimers();
  });

  it("moves onto the campaign its slot minted", async () => {
    const onMint = vi.fn();
    const { view, feed } = await reopened(onMint);
    command = { status: "working", said: "the check-in's run: running", hop: minted };
    held = "closed";
    store = 2;
    act(() => feed.frame("store:", store));
    for (let i = 0; i < 4; i += 1) await settle();
    expect(onMint).toHaveBeenCalledWith({ campaignId: "camp_new", cycleId: "cyc_1" });
    expect(view.result.current.phase).toEqual({ stage: "idle" });
  });

  it("lands back in review, the refusal beside Start, when its slot refuses it", async () => {
    const onMint = vi.fn();
    const { view, feed } = await reopened(onMint);
    const said = "the check-in's run: the backend did not answer its probe";
    command = { status: "failed", said, hop: null };
    held = null;
    store = 2;
    act(() => feed.frame("store:", store));
    for (let i = 0; i < 4; i += 1) await settle();
    expect(onMint).not.toHaveBeenCalled();
    expect(view.result.current.phase.stage).toBe("ready");
    expect(view.result.current.failure?.message).toBe(said);
  });
});
