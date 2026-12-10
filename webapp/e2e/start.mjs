// The one door to the browser walk, for a person and the gate alike: it starts the servers the asked
// projects read (`serve.mjs`), waits until each answers health, runs `playwright test` with its own
// arguments against their URLs, and ends the servers with it. No timeout of its own: a server that
// exits before it answers ends the walk with its code, and a loaded box only waits longer, named at
// each beat.
//
//   node e2e/start.mjs [playwright test arguments]      (`npm run e2e` builds first)

import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { openSync } from "node:fs";
import { createServer } from "node:net";
import os from "node:os";
import path from "node:path";
import { PYTHON, PYTHON_ENV, REPO, WEBAPP } from "./python.mjs";

// Each worktree's own, so two checkouts' walks never share a home a server holds a file of.
const TREE = createHash("sha256").update(REPO).digest("hex").slice(0, 12);
// The throwaway PROMPTPOTTER_HOME the cold and spend server binds, which a spec may stock before it asks;
// an adopted one (`PP_E2E_COLD_BASE_URL`) binds a home only its starter names.
const COLD_HOME = process.env.PP_E2E_COLD_HOME || path.join(os.tmpdir(), `promptpotter-e2e-${TREE}`);
// The throwaway home the walk server binds, a copy of its world (`PP_E2E_WALK_WORLD`).
const WALK_HOME =
  process.env.PP_E2E_WALK_HOME || path.join(os.tmpdir(), `promptpotter-e2e-walk-${TREE}`);

const ARGS = process.argv.slice(2);

// The projects asked, read as Playwright reads `--project`: case-insensitive, `*` a wildcard, none
// meaning every one. A cold-only run never starts the server reading a walk world.
const ASKED = ARGS.flatMap((arg, i) => {
  if (arg.startsWith("--project=")) return [arg.slice("--project=".length)];
  if (arg !== "--project") return [];
  const rest = ARGS.slice(i + 1);
  const end = rest.findIndex((next) => next.startsWith("-"));
  return end < 0 ? rest : rest.slice(0, end);
});
function runs(project) {
  const matches = (asked) =>
    new RegExp(`^${asked.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*")}$`, "i").test(
      project,
    );
  return ASKED.length === 0 || ASKED.some(matches);
}

// A port the OS just handed out, so no sibling clone's walk shares one.
function freePort() {
  return new Promise((resolve, reject) => {
    const probe = createServer();
    probe.once("error", reject);
    probe.listen(0, "127.0.0.1", () => {
      const { port } = probe.address();
      probe.close(() => resolve(String(port)));
    });
  });
}

const servers = [];

// Every server ends with everything it started before the walk exits (on Windows a kill ends only
// the process it names, so its tree goes), so no port or home outlives it.
async function exit(code) {
  await Promise.all(
    servers.map(({ proc }) => {
      if (proc.exitCode !== null || proc.signalCode !== null) return undefined;
      const gone = new Promise((resolve) => proc.once("exit", resolve));
      if (process.platform === "win32") spawnSync("taskkill", ["/pid", String(proc.pid), "/T", "/F"]);
      else proc.kill("SIGTERM");
      return gone;
    }),
  );
  process.exit(code);
}

for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => exit(130));

// Never a server already up: each binds a throwaway home it stocks at startup, which adopting one
// skips. Its output goes to a file, so the walk's report stays readable; its faults are teed apart
// too (`serve.mjs`), for `harness.ts` to fail on.
async function serve(name, backend, env) {
  const port = await freePort();
  const log = path.join(os.tmpdir(), `pp-e2e-${name}-${port}.out`);
  const out = openSync(log, "w");
  const proc = spawn(
    process.execPath,
    [path.join(WEBAPP, "e2e", "serve.mjs"), "--auth=off", `--backend=${backend}`],
    { cwd: WEBAPP, stdio: ["ignore", out, out], env: { ...process.env, PP_E2E_PORT: port, ...env } },
  );
  console.log(`[e2e] the ${name} server on :${port}, its log at ${log}`);
  const server = { name, proc, log, url: `http://127.0.0.1:${port}` };
  servers.push(server);
  return server;
}

// Health asked every quarter second, each ask bounded, until it answers or its server exits; each
// beat names the server still waited on.
const BEAT_MS = 5000;
async function answered({ name, proc, log, url }) {
  const since = Date.now();
  let beat = since;
  for (;;) {
    if (proc.exitCode !== null || proc.signalCode !== null) {
      console.error(`[e2e] the ${name} server exited before it answered health; its log: ${log}`);
      await exit(proc.exitCode || 2);
    }
    try {
      if ((await fetch(`${url}/api/v1/health`, { signal: AbortSignal.timeout(BEAT_MS) })).ok) return;
    } catch {
      // Not listening yet, or no answer within the bound.
    }
    if (Date.now() - beat >= BEAT_MS) {
      beat = Date.now();
      const waited = Math.round((beat - since) / 1000);
      console.log(`[e2e] still waiting on the ${name} server's health (${waited} s); its log: ${log}`);
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
}

const urls = {};
if ((runs("cold") || runs("spend")) && process.env.PP_E2E_COLD_BASE_URL && !process.env.PP_E2E_COLD_HOME) {
  console.error(
    "[e2e] PP_E2E_COLD_BASE_URL adopts a server whose home this walk cannot know: name it in PP_E2E_COLD_HOME too.",
  );
  process.exit(2);
}
if (["walk", "touch", "touch-writes"].some(runs) && !process.env.PP_E2E_BASE_URL) {
  // Unset, the world is this tree's, which the gate answers and builds when absent.
  const world =
    process.env.PP_E2E_WALK_WORLD ||
    execFileSync(PYTHON, [path.join(REPO, "scripts", "gate.py"), "--walk-world"], {
      cwd: REPO,
      encoding: "utf8",
      env: PYTHON_ENV,
      stdio: ["ignore", "pipe", "inherit"],
    }).trim();
  // A world is synthetic, so its backend is too.
  const walk = await serve("walk", "offline", {
    PROMPTPOTTER_HOME: WALK_HOME,
    PP_E2E_WALK_WORLD: path.resolve(world),
    PP_E2E_RESET: "",
  });
  urls.PP_E2E_BASE_URL = walk.url;
}
if ((runs("cold") || runs("spend")) && !process.env.PP_E2E_COLD_BASE_URL) {
  // `spend` measures against the real backend, so a run that will spend (`PP_E2E_SPEND`, without
  // which its specs skip) serves the throwaway world live; any other serves it offline.
  const spends = runs("spend") && Boolean(process.env.PP_E2E_SPEND);
  const cold = await serve("cold", spends ? "live" : "offline", {
    PROMPTPOTTER_HOME: COLD_HOME,
    PP_E2E_RESET: "1",
    PP_E2E_WALK_WORLD: "",
  });
  urls.PP_E2E_COLD_BASE_URL = cold.url;
}

await Promise.all(servers.map(answered));
const cli = path.join(WEBAPP, "node_modules", "@playwright", "test", "cli.js");
const walk = spawn(process.execPath, [cli, "test", ...ARGS], {
  cwd: WEBAPP,
  stdio: "inherit",
  env: { ...process.env, ...urls, PP_E2E_COLD_HOME: COLD_HOME },
});
walk.on("exit", (code, signal) => exit(code ?? (signal ? 130 : 1)));
