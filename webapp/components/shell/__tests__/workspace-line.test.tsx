import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { navigate, useGoneAddress, useViewed } from "@/lib/state/workspace";

const CAMPAIGN = "camp__aaaaaa";
const LEAF = `${CAMPAIGN}::cycle_a_fork_2`;

function Viewed() {
  const viewed = useViewed();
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

  it("views a nested campaign's line off its own address's deep read, never its outer's, and the bar names no cycle", async () => {
    const a = nestedLine(CAMPAIGN, "inner__bbbbbb");
    const asked = serveTrees([a]);
    window.history.replaceState(null, "", `#/${a.inner}`);
    render(
      <InWorkspace>
        <Viewed />
      </InWorkspace>,
    );
    expect(await screen.findByText(a.leaf)).toBeTruthy();
    expect(window.location.hash).toBe(`#/${a.inner}`);
    const deep = asked.filter((p) => p.includes("/hierarchy/")).map((p) => p.split("/hierarchy/")[1]);
    expect(new Set(deep)).toEqual(new Set([a.inner]));
  });

  it("judges a nested line gone only against its own campaign's read, never the one it left", async () => {
    const a = nestedLine(CAMPAIGN, "inner__bbbbbb");
    const b = nestedLine("camp__cccccc", "inner__dddddd");
    serveTrees([a, b]);
    window.history.replaceState(null, "", `#/${a.inner}`);
    render(
      <InWorkspace>
        <Viewed />
        <Gone />
      </InWorkspace>,
    );
    expect(await screen.findByText(a.leaf)).toBeTruthy();
    act(() => navigate({ campaign: b.inner }));
    expect(await screen.findByText(b.leaf)).toBeTruthy();
    expect(screen.getByText("nothing gone")).toBeTruthy();
    expect(window.location.hash).toBe(`#/${b.inner}`);
  });
});

function Gone() {
  return <p>{useGoneAddress()?.address ?? "nothing gone"}</p>;
}

// A campaign nested under a top-level campaign's cycle, its line standing on its own leaf.
function nestedLine(top: string, innerId: string) {
  const inner = `${top}::cycle_a~${innerId}`;
  const leaf = `${inner}::cycle_b`;
  const campaign = fixture("HierarchyCampaign");
  const tree = { ...campaign, address: inner, facts: { ...campaign.facts, live_cycle: leaf }, children: [] };
  return { inner, leaf, tree };
}

// Signed in; the listing serves no campaign, and each nested campaign's own address its deep read.
function serveTrees(lines: ReturnType<typeof nestedLine>[]): string[] {
  const asked: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    const path = decodeURIComponent(new URL(url, "http://x").pathname);
    asked.push(path);
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.endsWith("/hierarchy")) return Response.json({ entries: [], docked: [] });
    const line = lines.find((l) => path.endsWith(`/hierarchy/${l.inner}`));
    return line ? Response.json(line.tree) : new Response(null, { status: 404 });
  });
  return asked;
}
