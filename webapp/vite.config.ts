import { execFileSync } from "node:child_process";
import { copyFileSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv, type HtmlTagDescriptor, type Plugin } from "vite";
import { SERVED_CONTRACT } from "./lib/api/types.generated.ts";
import { brandOf, softwareApplicationLd, type Brand } from "./lib/brand-of.ts";
import { STORAGE_KEYS } from "./lib/storage-keys.ts";

const WEBAPP = import.meta.dirname;
const APP = path.join(WEBAPP, "app");
// The build environment of the page a host draws.
const BOXES = "boxes";
// `vitest.config.ts` resolves through it too.
export const RESOLVE = { alias: { "@": WEBAPP } };

const CARD_TITLE = "PromptPotter — automatic prompt optimizer for better AI answers";
const CARD_DESC =
  "Give PromptPotter the prompt you used on your AI provider. It critiques and " +
  "improves it on its own, then shows a measured gain on your own examples.";
// The site's card, read where the site serves it: a copy here would drift from it.
const CARD_IMAGE = "https://promptpotter.com/share-card-pot.png";
const CARD_IMAGE_ALT = "PromptPotter: fix a broken LLM pipeline in one hour. Then it just works, with proof.";

// Stamps `data-theme` before the first paint: a classic script outside the bundle, so it runs
// before any module, and a file, so the page CSP needs no inline script. Its key is the table's.
const THEME_INIT = "theme-init.js";
const THEME_INIT_SOURCE = `(function () {
  var s = null;
  try {
    s = localStorage.getItem(${JSON.stringify(STORAGE_KEYS.theme)});
  } catch (_) {}
  if ((s || "light") === "light") document.documentElement.setAttribute("data-theme", "light");
})();
`;

function head(brand: Brand): HtmlTagDescriptor[] {
  const meta = (attrs: Record<string, string>): HtmlTagDescriptor => ({ tag: "meta", attrs });
  return [
    meta({ name: "viewport", content: "width=device-width, initial-scale=1, viewport-fit=cover" }),
    // `data-theme` cannot drive this; the OS scheme query is the closest signal.
    meta({ name: "theme-color", content: "#181818", media: "(prefers-color-scheme: dark)" }),
    meta({ name: "theme-color", content: "#F5F1EA", media: "(prefers-color-scheme: light)" }),
    { tag: "title", children: "optimize, potter, learn" },
    meta({ name: "description", content: brand.description }),
    meta({ name: "application-name", content: brand.shortName }),
    { tag: "link", attrs: { rel: "author", href: brand.provider.url } },
    meta({ name: "author", content: brand.provider.name }),
    meta({ name: "creator", content: brand.provider.name }),
    meta({ name: "publisher", content: brand.publisher.name }),
    { tag: "link", attrs: { rel: "manifest", href: "/manifest.webmanifest" } },
    meta({ property: "og:type", content: "website" }),
    meta({ property: "og:url", content: new URL(brand.url).href }),
    meta({ property: "og:title", content: CARD_TITLE }),
    meta({ property: "og:description", content: CARD_DESC }),
    meta({ property: "og:image", content: CARD_IMAGE }),
    meta({ property: "og:image:width", content: "1200" }),
    meta({ property: "og:image:height", content: "630" }),
    meta({ property: "og:image:alt", content: CARD_IMAGE_ALT }),
    meta({ name: "twitter:card", content: "summary_large_image" }),
    meta({ name: "twitter:title", content: CARD_TITLE }),
    meta({ name: "twitter:description", content: CARD_DESC }),
    meta({ name: "twitter:image", content: CARD_IMAGE }),
    ...(["light", "dark"] as const).map((scheme) => ({
      tag: "link",
      attrs: {
        rel: "icon",
        type: "image/png",
        media: `(prefers-color-scheme: ${scheme})`,
        href: `/brand/tab-icon-pot-32${scheme === "dark" ? "-dark" : ""}.png`,
      },
    })),
    { tag: "script", attrs: { src: `/${THEME_INIT}` } },
    {
      tag: "script",
      attrs: { type: "application/ld+json" },
      children: JSON.stringify(softwareApplicationLd(brand)).replaceAll("<", "\\u003c"),
    },
  ];
}

// The globals a build compiles in; `vitest.config.ts` defines through it too, on the defaults.
export function defines(brand: Brand): Record<string, string> {
  // A bare global, not `import.meta.env.*`: Vitest moves those into `process.env`, which stringifies an object.
  return { __BRAND__: JSON.stringify(brand) };
}

// The `webapp/` bytes a build read, as a git tree of the worktree in an index of its own copied from
// the checkout's, so only a file whose stat moved is hashed: the tree the server names
// (`application/webapp_bundle.py::webapp_bundle`); null outside git.
const BUILD_SOURCE = "build-source.json";
function webappTree(): string | null {
  const scratch = mkdtempSync(path.join(tmpdir(), "pp-stamp-"));
  const index = path.join(scratch, "index");
  const git = (args: string[], env?: NodeJS.ProcessEnv) =>
    execFileSync("git", args, { cwd: WEBAPP, env, encoding: "utf8" }).trim();
  try {
    copyFileSync(git(["rev-parse", "--path-format=absolute", "--git-path", "index"]), index);
    const env = { ...process.env, GIT_INDEX_FILE: index };
    git(["add", "-A", "--", "."], env);
    // What a bundle never reads (`build-excludes.json`, which `webapp_bundle.py` reads too) is no input.
    const { exclude } = JSON.parse(readFileSync(path.join(WEBAPP, "build-excludes.json"), "utf8")) as { exclude: string[] };
    git(["rm", "-r", "-q", "-f", "--cached", "--ignore-unmatch", "--", ...exclude.map((glob) => `:(glob)${glob}`)], env);
    return git(["write-tree", "--prefix=webapp/"], env);
  } catch {
    return null;
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

// The page a host draws (`boxes/index.html`) is one file: its frame loads nothing beside it, so its script
// and its styles are written into it.
function oneFile(): Plugin {
  return {
    name: "promptpotter-one-file",
    applyToEnvironment: (env) => env.name === BOXES,
    generateBundle: {
      // After Vite's own, which fills the preload placeholder in the script.
      order: "post",
      handler(_options, bundle) {
        const files = Object.values(bundle);
        const page = files.find((f) => f.type === "asset" && f.fileName.endsWith(".html"));
        if (page?.type !== "asset") throw new Error("the host's page built no HTML");
        let html = String(page.source);
        const put = (tag: RegExp, text: string) => {
          if (!tag.test(html)) throw new Error(`the host's page names no ${tag}`);
          // By a function: a `$&` in the text is a pattern to `replace`.
          html = html.replace(tag, () => text);
        };
        for (const file of files) {
          if (file === page) continue;
          if (file.type === "chunk") {
            // `<!--` or `</script` in a string would end the script: a blank page, and no error.
            const code = file.code.replace(/<(?=!--|\/script)/gi, "\\x3C");
            put(/<script type="module"[^>]*><\/script>/, `<script type="module">${code}</script>`);
          } else if (file.fileName.endsWith(".css")) {
            put(/<link rel="stylesheet"[^>]*>/, `<style>${String(file.source)}</style>`);
          } else throw new Error(`the host's page would load ${file.fileName}`);
          delete bundle[file.fileName];
        }
        page.source = html;
      },
    },
  };
}

// What every page shares: the head, the theme script, the manifest, the build's source.
function shell(brand: Brand): Plugin {
  return {
    name: "promptpotter-shell",
    applyToEnvironment: (env) => env.name !== BOXES,
    // After the page's own `<meta charset>`, which must open the head.
    // Vite calls this hook for every environment's page, whatever `applyToEnvironment` says.
    transformIndexHtml: (_html, { path: page }) =>
      page === `/${BOXES}/index.html` ? [] : head(brand).map((tag) => ({ ...tag, injectTo: "head" as const })),
    configureServer(server) {
      server.middlewares.use(`/${THEME_INIT}`, (_req, res) => {
        res.setHeader("Content-Type", "text/javascript");
        res.end(THEME_INIT_SOURCE);
      });
    },
    generateBundle() {
      this.emitFile({ type: "asset", fileName: THEME_INIT, source: THEME_INIT_SOURCE });
      const manifest = {
        name: brand.name,
        short_name: brand.shortName,
        description: brand.description,
        start_url: "/",
        scope: "/",
        display: "standalone",
        background_color: brand.backgroundColor,
        theme_color: brand.themeColor,
        // Opaque: a transparent mark would vanish on a dark launcher.
        icons: [{ src: "/brand/app-icon-pot-512.png", sizes: "512x512", type: "image/png" }],
      };
      this.emitFile({ type: "asset", fileName: "manifest.webmanifest", source: JSON.stringify(manifest) });
      const source = { webapp_tree: webappTree(), served_contract: SERVED_CONTRACT };
      this.emitFile({ type: "asset", fileName: BUILD_SOURCE, source: JSON.stringify(source) });
    },
  };
}

export default defineConfig(({ mode }) => {
  const brand = brandOf(loadEnv(mode, WEBAPP, "VITE_"));
  return {
    root: APP,
    publicDir: path.join(WEBAPP, "public"),
    envDir: WEBAPP,
    resolve: RESOLVE,
    define: defines(brand),
    plugins: [react(), shell(brand), oneFile()],
    build: {
      outDir: path.join(WEBAPP, "out"),
      emptyOutDir: true,
      sourcemap: true,
    },
    // Both are built, the browser's first: it empties `out/`.
    builder: {},
    environments: {
      client: {
        build: {
          // Every page FastAPI's `StaticFiles(html=True)` serves: `/`, `/login/`, `/stage/`, and its miss page.
          rolldownOptions: {
            input: [
              path.join(APP, "index.html"),
              path.join(APP, "login", "index.html"),
              path.join(APP, "stage", "index.html"),
              path.join(APP, "404.html"),
            ],
          },
        },
      },
      [BOXES]: {
        consumer: "client",
        build: {
          emptyOutDir: false,
          copyPublicDir: false,
          sourcemap: false,
          cssCodeSplit: false,
          assetsInlineLimit: Infinity,
          rolldownOptions: {
            input: path.join(APP, "boxes", "index.html"),
            output: { codeSplitting: false },
          },
        },
      },
    },
    // `npm run dev` on :3000; production shares the API's origin.
    server: { port: 3000, proxy: { "/api": "http://127.0.0.1:8001" } },
  };
});
