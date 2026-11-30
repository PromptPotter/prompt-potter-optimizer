# Design: CONTROL (the recipe) and RECORDS (2026-11-30, read-only at `adfdae41d`)

**(m)** measured here with `git grep` / `git show` at `adfdae41d`. **[U]** unverified or an estimate. Paths are under
`promptpotter/`. **Verdict:** the recipe already exists at the door as four walked tables. The scatter is below
the door (a cycle is joined five times), beside it (the browser and the refusals are outside the tables) and on
the account (ten append doors where a cycle has one). The end state adds no mechanism: it completes the four tables.

## 1. Today

| Fact | Held by | Rows / size (m) | Written at | Read by | Writers |
|---|---|---|---|---|---|
| A command kind | `domain/command_kinds.py::CommandKind` (`Row`), `command_payloads.py::PAYLOAD_MODELS` | 45 kinds, 54 payload classes; 577 + 960 lines | import | 13 files (`git grep -l PAYLOAD_MODELS`): CLI, REST, MCP, generator, gate | 1 |
| A command filed and ended | `domain/command_events.py::CommandRecord`, `CommandAckRecord`, `CommandLanded` | 205 lines | `commands/dispatcher.py::_filed` :575, `_applied` :603/616/623 → `store/command_log.py::CommandLog.file/append/ack` :442–466 | `CommandBook` (`_State`, `_Inbox`, `_Book`, 476 lines), `command_reading.py`, `account_trail.py` | **1** (probe `CommandRecord\(` == 1) |
| A command's act | `commands/*.py` handlers → `dispatcher.py::Applier` | 2,040 lines; dispatcher 628 with 8 carriers (`CommandCall`, `Replaying`, `Applier`, `Dispatched`×3, `CommandOutcome`, `Opened`) | handlers call stores directly: 21 `stores.<x>.` sites in 7 handler files | the five doors | per handler |
| A read | `command_kinds.py::ReadKind` + `read_params.py::ReadParams` (`PARAMS_FOR_READ`) | 38 kinds, 42 classes, 1,042 lines | import | 7 files: `routers/reads.py`, `cli/commands/reads.py`, `host_surface.py`, `admin_bot.py`, `build_ts_types.py`, `offline_world.py` | 1 |
| A served subject (a cycle) | five builders: `served_dashboard.py::_serve` :790, `hierarchy_listing.py::cycle_entry` :260, `hierarchy_subtree.py::_Build._cycle` :577, `evidence/head_to_head.py::_read` :559, `views/readout.py::ReadoutProjection` :143 | read side 14,562 lines (`views/` 4,609, `evidence/` 3,123, 19 root files; the brief's 14,870 counts a wider list) | per GET | each door | **5 joins of one subject** |
| The served contract | `scripts/build_specs.py` → 3 files under `docs/specs/`; `scripts/build_ts_types.py` → `types.generated.ts` (6,929), `served-values.generated.ts`, `api/served_contract.py::SERVED_CONTRACT` | 137 + 872 lines of generator | gate `specs`, `ts-types` | webapp, `x-served-contract`, every frame | 2 generators |
| A refusal | `shared/errors.py` (31 classes) + `code="…"` literals | **121 codes at 160 sites in 61 files**; 0 in `types.generated.ts` | the raise | `webapp/lib/api/errors.ts`, CLI text | **no table** |
| The browser's door | `webapp/lib/api/reads.ts` (685, 49 hand exports), `commands.ts` (119), `lib/derivations/` (1,576, a sixth join) | | by hand | components | by hand |
| A cycle fact (Records) | `domain/records/*` (`RECORDS`, 43 classes in 17 modules), fold `domain/cycle_state.py::CycleState` (1,395) | | `infrastructure/ledger.py::CycleEventLog.append` :38, reached by `append_record` (50 sites / 17 files) and `CampaignStore.append` :285 (13 sites / 7 files), which calls it | `store/read_model.py::LedgerIndex` folds, `Projection`s | **1** |
| An account fact (Records) | `.workspace/events.jsonl` (3 direct `CycleEventLog.open_workspace(…).append`: `account.py:103`, `health.py:345`, `account_trail.py:156`), the command log, `ChargeBook.append` :183, `UserStore.record` :77, `RulerStore` :67, `VisitRecordStore` :41/47, `TenantDatasetStore` :105/137, `identity/grants.py:118`, `outbound.py:82` | 10 append doors, 9 appender classes, 2 fold engines (`LedgerIndex`; `command_log._Book` + `read_rows_past`) | each its own | each its own | **1 per file, 10 shapes of door** |
| Where a file is | `infrastructure/data_root.py::KINDS` (name, scope, glob, fate, shape; 861 lines) | no writer column | landing | landing, `data-root.generated.json` | `io.write_*`/`append_*` called in 23 files outside `store/`, 33 sites |
| The archive | `store/measurement_archive.py::MeasurementArchive.append` :267 | 636 lines | scoring | `archive_queries.py` | **1** |

Shapes that read wrong: `dispatcher.py::_filed_on` :462 and each `_on_*` :485–566 resolve one subject twice;
`routers/commands.py::ingest_upload` :80 is a typed route beside the derived loop; `Applier` carries five hooks
(`effect_fn`, `ack`, `rides`, `erases_filing`, the row's `replay`) because an act is a call, not events.

## 2. The end state

**Four tables, each walked, each with one generator. Nothing else is a place to edit.**

| Table (owner) | A row is | Derived from it, never written |
|---|---|---|
| `CommandKind` + its payload (`domain`) | kind, payload, capability, press, the subject family it files on | REST route, CLI verb, MCP tool, `BrowserKind` + the browser's typed sender, OpenAPI |
| `ReadKind` + its `ReadParams` (`application/read_params.py`) | route, framing, version stamp, text renderer, answer model | REST route, CLI read, MCP resource, the browser's `ReadAnswers` and fetcher |
| `RECORDS` + `CommandLogRow` + each account row type (`domain/records/`) | one event type, on one log family | AsyncAPI, the fold registry's coverage check (`LedgerIndex.check_every_arm_read`) |
| `REFUSALS` (`shared/errors.py`) **new** | code, HTTP status, `Said` words, the acts it offers | `RefusalCode` in `types.generated.ts`, the CLI's text, OpenAPI `responses` |

- **Events.** Control's own: `CommandRecord`, `CommandAckRecord`, `CommandLanded` (kept). Every other event is its piece's; Control owns only the rule that it is a row of a log family.
- **Folds.** `CommandBook` (status, end, a key's first act, a loop's controls), run by the one fold engine, `LedgerIndex`. A served subject is a fold of other pieces' logs **joined once**: `application/served_cycle.py::CycleJoin` (stage2_reads R2), `served_group.py`.
- **Commands.** `CommandDispatcher.open` stays the one door. A handler's end shape is `decide(fold, payload) -> tuple[Event, …]`, refusing by a `REFUSALS` row; the dispatcher appends; slow work is a worker reading the event. A retry answers from the fold of the first act's events, so `Replaying`, `replay_of`, `keeps_answer`, `Applier.rides` and the row's `replay` go.
- **Views.** One served model per subject in `domain`; `views/render/` is the one home of text; no view imports a store (3 files of `views/` + `evidence/` import `Stores` today (m)).
- **Records: one appender type.** `infrastructure/store/log.py::Log[R]` (path, row adapter, lock, tail, folds) is what `CycleEventLog` already is. **`CycleEventLog.append` stays the sole cycle writer, unchanged.** What changes is the account: its log is written through the same type (`.workspace/events.jsonl` and the command log become one `account.jsonl`, Fork 2); the three direct `open_workspace(…).append` writers go through `append_record(on_account=…)`; the other appenders become `Log` instances declared on their `KINDS` row; the second fold engine goes. `MeasurementArchive.append` stays the archive's one writer.
- **Where a fact is filed.** A `Kind` row gains its handle: a writer asks `KIND.at(root)` for a `Log` or a file handle and never builds a path. `io.write_*` is imported only under `infrastructure/store/`.
- **Owner per fact.** A kind → its row. Filing and end → the dispatcher. A command's subject → its payload's family (`_filed_on`, once). A served field → its subject's model. A refusal → its `REFUSALS` row. A file's place → its `Kind`. An event's place → its log family.
- **Imports.** Control's ladder entries: `domain/command_*`, `shared/errors.py`, `application/{commands/, read_params.py, served_*.py, hierarchy_*.py, cycle_reads.py, command_reading.py, views/, evidence/, host_surface.py, embedded_run.py}`, `presentation/`, the two generators. Records': `domain/records/`, `infrastructure/ledger.py`, `store/{log,read_model,command_log,measurement_archive,archive_queries}.py`, `data_root.py`. Control imports every piece's folds and no piece imports Control (rank A8, as today); `dispatcher.py` keeps importing no handler. Records imports `shared`, `domain`, `config` only.

### The recipe, today against the end state

**(a) A new served field** (history: 3.5 pieces; `3bb3f52f6` touched 27 files)

| Today (m) | End |
|---|---|
| 1 the wire model (`domain/dashboard_rows.py` or `domain/hierarchy.py`) | 1 the field on the subject's served model, described |
| 2 the builder, in each of the five joins that serves it (`served_dashboard.py::_serve`, `hierarchy_listing.py::cycle_entry`, `hierarchy_subtree.py::_Build._cycle`, `evidence/head_to_head.py::_read`, `views/readout.py::ReadoutProjection`) | 2 one clause in `served_cycle.py::CycleJoin` (or the fold it reads) |
| 3 its text: `views/render/*.py` and the CLI's read handler | 3 one line in `views/render/` if a person reads it as text |
| 4 `build_specs.py` and `build_ts_types.py` → 5 generated files | 4 `python scripts/build_specs.py` (it runs both; one command) |
| 5 `webapp/lib/derivations/*.ts` if the browser recomputes it, then the component | 5 the component reads the generated field |

**(b) A new command** (history: `commands` 100% of commits span pieces)

| Today (m) | End |
|---|---|
| 1 `command_kinds.py::CommandKind` row | 1 the row |
| 2 `command_payloads.py` payload class (`kind=`) | 2 the payload class |
| 3 `application/commands/<module>.py` handler returning an `Applier` | 3 `decide` in its piece's handler module: events out, or a `REFUSALS` row |
| 4 if it answers: `command_effects.py` + the `CommandEffect` union in `command_events.py`; if a retry cannot read its end: a `replay` def named on the row | — (the answer is a fold of its events) |
| 5 if a loop takes it: `store/command_log.py::_Inbox.feed/_arm/_take` and `Controls` | 4 a fold clause in the subject's fold, only if state is new |
| 6 a new refusal: a literal `code=` at the raise, then `webapp/lib/api/errors.ts` by hand | (step 3) |
| 7 the browser: a sender in `webapp/lib/api/commands.ts::commands`; a written CLI verb in `cli/main.py::VERBS` if not derivable | — (generated; a CLI verb is written only when `terminal_only`) |
| 8 two generators | 5 `python scripts/build_specs.py` |

**(c) A new fact filed on a log** (history: 3 pieces)

| Today (m) | End |
|---|---|
| Cycle: 1 a `CycleRecord` module in `domain/records/` · 2 `append_record(…)` at the site · 3 a clause in `CycleState` · 4 a `_handle_*` in each projection that prints it (10 in `views/readout.py`) | The same four, on every log: 1 the row type · 2 `append_record` / `Log.append` through the `Kind`'s handle · 3 the fold clause · 4 the view field (recipe a) |
| Account: pick one of 10 doors, or add an 11th: a store class, its `append`, its path in `config/paths.py`, a `Kind` row, a field on `Stores`, its own reader/fold | (the same four; no store class, no path, no `Stores` field) |

## 3. Boundaries (data that crosses)

| With | Crosses | Type |
|---|---|---|
| Host | the opened root and the landing's catalogue of files; Host's refusals are rows | `Root`, `data_root.Kind`; `REFUSALS` rows |
| Accounts | who asks and what they may file, verified at the edge; Control resolves no identity | `IdentityContext` in, capability named by the `CommandKind` row; an opened account's `Log` handles |
| Money | Control prices nothing: a paid command's `decide` emits Money's events, a served meter is Money's fold | `Hold` / `Bill` / `Refund` lines, `Money`, `CeilingMeter` |
| Pipelines | the resolved config a served node shows; a run knob is a pipeline field served generically | `pipeline_resolve.py::Resolution`, `PipelineParams` |
| Runs | a launch is one command and one event that a worker reads (replaces `Admitted`/`Launched` in the dispatcher's imports); a loop's inbox is `CommandBook.controls` | the launch event [U: named by the Runs design], `Controls`, `CycleState`, `Round` |
| Records | Control appends only through `CommandLog` and reads only folds at a `Moment` | `CommandLogRow`, `LedgerFold`, `Moment` |

## 4. Deletions

| What goes | Lines today (m) | After [U] |
|---|---|---|
| `dispatcher.py::Replaying`, `_no_body`, `Applier.rides`/`erases_filing` handling, `keeps_answer`, `kept_answer`, `_kept`, `replay_of`, `_on_campaign`, `_on_live_cycle`, `_on_cycle`, `_on_draft` (subject read once in `_filed_on`) | 628 | ≈330 |
| `command_log.py::_Versions`, `_State`, `_Book`, `_encoded` (onto `LedgerIndex` folds); `ledger.py::CycleEventLog.workspace_path/open_workspace` | 476 + 12 | ≈300 |
| Nine appender bodies and their path constants (`ChargeBook.append`, `UserStore.record`, `RulerStore`'s, `VisitRecordStore`'s two, `TenantDatasetStore`'s two, `grants.py:118`, `outbound.py:82`) | ≈120 | ≈30 as rows; `log.py` +≈90 |
| The four extra cycle joins and their carriers (stage2_reads D2, D4, D6, D7, D9, D10) | read side 14,562 | ≈ −1,400 |
| `routers/commands.py::ingest_upload` and the `_TYPED` exception (an upload's form declared on its payload) | 35 | 0 |
| 160 literal `code=` sites → raises by row; `errors.ts` hand list | 160 sites | `REFUSALS` +≈150 |
| `webapp/lib/api/reads.ts` hand descriptors; `lib/derivations/` engine facts | 685; 1,576 | ≈350; ≈600 |

**Net [U]: Python ≈ −1,900 (range −1,200 to −2,600); TypeScript ≈ −1,300.**

## 5. Data

- **Survivors, untouched:** `user`, `consent trail`, `api keys`, `api tokens`, `bulletins`, `job`, `queued launch`, install config. None is reshaped, so no migration. The consent trail keeps its own file: a survivor is not merged into a `Fate.RUN` log.
- **Wiped (run data, reshaped):** the command log and the workspace ledger, if Fork 2 merges them; both are `Fate.RUN` in `KINDS` (m). Count first: `ls .promptpotter/projects/*/campaigns`. The workspace ledger's tombstones are how a deleted campaign's spend is still counted [U: whether the wipe must take the charges with it is Money's].
- **Unaffected:** every cycle ledger, `measurements/`, charges, ruler, drafts, groups, the caches. `Log[R]` and `REFUSALS` change no byte on disk.
- **Contract:** `SERVED_CONTRACT` moves at K1 (the refusal union) and K5; the landing key of `data-root.generated.json` at K4.

## 6. The falsifier

- **`tests/`, facts that hold as written:** `test_identity.py::test_a_store_door_append_under_a_muted_scope_lands_nothing`, `::test_a_store_door_append_on_the_scopes_own_cycle_lands_through_its_handle`, `::test_an_embedded_launch_is_filed_as_its_command`, `::test_a_pause_filed_while_a_launch_claims_or_folds_its_cycle_is_that_launchs_to_take`; `test_archive.py::test_an_append_whose_cycle_is_deleted_before_its_cut_answers_not_found`, `::test_a_draft_ledger_append_past_its_discard_answers_not_found_and_makes_no_draft_dir`; every `every_door` / `at_every_door` test. New facts, one each: every code a door answers is a `REFUSALS` row; no write outside a `Kind`'s handle; a retry answers its first act with no `replay` row.
- **Offline run:** every leg `UNMOVED` and `derived UNMOVED` at every link (`python scripts/gate.py --against base --derived`); `scripts/offline_run.py --digests` equal (`estimator`, each `treatment:<optimizer>`); `assets/behaviour_keys.json` unwritten. K3 must leave each leg's `served.json` equal: it changes who joins, not what is served.

## 7. The links

| # | Link | Defs that go | Owns | Done when (`git grep -cE`, → 0) | Diff. | Easier after |
|---|---|---|---|---|---|---|
| K1 | A refusal is a row | 160 literal `code=` sites | `shared/errors.py`, the raising files (mechanical), `build_ts_types.py`, `webapp/lib/api/errors.ts` | `code ?= ?"[a-z_]+"` over `promptpotter/` minus `shared/errors.py` | 2 | nothing; first, it touches 61 files |
| K2 | One appender type | nine appender bodies, `CycleEventLog.open_workspace` | `store/log.py`, `ledger.py`, the nine store files, `data_root.py` (handle on `Kind`) | `append_jsonl\(\|append_line\(` outside `store/{io,log}.py` | 2 | Host's "data root and survivors" link (it edits `data_root.py`) |
| K3 | A cycle is joined once (R2) | the four extra joins | `served_cycle.py`, `served_dashboard.py`, `hierarchy_*.py`, `evidence/{read,head_to_head}.py`, `cycle_reads.py`, `origin_listing.py` | `def (_serve\|cycle_entry\|_cycle_facts)\b` over `application/` | 4 | Money's "one book" link (spend lines are joined at 17 sites) |
| K4 | One fold engine; the account log | `_Versions`, `_State`, `_Book` | `command_log.py`, `read_model.py`, `account_trail.py`, `account.py`, `health.py` | `class _(Book\|State\|Versions)\b\|open_workspace\(` | 3 | K2; Accounts' "account opened once" link |
| K5 | The browser is a generated door | hand descriptors, `ingest_upload` route, engine facts in `derivations/` | `build_ts_types.py`, `routers/commands.py`, `webapp/lib/api/`, `webapp/lib/derivations/` | `^export (const\|function)` in `reads.ts` minus the generic fetcher [U] | 3 | K3 (shapes settle first) |
| K6 | A file's place is its `Kind`'s | 33 `io.write_*` sites in 23 files outside `store/` | `data_root.py`, each of the 23 (other pieces' files: one commit per piece) | `\b(write_json\|write_text\|write_bytes\|write_yaml)\(` outside `infrastructure/store/` | 3 | Host's survivors link; Runs' "no `JobSpec` carrier" link (5 sites are `jobs/registry.py`) |
| K7 | A handler decides, the dispatcher appends | `Replaying`, `replay_of`, `keeps_answer`, `_kept`, `Applier.rides`, the four `_on_*` | `commands/*.py`, `domain/command_{kinds,effects,events}.py` | `Replaying\|replay_of\|\.rides\b\|def _on_(campaign\|cycle\|live_cycle\|draft)` | 5 | Runs' launch link (the nine launch carriers) and Money's holds link; last |

Chain: K1 ‖ K2 → K4; K3 → K5; K6 beside; K7 last. K1, K2, K3 touch disjoint files and run together.

## 8. Forks for the operator

1. **The refusal table: one in `shared/errors.py` (121 rows) or one beside each piece's events?** *Recommend:* one. A refusal is served words, so it is Control's; five tables is five recipes.
2. **Merge the command log and the workspace ledger into one `account.jsonl`?** It is the spine's "one log per subject"; it wipes both (run data) and puts the command rows and 3 account records in one row union. *Recommend:* yes, at K4, after K2 made them one type, so the merge is a `Kind` row edit and a wipe.
3. **Does the charge book join that log?** *Recommend:* Money's call; Control asks only that it is a `Log`.
4. **K7's depth: every handler pure, or only the kinds whose act is slow (the launches, the paid passes)?** *Recommend:* the slow kinds, with Runs and Money. The quick edits already file-then-act in one scope and gain only churn [U: not counted per kind].
5. **`evidence/` (3,123 lines) is a read, so Control's; its statistics are grading's.** *Recommend:* the read stays Control's and imports grading; no file moves (SECTION0 Fork 1 keeps the layers).
