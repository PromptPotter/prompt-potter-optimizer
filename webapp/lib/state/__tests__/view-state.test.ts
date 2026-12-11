import { describe, expect, it } from "vitest";
import {
  pruneStore,
  setViewState,
  STORED_DEVICE_FIELDS,
  STORED_FIELDS,
  viewStateOf,
} from "@/lib/state/view-state";

const DAY = 24 * 60 * 60 * 1000;
const NOW = 1_800_000_000_000;

const entry = (over: Record<string, unknown> = {}) => ({ at: NOW, flipped: ["row"], ...over });

describe("pruneStore", () => {
  it("keeps a record from within the 14-day window and drops one past it", () => {
    const store = { a: entry({ at: NOW - 13 * DAY }), b: entry({ at: NOW - 15 * DAY }) };
    expect(Object.keys(pruneStore(store, NOW))).toEqual(["a"]);
  });

  it("starts a reshaped field at its default and keeps every other field", () => {
    const store = { a: entry({ flipped: "row", expandedLanes: ["x::y|cand"], toggled: ["row"] }) };
    const kept = pruneStore(store, NOW).a;
    expect(kept).not.toHaveProperty("flipped");
    expect(kept?.expandedLanes).toEqual(["x::y|cand"]);
    expect(kept).not.toHaveProperty("toggled");
  });

  it("keeps no transient field and no subject left with none stored", () => {
    const store = {
      a: entry({ paging: { anchor: "c", pages: 2 }, beforeMaxSpeed: { cells: 2, abreast: 1 } }),
      b: { at: NOW, cells: { scope: "dataset", rankedBy: null } },
    };
    expect(pruneStore(store, NOW)).toEqual({ a: { at: NOW, flipped: ["row"] } });
  });

  it("evicts the campaigns viewed least recently once over the cap, with every subject under them", () => {
    const store: Record<string, unknown> = {};
    for (let i = 0; i < 30; i++) store[`c${i}`] = entry({ at: NOW - (30 - i) * 1000 });
    store["c0::cycle_a"] = entry({ at: NOW - 30 * 1000 });
    store["c29::cycle_a"] = entry({ at: NOW - 30 * 1000 });
    const kept = Object.keys(pruneStore(store, NOW));
    expect(kept).toHaveLength(25);
    expect(kept).not.toContain("c0");
    expect(kept).not.toContain("c0::cycle_a");
    expect(kept).toContain("c29::cycle_a");
  });

  it("survives a malformed entry instead of throwing the whole store away", () => {
    const store = { a: entry(), bad: null };
    expect(Object.keys(pruneStore(store, NOW))).toEqual(["a"]);
  });
});

describe("the keyed view store", () => {
  it("stores no measurement — every persisted field is an id, a flag, or a UI key", () => {
    expect([...STORED_FIELDS].sort()).toEqual(
      ["expandedForLane", "expandedLanes", "maskOpen", "flipped", "viewedPath", "viewedPick"].sort(),
    );
  });

  it("stores the device's display preferences, and neither the replayed bars nor the sidebar filter", () => {
    expect([...STORED_DEVICE_FIELDS].sort()).toEqual(
      ["everyCandidate", "sidebarCollapsed", "sidebarWidth", "treeShowCandidates"].sort(),
    );
  });

  it("keeps each subject's fields apart, and a null subject keeps nothing", () => {
    setViewState("camp-a", { maskOpen: true, beforeMaxSpeed: { cells: 2, abreast: 1 } });
    setViewState(null, { maskOpen: true });
    expect(viewStateOf("camp-a").maskOpen).toBe(true);
    expect(viewStateOf("camp-a").beforeMaxSpeed).toEqual({ cells: 2, abreast: 1 });
    expect(viewStateOf("camp-b").maskOpen).toBe(false);
    expect(viewStateOf(null).maskOpen).toBe(false);
  });
});
