# h2d: the install and link 4 stand proven; h2 is ready to land whole, pending the checks by eye

**Base** `20811103d` (h2c). `origin/main` is of 2026-12-18. **Tip** `arc/h2d` = `22aff9dfd`; `wip/h2d` holds the same tree in `wip:` commits.

| Link | `promptpotter/` | webapp | `package_lines` | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| install `e92391e` | 0 | lock and `package.json` | 114906 | 17524 → 17524 | 239 → 239 |
| 4 `22aff9dfd` | 0 | +319/-22 (generated 10) | 114906 | same | same |

**LEAN:** net growth is the page, its door and its build. No fact, step, wipe, route, judge hunk or `BASELINE` row.

**Proof:** `gate.py --against 20811103d`: 33 checks, one red, `journeys`, on the known `test_a_waiting_send_names_holds_that_were_open` alone. Every leg `UNMOVED`, digests equal, `SERVED_CONTRACT` unmoved. `npm audit --omit=dev`: 0.

**Guards:** `globalThis|EventSource|window.parent|_meta` in `host-door.ts` and `app/boxes`: nothing. `ext-apps`: `page.tsx` alone.

**Build:** `boxes/index.html`, one file, 1,120,809 B (323 kB gzip). Base's 55 files keep their names, hashes aside; that page is the only one added. No list names pages one by one: `scripts/build_release.py:32` copies the tree, `pyproject.toml:220` globs it, `deploy-linux/release-tree.sh:67` runs `npm run build`. No wheel was built.

**Driven headless, not in a real host:** the real `mcp` server over a potter leg's home, a stand-in host, a sandboxed `srcdoc` frame whose CSP allows no load.
- Six views mount, no console error, no request, no refused read.
- An unknown address, a null address and a declined call each mount their sentence. A declined call rests until "Ask again".
- Scrolled away: 0 calls in 12 s. Scrolled back: asks at once.
- A run gone under its box leaves a sentence, never another run.

**Decided in-run**
- Nothing is asked while the box is off screen, the 5 s retry of a failed read included: every call waits on the door.
- `toApiError` told a refusal by `error_id`, which MCP never sends; it now asks `next_acts`, which both doors send.
- `ShownRun` is emitted into `types.generated.ts` (brief: one emitted list), since a wire shape is never retyped.
- The page does not use `mount.tsx`: its favicon is a network load.
- The clock probe in `lib/CLAUDE.md` allows two `setInterval`.
- Commits carry `common.md`'s co-author line.

**Shared defs touched:** `client.ts::{failureKind, toApiError}`, `workspace.tsx::{writeHash, showHash}`, `vite.config.ts::shell`, `build_ts_types.py::main`.

## The lock (npm 12.0.2, Linux)
Added: `@modelcontextprotocol/ext-apps` 2.2.0 MIT; `@modelcontextprotocol/client` 2.6.0 and `core` 2.6.0 Apache-2.0; `@opentelemetry/api` 1.9.1 Apache-2.0; `eventsource` 3.0.7, `eventsource-parser` 3.1.1, `jose` 6.3.1, `pkce-challenge` 5.0.2, all MIT.
Development to runtime, same version: `@standard-schema/spec`, `cross-spawn`, `path-key`, `shebang-command`, `shebang-regex`, `zod` (MIT), `isexe`, `which` (ISC).
Removed: none. Version changed: none. Install script: none.

## One beat per view, measured
A settled idle beat is 66 B per call: all six views open, the top on screen, 8 calls, 8 unchanged, 528 B.
A box's FIRST beat also pays one body of about 119.6 kB, not named by the drive; I read it as the dashboard, whose second ask adds `?series=`.

| View | Calls | Unchanged | Bytes, first beat |
|---|---|---|---|
| Leader | 7 | 6 | 119973 |
| Candidates | 5 | 4 | 119841 |
| Spend | 3 | 2 | 119709 |
| Heatmap, Samples | 5 | 4 | 119841 |
| Optimizer | 6 | 5 | 119907 |
| Leader + Candidates | 8 | 7 | 120039 |

## CHANGELOG
**Claude can draw a run's live views in the chat**, where the app shows a server's pages: ask for a run, or for its leader, candidates, spend, heatmap, samples or optimizer. Each call draws a new box, which refreshes while you look at it and only reads.

## Owed by eye, in this order
1. Build the webapp, run the tip's server under Claude desktop, and read the client's capabilities at `initialize`. Without `io.modelcontextprotocol/ui` neither tool is offered, and nothing below can be seen.
2. `show-run` alone, then with views, then an unknown address: the page draws, and the refusal reads well.
3. The host's expand control is there; the large view fills, and the theme follows the host's.
4. A box refreshes while a run writes, stops when scrolled away, and an older box keeps its own run.
5. Decline a read, if the host asks: its words show, and "Ask again" recovers.
6. Shots at 390, 560, 720 and 1280, each view alone and all together, one candidate picked, light and dark, beside the operator's two defects.
7. Name a bare cycle id: does the model find the address by itself?

## Rows closed
None by this chain. "A host's page cannot ask 'unchanged'" was struck by link 3 and holds once the chain lands.

## Rows to file
None.

## Symptoms
- `webapp/lib/api/reads.ts::loadDashboard`: the second ask adds `?series=`; if that moves the validator, every reader pays one more body. Read off the code, not isolated.
- `webapp/lib/state/workspace.tsx::followPointer`: a chosen cycle can fall back to following the newest run, where one starts in its campaign and takes no line from it. The box then shows its "gone" sentence for a run that still stands. Root: a pin is no state the workspace knows.
- `webapp/components/ui/ErrorBoundary.module.css:4`: `10vh` reads the frame's height, now inside a host's page.
- `promptpotter/application/host_surface.py::_jsonable` keeps a NaN on every other tool answer.
- `promptpotter/presentation/mcp/server.py::_answered` sends each other answer twice.
- Decision 4's held read would remove the beat; not built.
- A box older than a restarted server is told nothing of a changed contract.
- `common.md` says `--against /tmp/hb`; the gate's `--against` takes a revision.
