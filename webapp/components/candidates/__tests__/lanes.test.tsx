import { act, cleanup, fireEvent, render, renderHook, screen, waitFor } from "@testing-library/react";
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
import { AHEAD_LABELS } from "@/lib/api/types";
import { SpendPane } from "@/components/dashboard/scoring/SpendPane";
import { CandidatesPane } from "../CandidatesPane";
import { DendrogramStrip, usePairedTree } from "../DendrogramStrip";
import { useTimeLane } from "../TimeLane";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { useViewedLineage } from "@/lib/state/lineage";

// What the pane and its toolbar read for the mask panel: the drawn campaign's view state.
function useMaskPanel() {
  const at = useViewedLineage().tree?.address ?? null;
  const maskOpen = useViewState(at, "maskOpen");
  return { maskOpen, setMaskOpen: (open: boolean) => setViewState(at, { maskOpen: open }), viewedPath: useViewed()?.path ?? null };
}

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
  const axis = plotAxis(views.map((v) => ({ key: v.key, round: v.reading?.arm.round ?? null, label: v.label, ahead: false })));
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
    window.history.replaceState(null, "", formatAddress({ subject: { path: inner("ia") }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }));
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
    const { result } = renderHook(() => useMaskPanel(), { wrapper });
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

// The served run's cycle read at a moment behind its head: one candidate ahead, mid round 1 where
// *measured* has round 1 measured in part; *inner* adds an inner run its cycle holds (a bar of no round).
const SERVED_CYCLE = `${SERVED.ServedDashboard.campaign_id}::${SERVED.ServedDashboard.cycle_id}`;
function behindHead({ measured = false, inner = false } = {}) {
  const origin = SERVED.ServedDashboard.line[0]!;
  const arm = (n: number) => ({ ...origin.reading.arm, round: 1, key: `k${n}`, label: `C1.${n}` });
  const at = (n: number) => `${SERVED_CYCLE}/r1/k${n}`;
  const line = measured ? [origin, { ...origin, address: at(1), reading: { ...origin.reading, arm: arm(1) } }] : [origin];
  const candidates = line.map((a) => fixture("HierarchyCandidate", { address: a.address, parent: SERVED_CYCLE, label: a.reading.arm.label }));
  const cycle = fixture("HierarchyCycle", { address: SERVED_CYCLE, parent: SERVED.ServedDashboard.campaign_id, children: [] });
  const outline = { address: `${SERVED_CYCLE}~i::ci`, parent: SERVED_CYCLE, entry_kind: "inner_cycle" as const, label: "inner", children: [], facts: { standing: null, spawn: null, rounds_closed: 0, deep: cycle.facts.deep } };
  const round = fixture("HierarchyRound", { address: `${SERVED_CYCLE}/r1`, parent: SERVED_CYCLE, children: candidates });
  const host = fixture("HierarchyCampaign", { address: SERVED.ServedDashboard.campaign_id });
  const unplaced = { address: `${SERVED_CYCLE}~i`, parent: SERVED_CYCLE, entry_kind: "inner_campaign" as const, label: "i", status: host.state.status, span: host.span, caveat: null, children: [outline] };
  const tree = { ...host, children: [{ ...cycle, children: [round, ...(inner ? [unplaced] : [])] }] };
  Object.assign(trees, {
    "/dashboard": fixture("ServedDashboard", { line, ahead: [{ address: at(2), arm: arm(2) }] }),
    [`/hierarchy/${SERVED.ServedDashboard.campaign_id}`]: { ...tree, facts: { ...tree.facts, root: SERVED_CYCLE } },
    [`/hierarchy/${SERVED_CYCLE}/@`]: { steps: [ray(SERVED_CYCLE, 10), ray(SERVED_CYCLE, 20)], cursor_prev: null },
  });
  const path = [{ campaignId: SERVED.ServedDashboard.campaign_id, cycleId: SERVED.ServedDashboard.cycle_id }];
  window.history.replaceState(null, "", formatAddress({ subject: { path, at: 15 }, views: DEFAULT_VIEWS, keys: { ...NO_KEYS, costDocked: true }, pins: [] }));
  return { path, word: `C1.2 · ${AHEAD_LABELS.ahead}` };
}

// What a lane's reading line and its control say at its last slot.
function saysAtEnd(name: string): [string | null, string | null] {
  const track = screen.getByRole("slider", { name });
  fireEvent.keyDown(track, { key: "End" });
  return [screen.getByRole("status").textContent, track.getAttribute("aria-valuetext")];
}

describe("a moment behind its head draws the head's later candidates on the one axis, holding no value", () => {
  it("the bars and the docked cost lane say an ahead slot by its label and the served word, never a lane's own", async () => {
    const { word } = behindHead();
    const { container } = render(<CandidatesPane />, { wrapper });
    await screen.findByRole("slider", { name: "Fitness" });
    expect(container.querySelectorAll("[data-ahead]").length).toBeGreaterThan(0);
    expect(saysAtEnd("Fitness")).toEqual([word, word]);
    fireEvent.keyDown(screen.getByRole("slider", { name: "Fitness" }), { key: "Escape" });
    expect(saysAtEnd("Spend")).toEqual([word, word]);
    // The playhead drawn stands on the moment; before every loaded step none is drawn.
    await waitFor(() => expect(container.querySelector("[style*='--at']")).not.toBeNull());
    act(() => navigate({ path: behindHead().path, at: 9 }));
    await waitFor(() => expect(container.querySelector("[style*='--at']")).toBeNull());
  });

  it("the Spend pane's own axis lays the slot ahead and says it so", async () => {
    const { word } = behindHead();
    render(<SpendPane />, { wrapper });
    await screen.findByRole("slider", { name: "Spend" });
    expect(saysAtEnd("Spend")).toEqual([word, word]);
  });

  it("mid round on an L4 outer, the slot ahead joins its round's band before the inner runs: no round is labelled twice", async () => {
    behindHead({ measured: true, inner: true });
    render(<CandidatesPane />, { wrapper });
    const labels = [...(await screen.findByRole("region", { name: "Fitness" })).querySelectorAll("[aria-hidden] > span")].map((l) => l.textContent).filter((t) => /^R\d+$/.test(t));
    expect(labels).toEqual(["R0", "R1"]);
  });
});

describe("the cursor is the address: picking a step moves the viewed moment", () => {
  const AXIS = plotAxis([{ key: "A::c0/r0/k0", round: 0, label: "C0", ahead: false }]);
  const BARS = [{ key: "A::c0/r0/k0", round: 0, arm: "k0" }];
  const useLane = () => ({ lane: useTimeLane(BARS, AXIS), at: useAt(), viewed: useViewed() });

  it("a step picked is the playhead, the latest is now, and an inner run's step opens that run", async () => {
    window.history.replaceState(null, "", formatAddress({ subject: { path: [{ campaignId: "A", cycleId: "c0" }] }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }));
    const { result } = renderHook(useLane, { wrapper });
    await waitFor(() => expect(result.current.lane.placed).toHaveLength(4));
    expect(result.current.lane.k).toBe(2);

    act(() => result.current.lane.pick(0));
    expect(result.current.at).toBe(10);
    // The lane draws the whole run, and the playhead stands on the viewed moment.
    expect(result.current.lane.placed.map((p) => p.step.offset)).toEqual([10, 20, 30, 5]);
    expect(result.current.lane.k).toBe(0);
    // A moment before every loaded step stands on none (the drawn playhead: the bars' world above).
    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }], at: 9 }));
    expect(result.current.lane.k).toBe(-1);
    act(() => navigate({ path: [{ campaignId: "A", cycleId: "c0" }], at: 25 }));
    expect(result.current.lane.k).toBe(1);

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
