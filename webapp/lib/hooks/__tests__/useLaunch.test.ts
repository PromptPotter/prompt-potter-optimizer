// @vitest-environment jsdom
import { createElement, type ReactNode } from "react";
import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FEED_VERSIONS_HEADER, type DraftReopenResponse } from "@/lib/api/types";
import { FakeStream, feedVersion } from "@/lib/__tests__/fake-stream";
import { clearReadCache } from "@/lib/read-cache";
import { setIn, SetupProvider, useSetup } from "@/lib/setup";
import { AuthProvider } from "@/lib/state/auth";

const settle = () => act(() => vi.advanceTimersByTimeAsync(0));

describe("Start launches under the cap its Run step declared", () => {
  const draft = {
    draft_id: "d1",
    held: { slug: "rows", n_samples: 3, raw_task_description: "label each row" },
    readiness: { complete: true, gaps: [] },
    launch_refusal: null,
    setup_schema: { type: "object", properties: {} },
  } as unknown as DraftReopenResponse["draft"];
  const stood = { [FEED_VERSIONS_HEADER]: JSON.stringify({ "store:": feedVersion(1) }) };
  const wrapper = ({ children }: { children: ReactNode }) => createElement(AuthProvider, null, createElement(SetupProvider, { draftId: "d1" } as Parameters<typeof SetupProvider>[0], children));
  // The bodies Start sent.
  let started: unknown[];

  beforeEach(() => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    clearReadCache(true);
    vi.useFakeTimers();
    started = [];
    vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
      const path = new URL(url, "http://x").pathname;
      const body = init?.body ? (JSON.parse(String(init.body)) as object) : {};
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/drafts/d1")) {
        const held: DraftReopenResponse = { draft, resolution: { last_resolution: null, raised: [], degraded_cause: null }, turn_owed: false, turn_refusal: null, start: null };
        return Response.json(held, { headers: stood });
      }
      // The server's answer: the press for the form it was asked with.
      if (path.endsWith("/drafts/d1/start-preview")) return Response.json({ press: { draft_id: "d1", ...body }, unsent: [], costs: null, price: null, unpriced: null, refusal: null }, { headers: stood });
      if (path.endsWith("/commands/start-checkin")) {
        started.push(body);
        return Response.json({ command_id: "cmd_1", launches: [] });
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

  it("sends the Run step's USD cap as Start's budget.usd, once, else the run spends uncapped or twice", async () => {
    const view = renderHook(() => useSetup(), { wrapper });
    for (let i = 0; i < 6; i += 1) await settle();
    act(() => view.result.current.editForm((form) => ({ ...form, launch: setIn(form.launch, ["budget", "usd"], 0.05) })));
    for (let i = 0; i < 6; i += 1) await settle();
    act(() => {
      view.result.current.start();
      view.result.current.start();
    });
    for (let i = 0; i < 6; i += 1) await settle();
    expect(started).toEqual([{ draft_id: "d1", budget: { usd: 0.05 } }]);
  });
});
