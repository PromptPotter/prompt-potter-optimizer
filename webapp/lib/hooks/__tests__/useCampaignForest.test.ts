// @vitest-environment jsdom
import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { commands } from "@/lib/api";
import type { HierarchyCampaign } from "@/lib/api/types";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { clearReadCache } from "@/lib/read-cache";
import { navigate } from "@/lib/state/workspace";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace as wrapper } from "@/lib/test-utils/in-workspace";

const useForest = () => useCampaignForest({ path: null, displayMetric: "fitness" });

// A campaign at *address* whose one cycle `cycleId` is its root, with *stubs* deletable stubs.
function served(address: string, cycleId: string, stubs: number, nested: HierarchyCampaign[] = []) {
  const root = `${address}::${cycleId}`;
  const cycle = fixture("HierarchyCycle", { address: root, parent: address });
  cycle.children = [...cycle.children, ...nested];
  const tree = fixture("HierarchyCampaign", { address, children: [cycle] });
  return { ...tree, facts: { ...tree.facts, root, deep: { ...tree.facts.deep!, deletable_stubs: stubs } } };
}

const A_INNER = [
  { campaignId: "A", cycleId: "c0" },
  { campaignId: "inner", cycleId: "ci" },
];

describe("useCampaignForest — the lineage cleanup is the drawn campaign's it was pressed on", () => {
  beforeEach(() => {
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path: [{ campaignId: "A", cycleId: "c0" }] }, views: DEFAULT_VIEWS, keys: NO_KEYS }),
    );
    vi.stubGlobal("EventSource", FakeStream);
    // A holds a campaign nested under its root cycle, served no stub: the dispatcher refuses its cleanup.
    const trees: Record<string, unknown> = {
      "/hierarchy/A": served("A", "c0", 2, [served("A::c0~inner", "ci", 0)]),
      "/hierarchy/B": served("B", "c0", 3),
    };
    vi.stubGlobal("fetch", async (url: string) => {
      const asked = new URL(url, "http://x").pathname;
      if (asked.endsWith("/auth/me"))
        return Response.json({ tenant_id: "t", user_id: "u" });
      const hit = Object.keys(trees).find((route) => asked.endsWith(route));
      return hit === undefined ? new Response(null, { status: 404 }) : Response.json(trees[hit]);
    });
    vi.spyOn(commands, "cleanup-empty-cycles").mockResolvedValue({} as never);
    clearReadCache(true);
  });
  afterEach(() => {
    cleanup();
    clearReadCache(false);
    window.history.replaceState(null, "", window.location.pathname);
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("an ack on A reads false on B, and true again on A", async () => {
    const { result } = renderHook(useForest, { wrapper });
    await waitFor(() => expect(result.current.cleanup.stubCount).toBe(2));
    act(() => result.current.cleanup.request());
    expect(result.current.cleanup.open).toBe(true);
    await act(async () => result.current.cleanup.confirm());
    expect(result.current.cleanup.acked).toBe(true);
    expect(result.current.cleanup.open).toBe(false);

    act(() => navigate({ path: [{ campaignId: "B", cycleId: "c0" }] }));
    await waitFor(() => expect(result.current.cleanup.stubCount).toBe(3));
    expect(result.current.cleanup.acked).toBe(false);

    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }] }));
    await waitFor(() => expect(result.current.cleanup.stubCount).toBe(2));
    expect(result.current.cleanup.acked).toBe(true);
  });

  it("a dialog opened on A is not open on B", async () => {
    const { result } = renderHook(useForest, { wrapper });
    await waitFor(() => expect(result.current.cleanup.stubCount).toBe(2));
    act(() => result.current.cleanup.request());
    act(() => navigate({ path: [{ campaignId: "B", cycleId: "c0" }] }));
    await waitFor(() => expect(result.current.cleanup.stubCount).toBe(3));
    expect(result.current.cleanup.open).toBe(false);
  });

  it("a drilled-in inner run draws its own campaign, offers no cleanup, and keeps its own lanes", async () => {
    const { result } = renderHook(useForest, { wrapper });
    act(() => navigate({ path: A_INNER }));
    await waitFor(() => expect(result.current.tree?.address).toBe("A::c0~inner"));
    expect(result.current.cleanup.stubCount).toBe(0);
    act(() => result.current.onLaneActivate("A::c0~inner::ci"));
    expect(result.current.expanded.has("A::c0~inner::ci")).toBe(true);

    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }] }));
    await waitFor(() => expect(result.current.tree?.address).toBe("A"));
    expect(result.current.expanded.has("A::c0~inner::ci")).toBe(false);
  });
});
