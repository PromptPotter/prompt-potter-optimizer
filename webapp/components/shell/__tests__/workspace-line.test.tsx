import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { useWorkspace } from "@/lib/state/workspace";

const CAMPAIGN = "camp__aaaaaa";
const LEAF = `${CAMPAIGN}::cycle_a_fork_2`;

function Viewed() {
  const { viewed } = useWorkspace();
  return <output>{viewed?.address ?? "nothing viewed"}</output>;
}

// Signed in; the listing serves the campaign, its line standing on a fork of its root.
function serveLine(liveCycle: string): void {
  const campaign = fixture("HierarchyCampaign");
  const listed = { ...campaign, address: CAMPAIGN, facts: { ...campaign.facts, live_cycle: liveCycle } };
  vi.stubGlobal("fetch", async (url: string) => {
    const path = new URL(url, "http://x").pathname;
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.endsWith("/hierarchy")) return Response.json({ entries: [listed], docked: [] });
    return new Response(null, { status: 404 });
  });
}

describe("a campaign's address views its line, never the cycle it stood on when opened", () => {
  beforeEach(() => clearReadCache(true));
  afterEach(() => window.history.replaceState(null, "", window.location.pathname));

  it("views the leaf the listing serves, and the bar keeps the line, so a fork moves the page", async () => {
    window.history.replaceState(null, "", `#/${CAMPAIGN}`);
    serveLine(LEAF);
    render(
      <InWorkspace>
        <Viewed />
      </InWorkspace>,
    );
    expect(await screen.findByText(LEAF)).toBeTruthy();
    // Pinned to that cycle, the next fork would strand the page on it.
    expect(window.location.hash).toBe(`#/${CAMPAIGN}`);
  });
});
