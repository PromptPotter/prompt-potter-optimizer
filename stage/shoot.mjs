// Photographs and films the app that `stage.py serve` serves, on the Playwright `webapp/node_modules` holds.
//
//   node shoot.mjs --base http://127.0.0.1:8021 --out pictures [--empty URL] [--dark] [--only answer live ...] [--repo DIR]
//
// takes every moment of MOMENTS below, in today's app. From a script of your own:
//
//   import { studio } from "./shoot.mjs";
//   const { scenes, live, shot, film, close } = await studio({ base: "http://127.0.0.1:8021", out: "pictures" });
//   await shot(`#/${scenes.finished}/chat`, "answer");
//   await shot(`#/${scenes.finished}/leader`, "why", { act: (page) => page.getByText("C4.1").first().click(), dark: true });
//   await film(`#/${await live()}/chat`, "live", 25, { size: "390" });
//   await close();
import { spawnSync } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, renameSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir, tmpdir } from "node:os";
import { delimiter, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

export const SIZES = {
  390: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true },
  1440: { viewport: { width: 1440, height: 900 } },
};
const STILLS = 8;

// ---- finding Playwright, a browser and an ffmpeg

/** The checkout whose `webapp/` holds Playwright: the one named, else the one the working directory is in. */
function checkout(named) {
  for (let at = resolve(named ?? process.env.STAGE_REPO ?? "."); ; at = dirname(at)) {
    if (existsSync(join(at, "webapp", "package.json"))) return at;
    if (at === dirname(at)) return null;
  }
}

/** Playwright's folder: `webapp/node_modules` of the checkout, else a global install. */
function libraryAt(repo) {
  const looked = [];
  const places = [
    () => repo && join(repo, "webapp", "node_modules"),
    () => spawnSync("npm root -g", { encoding: "utf8", shell: true }).stdout?.trim(),
  ];
  for (const place of places) {
    const folder = place();
    if (!folder) continue;
    looked.push(folder);
    const name = ["playwright-core", "playwright"].find((n) => existsSync(join(folder, n, "package.json")));
    if (name) return join(folder, name);
  }
  throw new Error(`shoot: no Playwright; looked for playwright-core and playwright in ${looked.join(" and ")}`);
}

const onPath = (program) =>
  (process.env.PATH ?? "").split(delimiter).map((folder) => join(folder, program)).find((file) => existsSync(file));

/** The newest Chromium in a folder of Playwright's browsers, the whole browser before its headless shell. */
function chromiumIn(folder) {
  if (!folder || !existsSync(folder)) return null;
  if (statSync(folder).isFile()) return folder;
  const newest = (kind) =>
    readdirSync(folder)
      .filter((name) => new RegExp(`^${kind}-\\d+$`).test(name))
      .sort((a, b) => Number(b.split("-").at(-1)) - Number(a.split("-").at(-1)));
  for (const build of [...newest("chromium"), ...newest("chromium_headless_shell")])
    for (const inner of readdirSync(join(folder, build), { withFileTypes: true }).filter((entry) => entry.isDirectory())) {
      const program = readdirSync(join(folder, build, inner.name)).find((file) =>
        /^(chrome|chrome-headless-shell|headless_shell)(\.exe)?$/.test(file),
      );
      if (program) return join(folder, build, inner.name, program);
    }
  return null;
}

/** `{ program, folder }`: the browser to start, and the folder of Playwright's browsers it came from, if any. */
function browser() {
  const own = { linux: ".cache/ms-playwright", darwin: "Library/Caches/ms-playwright", win32: "AppData/Local/ms-playwright" };
  const folders = [
    process.env.STAGE_BROWSER,
    process.env.PLAYWRIGHT_BROWSERS_PATH,
    "/opt/pw-browsers",
    join(homedir(), own.linux),
    join(homedir(), own[process.platform] ?? own.linux),
  ];
  for (const folder of folders) {
    const program = chromiumIn(folder);
    if (program) return { program, folder: statSync(folder).isDirectory() ? folder : null };
  }
  const system = ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "msedge", "microsoft-edge"];
  const program = system.map(onPath).find(Boolean);
  if (program) return { program, folder: null };
  throw new Error(
    `shoot: no browser; looked in STAGE_BROWSER (a program or a folder), PLAYWRIGHT_BROWSERS_PATH, ${folders.slice(2).join(", ")}, ` +
      `and on the PATH for ${system.join(", ")}`,
  );
}

/** Where Playwright finds the ffmpeg that writes its films, under the name its version asks for; null where there is none. */
function filmFolder(library, folder) {
  const core = existsSync(join(library, "browsers.json"))
    ? library
    : dirname(createRequire(join(library, "package.json")).resolve("playwright-core/package.json"));
  const { browsers } = createRequire(import.meta.url)(join(core, "browsers.json"));
  const wanted = `ffmpeg-${browsers.find((b) => b.name === "ffmpeg").revision}`;
  if (folder && existsSync(join(folder, wanted))) return folder;
  const other = folder && readdirSync(folder).find((name) => /^ffmpeg-\d+$/.test(name));
  const system = onPath("ffmpeg");
  if (!other && !system) return null;
  const shelf = mkdtempSync(join(tmpdir(), "stage-ffmpeg-"));
  if (other) symlinkSync(join(folder, other), join(shelf, wanted), "junction");
  else {
    mkdirSync(join(shelf, wanted));
    symlinkSync(system, join(shelf, wanted, process.platform === "darwin" ? "ffmpeg-mac" : "ffmpeg-linux"));
  }
  return shelf;
}

// ---- the studio

/** One browser over one served stage: `shot` and `film` write into *out*, and what went wrong on a page into `errors.log` there. */
export async function studio({ base, out, repo, dark: allDark = false }) {
  const library = libraryAt(checkout(repo));
  const { program, folder } = browser();
  const films = filmFolder(library, folder);
  if (films) process.env.PLAYWRIGHT_BROWSERS_PATH = films;
  console.log(`shoot: ${library}`);
  console.log(`shoot: ${program}${films ? "" : ", and no ffmpeg: a film is its stills alone"}`);
  const { chromium } = createRequire(import.meta.url)(library);
  const engine = await chromium.launch({ executablePath: program });
  mkdirSync(out, { recursive: true });
  const errors = join(out, "errors.log");
  writeFileSync(errors, "");
  let faults = 0;

  /** A fresh visitor's page at *size*, on *where*, once it has read what it shows. */
  async function opened(where, label, size, { dark = allDark, act, ...more } = {}) {
    const context = await engine.newContext({ ...SIZES[size], colorScheme: dark ? "dark" : "light", ...more });
    await context.addInitScript((theme) => localStorage.setItem("promptpotter.theme", theme), dark ? "dark" : "light");
    const page = await context.newPage();
    const note = (kind, text) => {
      faults += 1;
      appendFileSync(errors, `${label}-${size} | ${kind} | ${text}\n`);
    };
    page.on("console", (said) => said.type() === "error" && note("console", said.text()));
    page.on("pageerror", (error) => note("page", error.stack ?? error.message));
    page.on("response", (answer) => answer.status() >= 400 && note(answer.status(), `${answer.request().method()} ${answer.url()}`));
    const settle = settling(page);
    await page.goto(new URL(where, base).href, { waitUntil: "load" });
    await settle();
    if (await agree(page)) await settle();
    if (act) {
      await act(page);
      await settle();
    }
    return { context, page };
  }

  const named = (name, size, dark = allDark) => join(out, `${name}-${size}${dark ? "-dark" : ""}`);

  return {
    /** Each scene's address by name, and `base`, as the served stage says them. */
    scenes: await (await fetch(new URL("/stage", base))).json(),
    /** Starts a fresh run to watch, and gives its address. */
    live: async () => (await (await fetch(new URL("/stage/live", base), { method: "POST" })).json()).live,
    /** *where* (`#/<address>/<view>`, or `/` for the first page) at both sizes, `<out>/<name>-390.png` and `-1440.png`,
     *  after *act* did on the page what a person would. */
    async shot(where, name, { sizes = Object.keys(SIZES), ...how } = {}) {
      await Promise.all(
        sizes.map(async (size) => {
          const { context, page } = await opened(where, name, size, how);
          await page.screenshot({ path: `${named(name, size, how.dark)}.png` });
          await context.close();
        }),
      );
      console.log(`shoot: ${name}`);
    },
    /** *seconds* of *where* at one size: `<out>/<name>-390.webm`, and eight stills of it, `<name>-390-1.png` to `-8.png`. */
    async film(where, name, seconds = 25, { size = "390", ...how } = {}) {
      const at = named(name, size, how.dark);
      const record = films ? { recordVideo: { dir: out, size: SIZES[size].viewport } } : {};
      const { context, page } = await opened(where, name, size, { ...how, ...record });
      const began = Date.now();
      const until = (share) => page.waitForTimeout(Math.max(0, began + share * seconds * 1000 - Date.now()));
      for (let still = 1; still <= STILLS; still += 1) {
        await until((still - 0.5) / STILLS);
        await page.screenshot({ path: `${at}-${still}.png` });
      }
      await until(1);
      const video = page.video();
      await context.close();
      if (video) renameSync(await video.path(), `${at}.webm`);
      console.log(`shoot: film ${name}-${size}`);
    },
    /** Ends the browser and says what `errors.log` holds. */
    async close() {
      await engine.close();
      console.log(`shoot: ${faults} faults in ${errors}`);
    },
  };
}

/** Waits until the page has asked for nothing for a moment. A stream never ends, so it does not count; a live run's page
 *  never rests, so after six seconds it is enough that no read has been waiting for long. */
function settling(page) {
  const open = new Map();
  let moved = Date.now();
  page.on("request", (asked) => {
    if (asked.resourceType() === "eventsource" || /(:subscribe|\/feed)(\?|$)/.test(asked.url())) return;
    moved = Date.now();
    open.set(asked, moved);
  });
  for (const end of ["requestfinished", "requestfailed"])
    page.on(end, (asked) => {
      if (open.delete(asked)) moved = Date.now();
    });
  return async () => {
    const began = (moved = Date.now());
    const resting = (now) => open.size === 0 && now - moved >= 400;
    const busy = (now) => now - began >= 6000 && [...open.values()].every((since) => now - since < 1000);
    while (!resting(Date.now()) && !busy(Date.now()) && Date.now() - began < 30000) await page.waitForTimeout(50);
    await page.evaluate(() => document.fonts.ready);
  };
}

/** The one question a new data root asks before anything else, answered the way a person does: tick, then agree. */
async function agree(page) {
  const asks = page.getByRole("dialog").filter({ has: page.getByRole("checkbox") });
  if (!(await asks.count())) return false;
  await asks.getByRole("checkbox").first().check();
  await asks.getByRole("button", { name: /agree|accept/i }).click();
  await asks.waitFor({ state: "hidden" });
  return true;
}

// ---- the example: today's app

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { values: asked } = parseArgs({
    options: {
      base: { type: "string", default: "http://127.0.0.1:8021" },
      empty: { type: "string" },
      out: { type: "string", default: "pictures" },
      repo: { type: "string" },
      dark: { type: "boolean", default: false },
      only: { type: "string", multiple: true, default: [] },
    },
    allowPositionals: true,
  });
  const { scenes, live, shot, film, close } = await studio(asked);
  await shot(`#/${scenes.finished}/chat`, "answer");
  await shot(`#/${scenes.finished}/leader`, "leader");
  await film(`#/${scenes.live ?? (await live())}/chat`, "live", 25, { size: "390" });
  await close();
}
