import { defineConfig, devices } from "@playwright/test";
import { DESKTOP } from "./e2e/world";

// The servers are started outside Playwright, by the one door a person and the gate share
// (`e2e/start.mjs`), which hands each its URL: walk and touch read a copy of a walk world, cold and
// spend a throwaway PROMPTPOTTER_HOME. Either may be set by hand to walk a server already up.
const WALK_URL = process.env.PP_E2E_BASE_URL;
const COLD_URL = process.env.PP_E2E_COLD_BASE_URL;
if (!WALK_URL && !COLD_URL) {
  throw new Error("no server to walk: run `node e2e/start.mjs` (or `npm run e2e`), which starts them");
}

const PHONE = {
  ...devices["Desktop Chrome"],
  viewport: { width: 390, height: 844 },
  hasTouch: true,
  isMobile: true,
  baseURL: WALK_URL,
};
// The one walk spec that writes: its keys tab files `list-api-tokens`, a line in the workspace's
// command log that moves the feed every open page re-reads, so it walks after the read-only ones.
const WRITES = /walk[/\\]account\.spec\.ts/;

// The read-only walk runs as wide as the run asks (`--workers`; Playwright's default is half the
// box's cores); a project over a stateful server walks one test at a time.
export default defineConfig({
  testDir: "./e2e",
  forbidOnly: !!process.env.CI,
  // Every run, green too, leaves each spec's seconds in `test-results/durations.json`.
  reporter: [
    process.env.CI ? ["github"] : ["list"],
    ["json", { outputFile: "test-results/durations.json" }],
  ],
  timeout: 60_000,
  expect: { timeout: 15_000 },
  use: {
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "off",
    ignoreHTTPSErrors: true,
  },
  projects: [
    {
      // Only the specs whose layout exists at desktop width alone; the phone walks the rest.
      name: "walk",
      testMatch: /walk[/\\].*\.spec\.ts/,
      testIgnore: WRITES,
      grep: new RegExp(DESKTOP.tag),
      fullyParallel: true,
      // No project retries: a spec red then green on its retry is a defect, and the gate names it red.
      use: { ...devices["Desktop Chrome"], baseURL: WALK_URL },
    },
    {
      // The walk on a phone, the operator's surface: `hasTouch` + `isMobile` make `(pointer:coarse)` match.
      name: "touch",
      testMatch: /walk[/\\].*\.spec\.ts/,
      testIgnore: WRITES,
      grepInvert: new RegExp(DESKTOP.tag),
      fullyParallel: true,
      use: PHONE,
    },
    {
      // One at a time, after both: nothing reads the walk world while it writes.
      name: "touch-writes",
      testMatch: WRITES,
      grepInvert: new RegExp(DESKTOP.tag),
      dependencies: ["walk", "touch"],
      workers: 1,
      use: PHONE,
    },
    {
      // One at a time: its server is stateful (`PP_E2E_RESET` stocks it once, and a spec stocks it more).
      name: "cold",
      testMatch: /cold[/\\].*\.spec\.ts/,
      workers: 1,
      use: { ...devices["Desktop Chrome"], baseURL: COLD_URL },
    },
    {
      name: "spend",
      testMatch: /spend[/\\].*\.spec\.ts/,
      workers: 1,
      use: { ...devices["Desktop Chrome"], baseURL: COLD_URL },
    },
  ],
});
