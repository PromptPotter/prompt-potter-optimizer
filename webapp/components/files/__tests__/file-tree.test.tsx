import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import type { FilesResponse } from "@/lib/api/types";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { FilesPane } from "../FilesPane";

const FORK = "cycle_root_fork_beef";

const file = (path: string): FilesResponse["entries"][number] => ({ path, scope: "cycle", size: 2, mtime: "2026-01-01T00:00:00Z" });

// Signed in; the fork's file listing is the one read served.
function serveFiles(paths = ["rounds/round_0001.json", "dashboard.json"]): void {
  const listing: FilesResponse = { campaign_id: "demo__aaaaaa", cycle_id: FORK, entries: paths.map(file) };
  vi.stubGlobal("fetch", async (url: string) => {
    const path = new URL(url, "http://x").pathname;
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.endsWith(`/cycles/${FORK}/files`)) return Response.json(listing);
    return new Response(null, { status: 404 });
  });
}

const view = () =>
  render(
    <InWorkspace>
      <FilesPane />
    </InWorkspace>,
  );

describe("the files pane lists the viewed cycle", () => {
  beforeEach(() => {
    clearReadCache(true);
    serveFiles();
  });
  afterEach(() => {
    window.history.replaceState(null, "", window.location.pathname);
    vi.unstubAllGlobals();
  });

  it("offers no pick with no viewed cycle; heads a fork's files with its own cycle, its pick and folds kept under it", async () => {
    const none = view();
    expect(await screen.findByText(/No active campaign/)).toBeTruthy();
    expect(screen.queryByRole("treeitem")).toBeNull();
    none.unmount();
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path: [{ campaignId: "demo__aaaaaa", cycleId: FORK }] }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
    );
    const first = view();
    expect(await screen.findByText(`cycle ${FORK}`)).toBeTruthy();
    expect(screen.queryByText(/\(root\)/)).toBeNull();
    // One tree, one tab stop, a folder open until it is flipped.
    const rows = () => screen.getAllByRole("treeitem");
    expect(screen.getAllByRole("tree")).toHaveLength(1);
    expect(rows().filter((r) => r.tabIndex === 0)).toHaveLength(1);
    const names = () => rows().map((r) => r.firstElementChild?.textContent ?? r.textContent);
    expect(names()).toEqual(["▼", "▼", "round_0001.json", "dashboard.json"]);
    fireEvent.keyDown(screen.getByText("rounds/"), { key: "ArrowLeft" });
    fireEvent.click(screen.getByText("dashboard.json"));
    expect(screen.getByText("dashboard.json").closest("[role=treeitem]")?.getAttribute("aria-selected")).toBe("true");
    first.unmount();
    view();
    expect(await screen.findByText(`cycle ${FORK}`)).toBeTruthy();
    expect(names()).toEqual(["▼", "▶", "dashboard.json"]);
    expect(screen.getByText("dashboard.json").closest("[role=treeitem]")?.getAttribute("aria-selected")).toBe("true");
  });

  it("draws the listing in its served order: a name is never re-sorted in the browser", async () => {
    // Served in an order no name comparator would keep: `zeta/` before `10/`, `b.json` before `A.json`.
    serveFiles(["zeta/x.json", "10/y.json", "b.json", "A.json"]);
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path: [{ campaignId: "demo__aaaaaa", cycleId: FORK }] }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
    );
    view();
    expect(await screen.findByText("b.json")).toBeTruthy();
    const drawn = ["zeta/", "10/", "b.json", "A.json"].map((name) => screen.getByText(name));
    const follows = drawn.slice(1).map((el, i) => Boolean(drawn[i]!.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING));
    expect(follows).toEqual([true, true, true]);
  });
});
