// @vitest-environment jsdom
import { act, cleanup, renderHook } from "@testing-library/react";
import { createElement, type ReactNode } from "react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { FakeStream, feedVersion } from "@/lib/__tests__/fake-stream";
import { FEED_VERSIONS_HEADER, type DraftCampaignWire, type DraftReopenResponse } from "@/lib/api/types";
import { clearReadCache } from "@/lib/read-cache";
import { AuthProvider } from "@/lib/state/auth";
import { useDraft, type StartAsk } from "@/lib/state/draft";

const settle = async () => {
  for (let i = 0; i < 6; i += 1) await act(() => vi.advanceTimersByTimeAsync(0));
};
const ASK: StartAsk = { budget: { usd: 0.05 } };
const held = {
  draft: { draft_id: "d1", held: { raw_task_description: "label each row" }, readiness: { complete: true } } as unknown as DraftCampaignWire,
  resolution: { last_resolution: null, raised: [], degraded_cause: null },
  turn_owed: false,
  turn_refusal: null,
  start: null,
} satisfies DraftReopenResponse;

// Every command posted, in the order it arrived; an edit answers when the fact lets it.
let posted: [string, unknown][];
let edited: (r: Response) => void;

beforeEach(() => {
  FakeStream.opened = [];
  posted = [];
  vi.stubGlobal("EventSource", FakeStream);
  clearReadCache(true);
  vi.useFakeTimers();
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    const path = new URL(url, "http://x").pathname;
    const body: unknown = init?.body === undefined ? null : JSON.parse(String(init.body));
    const stood = { headers: { [FEED_VERSIONS_HEADER]: JSON.stringify({ "store:": feedVersion(1) }) } };
    const command = /commands\/(.+)$/.exec(path)?.[1];
    if (command !== undefined) {
      posted.push([command, body]);
      if (command === "edit-draft-campaign") return new Promise<Response>((done) => (edited = done));
      return Response.json({ command_id: "cmd_1", launches: [] });
    }
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    // The server's preview echoes the ask as the press, as `StartPreview.press` does.
    if (path.endsWith("/start-preview")) return Response.json({ press: { draft_id: "d1", ...(body as StartAsk) } }, stood);
    if (path.endsWith("/drafts/d1")) return Response.json(held, stood);
    throw new Error(`unrouted: ${url}`);
  });
});
afterEach(() => {
  cleanup();
  clearReadCache(true);
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

const opened = async () => {
  const wrapper = ({ children }: { children: ReactNode }) => createElement(AuthProvider, null, children);
  const { result } = renderHook(() => useDraft("d1", ASK), { wrapper });
  await settle();
  return result;
};

it("files one Start for two presses, under the limit typed, once the edit before it has landed", async () => {
  const draft = await opened();
  act(() => {
    void draft.current.edit({ raw_task_description: "new" });
    void draft.current.launch();
    void draft.current.launch();
  });
  await settle();
  expect(posted.map(([kind]) => kind)).toEqual(["edit-draft-campaign"]);
  edited(Response.json({ command_id: "cmd_0", launches: [] }));
  await settle();
  expect(posted.slice(1)).toEqual([["start-checkin", { draft_id: "d1", ...ASK }]]);
});

it("starts nothing on a draft that refused the edit still shown", async () => {
  const draft = await opened();
  act(() => {
    void draft.current.edit({ raw_task_description: "new" });
    void draft.current.launch();
  });
  await settle();
  edited(Response.json({ detail: "no" }, { status: 409 }));
  await settle();
  expect(posted.map(([kind]) => kind)).toEqual(["edit-draft-campaign"]);
});
