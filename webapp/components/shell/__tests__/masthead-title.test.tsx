import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { RunMasthead } from "../masthead/RunMasthead";

// Signed in; the listing and the deep read serve the offline world's campaign, nothing else.
function serveCampaign(): string {
  const campaign = fixture("HierarchyCampaign");
  vi.stubGlobal("fetch", async (url: string) => {
    const path = decodeURIComponent(new URL(url, "http://x").pathname);
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    if (path.endsWith("/hierarchy")) return Response.json({ entries: [campaign], docked: [] });
    if (path.endsWith(`/hierarchy/${campaign.address}`)) return Response.json(campaign);
    return new Response(null, { status: 404 });
  });
  return campaign.children[0]!.address;
}

describe("the masthead's first line says what the page shows", () => {
  beforeEach(() => clearReadCache(true));
  afterEach(() => window.history.replaceState(null, "", window.location.pathname));

  it("names the viewed leaf's served dataset and the model ids its pipeline resolved", async () => {
    window.history.replaceState(null, "", `#/${serveCampaign()}`);
    const { container } = render(
      <InWorkspace>
        <RunMasthead />
      </InWorkspace>,
    );
    expect(await screen.findByText("openai/gpt-oss-20b:nitro")).toBeTruthy();
    expect(container.querySelector(".run-title .run-name")?.textContent).toBe("justlogic/d234");
  });
});
