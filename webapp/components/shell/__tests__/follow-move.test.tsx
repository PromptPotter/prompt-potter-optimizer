import { cleanup, render, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { DEFAULT_VIEWS, formatAddress, NO_KEYS } from "@/lib/address";
import { activeRead } from "@/lib/api/reads";
import { clearReadCache, reaskRead } from "@/lib/read-cache";
import { useViewedLineage } from "@/lib/state/lineage";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";

function Tree() {
  useViewedLineage();
  return null;
}

let following = "A";
const asked: string[] = [];

function serve(): void {
  vi.stubGlobal("fetch", async (url: string) => {
    asked.push(url);
    const path = decodeURIComponent(new URL(url, "http://x").pathname);
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.endsWith("/sessions/active"))
      return Response.json({ hop: { campaign_id: following, cycle_id: "c0" }, said: null });
    if (path.endsWith("/hierarchy")) return Response.json({ entries: [], docked: [] });
    const own = /\/hierarchy\/([AB])$/.exec(path);
    if (own) return Response.json(fixture("HierarchyCampaign", { address: own[1]! }));
    return new Response(null, { status: 404 });
  });
}

describe("a followed run that moves to another campaign takes none of the old one's keys", () => {
  beforeEach(() => {
    following = "A";
    asked.length = 0;
    clearReadCache(true);
  });
  afterEach(() => {
    cleanup();
    clearReadCache(false);
    window.history.replaceState(null, "", window.location.pathname);
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("asks the new campaign's tree under no lens, and no render writes another's state", async () => {
    const errors = vi.spyOn(console, "error");
    window.history.replaceState(null, "", formatAddress({ subject: null, views: DEFAULT_VIEWS, keys: { ...NO_KEYS, lens: "score:x" }, pins: [] }));
    serve();
    render(
      <InWorkspace>
        <Tree />
      </InWorkspace>,
    );
    await waitFor(() => expect(asked.some((u) => u.includes("/hierarchy/A") && u.includes("lens="))).toBe(true));
    following = "B";
    reaskRead(activeRead().id);
    await waitFor(() => expect(asked.some((u) => u.includes("/hierarchy/B"))).toBe(true));
    expect(asked.filter((u) => u.includes("/hierarchy/B") && u.includes("lens="))).toEqual([]);
    expect(errors.mock.calls.flat().join(" ")).not.toContain("while rendering");
  });
});

describe("a lens the viewed cycle's served criterion already is", () => {
  afterEach(() => {
    cleanup();
    clearReadCache(false);
    window.history.replaceState(null, "", window.location.pathname);
    vi.unstubAllGlobals();
  });

  it("is dropped at the move: the tree is asked under no lens once the cycle's criterion is read", async () => {
    asked.length = 0;
    clearReadCache(true);
    const path = [{ campaignId: "A", cycleId: "c0" }];
    window.history.replaceState(null, "", formatAddress({ subject: { path }, views: DEFAULT_VIEWS, keys: { ...NO_KEYS, lens: "score:x" }, pins: [] }));
    vi.stubGlobal("fetch", async (url: string) => {
      asked.push(url);
      const at = decodeURIComponent(new URL(url, "http://x").pathname);
      if (at.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (at.endsWith("/sessions/active")) return Response.json({ hop: null, said: null });
      if (at.endsWith("/hierarchy")) return Response.json({ entries: [], docked: [] });
      if (at.endsWith("/dashboard"))
        return Response.json(fixture("ServedDashboard", { composite_fitness_formula: "x", composite_fitness_weights: null }));
      if (at.endsWith("/hierarchy/A")) return Response.json(fixture("HierarchyCampaign", { address: "A" }));
      return new Response(null, { status: 404 });
    });
    render(
      <InWorkspace>
        <Tree />
      </InWorkspace>,
    );
    await waitFor(() => expect(window.location.hash).not.toContain("lens="));
    const served = asked.findIndex((u) => u.includes("/dashboard"));
    expect(served).toBeGreaterThanOrEqual(0);
    await waitFor(() => expect(asked.slice(served).some((u) => u.includes("/hierarchy/A") && !u.includes("lens="))).toBe(true));
  });
});
