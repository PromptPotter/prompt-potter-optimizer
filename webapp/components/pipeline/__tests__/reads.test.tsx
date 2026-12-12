import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { campaignPipelineRead } from "@/lib/api/reads";
import { clearReadCache, reaskRead } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { NodeKnobsPanel } from "../NodeKnobsPanel";
import { PipelineFlow } from "../PipelineFlow";

const denied = { kind: "denied" as const, message: "Not yours to read." };
const RE_READ = /this is its last read/;

describe("PipelineFlow — a re-read that fails says so over the body it keeps (I2)", () => {
  it("draws the kept graph and the failure line", () => {
    render(
      <InWorkspace>
        <PipelineFlow
          bare
          tone="neutral"
          layer={{
            view: {
              nodes: [{ id: "answer", description: "", kind: "llm", tier: 0, rank: 0 }],
              edges: [],
              cycle: [],
            },
            read: { status: "failed", failure: denied, kept: {} },
            connector: null,
            reach: null,
            scope: null,
            nestsNode: null,
            active: null,
            isLive: false,
          }}
        />
      </InWorkspace>,
    );
    expect(screen.getByRole("button", { name: "Node: answer" })).toBeTruthy();
    expect(screen.getByRole("alert").textContent).toMatch(
      /^Could not re-read the pipeline; this is its last read\./,
    );
  });
});

describe("NodeKnobsPanel — the knobs a failed re-read keeps say they are its last read (I2)", () => {
  let refuse = false;
  beforeEach(() => {
    refuse = false;
    clearReadCache(true);
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path: [{ campaignId: "c", cycleId: "y" }] }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
    );
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/pipeline")) {
        if (refuse) return Response.json({ detail: "no", error_id: "e" }, { status: 403 });
        return Response.json({ optimizer: "o", optimizer_setup: { knobs: {}, node_config_schema: {}, main: [] } });
      }
      return new Response(null, { status: 404 });
    });
  });
  afterEach(() => {
    clearReadCache(true);
    window.history.replaceState(null, "", window.location.pathname);
    vi.unstubAllGlobals();
  });

  it("keeps the knobs under the failure line", async () => {
    render(
      <InWorkspace>
        <NodeKnobsPanel />
      </InWorkspace>,
    );
    await screen.findByText("o declares no knobs.");
    refuse = true;
    act(() => reaskRead(campaignPipelineRead("c", "cycle:c/y").id));
    expect(await screen.findByText(RE_READ)).toBeTruthy();
    expect(screen.getByText("o declares no knobs.")).toBeTruthy();
  });
});
