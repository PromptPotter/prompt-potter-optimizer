import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { commands } from "@/lib/api";
import type { ForkPreviewResponse } from "@/lib/api/types";
import { clearIncidents } from "@/lib/diagnostics";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { clearReadCache } from "@/lib/read-cache";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { selectedCandidateOf } from "@/lib/types";
import { SteerForkPanel } from "../SteerForkPanel";

// The fork's searchpoint: two prompt nodes, and a param the campaign holds (`movable_by` empty).
const PATH = [{ campaignId: "c", cycleId: "A" }];
const PIPELINE = {
  view: {
    nodes: [
      { id: "n1", description: "one", kind: "llm", tier: 0, rank: 0 },
      { id: "n2", description: "two", kind: "llm", tier: 1, rank: 1 },
    ],
    edges: [],
    cycle: [],
  },
  node_config_schema: {
    n1: [
      fixture("NodeConfigParam", { key: "temperature", kind: "number", value: 0.3, movable_by: [], lockable: true }),
      fixture("NodeConfigParam", { key: "task", kind: "prompt", value: "a", movable_by: ["optimizer"], lockable: true }),
    ],
    n2: [fixture("NodeConfigParam", { key: "task", kind: "prompt", value: "b", movable_by: ["optimizer"], lockable: true })],
  },
  model_capabilities: {},
  is_single_node: false,
};
const ROUND = fixture("RoundView", {
  round: 1,
  candidates: [
    fixture("ServedArm", {
      reading: fixture("ArmReading", { arm: { round: 1, key: "c1", label: "C1" } }),
      prompts: { n1: { fields: { task: "a" }, shots: [] }, n2: { fields: { task: "b" }, shots: [] } },
    }),
  ],
});
const CLEAN: ForkPreviewResponse = { steer: "clean", permitted: {}, refusal: null };

describe("SteerForkPanel — the start it sends is what the operator edited", () => {
  beforeEach(() => {
    vi.stubGlobal("EventSource", FakeStream);
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/pipeline")) return Response.json(PIPELINE);
      if (path.endsWith("/rounds/1")) return Response.json(ROUND);
      if (path.endsWith("/fork-preview")) return Response.json(CLEAN);
      return new Response(null, { status: 404 });
    });
    clearReadCache(true);
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path: PATH }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
    );
  });
  afterEach(() => {
    cleanup();
    clearIncidents();
    clearReadCache(false);
    window.history.replaceState(null, "", window.location.pathname);
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  const panel = async () => {
    render(
      <InWorkspace>
        <SteerForkPanel
          candidate={selectedCandidateOf("A", 1, "c1", "C1")}
          path={PATH}
          pipelineAt={null}
          onDone={() => {}}
          onCancel={() => {}}
        />
      </InWorkspace>,
    );
    return waitFor(() => {
      const boxes = screen.getAllByRole("textbox", { name: "task" });
      expect(boxes).toHaveLength(2);
      return boxes;
    });
  };
  // A field commits on blur, as the editor files it.
  const type = (box: HTMLElement, text: string) => {
    fireEvent.change(box, { target: { value: text } });
    fireEvent.blur(box);
  };
  const confirmed = async () => {
    const fork = vi.spyOn(commands, "fork-cycle").mockResolvedValue({} as never);
    const button = screen.getByRole("button", { name: "Confirm steered fork" });
    await waitFor(() => expect(button.hasAttribute("disabled")).toBe(false));
    await act(async () => fireEvent.click(button));
    const start = fork.mock.calls[0]![0].start;
    expect(start).toBeDefined();
    return start!;
  };

  // The fork's start is built here, sent with no round trip: every edit rides it, two nodes' committed
  // in turn both, and a held param the operator opened is sent open on its node alone. A node the start
  // names no narrowing for inherits the campaign's (`CycleStart.node_narrowing`).
  it("sends every edit the operator made, and only those", async () => {
    const [n1, n2] = await panel();
    type(n1!, "a2");
    type(n2!, "b2");
    fireEvent.click(screen.getByRole("button", { name: "🔒" }));
    const start = await confirmed();
    expect(start.origin_prompts).toEqual({
      n1: { fields: { task: "a2" }, shots: [] },
      n2: { fields: { task: "b2" }, shots: [] },
    });
    expect(Object.keys(start.node_narrowing ?? {})).toEqual(["n1"]);
    expect(start.node_narrowing?.n1).toContainEqual(expect.objectContaining({ key: "temperature", open: true }));
  });
});
