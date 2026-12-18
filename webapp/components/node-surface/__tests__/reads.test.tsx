import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress, nodeKey } from "@/lib/address";
import { campaignPipelineRead, roundRead } from "@/lib/api/reads";
import { clearReadCache, reaskRead } from "@/lib/read-cache";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { ThreadProvider } from "@/lib/state/chat-thread";
import { IngestFlowProvider } from "@/lib/state/ingest-flow";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { MeasurementRun } from "../MeasurementRun";
import { NodeConfigEditor } from "../NodeConfigEditor";
import { NodePane } from "../NodePane";

// Each holder draws its body off a read, then the read's re-ask is refused: the body stays, and the
// failure is said over it (I2), never a stale body alone.
const PATH = [{ campaignId: "c", cycleId: "y" }];
const SUBJECT = "cycle:c/y";
const RE_READ = /this is its last read/;
const ARM = { round: 1, key: "k1", label: "C1.1" };

const PIPELINE = {
  view: {
    nodes: [{ id: "n", description: "Answers the question.", kind: "llm", tier: 0, rank: 0 }],
    edges: [],
    cycle: [],
  },
  node_config_schema: {
    n: [fixture("NodeConfigParam", { key: "temperature", kind: "number", value: 0.3, movable_by: [], lockable: true })],
  },
  model_capabilities: {},
  is_single_node: true,
};
const ROUND = fixture("RoundView", {
  round: 1,
  candidates: [fixture("ServedArm", { reading: fixture("ArmReading", { arm: ARM }) })],
});

let refused: string | null = null;
beforeEach(() => {
  refused = null;
  clearReadCache(true);
  window.history.replaceState(
    null,
    "",
    formatAddress({ subject: { path: PATH }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
  );
  vi.stubGlobal("fetch", async (url: string) => {
    const path = new URL(url, "http://x").pathname;
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (refused !== null && path.endsWith(refused)) {
      return Response.json({ detail: "no", error_id: "e" }, { status: 403 });
    }
    if (path.endsWith("/pipeline")) return Response.json(PIPELINE);
    if (path.endsWith("/dashboard")) return Response.json(SERVED.ServedDashboard);
    if (path.endsWith("/rounds/1")) return Response.json(ROUND);
    return new Response(null, { status: 404 });
  });
});
afterEach(() => {
  clearReadCache(true);
  window.history.replaceState(null, "", window.location.pathname);
  vi.unstubAllGlobals();
});

function refuse(tail: string, id: string) {
  refused = tail;
  act(() => reaskRead(id));
}

describe("a node's panes keep their body under a failed re-read, and say so", () => {
  it("NodeConfigEditor", async () => {
    render(
      <InWorkspace>
        <NodeConfigEditor
          mode="search-space"
          pipelineAt={{ campaignId: "c", subject: SUBJECT }}
          scope="target"
          overlay={{}}
          node="n"
          readOnly={false}
          compact={undefined}
          modelCapabilities={undefined}
          onApply={() => {}}
          onNarrowing={undefined}
          onChange={undefined}
          keysAskedElsewhere={undefined}
        />
      </InWorkspace>,
    );
    await screen.findByText("🔒");
    refuse("/pipeline", campaignPipelineRead("c", SUBJECT).id);
    expect(await screen.findByText(RE_READ)).toBeTruthy();
    expect(screen.getByText("🔒")).toBeTruthy();
  });

  it("NodePane", async () => {
    render(
      <InWorkspace>
        <ThreadProvider>
        <IngestFlowProvider>
          <NodePane nodeKey={nodeKey({ id: "n", scope: "target" })} />
        </IngestFlowProvider>
        </ThreadProvider>
      </InWorkspace>,
    );
    await screen.findByText("Answers the question.");
    refuse("/pipeline", campaignPipelineRead("c", SUBJECT).id);
    expect(await screen.findByText(RE_READ)).toBeTruthy();
    expect(screen.getByText("Answers the question.")).toBeTruthy();
  });

  it("MeasurementRun", async () => {
    render(
      <InWorkspace>
        <MeasurementRun round={1} />
      </InWorkspace>,
    );
    await screen.findAllByRole("button", { name: /^C1\.1/ });
    refuse("/rounds/1", roundRead(PATH, 1).id);
    expect((await screen.findByRole("alert")).textContent).toMatch(/^Could not re-read round 1; this is its last read/);
    expect(screen.getAllByRole("button", { name: /^C1\.1/ }).length).toBeGreaterThan(0);
  });
});
