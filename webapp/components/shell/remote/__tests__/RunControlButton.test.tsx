import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { FakeStream } from "@/lib/__tests__/fake-stream";
import { DEFAULT_VIEWS, NO_KEYS, formatAddress } from "@/lib/address";
import { commands } from "@/lib/api";
import { ApiError } from "@/lib/api/client";
import { clearIncidents } from "@/lib/diagnostics";
import { clearReadCache } from "@/lib/read-cache";
import { SERVED, fixture } from "@/lib/test-fixtures";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { RunControlButton } from "../RunControlButton";

// A cycle still running, which offers a pause.
const PAUSE_WORDS = "Pause run";
const PAUSING_NOTE = "Finishing scoring samples — will pause after the current sample.";
const RUNNING = fixture("ServedDashboard", {
  run_phase: "running",
  stop: null,
  pausing_note: PAUSING_NOTE,
  admission: { ...SERVED.ServedDashboard.admission, offers: "pause", label: PAUSE_WORDS },
});

// The viewed cycle, the link the test moves; both cycles run, so each offers a pause.
const view = (cycleId: string) =>
  act(() => {
    const path = [{ campaignId: "c", cycleId }];
    window.history.replaceState(
      null,
      "",
      formatAddress({ subject: { path }, views: DEFAULT_VIEWS, keys: NO_KEYS, pins: [] }),
    );
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  });

const PAUSING = PAUSING_NOTE;

// A stopped cycle whose last claim, a Start, was refused: it still offers a start.
const REFUSED_WORDS = "Runs need an openrouter key: add one on the Account tab.";
const START_WORDS = "Start run";
const REFUSED = fixture("ServedDashboard", {
  admission: {
    ...SERVED.ServedDashboard.admission,
    offers: "start",
    label: START_WORDS,
    refusal: null,
    refused_with: { code: "no_api_key", message: REFUSED_WORDS, details: {}, next_acts: [], notes: [] },
  },
});
let served: typeof RUNNING = RUNNING;

describe("RunControlButton — the dock words the cycle it views", () => {
  beforeEach(() => {
    vi.stubGlobal("EventSource", FakeStream);
    vi.stubGlobal("fetch", async (url: string) => {
      const path = new URL(url, "http://x").pathname;
      if (path.endsWith("/auth/me"))
        return Response.json({ tenant_id: "t", user_id: "u" });
      return path.endsWith("/dashboard")
        ? Response.json(served)
        : new Response(null, { status: 404 });
    });
    clearReadCache(true);
  });
  afterEach(() => {
    cleanup();
    clearIncidents();
    clearReadCache(false);
    window.history.replaceState(null, "", window.location.pathname);
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
    served = RUNNING;
  });

  it("words how the last claim ended, from `refused_with`, beside the Start it still offers", async () => {
    served = REFUSED;
    view("A");
    render(
      <InWorkspace>
        <RunControlButton />
      </InWorkspace>,
    );
    expect(await screen.findByText(`Last launch refused: ${REFUSED_WORDS}`)).toBeTruthy();
    expect(screen.getByRole("button", { name: START_WORDS })).toBeTruthy();
  });

  const answers: [
    string,
    (settle: {
      resolve: (v: never) => void;
      reject: (e: unknown) => void;
    }) => void,
  ][] = [
    ["landed", (s) => s.resolve({} as never)],
    ["refused", (s) => s.reject(new ApiError(409, "/commands/pause"))],
  ];
  for (const [answered, answer] of answers) {
    it(`paints nothing on B when A's pause settles ${answered} after the view moved`, async () => {
      let settle!: {
        resolve: (v: never) => void;
        reject: (e: unknown) => void;
      };
      vi.spyOn(commands, "pause").mockReturnValue(
        new Promise<never>((resolve, reject) => (settle = { resolve, reject })),
      );
      view("A");
      render(
        <InWorkspace>
          <RunControlButton />
        </InWorkspace>,
      );
      fireEvent.click(await screen.findByRole("button", { name: PAUSE_WORDS }));
      expect(screen.getByText(PAUSING)).toBeTruthy();
      view("B");
      await act(async () => answer(settle));
      expect(screen.queryByText(PAUSING)).toBeNull();
      expect(screen.queryByRole("alert")).toBeNull();
      expect(
        (await screen.findByRole("button", { name: PAUSE_WORDS })).hasAttribute(
          "disabled",
        ),
      ).toBe(false);
    });
  }
});
