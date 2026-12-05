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

const entry = (over: Record<string, unknown> = {}) => ({ at: NOW, opened: ["row"], ...over });

describe("pruneStore", () => {
  it("keeps a record from within the window", () => {
    const store = { a: entry({ at: NOW - 13 * DAY }) };
    expect(Object.keys(pruneStore(store, NOW))).toEqual(["a"]);
  });

  it("drops a record past the 14-day window", () => {
    const store = { a: entry({ at: NOW - 15 * DAY }) };
    expect(pruneStore(store, NOW)).toEqual({});
  });

  it("starts a reshaped field at its default and keeps every other field", () => {
    const store = { a: entry({ opened: "row", expandedLanes: ["x::y|cand"], toggled: ["row"] }) };
    const kept = pruneStore(store, NOW).a;
    expect(kept).not.toHaveProperty("opened");
    expect(kept?.expandedLanes).toEqual(["x::y|cand"]);
    expect(kept).not.toHaveProperty("toggled");
  });

  it("keeps no transient field and no subject left with none stored", () => {
    const store = {
      a: entry({ paging: { anchor: "c", pages: 2 }, beforeMaxSpeed: { cells: 2, abreast: 1 } }),
      b: { at: NOW, cells: { scope: "dataset", rankedBy: null } },
    };
    expect(pruneStore(store, NOW)).toEqual({ a: { at: NOW, opened: ["row"] } });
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
      ["expandedForLane", "expandedLanes", "maskOpen", "opened", "viewedPath", "viewedPick"].sort(),
    );
  });

  it("stores the device's display preferences, and neither the replayed bars nor the sidebar filter", () => {
    expect([...STORED_DEVICE_FIELDS].sort()).toEqual(
      ["everyCandidate", "sidePanelWidths", "sidebarCollapsed", "sidebarWidth", "treeShowCandidates"].sort(),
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
