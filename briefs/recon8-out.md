# Recon 8: batch 8 discovery (tree `2e7c212c8`; every count is my own `git grep 2e7c212c8`; `[U]` = not verified)

## A. b8-home (N6)
**The eleven names:** `user_data_root`, `default_projects_root`, `block_packs_root`, `free_tier_path`, `optimizer_manifest_path`, `checkin_manifest_path`, `env_file_path` (seven read the home), and `install_datasets_root`, `research_datasets_root`, `optimizers_root`, `checkin_assets_root` (four read `PACKAGE_ROOT` or the checkout, never the home). Counts reproduce: 64 lines / 34 package files, 21 / 4 scripts, 69 / 7 tests.

**Classes.** D = door (a process entry, or a helper only its door calls, which takes the door's root). R = in reach (a `Stores`, `Session`, `Dispatched` or `IdentityBundle.data_root` in scope). I = install reader with no carrier. C = code constant (one of the four package names: no home read, outside N6).

| | D | R | I | C | other | sum |
|---|---|---|---|---|---|---|
| package | 20 | 13 | 20 | 10 | 1 (comment, `settings.py:184`) | 64 |
| scripts | 5 | 9 | 2 | 5 | | 21 |
| tests | 0 | 58 | 0 | 11 | | 69 |
| all | 25 | 80 | 22 | 26 | 1 | 154 |

**Package, by file** (`application/` unless prefixed):
- D: `account.py:469` (`local_stores`, 15 callers, all CLI, MCP, embedded) · `cycle_addressing.py:115` · `first_run.py:12` · `maintenance/landing.py:670,673` (`land_at_entry`) · `notices.py:31,64,90,100` · `config/settings.py:105` (import time) · `main.py:83,95,107` · `presentation/admin_bot.py:77` · `presentation/api/deps.py:65` · `presentation/cli/commands/reads.py:122` · `…/writes.py:97,144` · `presentation/cli/first_run.py:15,35`.
- R: `browser_sign_in.py:78,110,133` (the bundle; `:133` `[U]`) · `commands/operator_acts.py:74,78,91` (`dispatched.dispatcher.stores`) · `initialization/wiring.py:199` (the `stores=None` default goes) · `maintenance/landing.py:503` · `maintenance/landing_key.py:40` · `runner/entry.py:405` (`session.store`) · `config/prompt_blocks.py:109,128,204` (`PackShelf` is built by `Stores.block_packs`; it gains an `install` path).
- I: `account.py:457` · `free_tier.py:29` · `health.py:300` · `optimizer_manifest.py:795,809,1168,1179` (the manifest shadows) · `infrastructure/identity/grants.py:70` · `infrastructure/llm/capabilities.py:81` · `…/model_catalogue.py:64` · `…/pricing.py:134,375,398` · `infrastructure/outbound.py:82,87` · `infrastructure/store/visit_records.py:71` · `infrastructure/store/io.py:179,482,507` · `infrastructure/store/read_model.py:707`.
- C: `datasets/authored.py:97,300` · `datasets/startability.py:204` · `optimizer_contract.py:1101` · `optimizer_manifest.py:1163` · `infrastructure/store/dataset_access.py:95,190,249` · `infrastructure/store/stores.py:132,134`.

**Scripts.** D: `gate.py:1811`, `smoke_wheel.py:80,83,84,110`. R: `offline_run.py:470,617,823,960,1129,1214,1252,1330,1379` (seven are one `build_stores(default_identity(), projects_root=default_projects_root())`). I: `offline_run.py:462,474`. C: `build_optimizer_schemas.py:52`, `offline_run.py:400,948`, `smoke_wheel.py:67,78`.

**Tests.** C: `factories.py:554,596,602`, `test_identity.py:449,1528`, `test_scoring.py:1717,1718,1720`, `test_security.py:5501`, `world.py:170,176`. Every other line (58) is R: a fixture's `Stores` (`world.stores`, `built_stores`, `workspace()`) is in scope. 19 of them are `jobs_dir(default_projects_root())`, which `Stores.jobs_dir` already answers.

**Carrier for the install class: one install value, `store/root.py::Root`** (the home in long form, with the derived paths and `shadow(relative, shipped)` as its members). It is a field of `Stores` (`stores.root`; today the home is only implied as `shared_root.parent`, `stores.py:108`) and the one parameter of each install reader. `[U]`: the callers of the 22 I lines are counted, not read (`notify_operator` 10 calls / 5 files, `default_identity_paths` 8 / 4, `checkin_manifest` 7 / 4, `_located` 6 / 2, `free_tier` 6 / 1, `host_user_id` 5 / 5); the manifest shadows sit under `select_optimizer`, which many callers reach with no `Stores`, so link 2 opens with that grep.

**Three findings that move the plan.**
- `io.py:179` is under every write: `_from_root` has four callers (`stamp`, `_durable`, `refuse_off_workspace`, `_created`), all handed a bare path. No parameter reaches them short of the handle link, so `io.py`'s three lines and `read_model.py:707` ride link 3.
- The four "re-point" lines are not home lines. `offline_run.py:3169`, `world.py:446`, `world.py:451` are `send_pacing.cache_clear()`, an `lru_cache` whose limiter is built from `settings.RATE_LIMITS` (`llm/registry.py:79–93`); `offline_run.py:3168` re-reads `BOX_KEY_FILE` from the leg's env (`:2439`). N6 deletes none of them. Drop them from b8-home's done-when and file the row: "settings is a process global: the pacing cache and the box key are re-read by hand".
- A relocated dataset tier is half-read: `Stores.install_datasets_root` is relocatable (`world.py:176` asserts it differs from the wheel's), yet `authored.py:97,300` and `dataset_access.py:190` read `defaults.yaml` at `paths.install_datasets_root()`. File the row; it is outside N6.

**Landing key.** `derived_landing_key()` hashes `KINDS × row_schema`: it is **per code revision**. Only its cache file is per home (`<home>/.cache/landing-keys/<code digest>`, `landing_key.py:40`), and `_derived` is `@cache`d per process. So each fresh process on a fresh home derives it again, and `_code_digest` reads every package `.py` per process. `[U]` which of the two costs the 0.5–1 s. **Derive it once at `land_at_entry`** (`landing.py:665`), which hands it to its two readers (`landing.py:614`, `:662`) and files it under the door's `Root`. A world or leg home copied from a landed one (`world.py:198`, `:421`) inherits the file.

**Link order.**
1. `Root` and `Root.from_env()` (the one env read); `Stores.root`; `build_stores(identity, root=…)`; `land_at_entry() -> Root`. The 25 D and 80 R lines re-point. `_long_root`'s cache goes.
2. The 18 I lines outside `io.py` and `read_model.py` take `root`; the landing key takes it too.
3. Only on the Windows held-handle answer: the placer and the fold snapshot read the `Stores`-owned handle (4 lines), with `read_tail`, `_holding`, `_poll_lock`.

**Done when.**
- `git grep -nE "\b(user_data_root|default_projects_root|block_packs_root|free_tier_path|optimizer_manifest_path|checkin_manifest_path|env_file_path)\(" -- promptpotter scripts tests ':!promptpotter/config/paths.py'` is **2**, both in `settings.py`: `:105` (the import door, which keeps `env_file_path()`) and the comment at `:184`. It is 6 after link 2 (`io.py` 3, `read_model.py` 1).
- **The door count in the package is 2:** `git grep -n "Root.from_env(" -- promptpotter` finds `landing.py` (inside `land_at_entry`, which serves `main.py:75`, `cli/main.py:1092`, `runner/entry.py:479`, `queued_launch.py:64`, `admin_bot.py:246`, and `gate.py:1810`) and `embedded_run.py` (`[U]` whether an embedded host lands).
- `[U]` the count in scripts and tests. Each place that sets a home today becomes one door: 12 `setenv`/`environ` lines in tests (`conftest.py:11,62`, `world.py:139,426` and 8 in facts), `gate.py:2820`, `offline_world.py:1216`, `offline_run.py:2337`, `smoke_wheel.py:55`. The tests' builder is `factories.py::workspace` (`:442–446`), so the 58 R lines hold only if it takes the fact's root from one fixture; the brief's first link counts them.
- The four C names keep their 26 lines.

## B. b8-holds (N10 rest)
**Two books, two ends.** A cycle's ledger holds the job's claim and the stop (`CycleHolds`, `cycle_state.py:962`). The account's charge book holds the job's hold; its one Release is `release_run` (`holds.py:467`), called at `opening.py:78` and by the reaper (`holds.py:477`).

**Charges that reach `stores.charges` after the stop record** (`entry.py:116`, inside `close_cycle` at `:190`):
- `entry.py:353` → `spend_book.py:588`: the set-aside's Release, on every run that holds a book.
- **A rebase.** `entry.py:218` and `:344` (with `rebasing`) record `REBASED` on the parent; `entry.py:219` and `:360` then run the fork under the same job, landed on the child before the stop (`fork.py:240`). Every hold and bill of the fork follows the parent's stop under the same hold id.
- None from `drain_cycle` (`open_cycle.py:206–215`) or the bench (`entry.py:321`, before the close). `[U]` a judge and an L4 grade: no call site of either was found between `entry.py:190` and `opening.py:78`, and neither was grepped by name.
- `[U]` a send still out at a cancel: it would settle through `spend_book.py:762–790` when its task ends.

**Is a late bill safe after a Release? A bill yes, a send no.**
- `MoneyFold._bill` adds to the account's spend unconditionally (`money_fold.py:286`) and draws on every kept hold above (`:291`, `:301–304`); a released hold stays kept while an open call names it (`:266–273`). `held_back` is right as written.
- A new send is not safe: `SpendBook` indexes `money.holds[self.hold_id]` (`spend_book.py:356`, `:364`, `:280`, `:488`), and a released hold with no open child has left `_holds`. A Release at a `REBASED` stop makes the fork's first send a `KeyError`.

**The stop's writer.** `declare_stop` (`campaign_store.py:193`) has three callers: `entry.py:116` (the run), `opening.py:144` (`_stamp`, already after `:78`), `campaign_store.py:224` (`declare_ended`, reached from `reaper.py:67` and `opening.py:280`, only where no producer holds). `CampaignStore` is built with no charge book (`stores.py:144`), so it cannot release. The job id is reachable at the run's door: the claim's `hold_id` (`entry.py:98`), with `session.store.charges`.

**Decision: no to "a cycle's stop releases"; yes to "a line's end releases".** A job outlives each rebased cycle, so the Release is keyed on the line, not the stop.
1. `entry.py::close_cycle`, in `if not rebasing:` (`:182–186`), before `declare_run_stop`: `release_run(session.store, <the claim's hold_id>)`. Release first, so a reader that sees the stop finds the hold closed. Where the cycle holds no claim (`entry.py:98` reads `None` before admission's lands), nothing is released there and `Opening.__exit__` does it.
   - The set-aside's Release stays at `entry.py:351–353`, after the stop: the stop's count reads the set-aside from `money.open` (`spend_book.py:326`), and the open set-aside keeps the released job hold in the fold (`money_fold.py:272`).
   - `[U]` `spend_counts` at `entry.py:99` builds a book on the released hold; the link's first test pins the stop's `StopSpend` unchanged.
2. `holds.py:134` and `:166`: the `.stopped` reads become one helper reading the hold's openness in the charge book (`money_on(stores.charges.path).open`). `CycleHolds.stopped` and its fold lines go (`cycle_state.py:965–966`, `:971`, `:985`, `:995`). `[U]`, and it can flip this step: every admitted job `_live_on` lists must hold an open hold there. `hold_job` has two callers (`holds.py:383`, `:776`); `slotless_opening` (`opening.py:173`) shows only `hold_on`.
3. `Opening.__exit__`'s `release_run` (`opening.py:76–78`) **stays**: it is the release of every job with no line end. Those are a scoring pass and a paid call (no pass writes a stop: `RunPhaseRecord.stop(` has three writers), a launch raised before `running_on`, a raise outside the runner's try, and an inner seat. Its guard reads the registry's `released`, not the book, so a run would file two Releases. `release_run` therefore appends only where the hold is open, as `release_aside` does (`spend_book.py:587`): one Release per job.

## C. b8-bench (N8)
- **`BenchStatus` stays.** It is `BenchScore.status` (`bench.py:506`), built by `bench_status` (`bench.py:351`) in `line.py:378`. Readers: `BenchGradeAction.tsx:12–39` (`offered`, `can_run`, `refusal`), `ChannelDetail.tsx:83` (`reads_before`), `channel-parts.tsx:91` (`state`), `measuring.py:92–95` (`refusal`, `held_by`), `hierarchy_listing.py:174–175` (`scored`, `expected`), three renderers (`state`). No field is served elsewhere: its `stop`, `scored`, `expected` and `reads_before` come from `PassOutcome` (`bench.py:208`), which is not served, and `state` is the passes' state where `vs_origin.state` is the pair's.
- Three of its fields have no reader by a `status\.` grep: `trigger`, `stop`, and `subject` (one test, `test_scoring.py:2139`). They go `[U]`.
- **`BenchScope` stays this batch, and its row is restated.** `BenchScore.scopes` has one writer (`line.py:412`) and no reader in the package, the webapp, `webapp/e2e` or the tests (`factories.py:1340` passes `[]`). But on a bench spanning two datasets the levels above it are served null (`line.py:168–173`), so `scopes` is the only place those levels are reported. Excising it makes a state the system enters unreportable; a rename only relabels. The one edit: `BenchScope.dataset` becomes a required `str`, the benchmark name `RulerScope.dataset` carries (`ruler.py:27`), so `None` goes. File the row: "a multi-dataset bench's levels are served and rendered nowhere". `[U]` whether any shipped bench spans two datasets.
- The row's "Held: l4-runs owns `bench/line.py`" is **stale**: `BACKBONE.md:408` says the hold lapses when N8 owns the file, and no remote branch names l4-runs.
- **`UnreadPair` stays as a type.** It is an arm of the served union (`paired_reading.py:728`, `types.ts:37`). The standpoint's done-when ("`UnreadPair` empty") contradicts its own row, whose re-test is `git grep -c "spec=ROUND_LIFT_SPEC" -- promptpotter` at 0 (2 now: `line.py:400`, `paired_reading.py:714`). Old code that goes: the hand build at `line.py:394–402`, and the two `spec=` stamps. Plan: `_Paired.spec` defaults to `ROUND_LIFT_SPEC` (`paired_reading.py:621`), and `UnreadPair.of` takes the optional `cell_set`, `scope` and `instrument_id`, so `line.py` calls it.
- That meets the re-test and not the row's root. `UnreadPair.of` stays as the memberless builder beside `read_pair`'s `absent` (`paired.py:189`), because `domain/origin_panel.py:231` calls it and cannot import `scoring/paired.py`. Restate the row as "two builders: one memberless, one membered".
- **Done when:** `git grep -c "spec=ROUND_LIFT_SPEC" -- promptpotter` is 0, `git grep -n "UnreadPair(" -- promptpotter` finds `paired.py:190` and `paired_reading.py` only, and `BenchScope.dataset` is a `str`. b8-bench is then small enough to ride another chain.

## D. b8-doors (E6)
Existing doors: `World.campaign` (run to an end, or to a step pause), `.minted`, `.resume`, `.fork`, `.opened`, `.head_to_head`; `FakeBackend.before_answer` (`offline_world.py:775`), awaited inside the run's own task before each cell.

**`state=Running()` (9): each seats "a producer declared RUNNING and holds the cycle" on a minted cycle, with no run.**

| line | the fact | door |
|---|---|---|
| `factories.py:756` (`walking_cycle`) | a loop command lands on a walking cycle | missing: `walking` |
| `test_security.py:2527` (`_running`, 3 callers) | a held, running cycle refuses deletes and attaches | missing: `walking` |
| `test_security.py:4086` | an inner leaf's run refuses a pause sent into it | missing: `walking`, on the inner world |
| `test_security.py:4152` | a loop command is taken by its loop or voided at its end | missing: `walking` |
| `test_security.py:4590` | a running job's cancel resolves once it runs | missing: `walking` |
| `test_security.py:4850` | the loop takes an answered hold and ends | missing: `walking(until=GATE)` |
| `test_scoring.py:3231` | a second RUNNING is a new launch, so the old press is void | `campaign(step_rounds=1)` then `resume` `[U]` |
| `test_security.py:3012` | the reaper ends a cycle that says RUNNING with no producer | missing: `vanished` |
| `test_spend.py:1416` | a launch sweeps no standing ceiling | `campaign(step_rounds=1)` then `resume` `[U]` |

**`execute_round(` (7): each drives a round by hand on `opened_round`'s cycle (`factories.py:626`).**

| line | the fact | door |
|---|---|---|
| `test_scoring.py:4493` | round 1 ran inside its budget | `campaign(rounds=2, step_rounds=1)` |
| `test_scoring.py:4502`, `:4616` | a budget cuts a round after N paid cells | missing: `campaign(budget=…)` (`world.py:230` fixes `Budget()`) |
| `test_scoring.py:4676` | round 1 closed, then a bench pass banked | `campaign(rounds=1)` |
| `test_scoring.py:5161` | arms answered at the operator hold fill the seat | missing: `walking(until=GATE)` |
| `test_scoring.py:5249`, `:5251` | a refused round file is one warning, round 2 files its own | `campaign(step_rounds=1)` then `resume`, the write fault set between |

**Decision: b8-doors adds three doors to `tests/world.py`.**
- `World.walking(until=RunPhase.RUNNING)`: an async context manager. It launches `campaign` as a task through `run_campaign` and yields the hop once the run's own ledger reads *until*. For RUNNING it parks the run at `before_answer` (`offline_world.py:821`); for GATE the run parks itself at its operator hold. Leaving the block lets the run end. It serves 7 lines.
- `World.campaign(budget=…)`: the launch's budget, handed to `run_campaign`. It serves 2 lines.
- `World.vanished()`: a run in a child process (`offline_world.py::run_child`, `:1243`) killed mid-walk, so its cycle says RUNNING and no producer holds it. It serves 1 line. `[U]` whether `run_child` can be killed at a named cell.
- `[U]`: `:4502` and `:4616` zero the share from inside the answer hook; whether a declared budget cuts at the same cell is the chain's first check. The three `[U]` rows were mapped from the fact's comment, not from a run.

## E. E1 design
- **`job_status` names nothing:** 0 hits at the tree. Of the three, none is the value.
- **The one served value is `RunAdmission`** (`domain/hierarchy.py:99`, served as `dash.admission`): `offers`, `refusal`, `payload`, `stop_acts`, `refused_with`. `useRunControl.ts:37–38` already reads it.
- **`ProducerReading` stays** (`phases.py:222`, 15 lines in 3 files): it is "what the run is doing", the `producer` field beside the admission, and its words are `PRODUCER_STATE_INFO`.
- **`NextAct` stays** (`command_kinds.py:490`, 92 lines in 25 files): it is the element of `stop_acts` and of a `Refusal`'s acts, not a state.
- **What E1 adds:** two served strings on `RunAdmission`. `label`, from a word row per `RunAction` ("Pause run", "Resume run", "Start run"), and `pausing_note`, the sentence over `pause_waits_on` (`served_dashboard.py:870`).
- **What it replaces:** `useRunControl.ts:78–80` (`pausingNote`) and `:82` (the `label` ternary). `running: action === "pause"` at `:74` stays a read of `offers`.
- **This contradicts `standpoint5.md:24`,** which lists `ProducerReading` and `NextAct` as E1's old code. Both have live readers and neither goes; E1's deletable code is the browser's two lines and, `[U]`, its other two defs (`NoApiKeyError`, `outside_free_tier_refusal`), which were not read. `stage2_edges.md` uses "E1" for another move (the model catalogue), so the standpoint's E1 has no design text behind it.
