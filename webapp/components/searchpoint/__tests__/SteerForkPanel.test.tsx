import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import type { ForkPreviewResponse } from "@/lib/api/types";
import { clearIncidents } from "@/lib/diagnostics";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { selectedCandidateOf } from "@/lib/types";
import { SteerForkPanel } from "../SteerForkPanel";

const NO_KEY = "Runs need an openrouter key: add one on the Account tab.";
// The fork's launch is refused although the steer itself stays inside what each node permits.
const PREVIEW: ForkPreviewResponse = {
  steer: "clean",
  permitted: {},
  refusal: { code: "no_api_key", message: NO_KEY, details: {}, next_acts: [], notes: [] },
};

describe("SteerForkPanel — Confirm answers the refusal its preview serves", () => {
  beforeEach(() => {
    vi.stubGlobal("EventSource", FakeStream);
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
      return path.endsWith("/fork-preview")
        ? Response.json(PREVIEW)
        : new Response(null, { status: 404 });
    });
    clearReadCache(true);
  });
  afterEach(() => {
    cleanup();
    clearIncidents();
    clearReadCache(false);
    vi.unstubAllGlobals();
  });

  it("disables Confirm and words the refusal", async () => {
    render(
      <InWorkspace>
        <SteerForkPanel
          candidate={selectedCandidateOf("A", 1, "c1", "C1")}
          path={[{ campaignId: "c", cycleId: "A" }]}
          pipelineAt={null}
          onDone={() => {}}
          onCancel={() => {}}
        />
      </InWorkspace>,
    );
    expect(await screen.findByText(NO_KEY)).toBeTruthy();
    await waitFor(() =>
      expect(
        screen.getByRole("button", { name: "Confirm steered fork" }).hasAttribute("disabled"),
      ).toBe(true),
    );
  });
});
