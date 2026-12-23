# h2: links 1 and 2 stand proven; link 3 waits on r24i's `read_at`

**Base** `d7da57238` (`4e13fb290` + `c3f35f463`; its `BASELINE` conflict re-measured, `package_lines` 114653). `origin/main` is of 2026-12-18. **Tip** `arc/h2` = `wip/h2` = `3e403115f`. Stopped as the stub says: `git grep -c "def read_at"` prints nothing. Links 3 and 4 are a second run's. Nothing lands before link 4.

| Link | Commit | webapp | `promptpotter/` | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 1, one door | `32c877e05` | +103/-95 | 0 | 17524 → 17524 | 239 → 239 |
| 2, a view grows | `3e403115f` | +92/-10 | 0 | same | same |

**Proof at the tip:** `gate.py --against d7da57238`: 33 checks, one red, `journeys`, on `test_a_waiting_send_names_holds_that_were_open` alone (`wave-6.md`'s known red). Every leg `UNMOVED`. Digests equal at base and tip. No fact, step, wipe, route or model added.

**Link 1 alone is red on `doc-claims`:** two probes in `lib/CLAUDE.md` did not parse. Link 2 fixes them, since link 1 was already pushed and no force-push is allowed.

**Link 1's request table:** URL, method, headers, body and answer of every read factory (with and without a validator and a subject), the export, the logout and every command: 224 lines, equal at base and tip.

| Probe | Before | After |
|---|---|---|
| `fetch(` in lib, components | `client.ts` 1 | same |
| `jget` | 1 file | none |
| `typeof EventSource` | `read-cache.ts` 1 | `client.ts` 1 |

**Link 2, measured in headless Chromium** (synthetic views, no screenshot, no real run): a 700 px plot with a 900 px pick is whole, no scroller but a list's (480 px). At 390 wide the pick takes the body's place. Off-screen views draw nothing, and the page height settles without jumping. That the real page draws is not claimed.

**Decided in-run**
- **Link 2's stop-if, resolved, not stopped:** Leader is a `document` holding lists (`LeaderRoster`, `SampleTrajectory`, both `40vh`). So the bound sits on each list, never on the view: any inline `vh` height reads `--rows-h`, 480 px, or 80dvh where `framed`.
- A stacked view off the screen would collapse to nothing and make the page jump, so it holds its last height (320 px before its first draw). Not in the brief.
- `Boxes` takes `offered` and `framed`; link 4 passes both.
- `send` answers `{text, stood}`, never a `Response`.
- `setDoor` and `Boxes` have no caller until link 4.
- `components/CLAUDE.md`, outside the file set: one clause, made stale by `boxes/`.

**Shared defs touched:** `reads.ts::{read, readUrl, loadDashboard, healthRead, exportUrl, exportText}` and the two `POST` reads; `read-cache.ts::followFeed`; `useCycleEvents`.

## Rows closed
None. "A host's page cannot ask 'unchanged'" closes with link 3.

## Rows to file
None.

## Symptoms
- `webapp/components/ui/DataTable.tsx:65`, `Matrix.tsx:43`: a list's height is an inline `70vh`, so `boxes.css` overrides it by `[style*="vh"]` and `!important`. Root: the default should be a token (both files are outside this chain's set).
- `webapp/components/ui/ErrorBoundary.module.css:4`: `margin: 10vh auto` reads the frame's height; link 4 mounts it in the page.
- `webapp/components/ui/Pane.module.css`: the shell's phone form asks the screen (`@media`), its other widths the column. The stacked page asks the column; whether the shell follows is the lander's.
- `webapp/lib/live-stream.ts`: takes a URL, so both stream readers lay `API` themselves. Root: it should take an address.
- `webapp/components/ui/ErrorBoundary.tsx:22`, `promptpotter/presentation/api/middleware/headers.py:82` cite `client.ts::send`, now the HTTP door's private request; still true.
- `promptpotter/application/host_surface.py::_jsonable` keeps a NaN on every tool answer.
- `promptpotter/presentation/mcp/server.py::_answered` sends each answer twice.
- Decision 4's held read would remove the beat; not built.
- A box older than a restarted server is told nothing of a changed contract.
