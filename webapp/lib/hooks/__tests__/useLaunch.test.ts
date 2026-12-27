// @vitest-environment jsdom
import { createElement, type ReactNode } from "react";
import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FEED_VERSIONS_HEADER, type DraftCampaignWire, type DraftReopenResponse } from "@/lib/api/types";
import { FakeStream, feedVersion } from "@/lib/__tests__/fake-stream";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { useIngestFlow } from "@/lib/hooks/useIngestFlow";
import { clearReadCache } from "@/lib/read-cache";
import { AuthProvider } from "@/lib/state/auth";

const settle = () => act(() => vi.advanceTimersByTimeAsync(0));

describe("Start launches under the cap its Run step declared", () => {
  const draft = {
    draft_id: "d1",
    held: { slug: "rows", n_samples: 3, raw_task_description: "label each row" },
    answer_terms_size: 0,
    files: [],
    readiness: { complete: true },
    launch_refusal: null,
  } as unknown as DraftCampaignWire;
  const stood = { [FEED_VERSIONS_HEADER]: JSON.stringify({ "store:": feedVersion(1) }) };
  const wrapper = ({ children }: { children: ReactNode }) =>
    createElement(AuthProvider, null, createElement(ThreadProvider, null, children));
  // The body Start sent.
  let started: unknown;

  beforeEach(() => {
    FakeStream.opened = [];
    vi.stubGlobal("EventSource", FakeStream);
    clearReadCache(true);
    vi.useFakeTimers();
    started = null;
    vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/drafts/d1")) {
        const body: DraftReopenResponse = {
          draft,
          resolution: { last_resolution: null, raised: [], degraded_cause: null },
          turn_owed: false,
          turn_refusal: null,
          start: null,
        };
        return Response.json(body, { headers: stood });
      }
      if (path.endsWith("/commands/start-checkin")) {
        started = JSON.parse(String(init?.body));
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

  it("sends the Run step's USD cap as Start's budget.usd, else the run spends uncapped", async () => {
    const view = renderHook(
      () =>
        useIngestFlow({
          subject: "d1",
          onMint: () => {},
          onDraft: () => {},
          onDiscarded: () => {},
          onCompose: () => {},
        }),
      { wrapper },
    );
    for (let i = 0; i < 4; i += 1) await settle();
    expect(view.result.current.phase.stage).toBe("ready");
    await act(() => view.result.current.startFromReady({ budget: { usd: 0.05 } }));
    expect(started).toEqual({ draft_id: "d1", budget: { usd: 0.05 } });
  });
});
