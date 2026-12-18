import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { ROWS_RAN_LABELS, type ServedRound } from "@/lib/api/types";
import { clearReadCache } from "@/lib/read-cache";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { SampleTrajectory } from "../SampleTrajectory";

// The viewed cycle's dashboard serves these rounds, each on a set of its own.
function serve(ran: ServedRound["rows_ran"][]): void {
  const rounds = ran.map((rows_ran, round) =>
    fixture("ServedRound", { round, rows_ran, selection: [1, 2], selection_movement: ["new", "new"] }),
  );
  const dash = fixture("ServedDashboard", { rounds, sample_coverage: { ...SERVED.ServedDashboard.sample_coverage, first_measured: [1, 2] } });
  vi.stubGlobal("EventSource", FakeStream);
  vi.stubGlobal("fetch", async (url: string) => {
    const path = new URL(url, "http://x").pathname;
    if (path.endsWith("/auth/me")) return Response.json({ tenant_id: "t", user_id: "u" });
    return path.endsWith("/dashboard") ? Response.json(dash) : new Response(null, { status: 404 });
  });
  clearReadCache(true);
  window.history.replaceState(null, "", formatAddress({ subject: { path: [{ campaignId: "c", cycleId: "y" }] }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }));
}

const draw = () => render(<InWorkspace><SampleTrajectory /></InWorkspace>);

afterEach(() => {
  cleanup();
  clearReadCache(false);
  window.history.replaceState(null, "", window.location.pathname);
  vi.unstubAllGlobals();
});

describe("the sample trajectory says how each round's rows ran, in the server's word", () => {
  it("says a word the rounds share once, in the toolbar, and no false objective", async () => {
    serve([null, "informative", "informative"]);
    const { container } = draw();
    expect(await screen.findByText(`rows ${ROWS_RAN_LABELS.informative}`)).toBeTruthy();
    expect(container.textContent).not.toContain("decision_information_gain");
    expect(screen.getAllByRole("rowheader").map((h) => h.getAttribute("title"))).toEqual([null, null, null]);
  });

  it("where the rounds differ, says each on its own row and none in the toolbar", async () => {
    serve(["random", "cold"]);
    draw();
    const heads = await screen.findAllByRole("rowheader");
    expect(heads.map((h) => h.getAttribute("title"))).toEqual([`rows ${ROWS_RAN_LABELS.random}`, `rows ${ROWS_RAN_LABELS.cold}`]);
    expect(screen.queryByText(/^rows /)).toBeNull();
  });
});
