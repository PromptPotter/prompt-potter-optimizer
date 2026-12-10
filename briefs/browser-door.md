# browser-door: the browser's command map is folded from the generated contract (move 7)

**BASE:** `529c5856a` (origin/release/next). Every file:line was read there. `common.md` binds you; where it differs,
this brief wins (data migrates by one step, never a wipe: operator 12-04, root `CLAUDE.md` § Non-negotiables. This
chain reshapes no data, so it ships no step and wipes nothing).
**Keys:** NONE move. The chain edits one script and `webapp/`; no file under `promptpotter/` but one doc line and
what `build_ts_types.py` regenerates. At BASE (`assets/behaviour_keys.json`): potter `31851c5d539fdc6d`, capo
`d867633c066c3a33`, capo-pobb `67560c03becb8fac`, gepa `641bf5a3db13e478`, levi `384153aa1f7aba2d`, estimator
`9938073f025fe11e`; landing key `b8dc6f35352bd8bf` (`application/maintenance/landing_key.json`). An eighth fixed
point: `SERVED_CONTRACT` `26d42396f21d74a8` (`presentation/api/served_contract.py:4`, a hash of the OpenAPI paths and
components). It moves only if a route or a wire model moved, which this chain may not do: a move of any of the eight
is a failed proof, named, never a regeneration.
**ENV:** `npm ci` in `webapp/` is approved (the image has no `node_modules`). No other install.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `backbone-v2.md:88` names "the browser as a generated door"; `design-root-moves.md` move 7 reads it nine-tenths
  done. Read at BASE: every per-kind TYPE is generated already (`BrowserKind`, `CommandPayloads`, `CommandResponses`:
  `build_ts_types.py::_emit_command_contract` :274–306, into `types.generated.ts:5126–5228`). What is left by hand is
  the VALUE: `webapp/lib/api/commands.ts::commands` (:62–98), 35 rows naming each browser kind a second time, held
  complete by `satisfies Record<BrowserKind, …>` (:98). A kind whose `Press` opens the browser
  (`domain/command_kinds.py::CommandKind.browser` :135) turns `tsc` red until a person types its row.
- The one fact a row adds over the types is HOW the body is posted: 34 rows are `json(kind)`, one is the hand-written
  `ingestUpload` (:48–58). The generator already reads that fact off the mounted route and throws it away
  (`build_ts_types.py:284–286`: "a kind posted as a form has no JSON body to type" → `continue`).
- Every command a feature adds next (#93, retune's Adopt and `publish`) pays the row.

## Where the plan is wrong
- **"34 hand-written command rows restating route, method and body type":** no row states a route or a method. One
  builder spells `POST ${API}/commands/${kind}` (:24); the body and answer types are indexed from the generated
  interfaces (:23). The restated facts are two: the kind's name (35 times) and json-or-form (35 times). Measured:
  34 `json("` + 1 `ingestUpload` row = 35 = `BrowserKind`'s 35 members.
- **"The generated file it adds": none.** A new `*.generated.ts` needs the `ts-types` row's `reads` and `writes`
  (`scripts/gatehouse/graph.py:295–296`) and a path constant (:65–69), or a hand-edit of it re-keys no check and
  `_producers` (:205–217) orders no web check after it. `graph.py` is `gate-probes`'. The map rides the existing
  channel: data in `webapp/lib/api/types.generated.ts`, already that row's read and write, already judged by
  `kit.py::rewrote` (:100–107), already reached through `lib/api/types.ts:3` alone. **No `scripts/gatehouse/*` edit.**
  A generated file of 34 `json("…")` lines would also import `json` back from `commands.ts`, and the design's probe
  (scoped to `commands.ts`) would read 0 while the restatement stood in the file beside it.
- **"The one multipart kind declares its body on its row"** (move 7a) would add a `Row` column to
  `command_kinds.py`, which `handlers` (move 1) reshapes, for a fact FastAPI already holds: the mounted route's
  `dependant.body_params` (`routers/commands.py:53–66`: `file` a `File`, `slug` a `Form`). The generator reads the
  route, as it does for `response_model` (:283). § Next pass 1.
- **The roadmap pulls the map ahead of the handlers link** (`roadmap.md:86–87`); the design said "riding move 1's
  regeneration" (7b). Ahead is safe because nothing here reads what `handlers` deletes: see § Never touch. Never
  edit the roadmap; report it.
- **`gate.py --web` does not run the staleness check:** `ts-types` is lane `py` (`graph.py:290–291`) and `--web`
  selects lane `web` alone (`graph.py::asked_kinds` :702–704). Run it by name.
- **No `code-debt-cleanup.md` row closes:** root E (:1111–1126) is the derivations' and names no command map.

## Links (one commit each)
**Doors:** only the browser's. The CLI, `/potter-run`, `embedded_run.py` and REST read `CommandKind` and
`PAYLOAD_MODELS` directly and are untouched; no route, payload model, `Row` column or served field moves.

### 1. `commands` is folded from the generated table; no kind is typed twice [no key]
- **Wrong:** above. Also `ingestUpload(file, slug?)` is the one sender whose arguments are positional and whose
  field names (`"file"`, `"slug"`, :50–51) are hand-copied from the route's parameters; nothing fails if they drift.
- **The decision:** `_emit_command_contract` emits, beside what it emits today, into `types.generated.ts`:
  (a) one const over the browser's kinds in sorted order, each kind → how its body is posted (`"json"` | `"form"`),
  read at :285 where the `continue` is, with `BrowserKind` derived from it (`keyof typeof`), the pattern
  `TONES`/`Tone` (:452–457) and `READ_ROUTES`/`ReadKind` (:233–234) already use; (b) one interface typing each
  form-posted kind's fields off the route's body params (an `UploadFile` is a `Blob`; an optional `Form` field is
  omittable). Names proposed: `BROWSER_BODIES`, `CommandForms` (0 hits at BASE; grep again before use).
  `CommandPayloads` stays the JSON bodies alone: `e2e/harness.ts:235` sends `keyof CommandPayloads` as JSON.
  `commands.ts` keeps `mintCommandId`, `acked`, `cycleAddress` and the four type aliases, and holds ONE sender per
  body form and ONE fold of the const into `commands`, typed by one mapped type over `BrowserKind`
  (json: `(payload, commandId?) => Promise<CommandResponses[K]>`; form: `(form) => Promise<CommandResponses[K]>`).
  The form sender appends each field its type names and skips an absent or empty one, as :51's `if (slug)` does
  at BASE; a body form the fold has no sender for fails `tsc`
  (exhaustive over the const's values), never a runtime default. One cast at the fold at most, with its reason.
- **Callers import what they import today:** `commands` from `@/lib/api/commands` (6 files) or the `@/lib/api`
  barrel (`index.ts:10`). `BrowserKind` has no holder outside `commands.ts` and the generated file (measured), so
  the `satisfies` line is the only exhaustiveness check to replace. 43 `commands[` sites in 20 files; 42 stay
  byte-equal. One moves:
  `lib/hooks/useIngestFlow.ts:278` passes the form's fields by name. No second export, no alias for the old call.
- **First, the fact (red at BASE):** a `logic` vitest (`webapp/lib/api/__tests__/commands.test.ts`, the suite's
  `fetch` stub as `lib/__tests__/feed-order.test.ts:38` lays it): the upload posts a `FormData` holding `file` and
  `slug` to `/commands/ingest-upload` with an `Idempotency-Key` and no `Content-Type`; a JSON kind posts its payload
  with `Content-Type: application/json` and its `Command-Id` when given; `Object.keys(commands)` is the const's keys.
- **Faithful means:** URL, method, headers and body bytes of all 35 kinds equal BASE (`ProviderKeys.test.tsx:107,
  126`, `AccountProfileTab.test.tsx:66`, `useIngestFlow.test.ts:101` stay green unedited); `acked` unmoved, so an ack
  still waits on `reached` (:39–45).
- **Holders:** `scripts/build_ts_types.py:274–306` (and `_emit_type` :77 for the upload's type);
  `webapp/lib/api/commands.ts:5–14, 21–35, 47–98`; `types.generated.ts` (regenerated, never hand-edited);
  `lib/hooks/useIngestFlow.ts:278`; `promptpotter/domain/CLAUDE.md:13` ("a kind the browser presses takes its
  sender in `commands.ts::commands`": now it takes none); `webapp/e2e/harness.ts:234` (the comment's citation, if
  the line it names moved); `webapp/lib/CLAUDE.md` § A wire shape is GENERATED (one clause: a command's sender is
  folded from the generated table).
- **Probe:** `git grep -c 'json("' -- webapp/lib/api/commands.ts` 34 → 0 (the design's demo);
  `git grep -cE '^  ("[a-z-]+"|[a-z]+): (json\(|ingestUpload)' -- webapp/lib/api/commands.ts` 35 → 0;
  `git grep -c ingestUpload -- webapp` 2 (one file) → 0; `git grep -c 'satisfies Record<BrowserKind' --
  webapp/lib/api/commands.ts` 1 → 0; `git grep -c '\${API}/commands/' -- webapp/lib/api/commands.ts` 2 → 1 (the URL
  is spelled once, above both body forms); `git grep -c "" -- webapp/lib/api/commands.ts` 118 → fewer, reported.
- **The demo (never committed, never in a `wip/` push; the one exception to § Never touch):** on the clean tree
  AFTER the link's commit, blank one `no_browser` reason in `command_kinds.py` (`post-bulletin`, :366; if import
  refuses it, `withdraw-bulletin`, :373), run `build_ts_types.py`, then `npx tsc --noEmit` in `webapp/`: green with
  zero hand `.ts` edits, and `commands` holds the kind. `git checkout -- .`; `git status` clean. Report it.

## Owns
`scripts/build_ts_types.py::_emit_command_contract` (and the one `_emit_type` arm); `webapp/lib/api/commands.ts`;
the new test; `useIngestFlow.ts:278`; the three doc lines. **Shared files:**
- `webapp/lib/api/types.generated.ts`: every chain that moves a served shape regenerates it (`window-c.md:185`); the
  lander regenerates last on the merged tree. Your diff there is the command block alone (:5126–5228); any other
  hunk means your base drifted: stop and name it.
- `scripts/build_ts_types.py`: no chain beside you edits it (`rewrite-kind` edits `build_optimizer_schemas.py`:
  its brief :113; `knobs-model` only runs it: :55).
- `promptpotter/domain/CLAUDE.md`: yours the last clause of :13 alone (`window-c` cites the file, :37).
- `presentation/api/served_contract.py` and `lib/__tests__/estimate-words.generated.json`: written by the same
  script; both must read `unchanged`.
**Never touch:** `scripts/gate.py`, `scripts/gatehouse/*` (`gate-probes`: `engine_probes.py`, `graph.py`,
`python_tools.py`); `domain/command_kinds.py`, `domain/command_payloads.py`, `presentation/api/routers/commands.py`,
`application/commands/**` (`handlers` later; `carriers-go` now: `launching.py`, `dispatcher.py`, the launch
carriers); every file of `window-c`, `knobs-model`, `rewrite-kind`, `logs-on-log`, `store-callers`.
**Not built here, because `handlers` deletes it:** nothing reads `dispatcher.py::command_answer` (:269),
`handler_of`, `Applier` or a `Row` column other than through `CommandKind.browser`, `PAYLOAD_MODELS` and the MOUNTED
route (its body params and `response_model`), which every handler shape still mounts. No `Row` column, no offer
table, no refusal wording (`KindsRefused` is move 1's), no client-worded mint (webapp-v2's).

## Proof
- **Per link:** the fact red at BASE, green at the tip; the probes; `gate.py --changed`.
- **Staleness:** `python scripts/gate.py --only ts-types` green on the committed tree (it reruns the script; a
  `wrote` line is red). Then hand-edit one byte of the new const in `types.generated.ts`: the same check is red and
  restores it. Report both.
- **Web lane:** `python scripts/gate.py --web` green: `tsc`, `eslint`, `vitest` (both projects), `vite-build`,
  `lockfile`, `vendor-marks`. `playwright` as the image allows; if it cannot run there, say so, never "green".
- **At the tip:** the full gate, then `gate.py --against 529c5856a`: all five fingerprints, the estimator, every
  decision and request, `WORLD`, the landing key and `SERVED_CONTRACT` UNMOVED; `openapi.generated.json` no diff.
- **The surface ledger:** no row raised (its `browser` group skips `.generated.` files:
  `complexity_ledger.py:157`; the hand file shrinks).
- **The shrink measure** is `git diff --shortstat 529c5856a HEAD -- webapp scripts ':!*.generated.*'`, reported
  beside the generated file's own +/−; `-- promptpotter` reads one doc line and no code.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `ingest-upload` is a second mount beside `_Dispatching` (`routers/commands.py:53–73`): it reads no `Command-Id`
  (:87–88 is the generic route's alone), so an upload cannot be named by its `cancel`, and it builds its own
  `CommandDispatcher` without the job registry (:69 against :118).
- `webapp/e2e/harness.ts::command` (:235–249) is a second sender of `/commands/{kind}`: its own idempotency key,
  no `Command-Id`, no ack wait. Playwright's request context cannot ride `client.ts::send`; a row, not a link.
- Two specs post a command by a hand-spelled URL and header (`e2e/cold/account-phone.spec.ts:27`,
  `onboarding-signed-in.spec.ts:41`), past `harness.ts::command`.
- `json()` offers `commandId` to all 34 kinds; no served fact says which kinds' acts a `cancel` can name
  (`git grep -ciE "cancell?able" -- promptpotter/domain` reads 0; confirm before filing).
- `lib/api/account.ts` (7) and `ingest.ts` (4) wrap one `commands[…]` call each in a named function: a second
  name per kind beside the map.

## Next pass (by def)
1. **The upload is a payload like any other** [after `handlers`; `SERVED_CONTRACT` moves]: `ingest-upload` mounts
   through `_Dispatching` with a declared multipart body, so `Command-Id` and the job registry reach it and
   `CommandForms` is read off `PAYLOAD_MODELS`, not a route's parameters.
2. **Cancellable is a `Row` fact** [after `handlers`]: the mapped type offers `commandId` only where served.
3. **The e2e sender rides the generated table** [none]: `harness.ts::command` typed by `BROWSER_BODIES`.
4. **Offers and refusals from the handler run dry** (move 1): `useFiles` and `KindsRefused`; never here.

**Push:** `arc/browser-door`. **Report** (`out/browser-door-report`, ≤400 words): the link +added/−deleted (hand
files and generated apart); probes before → after; the fact red → green; the demo's kind and its `tsc` result; the
staleness check both ways; all eight fixed points unmoved; the web lane per check; the roadmap line to re-order;
Rows; Symptoms.
