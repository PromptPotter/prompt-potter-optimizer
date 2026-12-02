import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { FilesResponse } from "@/lib/api/types";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { FileTree } from "../FileTree";

const FORK = "cycle_root_fork_beef";

// Signed in; the fork's file listing is the one read served.
function serveFiles(): void {
  const listing: FilesResponse = {
    campaign_id: "demo__aaaaaa",
    cycle_id: FORK,
    entries: [{ path: "dashboard.json", scope: "cycle", size: 2, mtime: "2026-01-01T00:00:00Z" }],
  };
  vi.stubGlobal("fetch", async (url: string) => {
    const path = new URL(url, "http://x").pathname;
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.includes(`/cycles/${FORK}/files`)) return Response.json(listing);
    return new Response(null, { status: 404 });
  });
}

describe("the files pane names the cycle it lists", () => {
  beforeEach(() => clearReadCache(true));
  afterEach(() => window.history.replaceState(null, "", window.location.pathname));

  it("heads a fork's files with the fork's own cycle, never a root", async () => {
    serveFiles();
    render(
      <InWorkspace>
        <FileTree campaignId="demo__aaaaaa" cycleId={FORK} />
      </InWorkspace>,
    );
    expect(await screen.findByText(`cycle ${FORK}`)).toBeTruthy();
    expect(screen.queryByText(/\(root\)/)).toBeNull();
  });
});
