// It does not build — `npm run e2e` builds once, since two servers start at once. `start.mjs` starts it
// for a walk, `fake_issuer.ts` for its signed-in spec, each naming the port.

import { spawn, spawnSync } from "node:child_process";
import { appendFileSync, existsSync, rmSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { PYTHON, PYTHON_ENV, REPO, WEBAPP } from "./python.mjs";

const PORT = process.env.PP_E2E_PORT;
if (!PORT) {
  console.error("[e2e] serve.mjs needs PP_E2E_PORT");
  process.exit(2);
}

// Auth posture is what tells the worlds apart, so it is an argument: an inherited or `.env` value would decide it unseen.
const AUTH = process.argv.find((arg) => arg.startsWith("--auth="))?.slice("--auth=".length);
if (AUTH !== "on" && AUTH !== "off") {
  console.error("[e2e] serve.mjs needs --auth=on or --auth=off");
  process.exit(2);
}

// So is the backend's: `offline` serves the same schema on every machine, `live` whatever this one runs.
const BACKEND = process.argv.find((arg) => arg.startsWith("--backend="))?.slice("--backend=".length);
if (BACKEND !== "offline" && BACKEND !== "live") {
  console.error("[e2e] serve.mjs needs --backend=offline or --backend=live");
  process.exit(2);
}

// The build is `serve_app.py`'s to refuse: missing or stale, by the app's own bundle check.
if (!existsSync(PYTHON)) {
  console.error(`[e2e] no venv interpreter at ${PYTHON} — run \`python scripts/gate.py\``);
  process.exit(2);
}

// PROMPTPOTTER_HOME is read once at import (`config/paths.py`), so it must be set before spawn.
const home = process.env.PROMPTPOTTER_HOME;

// `reset_world.py` decides WHAT to delete and does it — never an `fs.rmSync` here.
if (home && process.env.PP_E2E_RESET === "1" && process.env.PP_E2E_KEEP !== "1") {
  const args = [path.join(WEBAPP, "e2e", "reset_world.py"), path.resolve(home)];
  // An offline world's caches cost nothing, and a warm one changes what its campaigns bill.
  if (BACKEND === "offline" || process.env.PP_E2E_DROP_CACHES === "1") args.push("--drop-caches");
  const reset = spawnSync(PYTHON, args, { cwd: REPO, stdio: "inherit", env: PYTHON_ENV });
  if (reset.status !== 0) process.exit(reset.status ?? 2);
}

// `PP_E2E_WALK_WORLD` (an environment value, so no shell parses the path) names a run's workspace this
// home becomes a copy of (`walk_world.py`); never served itself.
const WORLD = process.env.PP_E2E_WALK_WORLD;
if (WORLD && !home) {
  console.error("[e2e] PP_E2E_WALK_WORLD needs PROMPTPOTTER_HOME: the world is copied there, never served in place");
  process.exit(2);
}
if (home && WORLD) {
  const world = spawnSync(PYTHON, [path.join(WEBAPP, "e2e", "walk_world.py"), WORLD], {
    cwd: REPO,
    stdio: "inherit",
    env: PYTHON_ENV,
  });
  if (world.status !== 0) process.exit(world.status ?? 2);
}

// TEED so `harness.ts` fails on faults the server swallows, which the browser's console guard never sees.
const FAULTS = path.join(os.tmpdir(), `pp-e2e-server-${PORT}.log`);
rmSync(FAULTS, { force: true });

// Anchored to the LEVEL COLUMN; WARNING is absent: the engine warns on states it handles.
const FAULT_LINE =
  /^\d{4}-\d{2}-\d{2} \S+ +(ERROR|CRITICAL)\b|^(ERROR|CRITICAL):|^Traceback \(most recent call last\):/;
const NEW_RECORD = /^\d{4}-\d{2}-\d{2} |^(INFO|WARNING|DEBUG|ERROR|CRITICAL):/;

// A fault stays open until the next LOG RECORD, never a blank line: `logger.exception` emits none after the traceback.
let open = false;

function tee(stream, out) {
  let held = "";
  stream.on("data", (chunk) => {
    out.write(chunk);
    const lines = (held + chunk.toString()).split("\n");
    held = lines.pop() ?? "";
    for (const line of lines) {
      if (FAULT_LINE.test(line)) open = true;
      else if (open && NEW_RECORD.test(line)) open = false;
      if (open) appendFileSync(FAULTS, line + "\n");
    }
  });
}

console.log(`[e2e] :${PORT} serving ${home ?? "<checkout workspace>"}`);
const server = spawn(
  PYTHON,
  [path.join(WEBAPP, "e2e", "serve_app.py"), `--backend=${BACKEND}`, PORT],
  {
    cwd: REPO,
    stdio: ["inherit", "pipe", "pipe"],
    env: { ...PYTHON_ENV, PROMPTPOTTER_AUTH: AUTH },
  },
);
tee(server.stdout, process.stdout);
tee(server.stderr, process.stderr);

// A signal ends this process only once its server has: exiting first leaves the port bound, and the
// next server on it (`fake_issuer.ts`'s, file after file) finds its health answered by the one going.
for (const signal of ["SIGINT", "SIGTERM"]) {
  process.on(signal, () => server.kill(signal));
}
server.on("exit", (code) => process.exit(code ?? 0));
