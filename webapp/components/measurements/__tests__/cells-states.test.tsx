import type { ReactNode } from "react";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { PairwiseComparison } from "@/lib/api/types";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { fixture } from "@/lib/test-fixtures";
import { SubjectFlips } from "@/components/searchpoint/SubjectFlips";
import { MeasurementsPane } from "../MeasurementsPane";
import { Roster } from "../Roster";

// Signed out, so every gated read rests idle; the cells read, ungated, answers 404.
function serveNoSlice(): void {
  vi.stubGlobal(
    "fetch",
    async (url: string) =>
      new Response(null, { status: url.includes("/cells?") ? 404 : 401 }),
  );
}

function view(pane: ReactNode) {
  return render(<InWorkspace>{pane}</InWorkspace>);
}

describe("a cells read's answer, as its panes say it", () => {
  beforeEach(() => clearReadCache(true));

  it("says a 404 is no cells yet: answered, never loading", async () => {
    serveNoSlice();
    view(
      <MeasurementsPane
        preset={{
          path: [{ campaignId: "c", cycleId: "y" }],
          datasetName: "ds",
          scope: "cycle",
        }}
      />,
    );
    expect(await screen.findByText("No measured cells here yet.")).toBeTruthy();
    expect(screen.queryByText("Loading…")).toBeNull();
  });

  it("says an idle roster read names nothing to read, never that it loads", async () => {
    serveNoSlice();
    view(<Roster>{() => null}</Roster>);
    await act(async () => {});
    expect(
      screen.getByText("Open a campaign to see its samples."),
    ).toBeTruthy();
    expect(screen.queryByText(/^Reading this campaign’s samples/)).toBeNull();
    expect(
      screen.queryByText("No samples on this campaign’s dataset yet."),
    ).toBeNull();
  });

  it("says a refused read on the flips card, never a list of empty cells", async () => {
    // Signed in, following c::y on dataset ds; every cells read is refused.
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me"))
        return Response.json({ tenant_id: "t", user_id: "u" });
      if (path.endsWith("/sessions/active")) {
        return Response.json({
          hop: { campaign_id: "c", cycle_id: "y" },
          said: null,
        });
      }
      const cycle = fixture("HierarchyCycle", { address: "c::y", parent: "c" });
      if (path.endsWith("/hierarchy")) {
        return Response.json({
          entries: [
            fixture("HierarchyCampaign", { address: "c", children: [cycle] }),
          ],
          docked: [],
        });
      }
      // The viewed leaf's dataset is its served subtree tag.
      if (path.endsWith("/hierarchy/c")) {
        return Response.json(
          fixture("HierarchyCampaign", { address: "c", children: [cycle] }),
        );
      }
      return new Response(null, {
        status: path.endsWith("/cells") ? 403 : 404,
      });
    });
    const hit = fixture("ReadPair");
    const vsOrigin: PairwiseComparison = {
      subject_a: "candidate:c/y/r0/a0",
      subject_b: "candidate:c/y/r1/a1",
      reading: hit,
      hit: {
        ...hit,
        headline: {
          ...hit.headline,
          flips: { gained: 1, lost: 0, unchanged: 9 },
        },
      },
      gained: ["s1"],
      lost: [],
    };
    view(
      <SubjectFlips
        vsOrigin={vsOrigin}
        partial={null}
        before={{ key: "a0", round: 0, label: "C0", title: "C0" }}
        after={{ key: "a1", round: 1, label: "C1.1", title: "C1.1" }}
      />,
    );
    fireEvent.focus(screen.getByText("now right").parentElement!);
    expect(
      await screen.findByText(/Could not read the flipped cells\./),
    ).toBeTruthy();
  });
});
