# r17-served-code-outlives-its-row: a code is typed where it is built, raised by its status's class, and once filed it never leaves the table (R17, whole)

**BASE:** the tip of `origin/release/next` ONCE IT HOLDS r04's landing: `git grep -c "class LaunchRequest" <base>
-- promptpotter` is 0 (it is 1 at `d1526bc71`, in `initialization/stages.py`). If it is not 0, stop and report:
this chain does not start. Every file:line and count below was read at **`d1526bc71`** with `git grep` /
`git show`; nothing was run on the planner's tree. r04 moves several holders: recount ALL of them in your census
and say which moved. `common.md` binds you; where it differs, this brief wins. **It differs three ways:** (1)
data: NO wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure translator from the
shapes the key it leaves wrote; a file it cannot translate refuses the landing, named (operator, 12-04); (2)
"rows to file" and "three cuts stop the chain" do not apply inside this root: a holder outside Owns is added to
Owns and named; (3) no "Next pass". `gate.py --against` takes a revision, no `/tmp/hb` home.
**Keys at `d1526bc71`:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654` (r04's step will have moved it: read `landing_key.json` at your base).
**Keys that move, named (expected, fine; never a reason to cut a link):**
- **Landing key, link 2, ONE step, and never again for a code (redrawn by the critique of 12-11).**
  `scripts/build_specs.py::derived_landing_key` (:100–105) hashes every `KINDS` row's pydantic schema
  (`row_schema` :68–69), whatever its fate. Two rows hold a refusal: the box log
  (`infrastructure/data_root.py:189`, SURVIVOR, `BOX_LINE`: `records/box.py::JobEnded.refusal` :93) and the
  command log (`data_root.py:310`, a RUN row: `command_events.py::CommandAckRecord.refusal` :142). **Census:**
  `row_schema` over every `KINDS` row, each whose schema names `Refusal` listed. The key moves ONCE here,
  because the ack loses `http_status`.
- **The first draft's standing consequence is REFUSED: "every landing that adds or retires a code moves the
  landing key and ships a step, empty for an addition".** It would make each new refusal a landing-key
  chain (a step, `landing_key.json`, a re-chain by the lander, a walk of every home under the landing lock)
  to translate nothing: the "several pieces, every time" `backbone-v2.md` names as the thing to end, and
  r23's amended brief and `r28` each add a code while this chain is in flight. And it keeps row 3's defect
  in a new place: a loaded line is still proven against today's table (by the field's `Literal` instead of
  `_served`), so the home is stranded the day a code is missing from the table. The census below shows the
  table CANNOT be proven complete (codes were spelled at raise sites, in no table, until `50d282f5a`, 12-03).
- **The shape instead (link 2 builds it): a filed code is the string its door served then.** The schema of a
  filed refusal's `code` is a string, and loading a line checks it against nothing: so no code added, retired
  or forgotten can move the landing key or refuse a file, and row 3 is closed by construction, not by a list
  someone must keep whole. The table types what is BUILT (`mypy`) and answers a status where one is SERVED.
  **Its probe, which no rename games (run in link 2, pasted, not committed):** add a scratch literal to
  `Served422`, run `python scripts/build_specs.py`: `landing_key.json` is byte-equal; move a literal to a
  retired group: byte-equal; a box line and an ack filed with the code `zz_never_served` both load.
- **Possibly, to be read and named:** an L4 leg's requests in link 5, if an offline leg holds an unscoreable
  inner cell whose words reach the outer optimizer (`gate.py --against <base>` per link names the leg; potter's
  key moves only if potter's package is opened, and it is not). A stop reason in link 4 (a source outage stops
  on another reason): a move in what future lines file, no reshape.
- **Must NOT move:** every behaviour key, `WORLD`, the estimator; no file under `application/optimizers/`.
**ROOT (the invariant):** a served code is a type. Every code is spelled once, in its status's group; a refusal
is raised by the class of its status and built only from a typed code, so no code is proven at runtime; a
status is derived from the code wherever a door serves it; and a FILED code is read as the string it was
filed as, checked against no table, so every line ever filed reads. A code this build no longer raises moves
to its status's retired group, so a kept refusal is served again under the status it had.
**PROBE:** the heading's `git grep -cE 'code="[a-z_]+"' -- promptpotter` (145 lines / 56 files at `d1526bc71`)
counts spellings, not the invariant: a typed literal at a raise is right. It may only fall; report it. The
invariant's probes, all → 0:
- `git grep -cE '(^|[^.[:alnum:]_])served\(' -- promptpotter/shared promptpotter/domain/refusal.py promptpotter/domain/command_events.py`
  **5 lines / 3 files** (the runtime door and its four callers) → 0;
- `git grep -cE '[^A-Za-z_]PotterError\(' -- promptpotter` **21 lines / 15 files** (all 21 construct one,
  raised, returned or wrapped: the critique recounted; link 1 names 19, `registry.py:329` is the symptom
  below and `command_events.py:125` goes with `KeptRefusal`) → 0;
- `git grep -cE 'class [A-Za-z]+\(PotterError\)' -- promptpotter` **12 lines / 6 files** (a subclass naming no
  status) → 0;
- `git grep -c "code: str" -- promptpotter/domain/refusal.py` **2** → 0;
- `git grep -c "http_status" -- promptpotter/domain/command_events.py` **3** → 0;
- `git grep -cE "field_validator|_served" -- promptpotter/domain/refusal.py` **3** → 0 (the first probe is
  zeroed by renaming `served`; this one and the scratch probe under Keys are not);
- `git grep -cE "\bcode=.*\.value\b|<= SERVED_STATUS" -- promptpotter` **4 lines / 2 files**
  (`prompt_blocks.py:38, :154, :166`, `domain/bench.py:278`: a code that reaches a refusal through an enum's
  value, or is proven by an import-time assert) → 0.
**A second and a third spelling the first draft missed (critique, 12-11; link 2's):** `domain/bench.py::PassRefusal`
(:227, a `StrEnum` of thirteen 409 codes, proven against the table by the assert at :278 and rebuilt from a
string at `domain/campaign.py:279`) and `domain/campaign.py::CampaignRefusalCode` (:270, a `Literal` of three
of them). "Every code is spelled once" means these are derived from, or typed by, their group in the table.
Replace the heading's probe with the first three in link 1.
**ROWS IT CLOSES (7 of 7, and 1 nit; ledger titles):** **A served code no literal spells is proven only at
runtime** · **A 409 is raised bare where a catcher reads `ConflictError`** · **A retired code strands every
home that filed it** · **The error handler names a code no row holds** · **A kept refusal stores a status no
door re-raises** · **An unstartable dataset is a refused input** · **An inner cell's fault and an operator
refusal share one string** · § Nits `promptpotter/shared/errors.py` (`SlugTakenError`, `RateLimitedError` pass
`code=` through `super().__init__`).
**WHAT STAYS OPEN OF THIS ROOT:** nothing.
**ADDED 2026-12-11 (r28's landing left it, it is this root's):** a refusal raised at `open_launch` after the mint
(`gold_outside_contract`, unowned terms; `runner/entry.py::run_job`) was filed as the cycle's `input_refused`
stop with its sentence and NO code, so a detached launch's asker read no `Refusal`. r04 (landed `8bf920ffc`)
types a launch's refusal on its job's END line. Probe first: a REST `mint_campaign` on a bank with one gold
outside its contract. If its command reading serves the code `gold_outside_contract` at REST, the host task,
the webapp and the terminal alike, say so and build nothing; if any door serves words without the code, close
it here through the END line's one reader (no second path), with that fact at every door.
**WAITS ON r04** (it cannot be harvested beside it). Measured at `d1526bc71`, r04 owns or rewrites: five of the
bare raises (`jobs/interlock.py:39`, `jobs/registry.py:122`, `jobs/launcher/admission.py:247`,
`infrastructure/store/command_log.py:378`, `commands/campaign_acts.py:195`); the kept refusal's writer and
reader (`commands/dispatcher.py:252`, `command_events.py`); the box line's refusal (`registry.py:329, :342`,
and r04's link 1 reshapes job lines in `records/box.py` under its own step); two of the inner-cell raises
(`inner/spawn.py::_open_seat` :226, :242). r04 moves the landing key on the box log's row; under the shape
settled below yours moves it on the command log's row alone (confirm with `row_schema`, both rows, before → after).
**Beside r13, r23, r29, r30: yes**, by named def (below).
**The ledger's "Lane B, after R16" is lane order, not a dependency (settled, critique 12-11).** R17 reads
nothing R15 or R16 will build. What it shares with R16 is five raise lines (`jobs/quota.py:119, :130`,
`domain/money_admit.py:467, :485, :603`), where it swaps a bare `PotterError` for its status's class; no
chain holds those files now (R16 waits on R15, R15 on r13). Landing first, it hands R16 typed raises to
keep; landing after, it would find fewer. With R15 it shares one line, `domain/phases.py:773`. In link 1's
report line, say which rows of § R16 and § R15 name those lines, so their briefs recount.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH**
`HEAD:refs/heads/wip/r17-served-code-outlives-its-row` after EVERY link and every ~30 minutes inside one (a
model limit killed four chains on 12-11 with nothing pushed). **THE BAR:** readability first. **Model:** Fable
(the filed-code design and its step; links 1 and 3 are a sweep a sub-agent may take, in the foreground).

## Why
- `backbone-v2.md` § Why the overhaul changed course: "a new served field or refusal ... each touch several
  pieces, every time. They scatter because each kind of change has no single recipe." Wave 2 made the status one
  table row (`shared/errors.py::SERVED_STATUS` :152–154); `65836bda5` made a raise's code a type. What is left
  enters by `served()` (:157–162), a `ValueError` at runtime.
- The stranded home is real, not hypothetical: `producer_live` and `job_unreadable` were 409 codes at v0.9.1
  (`git show f5d69a248:promptpotter/shared/errors.py`, :129–138; raised `producer_lock.py:67, :86`) and are in
  no group at `d1526bc71`. `domain/refusal.py::Refusal._served` (:28–31) validates every FILED code against
  today's table, so a box line or a command line holding either refuses its whole log.
- Honest traces: a filed refusal is what a door served then. It is never rewritten to a code of today; it is
  read as what it was.

## Census first (no commit)
- Each row's Re-test at your base, as written; each probe above, recounted.
- **Every code a home may hold and today's table lacks (the first draft's method could only ever find two;
  critique, 12-11).** The table in `shared/errors.py` begins at `50d282f5a` (2026-12-03): over its 15 commits
  the subtraction yields exactly `producer_live` and `job_unreadable` (both 409, last in the table at
  `f5d69a248`). Before it a code was spelled where it was raised, and refusals have been FILED since
  `09b692837` (2026-11-08, the command log's acks) and `247d19d91` (11-13). A sample of six older revisions
  finds eighteen more spellings today's table lacks: `arms_unbound`, `instrument_novel`, `mint_undeclared`,
  `nothing_to_replace`, `optimization_invalid`, `optimizer_below_target`, `origin_already_run`,
  `plan_unreadable`, `queue_expired`, `queue_withdrawn`, `repair_refused`, `request_invalid`,
  `ruler_unpersisted`, `search_pool_below_round`, `sp_budget_exceeds_dataset`, `spend_ceiling_reached`,
  `task_context_empty`, `task_framing_off`. Your census, over EVERY commit since `09b692837`:
  `git grep -ohE '\bcode ?= ?"[a-z_]+"' <commit> -- promptpotter`, less today's table; for each survivor, the
  class and status it was served under at its last commit (it is a retired code of that status), or why it
  was never a served code (a stop reason, an OAuth parameter), or the step in `STEPS` that already rewrote
  it. The list will still not be provably whole: that is why link 2's shape does not depend on it, and why
  its step checks the list against what homes actually hold.
- **Every site that files or re-reads a `Refusal`:** `Refusal.of` and `Refusal(` constructions (the planner
  counted `[^A-Za-z_]Refusal\(code=` 6 lines / 3 files: `config/prompt_blocks.py:38`, `main.py:222, :225, :235,
  :419`, `domain/phases.py:369`), `RefusalError` (`host_surface.py:487`, the one re-raise of a kept refusal),
  `domain/hierarchy.py:94–143`, `domain/phases.py:275, :362`.
- **Read first, unverified by the planner:**
  - that the field declaration you choose for a filed code yields a plain string in `row_schema` of both
    rows and loads an unknown code (the scratch probe under Keys: run it before you write the step);
  - which statuses Starlette and FastAPI raise as `HTTPException` on this app's routes (link 3's domain);
  - whether `CellUnscoreableError`'s message reaches potter's L1 request, and on which offline leg;
  - every `except ConflictError` and `except PotterError` whose catch set link 1 changes.

## Links (one commit each, in this order)
**Doors:** a refusal is served by REST (`main.py::potter_error_handler` :194–200, `ErrorEnvelope` :108), MCP
(`presentation/mcp/server.py:94–114`), the terminal (`presentation/cli/main.py:878–884`), raised whole to an
embedded caller (`embedded_run.py`), read by `/potter-run` off the terminal's, and by the webapp off REST's.
Every link lands in `shared/`, `domain/` or `application/`; a door only renders.

### 1. A refusal is raised by its status's class [no key]
- **Wrong:** `PotterError` is constructible with any code (:165–181) and twelve subclasses name no status
  (`shared/errors.py:188, :230, :234, :265, :528, :540, :574`; `application/account.py:131`;
  `domain/connector.py:36`; `domain/refusal.py:47`; `infrastructure/store/private_root.py:15`;
  `shared/extras.py:100`), so a 409 raised bare (`jobs/quota.py:119, :130`, `jobs/launcher/admission.py:247`,
  `domain/money_admit.py:467, :485, :603`, `infrastructure/store/command_log.py:378`, `jobs/interlock.py:39`,
  `jobs/registry.py:122`, `commands/campaign_acts.py:195`) passes every `except ConflictError`
  (`presentation/cli/commands/launch.py`, `datasets/startability.py`). `SlugTakenError` (:412–420) and
  `RateLimitedError` (:265–271) pass `code=` up through `super().__init__`.
- **The decision:** one class per status group, each `PotterError[ServedNNN]` (today 400, 401, 404, 409, 422
  have one; 403, 405, 413, 429, 500, 503 gain theirs, `RateLimitedError` being 429's); `PotterError` itself is
  constructed nowhere; every subclass names its status's class; a code that is the class's own is a class
  attribute. The remaining bare constructions: `cycle_files.py:79`, `main.py:408` (`too_large`),
  `presentation/api/deps.py:30, :62, :73` (503s), `optimizer_manifest.py:702`, `maintenance/landing.py:519`,
  `host_surface.py:489`, `views/render/answers.py:215` (the last two name no code: say what each is, a refusal
  of a status or a bug that should be an assertion).
- **Named move:** each `except ConflictError` now catches the 409s that passed it. List every catcher and what
  the operator sees change, per door; a catch that now swallows a refusal it must not is fixed by catching the
  code's own class, never by re-raising bare.
- **Probe:** the second and third root probes → 0 · the row's re-test: no bare raise passes a `Served409`
  literal (now a `mypy` error: prove it on a scratch file, do not commit it).

### 2. A code is typed where it is built, and a filed code stays in the table [LANDING KEY; the step]
- **Wrong:** `Refusal.code` is `str` (`domain/refusal.py:20`) checked by `_served` (:28–31) at EVERY
  validation, a load from disk included; `FileKind`'s rows (`shared/errors.py:491–520`) are tuples `mypy`
  checks against no signature; `config/prompt_blocks.py::shelf_refusal` (:36–38) passes an enum's `.value`;
  `command_events.py::KeptRefusal` (:113–127) stores `http_status` beside its `Refusal` for a `raised()` that
  has no caller, while the one real re-raise, `RefusalError` (`refusal.py:47–53`), takes the status from the
  table by `served(refusal.code)` (:52), which fails for a code since dropped.
- **The decision:**
  - The table gains RETIRED groups, one per status that needs one (`Retired409 = Literal["job_unreadable",
    "producer_live"]`, plus your census), beside the served ones. `FiledCode` is every served and every retired
    code; the status table covers `FiledCode`. `PotterError[C: ServedCode]` is unchanged, so no raise may name
    a retired code (`mypy`). Retiring a code is moving its literal from its served group to its retired group:
    ONE edit, no key, no step. A code is deleted from the table never.
  - **A filed code is a string (the shape settled under Keys).** `Refusal.code` is annotated `FiledCode`, so
    `mypy` refuses `Refusal(code="no_such", …)` at every construction (the row's re-test), and it is declared
    once, in `shared/errors.py`, as a field whose schema is a string and whose load checks nothing (pydantic's
    `SkipValidation` and `WithJsonSchema` on the one alias are one way; any way that passes the scratch probe
    is right). The validator goes, `served()` goes, and nothing takes their place on the load path.
    `Refusal.of` and `worded_refusal` (`phases.py:368–369`) are the typed makers.
  - **A status is answered where a refusal is SERVED, by one total def** (link 3 gives it its other half): the
    table's status for a code in `FiledCode`; for a filed code in no group, this server's own fault
    (`internal_error`, the log line naming the filed code), never a status guessed for it. Its one caller on
    a filed code is `RefusalError` (the kept refusal read again, `host_surface.py:486–487`). A box line's
    refusal is served as data (`domain/hierarchy.py:97` `refused_with`), under no status: it needs none.
  - **The union still reaches the browser:** the REST door's envelope (`main.py::ErrorEnvelope`, :108) declares
    `code` as the plain union, so OpenAPI and `types.generated.ts` enumerate it; the filed rows do not.
  - `domain/bench.py::PassRefusal` and `domain/campaign.py::CampaignRefusalCode` (see PROBE) are typed by
    their group; the import-time assert at `bench.py:278` goes.
  - `FileKind`'s rows are typed values (a row's code is a `ServedCode` to `mypy`); `PackRefusalKind`'s members
    are typed by the codes they are; `main.py`'s literals are checked by the field.
  - `KeptRefusal` goes: `CommandAckRecord.refusal: Refusal | None`. `RefusalError` derives its status from the
    table over `FiledCode`. Holders: `commands/dispatcher.py:252` (writer), `host_surface.py:486–487` (reader),
    `command_events.py:113–127, :142`.
- **The step (ONE):** `Step(<the key your base holds>, <tip key>, "<one line>", _filed_codes)` appended to
  `STEPS`; the key regenerated by `python scripts/build_specs.py`, a fixpoint. The lander re-chains `leaves` if
  another landing-key chain lands first.
  - It rewrites each command-log ack whose `refusal` holds `http_status` to the `Refusal` inside it, by line
    edit through `StepTree`, an operator's bytes kept; an ack already flat is left (so it walks twice).
  - **It drops a filed status only where the table gives it back (honest traces: a step carries what was
    filed, and recomputes nothing).** `http_status` is the one FILED record of what a door served. For each
    ack: the table's status for its code equals the filed one, and the field goes. The code is in NO group:
    the step raises `StepRefusedError` on that file naming the line, the code and the status it was filed
    with; that message is the whole fix, one literal in `Retired<status>`, so the retired groups are proven
    against every home that lands, not against a census. The code is in a group of ANOTHER status (statuses
    were set per class before `50d282f5a`, so a code still served may have been filed under an older one):
    no literal can mend that and a refusal would strand the home, so the field goes and the landing's tally
    names each one (file, line, code, filed status, today's), on the channel `land_at_entry` already says
    what it dropped by; a kept refusal read again is served under its code's status today. Census: list
    every code whose status changed since `09b692837`, so the tally's size is known before the lander runs.
  - It does not open the box log: an `ended` line holds no status, and its code reads as filed under the
    new shape. (Fewer files than the first draft's step, and none of r04's box-line step's.) It invents no
    status and maps no code to another.
  - **Walks twice:** a home walked twice is byte-equal to walked once (a fact in
    `tests/edges/test_landing_steps.py`, red before the translator exists).
  - **`land-data --dry-run` on an old-shape home:** on a copy of an offline leg's home written at your base
    (`python scripts/offline_run.py` there, before link 2), and on one you build holding: an ack filed 409
    `producer_live` (lands, flat), an ack whose code no group holds (the dry-run names the file, the code and
    its filed status, and refuses; add the literal to that status's retired group and it lands), an ack whose
    filed status disagrees with its group (lands, named in the tally), and box `ended` lines filed `producer_live` and
    `zz_never_served` (both read, untouched). Paste the outputs. The lander runs it on the desk's real home
    and, on the operator's word, the box's: reading the box is free, landing it is his.
- **Generated, same link:** `build_specs.py` and `build_ts_types.py`: the code union reaches OpenAPI and
  `webapp/lib/api/types.generated.ts`. The webapp is free to you: a component that branches on a code string
  now type-checks against the union; fix what `tsc` names, add no rule.
- **Probe:** root probes one, four and five → 0 · the rows' re-tests: a scratch `Refusal(code="no_such", …)`
  fails `mypy`; a line filed under a retired code reads and re-raises with its status;
  `git grep -n "def raised" -- promptpotter` names no `KeptRefusal`.

### 3. The HTTP handler serves a declared code for every status it can meet [no key: a code moves none]
- **Wrong:** `main.py::routing_error_handler` (:214–229) builds a code from `HTTPStatus(exc.status_code).name`
  (:225): a status with no row (406, 415) raises inside the handler and is served a 500.
- **The decision:** each status the framework raises on this app's routes has its group and one code, spelled
  in the table like any other (the census lists them); the handler asks ONE total def in `shared/errors.py` for
  the code of a status. A status outside the table is this server's fault: `internal_error`, its log line
  naming the status. It is the same def link 2 asks for a filed code's status: one total answer, two askers.
- **Probe:** `git grep -c "HTTPStatus(" -- promptpotter/main.py` 1 → 0 · a fact, red first: a 415 and a 406 are
  served as a `Refusal` under their own status.

### 4. An unstartable dataset is its own error, not a refused input [no key; a stop reason moves]
- **Wrong:** `domain/dataset_start.py::DatasetUnstartableError` (:34–35) subclasses `OperatorInputError`, though
  `StartBlock.BACKEND_UNREACHABLE`, `SOURCE_UNREACHABLE` and `MISSING_EXTRA` (:14–17) name no value anyone
  wrote; `REFUSED_BY` maps the operator's author to `StopReason.INPUT_REFUSED` (`domain/phases.py:773`), so a
  mid-run outage in `datasets/loaders.py::fetch_bank` (:283) stops `input_refused`.
- **The decision:** the error names its status's class by what blocked: a block the operator's definition
  caused stays a 422 of theirs; an unreachable backend or source and a missing extra are the install's or the
  network's, served under the codes the table already holds (`backend_unreachable`, `extra_missing`,
  `dataset_unstartable`) and stopped on the reason that fault already has (`StopReason.BACKEND_UNREACHABLE`,
  `phases.py:69, :630`). No new stop reason unless none fits: then say which and why.
- **Holders:** `dataset_start.py:14–40`; `datasets/startability.py:82, :102, :106, :118, :121, :124`;
  `datasets/loaders.py:283`; `phases.py:773`; `shared/extras.py:100` (`MissingExtraError`: one error for a
  missing extra, not two).
- **Probe:** the row's re-test as a fact, red first: a source outage at a resume stops on no `*_refused`
  reason · `git grep -c "DatasetUnstartableError(OperatorInputError)" -- promptpotter` 1 → 0.

### 5. An inner cell's fault carries the code of what refused it [no key; an L4 request may move, named]
- **Wrong:** `inner/spawn.py::_continue_inner_campaign` (:151–170) and `_open_seat` (:226, :242) raise
  `CellUnscoreableError(str(refused), spent={})` (3 lines) or prose of their own (:157, :161, :331): an
  operator refusal's sentence becomes the cell's fault text, which may reach the outer optimizer.
- **The decision:** `CellUnscoreableError` (`shared/errors.py:44–52`) carries what refused it as facts (the
  refusal's code and details, or a cell fault's own kind), and each reader words it: the operator's surfaces
  through `refusal_words`, the outer optimizer through the words its wire declares for a failed cell. No reader
  receives a sentence written for another.
- **Probe:** `git grep -c "CellUnscoreableError(str(" -- promptpotter/application/inner/spawn.py` 3 → 0 · the
  row's re-test: no raise in that file passes prose · `--against <base>`: each L4 leg's requests UNMOVED, or
  the leg and the field named.

## Owns
`promptpotter/shared/errors.py`, `domain/refusal.py`, `domain/command_events.py` (`KeptRefusal`,
`CommandAckRecord.refusal`), `domain/dataset_start.py`, `config/prompt_blocks.py` (`PackRefusalKind`,
`shelf_refusal`), `domain/bench.py` (`PassRefusal` :227–278), `domain/campaign.py` (`CampaignRefusalCode`,
`CampaignRefusedError` :268–279), `main.py` (the handlers :150–236, :408, :419), `presentation/api/deps.py:30–73`,
`application/host_surface.py:480–489`, `commands/dispatcher.py::_rejected`, every raise site link 1 names,
`application/inner/spawn.py` (`_continue_inner_campaign`, the raises in `_open_seat` and `run_inner_cycle`),
`datasets/startability.py` (the `DatasetUnstartableError` raises), `datasets/loaders.py:283`,
`maintenance/steps.py` (your one step and translator), `landing_key.json`, the generated specs and types, your
facts, `docs/operations/access-model.md` and `docs/developer/conventions.md` where they say how a refusal is
added, `application/CLAUDE.md`'s refusal recipe, § R17's seven rows and its nit.
**Shared files (edit only the named def):**
- `maintenance/steps.py::STEPS`, `landing_key.json`, generated specs: every landing-key chain appends; the
  lander chains. `tests/edges/test_landing_steps.py`: your step's facts.
- `domain/phases.py`: `:773` and `worded_refusal` (:368–369). `StopReading` is r13's read; the rest is R01's.
- `domain/records/box.py` (r13 owns `domain/records/**`; r04 reshaped its job lines): NO edit; `JobEnded.refusal`
  changes through `Refusal`'s own type.
- `inner/spawn.py`: r13 holds :335–344 and `_ran_where`; r29 adds one pure def; the rest is R02's.
- `jobs/quota.py`, `domain/money_admit.py`: the raises only (R16 owns the money rules).
- `application/optimizer_manifest.py:702`: one raise (R10's file; r23 holds `_select`, `_stamps`).
- `datasets/startability.py`: R20 edits `_offer`; R28 adds one clause to the reading.
- `shared/errors.py`: R28 adds ONE literal to `Served422` (`gold_outside_contract`) and r23's amended brief a
  typed refusal: each is a served code like any other, landed before you or after, and moves no key.
- Facts and scripts that hold what you remove, at `d1526bc71` (the first draft listed none; recount):
  `tests/rules/test_refusal.py:30` (builds a bare `PotterError` per code to read its status: it reads the
  table), `tests/edges/test_refusal.py:38, :59`, `test_exhibit.py:196`, `test_delegation.py:166`,
  `test_admission_holds.py`, `test_host_tasks.py`, `test_run_bill.py`, and `scripts/offline_world.py` (two
  lines; r29's file: the line only).
- `webapp/**`: only what `tsc` names after the regenerated types.
- `tests/**` (r29 owns fixtures, `tests/world.py`, `conftest.py`): facts in new files or the file named for
  the path they prove.
- `docs/specs/code-debt-cleanup.md`: § R17 and its nit line.
**Never touch:** `application/optimizers/**`, the toolkit, `variation/`; `domain/cycle_state.py`,
`scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`, `run_stop.py` (r13); `pipeline_resolve.py`,
`preflight.py`, `initialization/wiring.py` (r23); `scripts/offline_world.py`, `scripts/offline_run.py`,
`tests/world.py` (r29); `scripts/gatehouse/**`, `processes.py`, `complexity_ledger.py` BASELINE (r30);
`data_root.py::KINDS` rows' fates and patterns; the refusal WORDS (`domain/account_words.py`, a handler's
sentence): this root moves types and classes, not prose; the live box.

## Proof
- Per link: its probes, its facts red before and green after, `gate.py --changed`, `mypy` clean with
  `served()` gone. The surface ledger: no row raised (the status classes and retired groups are the fix's
  substance: name their lines if `package_lines` rises; `served()`, `KeptRefusal` and the validators are the
  deletions).
- **The gate gets no slower.** No new gate leg. Parity is ONE parametrized fact per door over the table's
  status groups, each case a refusal raised below the door on an app, an MCP session and a terminal the edge
  fixtures already hold (no server, no run, no sign-in per case): eleven groups by three doors under 3 s
  together. The step's facts ride `test_landing_steps.py`'s existing home builder. Whole chain under 5 s on
  `gate.py --py`, less `tests/rules/test_refusal.py`'s per-code loop, which the table's type replaces: paste
  `pytest --durations=15` for your files.
- At the tip: all seven root probes at 0; the full gate; `gate.py --against <base> --derived`: every behaviour
  key, `WORLD`, the estimator UNMOVED; each leg's decisions, requests and derived files UNMOVED or named with
  its link; `landing_key.json` old → new, a fixpoint.
- The step: link 2's three proofs, outputs pasted.
- Parity, as facts: one refusal of each status group, raised below the doors, is served with the same code,
  status and acts by REST, MCP and the terminal's `--json`; a kept refusal read again through the host tool
  re-raises with its code's status, a retired code included.
- A fact you add holds on Windows (`common.md`).

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `jobs/registry.py:329` wraps any exception as `PotterError(str(ended))` to file a refusal: an
  `internal_error` filed for a fault (R03's **A faulted job is never filed ended**, r04's: read what r04 left).
- `main.py::ErrorEnvelope` subclasses `Refusal` (:108) to add its log id: a served model extended at a door.
- `shared/errors.py::PotterError.__init__` sets `self.code = code or self.code` (:179): an instance attribute
  shadowing a class one; with link 1 a class's own code never passes through `__init__`.
- `domain/hierarchy.py:123, :131, :143` rebuild a `Refusal` from `dict(refusal)` to change one field: three
  copies by hand where `model_copy` or a maker would say it.
- `SendRefusedError` carries `category` in `details` and as an attribute (:196–199).
- `launch.py`'s and `startability.py`'s `except ConflictError`: after link 1, say what each was missing.

## Push / Report
**Push:** `arc/r17-served-code-outlives-its-row`; `wip/r17-served-code-outlives-its-row` after every link.
**Report** (`out/r17-served-code-outlives-its-row-report`, ≤400 words): first line, "R17 closed, nothing open"
or what stands and why, then the scratch probe's three results (a code added, a code retired and an unknown
filed code: the landing key byte-equal, both lines read); the base sha and which holders r04 had moved; per link the commit and +added/−deleted; each probe before → after;
the retired codes with their status and the commit each was last served at; the landing key old → new, the
step's line, its twice-walk verdict and the dry-run outputs; each `except` whose catch set changed; every
behaviour key UNMOVED; the L4 leg and stop-reason moves, or none; gate and `--against`. Appendices: Rows closed
(bold titles), Symptoms (fixed or rooted), holders added to Owns.
