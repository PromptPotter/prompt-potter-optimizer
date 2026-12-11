import { act, cleanup, render, renderHook, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { placeSteps, plotAxis, type RayStep } from "@/lib/derivations";
import { clearReadCache } from "@/lib/read-cache";
import { navigate, useAt, useViewed } from "@/lib/state/workspace";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { InWorkspace as wrapper } from "@/lib/test-utils/in-workspace";
import type { CandidateBar } from "@/lib/types";
import { Plot } from "@/components/ui";
import { DendrogramStrip, usePairedTree } from "../DendrogramStrip";
import { useTimeLane } from "../TimeLane";
import { useCandidatesModel } from "../useCandidatesModel";

beforeEach(() => {
  vi.stubGlobal("ResizeObserver", class { observe() {} disconnect() {} });
});

function bar(i: number): CandidateBar {
  const node = fixture("HierarchyCandidate", { address: `c/r${i}/k${i}` });
  node.facts.reading = fixture("ArmReading", { arm: { round: i, key: `k${i}`, label: `C${i}` } });
  return { key: node.address, idx: i, label: `C${i}`, node, reading: node.facts.reading, inFlight: false, overlap: null, verify: null, bench: null };
}

const step = (i: number): RayStep => ({
  key: `s${i}`, path: [], pathKey: "c", offset: i, ts: "2026-12-11T00:00:00Z", gapBeforeS: 0, cluster: 1,
  activity: { key: "a", tone: "quiet", label: `step ${i}`, value: null, sub: null, detail: null }, round: i, arm: `k${i}`,
});

function Lanes({ views }: { views: CandidateBar[] }) {
  const axis = plotAxis(views.map((v) => ({ key: v.key, round: v.reading?.arm.round ?? null, label: v.label })));
  const tree = usePairedTree(views, axis);
  const placed = placeSteps(views.map((_, i) => step(i)), views.map((v, i) => ({ key: v.key, round: i, arm: `k${i}` })), axis.centers, "c", () => null);
  return (
    <Plot
      axis={axis}
      hint=""
      lanes={[
        {
          key: "lineage", label: "Lineage", height: tree.height, current: null, said: () => "",
          body: <DendrogramStrip geo={tree} views={views} metric="fitness" pickedAddress={null} onSelect={() => {}} forkedFrom={new Map()} onFreeHierarchy={() => {}} />,
        },
        { key: "timeline", label: "Timeline", stops: placed.map((p) => ({ key: p.step.key, x: p.x })), current: 0, onPick: () => {}, said: (i) => `step ${i}` },
      ]}
    />
  );
}

describe("the candidates' lanes sit on an axis derived from their rows", () => {
  it("draws the tree and the steps on first paint, with no canvas mounted", () => {
    const { container } = render(<Lanes views={[bar(0), bar(1), bar(2)]} />);
    expect(container.querySelector("canvas")).toBeNull();
    expect(screen.getAllByRole("button", { name: /^Candidate C\d/ })).toHaveLength(3);
    const dots = [...container.querySelectorAll(".cand-dendro-dot")].map((d) => d.getAttribute("cx"));
    expect(dots).toEqual(["16.666667%", "50%", "83.333333%"].map((pct) => expect.stringMatching(pct.slice(0, 5))));
    expect(screen.getByRole("slider", { name: "Timeline" }).querySelectorAll("line")).toHaveLength(3);
  });
});

// A campaign at *address* whose one cycle is its root.
function served(address: string, cycleId: string) {
  const root = `${address}::${cycleId}`;
  const tree = fixture("HierarchyCampaign", { address, children: [fixture("HierarchyCycle", { address: root, parent: address })] });
  return { ...tree, facts: { ...tree.facts, root } };
}

const inner = (id: string) => [{ campaignId: "A", cycleId: "c0" }, { campaignId: id, cycleId: "ci" }];

// Three steps of the outer cycle, then one of its inner run `ia`.
const ray = (parent: string, offset: number) =>
  fixture("HierarchyStep", { address: `${parent}/@${offset}`, parent, facts: { ...SERVED.HierarchyStep.facts, offset, round: null, arm: null } });
const STEPS = { steps: [ray("A::c0", 10), ray("A::c0", 20), ray("A::c0", 30), ray("A::c0~ia::ci", 5)], cursor_prev: null };

const trees: Record<string, unknown> = {};

beforeEach(() => {
    window.history.replaceState(null, "", formatAddress({ subject: { path: inner("ia") }, views: DEFAULT_VIEWS, keys: NO_KEYS }));
    trees["/hierarchy/A::c0/@"] = STEPS;
    vi.stubGlobal("EventSource", FakeStream);
    Object.assign(trees, {
      "/hierarchy/A": served("A", "c0"),
      "/hierarchy/A::c0~ia": served("A::c0~ia", "ci"),
      "/hierarchy/A::c0~ib": served("A::c0~ib", "ci"),
    });
    vi.stubGlobal("fetch", async (url: string) => {
      const path = decodeURIComponent(new URL(url, "http://x").pathname);
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      const hit = Object.keys(trees).find((route) => path.endsWith(route));
      return hit === undefined ? new Response(null, { status: 404 }) : Response.json(trees[hit]);
    });
    clearReadCache(true);
  });
afterEach(() => {
  cleanup();
  clearReadCache(false);
  window.history.replaceState(null, "", window.location.pathname);
});

describe("the mask panel's open state is the drawn campaign's own", () => {
  it("opened on inner run A, it reads closed on inner run B and on their outer", async () => {
    const { result } = renderHook(() => useCandidatesModel(SERVED.ServedDashboard), { wrapper });
    await waitFor(() => {
      act(() => result.current.setMaskOpen(true));
      expect(result.current.maskOpen).toBe(true);
    });
    act(() => navigate({ path: inner("ib") }));
    await waitFor(() => expect(result.current.viewedPath?.[1]?.campaignId).toBe("ib"));
    await act(async () => {});
    expect(result.current.maskOpen).toBe(false);
    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }] }));
    await act(async () => {});
    expect(result.current.maskOpen).toBe(false);
    act(() => navigate({ path: inner("ia") }));
    await waitFor(() => expect(result.current.maskOpen).toBe(true));
  });
});

describe("the cursor is the address: picking a step moves the viewed moment", () => {
  const AXIS = plotAxis([{ key: "A::c0/r0/k0", round: 0, label: "C0" }]);
  const VIEWS = [bar(0)];
  const useLane = () => ({ lane: useTimeLane(VIEWS, AXIS), at: useAt(), viewed: useViewed() });

  it("a step picked is the playhead, the latest is now, and an inner run's step opens that run", async () => {
    window.history.replaceState(null, "", formatAddress({ subject: { path: [{ campaignId: "A", cycleId: "c0" }] }, views: DEFAULT_VIEWS, keys: NO_KEYS }));
    const { result } = renderHook(useLane, { wrapper });
    await waitFor(() => expect(result.current.lane.placed).toHaveLength(4));
    expect(result.current.lane.k).toBe(2);

    act(() => result.current.lane.pick(0));
    expect(result.current.at).toBe(10);
    // The lane draws up to the viewed moment, and the playhead stands on it.
    expect(result.current.lane.placed.map((p) => p.step.offset)).toEqual([10]);
    expect(result.current.lane.k).toBe(0);

    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }], at: 20 }));
    act(() => result.current.lane.pick(1));
    expect(result.current.at).toBe(20);
    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }], at: null }));
    act(() => result.current.lane.pick(2));
    expect(result.current.at).toBeNull();

    act(() => result.current.lane.pick(3));
    expect(result.current.viewed?.path).toEqual(inner("ia"));
  });
});
