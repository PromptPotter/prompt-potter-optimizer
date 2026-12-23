# h2: a host draws the webapp's own views, and the page reads them by address through one door

**NOT READY.** Link 4 needs the operator's install (§ The install). Link 3 waits on two defs of other chains (§ WAITS-ON).

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), row **A host's page cannot ask "unchanged"** (filed to h2 by h1). The page
itself is a feature on the operator's word. **The root sentence:** the webapp reads through one `Door`
(ask an address, send an act, name a link, say whether a stream reaches it); a browser tab's door is HTTP, a host's frame's door is one tool taking the same
address and answering the row's own envelope. No surface parses an address back, rebuilds a response or patches a global.

**Four links. No landing key, no step, no wire move.** Model: Opus. Chain id `h2`. Push only `wip/h2`, `arc/h2`,
`out/h2-report`. No paid call. **They land together:** links 1 to 3 have no reader without link 4.
**BASE:** the pushed tip holding r24i's link 1 and r24g's link 3. Until it exists, links 1 and 2 can start on `085dd0e08` (r24g's links 1 and
2). Defs and counts were read at `c3f35f463` unless a line says otherwise: the def is the cite. **Recount at your base.**

**FILE SET** (any other file is a cut):
- `webapp/lib/api/{client, reads, commands, account}.ts` (the callers of `send`, `jpost` and `jgetIfNoneMatch`: a census found no
  other), `lib/api/host-door.ts` (new), `lib/read-cache.ts` (`followFeed`, one new def), `lib/hooks/useCycleEvents.ts` (its guard), `lib/cadence.ts`, `lib/address.ts` (one comment),
  `lib/state/workspace.tsx::writeHash`, `lib/CLAUDE.md` (the clock and the door sentences).
- `webapp/components/shell/{Views, families}.tsx`, `components/ui/Pane.module.css`,
  `components/candidates/CandidatesToolbar.tsx::RunExports`, `components/boxes/Boxes.tsx` (new), `app/styles/index.css`,
  `app/styles/domains/boxes.css` (new), `app/boxes/{index.html, page.tsx}` (new), `vite.config.ts`, `webapp/CLAUDE.md`
  § Build, `package.json` and its lock (link 4 alone).
- `promptpotter/application/host_surface.py` (two new request arms and the page's constants), `application/read_params.py`
  (one method on `ReadParams`, only if link 3 needs it), `presentation/mcp/server.py` (`list_tools`, `call_tool`, two resource
  handlers), `scripts/build_ts_types.py` (one emitted list) and what it writes.
- `docs/developer/stable-api.md` (the MCP sentence); `promptpotter/{application, presentation}/CLAUDE.md` where stale.

## House rules
`common.md`, `wave-6.md` and `RUNNER.md` bind you; where this brief differs, this brief wins.
1. **No new test function, no designed red, no lander file, no judge file, no step.**
2. **You run no `npm install` and change no dependency.** `npm ci` only, on the lock the operator's install made.
3. **No command from the page.** Steering, saving and uploading stay the chat's. The page reads.
4. **No read row changes:** no field, route, docstring or `ReadKind` member. `active-session` gains no `run` and no page flag.
5. Prefer the deletion. A file you own that ends with two ways to do one thing is not done.
6. A link is one commit naming `h2 link N`; push `wip/h2` after every commit. The co-author line names your model.

**WAITS-ON** (by def; any false stops that link, not the ones before it):

| Link | Def | Check at `<BASE>` | Must print |
|---|---|---|---|
| 1, 2 | a cycle read takes the address (r24g link 1) | `git grep -c "descend" <BASE> -- promptpotter/application/read_params.py` | nothing (already so at `085dd0e08`) |
| 3 | the one parser (r24i link 1) | `git grep -c "def read_at" <BASE> -- promptpotter/application/read_params.py` | 1 |
| 3 | the envelope (h1) | `git grep -c "class ReadEnvelope" <BASE> -- promptpotter/application/read_params.py` | 1 |
| 3 | the followed run is an address (r24g link 3) | `git grep -A12 "class ActiveSessionResponse" <BASE> -- promptpotter` | a field `address`, no `hop` |
| 4 | the browser holds the served address (r24g link 3) | `git ls-tree --name-only <BASE> webapp/lib/ids.ts` | nothing |
| 4 | the install | `git grep -c "modelcontextprotocol/ext-apps" <BASE> -- webapp/package.json` | 1 |
| all | the resource door is gone (m1) | `git grep -c "resource" <BASE> -- promptpotter/presentation/mcp/server.py` | nothing |

**Not a wait:** r24k. A row it stamps answers "unchanged" to the page with no edit of yours; before it, such a row pays its
body on each ask. h1d and r24l: neither gives a def you read.

## What a real host showed (Claude desktop, 2026-12-23, an unlanded draft of this page)
Seen: the page draws inline; no approval prompt per read; each call draws a NEW box and leaves the earlier one; the host has its
own expand control; the model sees no `_meta` and did not call `cycle-dashboard` itself. **Not seen:** a box refreshing while a
run writes; `_meta` reaching the page; the page over this base, whose resource handlers m1 deleted. So nothing here rides
`_meta`, and the lander probes the rest (§ Lander's checks). The same app's log for another server shows it declaring
`io.modelcontextprotocol/ui` at every logged `initialize` from 2026-01-27 to 2026-02-24, the last one.

The draft is not on any branch. It worked by adapters you do **not** carry over: a page-wide replacement of `fetch` and
`EventSource`; a parser turning each URL back into a tool and its arguments; a stand-in event stream polling `active-session`
for versions in `_meta`; a `status` spliced into a refusal; a fifth run resolver; three hand lists of the views; a
`window.parent` test; its own Expand button; the display modes declared twice.

## Symptoms at BASE
1. `client.ts::send` calls itself "the ONE door to the API", yet two readers open streams beside it (`read-cache.ts::followFeed`,
   `useCycleEvents.ts`, both by `live-stream.ts`), and `RunExports` assigns `window.location` to a URL. A page with no network of its own has nowhere to plug in.
2. `ReadParams.enveloped(caller, held)` answers "unchanged", and only `routers/reads.py::_framed` passes `held`.
   `HostSession._call_tool` uses `answered`, so a host pays a whole body each time.
3. `enveloped` calls `answer` synchronously: right for the framed rows, wrong for an async row, which `_endpoint` sends to
   `answered` instead.
4. `host_surface.py::_jsonable` keeps a NaN (pydantic's default for a Python value) and `server.py::_text` writes it as the bare
   word `NaN`, which a browser's `JSON.parse` refuses. HTTP writes `null` (`model_dump_json`).
5. `server.py::_answered` sends every answer twice, as text and as structured content.
6. The SDK advertises `resources` only where `resources/list` is served (`Server.get_capabilities`), so a page served by
   `resources/read` alone may never be asked for.
7. `Views` is built for a row of equal-height columns: `.view` is a bounded box, `Pane` gives the body and a picked detail
   half of it each, and `useOnScreen` watches the row as its scroller. Stacked in a page that grows, all three are wrong.
8. `client.ts::jget` has no caller (`git grep -w jget -- webapp/lib webapp/components webapp/app`: its own line).
9. `ApiError.status` is a number a door without HTTP cannot say.

## Decided
1. **One `Door`, in `client.ts`:** `ask(address, held, signal, subject)` → `Conditional<T>`; `send(address, init)` for what is no
   conditional read (a command, a `POST` read, an export's text); `href(address)` → a URL a link may open, or null where none
   can; `streams()` → whether a live stream reaches this page. Both stream readers ask it before `openLiveStream`; the HTTP
   door's answer is today's `typeof EventSource !== "undefined"`, moved, so no test opens a stream it did not open before. The HTTP door is today's code moved into it. One module variable holds the door, HTTP by default; the host page sets it
   once, before anything reads. No context, no flag, no second client.
2. **An address is what the browser already prints** (`readUrl`, less `API`): the HTTP door puts `API` before it, the host door
   sends it as it is.
3. **A box asks "unchanged" with the envelope's validator, in the call's arguments.** The tool `read {address, held}` answers
   `{body, validator}`, `body` null for unchanged: `ReadEnvelope`, nothing beside it.
4. **A drawn box refreshes by asking again, not by a feed.** On a beat, every mounted read that follows a subject is asked with the
   validator it holds. The rows whose answers are large and live (dashboard, listing, subtree, steps, evidence, cells) are
   validated (`ReadParams.validates()`), so an idle beat carries a few short "unchanged" answers. No feed tool, no version map, no frame.
   - It is a clock, and `webapp/lib/CLAUDE.md` says "No read asks on a clock". That sentence gains its one exception by name:
     a frame no stream reaches. `HOST_BEAT_MS` is 10 s, in `cadence.ts`.
   - **The beat runs only while the box is on the reader's screen** (one `IntersectionObserver` on the page's root, and
     `document.hidden`); a box scrolled back to asks at once. Every call draws a new box and the old ones stay, so without this
     a long chat would poll for all of them.
   - A held read (the call waits until something moves) would remove the clock. How long a host lets a call stand is unknown,
     and the streams' wait on writes is h1d's: not built, one line in Symptoms.
5. **Two tools, declared at the MCP door for a host that draws, in no catalogue.** `show-run {address?, views?}` carries the
   page; `read` is the page's own, hidden from the model (`_meta.ui.visibility: ["app"]`). Both are `HostRequest` arms admitted
   at `HostSession.answer`; their schema and description are their models' own. `HOST_TOOLS` and every row stay as they are.
6. **`show-run` answers what the page draws:** the run's address, the line saying why there is none, and the views. The page
   reads that answer alone, never the arguments a host echoes. Asked with no address it resolves the run to follow
   (`followed_cycle`) and **pins it**: a box about one run never turns into another run's when a new one starts. A named address
   resolves by `resolve_cycle` and is refused here where nothing holds it, so the model can correct its call. No name-only
   lookup is added: a bare cycle id is refused with "read `hierarchy` for its address".
7. **The description says what happens,** in these words or shorter ones: *"Draws a run's live views in the chat. Each call draws
   a new box; earlier boxes stay and refresh themselves while they are on screen, so call it again only for another run or other
   views, never to update one. Draw no chart of your own."* It lists the views from the one enum.
8. **One list of the views a host may ask for:** a Python literal in `host_surface.py`, emitted by `build_ts_types.py`; the page
   types it against `FamilyId`. Chain w1's served enum replaces it.
9. **A view grows with its page unless it scrolls rows.** `families.tsx` already types each view's `reading`. In a stacked page a
   `plot`, `graph` or `document` takes its content's height; a `rows` view keeps a bounded height, because its list is
   virtual (`Rows.tsx::useVirtualizer` needs a scroller). `Views` puts the reading on the column; CSS does the rest.
10. **The page offers no size control.** The host has one. The display modes are declared once, on the page's resource.
11. **The page writes nothing.** The host door's `send` puts its address to the same `read` tool, and the server refuses it: no
    command is a read row, so `read_at` (or link 3's own check) says "This box only reads: ask for it in the chat, or open
    PromptPotter." The sentence is the server's, as `errors.ts` asks. A call the host itself declined has no served refusal: it
    shows the host's words and is not asked again until the box is pressed.
12. **An export is offered where a link can leave.** `RunExports` draws nothing when `href` answers null. No frame test.

## Link 1: the browser reads through one door
**Owns.** Decisions 1, 2 and 12; every caller of `send` and `jgetIfNoneMatch` (`reads.ts`, `commands.ts`, `account.ts`);
`toApiError` split so the refusal's parsing takes a body, not a `Response`; `ApiError.status` nullable, its readers by census;
`jget` deleted; `streams()` asked by both stream readers.
**Probes.** `git grep -cE "\bfetch\(" -- webapp/lib webapp/components` → `client.ts` 1. `git grep -cw "jget" -- webapp` → 1 file to nothing.
`git grep -c "typeof EventSource" -- webapp/lib/read-cache.ts` → 1 to nothing; in `client.ts`, 0 to 1.
**Proof.** `npm test`, the typecheck, `--web`. A throwaway: the URL, method and headers of every read factory's first ask, base
and tip, line-equal.
**Stop-if.** A caller needs the `Response` itself for more than its body, its validator and its versions: name it.

## Link 2: a view grows with a page that stacks it
**The webapp's own screens do not move, by construction:** every rule and the observer's root hang on the stacked page's own
container, so nothing selects a column of the shell. You take no screenshot; the diff has to show it.
**Owns.** Decision 9; `Boxes.tsx` (the chips, `Views`, nothing else); `boxes.css`; `useOnScreen`'s root (the row where the row
scrolls, else the viewport); `Pane.module.css`'s two-row split, equal halves only where the column's height is bounded.
**The defects, by the draft's code and its stand-in shots.** The operator reported two. No note names them, so these are
candidates: fix all, and the lander matches them to his screenshots.
- (a) *Cut boxes:* `.boxes .view{max-height:640px}` cut Leader, Heatmap and Samples mid-row and gave each its own scrollbar
  inside the chat's. In the host's large view the cap stayed and the rest of the screen was empty.
- (b) *A pick cuts the chart:* under that cap, `.column.withDetail > .split` gave the body and the picked candidate half each: the
  Timeline lane was sliced and both halves scrolled.
- (c) *A lone view looks switched off:* its chip was `disabled`, and `Chip.module.css` draws that at half opacity. Keep it lit;
  a press on the last one does nothing.
- (d) *Two width rules in one pane:* `Pane.module.css` turns to its phone form by `@media`, the frame's width, while the pane's
  own rules read `@container column`. Inside a chat the two disagree. In the
  stacked page the container decides; whether the shell follows is the lander's, one line in Symptoms.
**Rule for heights.** Inline, the host sizes the frame to the page, so no height there may read `vh`/`dvh`: it would feed on
itself. In the large view the frame is fixed, and a `rows` view may fill it; the page's mode comes from the host's context.
**Proof.** `--web`. **Shots owed** (lander): the page at 390, 560, 720 and 1280 wide, each view
alone and all together, one candidate picked, light and dark.
**Stop-if.** A `rows` view cannot be told from its `reading` (a `document` holding a virtual list): name it.

## Link 3: the host door answers an address, and offers the page
**Owns.** Decisions 3, 5, 6, 7 and 8, and 11's refusal; `HostSession`'s two arms; `list_tools`, `call_tool`, `resources/list` and
`resources/read` for the page's one URI.
**Change.**
- `read`: `read_at(address)`, refused where the row is `host=False`, streams, or answers a file; then the row's envelope against
  `held`, off the loop. Symptom 3: one async def on `ReadParams` says "this row's envelope, sync or async", used by this door and
  by `_endpoint`, or none is added and the split `_endpoint` makes is reused. Never a second copy of it.
- Its text is JSON as HTTP writes it (a NaN is `null`), sent once: no output schema, no structured content.
- The page is `ui://promptpotter/run`, `text/html;profile=mcp-app`, the built `boxes/index.html` under `webapp_static_root()`.
  `resources/list` names that one resource (Symptom 6). No value is a resource.
- **Offered** where the session declares the extension `io.modelcontextprotocol/ui` (`check_client_capability`, as
  `_claims_task` does; it matches by presence) and the page is built. Everywhere else both tools and the resource are absent, and the
  door reads as it does at base. The server declares the same extension.
**Probes.** `git grep -cE "_meta|\bmeta=" -- promptpotter/application/host_surface.py` → nothing, as at base. `HOST_TOOLS` prints the same names at base and tip.
**Proof.** `gate.py --against <BASE>`: every leg `UNMOVED`. A throwaway through an in-process MCP session on the `potter/resumed`
leg's home: with no `ui` extension, `tools/list` equals base; with it, two tools more; for every GET row a host may call, `read` of
its address equals the route's body, and asked again with its validator answers `body: null` wherever the route answers 304.
**Stop-if.** A row's body differs between the two doors. `read_at` does not take an address `readUrl` prints: name the row.

## Link 4: the page (last; needs the install)
**Owns.** `host-door.ts` (a `Door` over the client's `callServerTool`, and the beat), `page.tsx`, `index.html`, `vite.config.ts`,
`package.json` and lock, `writeHash`, `read-cache.ts`'s one new def (ask every mounted read that follows a subject, joining a
flight in the air).
**The page.** Connect; set the door; on the tool's result, write its address and views into the webapp's own hash
(`formatAddress`, newest first, as `Views` draws) and mount `WorkspaceListener` and `Boxes` under the `ErrorBoundary`. A refusal
or a null address mounts its sentence. The theme follows the host's.
**Three facts the draft paid for; keep them:**
- The frame loads nothing beside its page. A second Vite environment (`builder: {}`; `consumer: "client"`, `cssCodeSplit: false`,
  `assetsInlineLimit: Infinity`, `codeSplitting: false`, no public dir, no sourcemap, `emptyOutDir: false`) builds
  `app/boxes/index.html`, and one plugin applied to it alone writes the script and the styles into the HTML. The other pages'
  inputs then sit under `environments.client`, and `shell()` skips this one.
- That plugin runs `generateBundle` with `order: "post"`, or Vite's preload placeholder stays undefined. In the script it replaces
  `/<(?=!--|\/script)/gi` by `\x3C`, or the page is blank with no error. It inserts by a function, since `$&` in a script is a
  pattern to `replace`.
- `writeHash` sets the hash on a full `URL` of the page: in `about:srcdoc` a relative `replaceState` resolves on the host's address.
**Probes.** `git grep -cE "globalThis|EventSource|window\.parent|_meta" -- webapp/lib/api/host-door.ts webapp/app/boxes` → nothing.
`git grep -l "modelcontextprotocol/ext-apps" -- webapp/app webapp/lib webapp/components` → `page.tsx` alone (`host-door.ts` takes
the one method it calls as a type of its own).
**Proof.** `npm run build` writes `out/boxes/index.html`, one file, its size printed (the draft's: 1.14 MB); every other output
file equals base's list. `--py --web`.
**Stop-if.** The page needs a header, a cookie or a network request. The build of the other pages moves.

## The install (the operator's alone)
**What needs it:** `page.tsx`'s one import, and so link 4's typecheck and build. **Links 1 to 3 need nothing.**
**What:** `@modelcontextprotocol/ext-apps` `^2.2.0` (MIT; 2.2.0 is what drew). It is more than one package: its required peers
`@modelcontextprotocol/client` and `core` (2.6.0, Apache-2.0) bring `@opentelemetry/api` 1.9.1, `eventsource` 3.0.7,
`eventsource-parser` 3.1.1, `jose` 6.3.1 and `pkce-challenge` 5.0.2, and `zod`, `cross-spawn` and `@standard-schema/spec` move from
development to runtime (read off the draft's lock diff).
**The commands,** the lock on Linux (`scripts/gatehouse/lockfile.py` refuses a Windows-resolved one), with npm 12.0.2, on the
branch link 4 will build on:
```bash
# WSL, in the checkout's webapp/
npm --version                                   # 12.0.2
npm install --package-lock-only @modelcontextprotocol/ext-apps@^2.2.0
# then, on each machine that builds
npm ci
```
Commit `package.json` and `package-lock.json` alone, push, and name the sha in the stub.
**Without it:** a hand client of the page's messages is possible (about sixty lines by an earlier estimate) and is ours to keep
against a moving spec. Not recommended, and not built unless the operator says so.

## What moves
- **L, T, P, B, the estimator, `SERVED_CONTRACT` and `--digests` hold.** No route, model, row or record is touched.
- **Every leg `UNMOVED`.** No L4 seat is voided: no member, manifest, toolkit or scoring file is opened.
- `types.generated.ts` gains the views list. `package_lines` and `surface-ledger` rise: name each with its reason. **This chain
  adds more than it deletes.** Gone from the tree: `jget`. Never landed: the adapters listed above.

## Overlap (a shared file is no wait)
- **r24g:** links 3 and 4 edit `reads.ts::{read, readUrl}`, `address.ts`, `workspace.tsx` and `read-cache.ts::readName`. You change
  none of those defs (in `workspace.tsx` only `writeHash`); link 4 builds on them.
  Its link 1 owns `exportUrl`'s route; you make the return nullable.
- **r24k:** `ReadParams.{enveloped, validates}` and the router's framing. You add at most one async def beside them; if r24k landed
  first, build on its form. Its import check wants `folds` or `hashed` per row, and you add no row. Both of you
  add an emitted name to `build_ts_types.py`: regenerate, never merge, `types.generated.ts`.
- **r24i:** `read_at` is its link 1's. Its verb `read ADDRESS` and your tool `read` are one word for one thing, on purpose. It no
  longer opens `host_surface.py`'s resource defs; you add the page's handlers there.
- **r24l** (planned after r24k): it rewrites `jgetIfNoneMatch`'s `subject` and `followFeed`. If you land first, its file set gains
  the HTTP door in `client.ts`; the host door names no subject.
- **h1d:** the streams' wait. You read no stream.

## Lander's checks (on the desk; never the runner's)
1. **Before the landing: what the real host declares to this server.** Run the tip's server under Claude desktop and read the
   client's capabilities at `initialize`. Another server's log declares `io.modelcontextprotocol/ui` in all 42 since
   2026-01-27; this server's own connection was never logged. If it declares nothing, the condition hides
   the page where it is proven to draw: offer both tools always instead. That reddens `test_mcp_door.py`'s list of tools for a
   client declaring nothing, which then names the two.
2. **The page draws again** over the new resource handlers: `show-run` alone, then with views, then an unknown address.
3. **A box refreshes itself** while a run writes, its beat stops when scrolled away, and an older box still shows its own run.
4. The host's expand control is still there with the modes declared once. If not, declare them in the client too (its types say
   some hosts read only that).
5. Link 2's shots, beside the operator's own screenshots: are (a) to (d) the two defects he meant?
6. Whether the model finds a run's address by itself when a person names a bare cycle id.

## For the lead
1. **Pinning (Decision 6).** Recommended. The other way, a box asked with no run follows the newest, as the webapp does, so every
   older box changes its subject when a run starts.
2. **The beat (Decision 4)** costs about one call per mounted read per 10 s, for boxes on screen. An account's read bucket refills
   20 a second and the host is exempt (`quota.py::_REQUEST_RATES`). The other way is one feed tool, one call per beat and more code.
3. **Writes from the page** and the webapp becoming this page (north light's tier B) are later decisions. Nothing here assumes them.

## Report
As `common.md` says, and: link 1's request table; link 3's per-row comparison; calls and bytes of one idle beat per view; the page's
size; `--against <BASE>` per leg. **Ledger hunk:** strike "A host's page cannot ask 'unchanged'". **CHANGELOG:** Claude can draw a
run's live views in the chat; each call draws a new box, which refreshes while you look at it. **Symptoms** (owed even if empty),
with these: `_jsonable`'s NaN on every other tool answer; `_answered` sending each answer twice; the held read of Decision 4; a box
older than a restarted server is told nothing of a changed contract.
