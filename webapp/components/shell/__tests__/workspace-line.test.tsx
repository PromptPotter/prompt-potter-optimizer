import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { RECONNECT_POLL_MS } from "@/lib/cadence";
import { hierarchyRead } from "@/lib/api/reads";
import { clearReadCache, GONE_CONFIRM_LIMIT, reaskRead } from "@/lib/read-cache";
import { useCampaign } from "@/lib/hooks/useRegistry";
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

  it("restores a remembered pin on the cycle its line runs on, once a fork took the line from the pinned cycle", async () => {
    const other = "camp__zzzzzz";
    const pinned = `${CAMPAIGN}::cycle_a`;
    const row = fixture("HierarchyCycle");
    const cycle = (address: string, lineLive: string) => ({ ...row, address, parent: CAMPAIGN, facts: { ...row.facts, line_live: lineLive } });
    const campaign = fixture("HierarchyCampaign");
    const serve = (lineLive: string) => {
      const forked = lineLive === pinned ? [] : [cycle(lineLive, lineLive)];
      const held = { ...campaign, address: CAMPAIGN, facts: { ...campaign.facts, live_cycle: lineLive }, children: [cycle(pinned, lineLive), ...forked] };
      const away = { ...campaign, address: other, facts: { ...campaign.facts, live_cycle: `${other}::cycle_z` }, children: [] };
      vi.stubGlobal("fetch", async (url: string) => {
        const path = new URL(url, "http://x").pathname;
        if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
        if (path.endsWith("/hierarchy")) return Response.json({ entries: [held, away], docked: [] });
        return new Response(null, { status: 404 });
      });
    };
    serve(pinned);
    window.history.replaceState(null, "", `#/${pinned}`);
    render(
      <InWorkspace>
        <Viewed />
        <Line />
      </InWorkspace>,
    );
    expect(await screen.findByText(pinned)).toBeTruthy();
    act(() => navigate({ campaign: other }, { resume: true }));
    expect(await screen.findByText(`${other}::cycle_z`)).toBeTruthy();
    // Forked offline while the page stood elsewhere: the listing's next answer names the line's cycle.
    serve(LEAF);
    reaskRead(hierarchyRead().id);
    expect(await screen.findByText(`line ${LEAF}`)).toBeTruthy();
    act(() => navigate({ campaign: CAMPAIGN }, { resume: true }));
    expect(await screen.findByText(LEAF)).toBeTruthy();
    expect(window.location.hash).toBe(`#/${LEAF}`);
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

  it("leaves a nested line its own address confirms gone, and says so", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      const gone = nestedLine(CAMPAIGN, "inner__eeeeee");
      const asked = serveTrees([]);
      window.history.replaceState(null, "", `#/${gone.inner}`);
      render(
        <InWorkspace>
          <Viewed />
          <Gone />
        </InWorkspace>,
      );
      const misses = () => asked.filter((p) => p.endsWith(`/hierarchy/${gone.inner}`)).length;
      await vi.waitFor(() => expect(misses()).toBe(1));
      for (let miss = 1; miss < GONE_CONFIRM_LIMIT; miss++) {
        await act(() => vi.advanceTimersByTimeAsync(RECONNECT_POLL_MS));
      }
      expect(misses()).toBe(GONE_CONFIRM_LIMIT);
      expect(await screen.findByText(gone.inner)).toBeTruthy();
      expect(window.location.hash).not.toBe(`#/${gone.inner}`);
    } finally {
      vi.useRealTimers();
    }
  });
});

function Line() {
  return <p>line {useCampaign(CAMPAIGN)?.facts.live_cycle}</p>;
}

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
