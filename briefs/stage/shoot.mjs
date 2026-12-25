// Photographs and films the app that `stage.py serve` serves, on the Playwright `webapp/node_modules` holds.
//
//   node shoot.mjs --base http://127.0.0.1:8021 --out pictures [--empty URL] [--dark] [--only answer live ...] [--repo DIR] [--now 2026-12-25T00:00:00Z]
//
// takes every moment of `moments` below, and `live` with its two films, in today's app. From a script of your own:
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

/** A browser and nothing served: `same.mjs` reads pictures with it. */
export async function browserAlone(repo) {
  const { chromium } = createRequire(import.meta.url)(libraryAt(checkout(repo)));
  return chromium.launch({ executablePath: browser().program });
}

/** One browser over one served stage: `shot` and `film` write into *out*, and what went wrong on a page into `errors.log` there.
 *  *now* stops the page's clock there, so that two pictures of one run say the same "27m ago" (`same.mjs`). */
export async function studio({ base, out, repo, dark: allDark = false, now }) {
  const library = libraryAt(checkout(repo));
  const { program, folder } = browser();
  const films = filmFolder(library, folder);
  if (films) process.env.PLAYWRIGHT_BROWSERS_PATH = films;
  console.log(`shoot: ${library}`);
  console.log(`shoot: ${program}${films ? "" : ", and no ffmpeg: a film is its stills alone"}`);
  const { chromium } = createRequire(import.meta.url)(library);
  // A sandboxed frame in a process of its own is laid out at half its width where a phone is emulated.
  const engine = await chromium.launch({ executablePath: program, args: ["--disable-features=IsolateSandboxedIframes"] });
  mkdirSync(out, { recursive: true });
  const errors = join(out, "errors.log");
  writeFileSync(errors, "");
  let faults = 0;

  /** A fresh visitor's page at *size*, on *where*, once it has read what it shows. */
  async function opened(where, label, size, { dark = allDark, act, ...more } = {}) {
    const context = await engine.newContext({ ...SIZES[size], colorScheme: dark ? "dark" : "light", ...more });
    await context.addInitScript((theme) => window === top && localStorage.setItem("promptpotter.theme", theme), dark ? "dark" : "light");
    if (now) await context.clock.setFixedTime(new Date(now));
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
      try {
        await act(page);
      } catch (error) {
        await page.screenshot({ path: `${named(label, size, dark)}-failed.png` });
        await context.close();
        throw error;
      }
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
          await page.screenshot({ path: `${named(name, size, how.dark)}.png`, animations: now ? "disabled" : "allow" });
          await context.close();
        }),
      );
      console.log(`shoot: ${name}${(how.dark ?? allDark) ? " (dark)" : ""}`);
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
    // What has landed may still open the next read: a pane says `aria-busy`, or "Reading the ...", while one flies.
    const read = () => !document.querySelector('[aria-busy="true"]') && !/^\s*Reading the .*(…|\.\.\.)\s*$/m.test(document.body.innerText);
    await page.waitForFunction(read, null, { polling: 50, timeout: 8000 }).catch(() => {});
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

// ---- the moments, in today's app

const HERE = dirname(fileURLToPath(import.meta.url));

/** Every moment by name: one or more pictures `[where, name, how]` (`studio().shot`'s arguments). *scenes* are the served
 *  stage's, *inner* one run inside `self`, *listed* its campaigns by label, *out* the pictures' folder, *empty* the address of a stage laid with nothing, where one is served. */
function moments({ scenes, inner, listed, empty, out }) {
  const { finished, fork, compare, halted, self, draft } = scenes;
  const press = (page, name) => page.getByRole("button", { name, exact: true }).first().click();
  const pins = ["capo", "gepa"].filter((label) => label in listed).map((label) => `;pin=${encodeURIComponent(listed[label])}`);
  const dropped = async (page) => {
    await page.locator("input[type=file]").first().setInputFiles(join(HERE, "support-mails.csv"));
    await press(page, "Propose it from the rows");
    await page.getByText("What should happen with").first().waitFor({ timeout: 20000 });
  };
  const steered = async (page) => {
    await press(page, "Steer & fork");
    const problem = page.getByRole("dialog").locator("details").filter({ has: page.getByLabel("Problem", { exact: true }) }).last();
    await problem.locator("summary").first().click();
    await problem.locator("textarea").fill("A ticket about money back is billing, even where it names a parcel.");
    await problem.scrollIntoViewIfNeeded();
  };
  return {
    start: empty && [[new URL("/", empty).href, "start"]],
    // A check-in the stage holds, and the drop itself, on the empty app.
    draft: draft && [[`#/${draft}`, "ask-draft"]],
    ask: empty && [
      [new URL("/#/new", empty).href, "ask", {
        // Both ends of the one check-in: each more a page opens stays in the list.
        act: async (page) => {
          await dropped(page);
          await page.getByRole("button", { name: "Start campaign" }).scrollIntoViewIfNeeded();
          await page.screenshot({ path: join(out, `ask-price-${page.viewportSize().width}.png`) });
          await page.getByText("What should happen with").first().scrollIntoViewIfNeeded();
        },
      }],
    ],
    answer: [[`#/${finished}/chat`, "answer", { both: true }], [`#/${finished}/leader`, "answer-leader"]],
    why: [
      [`#/${finished}/leader`, "why", { act: (page) => page.getByText("keys the same").first().click() }],
      [`#/${finished}/leader`, "why-rows", { act: (page) => page.getByText("now right").first().click() }],
      [`#/${finished}/candidates`, "why-race"],
    ],
    // The view named last is the one a phone shows.
    nodes: [
      [`#/${finished}/optimizer/node=optimizer.l1_generate`, "nodes", { both: true }],
      [`#/${finished}/optimizer`, "nodes-loop"],
      [`#/${finished}/node=target.llm_only`, "nodes-pipeline"],
    ],
    rows: [
      [`#/${finished}/samples`, "rows", { act: (page) => page.getByRole("button", { name: /#1 s\d+/ }).first().click() }],
      [`#/${finished}/heatmap`, "rows-matrix"],
    ],
    steer: [
      [`#/${finished}/leader`, "steer", { act: steered }],
      [`#/${finished}/leader`, "steer-start", {
        act: async (page) => {
          await steered(page);
          await page.getByRole("dialog").getByRole("button").last().scrollIntoViewIfNeeded();
        },
      }],
      [`#/${fork}/leader`, "steer-after"],
    ],
    money: [[`#/${finished}/spend`, "money"]],
    compare: [
      [`#/${compare}/leader${pins.join("")}`, "compare", {
        act: (page) => page.getByRole("table").last().evaluate((table) => table.scrollIntoView({ block: "center" })),
      }],
    ],
    self: self && [[`#/${self}/chat`, "self"], [`#/${self}/candidates`, "self-race"], [`#/${self}/samples`, "self-rows", {
      act: (page) => page.getByRole("button", { name: /#1 s\d+/ }).first().click(),
    }], [`#/${inner}/candidates`, "self-inner"]],
    trouble: [[`#/${halted}/chat`, "trouble"]],
    // A phone has a page for the list; a wide screen keeps it at the side.
    list: [[`#/${finished}/campaigns`, "list", { sizes: ["390"] }], [`#/${finished}/chat`, "list", { sizes: ["1440"] }]],
    account: [[`#/${finished}/account=keys`, "account"], [`#/${finished}/account=usage`, "account-usage"]],
    box: [[`/stage/box?address=${encodeURIComponent(finished)}`, "box", {
      act: (page) => page.frameLocator("iframe").getByText("held out").first().waitFor({ timeout: 20000 }),
    }]],
  };
}

/** A run in flight, once it races candidates of its second round, then 25 seconds of it at each size. */
async function inFlight({ live, shot, film }) {
  const where = `#/${await live()}/chat`;
  const racing = { act: (page) => page.getByText(/C2\.\d · scoring/).first().waitFor({ timeout: 150000 }) };
  await Promise.all([shot(where, "live", racing), shot(where, "live", { ...racing, dark: true })]);
  await Promise.all(Object.keys(SIZES).map((size) => film(where, "live", 25, { size })));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { values: asked, positionals } = parseArgs({
    options: {
      base: { type: "string", default: "http://127.0.0.1:8021" },
      empty: { type: "string" },
      out: { type: "string", default: "pictures" },
      repo: { type: "string" },
      dark: { type: "boolean", default: false },
      now: { type: "string" },
      only: { type: "string", multiple: true, default: [] },
    },
    allowPositionals: true,
  });
  const only = [...asked.only, ...positionals];
  const { scenes, live, shot, film, close } = await studio(asked);
  const { entries } = await (await fetch(new URL("/api/v1/hierarchy?depth=0", asked.base))).json();
  const listed = Object.fromEntries(entries.map((entry) => [entry.label, entry.address]));
  // The first run inside round 1's second candidate, the one that won.
  const deep = scenes.self && (await (await fetch(new URL(`/api/v1/hierarchy/${scenes.self}`, asked.base))).json());
  const inner = deep?.children[1].children[1].children[0].children[0].address;
  const all = moments({ scenes, inner, listed, empty: asked.empty, out: asked.out });
  const wanted = (name) => only.length === 0 || only.includes(name);
  const missing = Object.keys(all).filter((name) => wanted(name) && !all[name]);
  if (missing.length) console.log(`shoot: not on this stage: ${missing.join(", ")}`);
  const failed = [];
  const tried = (name, taking) => taking.catch((error) => failed.push(`${name}: ${error.message.split("\n")[0]}`));
  const queue = Object.entries(all).filter(([name, pictures]) => wanted(name) && pictures).flatMap(([, pictures]) => pictures)
    .flatMap(([where, name, { both, ...how } = {}]) => [
      () => tried(name, shot(where, name, how)),
      ...(both ? [() => tried(`${name}-dark`, shot(where, name, { ...how, dark: true }))] : []),
    ]);
  // Three pictures at a time, each at both sizes: a machine of four cores keeps up.
  const taking = async () => {
    for (let next = queue.shift(); next; next = queue.shift()) await next();
  };
  // The first page goes alone: the next one leaves a check-in behind.
  if (all.start && wanted("start")) await queue.shift()();
  await Promise.all([taking(), taking(), taking()]);
  if (wanted("live")) await tried("live", inFlight({ live, shot, film }));
  await close();
  if (failed.length) {
    console.error(`shoot: not taken:\n  ${failed.join("\n  ")}`);
    process.exitCode = 1;
  }
}
