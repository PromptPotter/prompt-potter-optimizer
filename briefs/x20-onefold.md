# x20-onefold: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § ONEFOLD below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a decision
already made: build it, never reopen it.

**Why this wave.** The reshape has two aims: (1) separation and seams, (2) less code through the unifications the
seams expose. Waves 1-4 delivered (1) and left every second holder of a moved fact standing: a chain was done when its
red fact went green, so it added a clause, a field and a test, and the older holder stayed because it was "not in
Owns". The package grew while the duplication counts stayed flat. This wave's chains are deletions. **A chain is done
when the old holders its section names are gone, by the grep it names, never when a new fact is green.**

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; every money check (`preflight.py::check_cap_funds_round`, `refuse_arm_below_round`);
  the launch verbs (`new`, `resume`, `head-to-head`) and their `embedded_run.py` arguments; the stop line's wording;
  the head-to-head spend lines a renderer rebuilds. If your unification needs an edit there, build the rest, and report
  the edit with its grep and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there unless a **Decided (exception)** line in your section names it.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns, unless the
  file is another chain's (table below): then report it, and the landing does it.
- **The landing owns these files, so do not edit them:** `scripts/complexity_ledger.py` (BASELINE),
  `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
  `assets/optimizers/potter/resolved_schemas.json`, `docs/specs/openapi.generated.json`, `docs/specs/roadmap.md`,
  `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`. Name each debt row you close or file, and each citation your
  commit makes stale, in the report instead. This overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** A deletion is proven by the offline run (`scripts/offline_run.py --against` BASE's
  home), never by a new test. Add a fact only where the unification makes a rule pure (a table over it, `tests/CLAUDE.md`
  § Three tiers), under a heading of your own numbered after the file's last `# N.` section, with no chain id in it. A
  leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is ONEWORLD's; any other chain that needs one names
  it in the report instead.
- **Six other chains build beside you** (ONEFOLD, LINEWALK, KNOBROW, ONETEXT, FLAGFIELD, PAIRROWS, ONEWORLD, minus
  you). Their files are disjoint except these, where each touches only its own defs:

| File | Who edits what |
|---|---|
| `application/views/render/ansi.py`, `render/phase.py` | ONETEXT `render_bench_scored`, `_render_verify_graded`, `fmt_elapsed`, `_minutes` · ONEFOLD (link 2) the rest |
| `domain/narration.py` | ONEFOLD · ONETEXT the inline duration only (one line) |
| `domain/run_standing.py` | LINEWALK · ONETEXT `_per_unit_time` only |
| `application/hierarchy_listing.py` | LINEWALK · ONETEXT none (`_bench_row` takes ONETEXT's text at the landing) |
| `application/bench/line.py` | PAIRROWS `_bench_member`, `pair_on_bench`, `bench_line` · ONEWORLD `BenchLine.dataset` (and its one write in `bench_line`), `read_bench`, `bench_selection`, `reserve_selection_pass`, its new defs |
| `application/optimizer_contract.py` | KNOBROW `MemberCoupling` · PAIRROWS `Selector.parent_read`, the `DrawSize.pool` comment |
| `domain/cycle_state.py` | ONEFOLD (LINEWALK reads `CYCLE_FACTS`, edits nothing) |
| `application/preflight.py` | KNOBROW the one `CouplingActive(` site only |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_*.py`, `tests/factories.py` | each chain appends under a heading of its own · ONEWORLD alone edits existing facts and helpers |

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Names:** a merged concept keeps the better of its names; grep the new name for collisions first.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- **Each old holder your section names is gone: its grep reaches the number the section states, at your tip.** A
  holder you keep is named with why (it varies, it is a view, it is fenced) and the grep that still finds it.
- **`package_lines` against BASE (+/-) per link, beside the section's estimate.** A chain that lands with a
  non-negative package delta names which holder still stands and why. Justify every added line.
- Equals-main against BASE: decisions and requests per leg UNMOVED, or each move named with its cause; digests and
  behaviour keys old -> new; derived `dashboard.json` / `export.json` moves named where a served shape moved.
- Where a link moves behaviour on purpose (a fix the unification exposes), its fact is red at BASE (show it) and green
  at your tip.
- `scripts/gate.py --changed` and your test files are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.

"All checks green" alone is not done.

Push `arc/x20-onefold` and the report as `out/x20-onefold-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § ONEFOLD. One holder per cycle fact, and the terminal prints the fold's rows (two links)
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Link 1 (one holder):** the dashboard fold keeps no fact the cycle fold keeps; a warning is served as its
  record. **Owns:** `domain/dashboard_fold.py` · `domain/cycle_state.py` (`_audit`, `BENCH_READINGS`) ·
  `domain/round_audit.py` · `domain/round.py::Round.arm_readings` ·
  `infrastructure/store/lineage_queries.py::read_cycle` · `webapp/components/pipeline/BackendRetries.tsx`.
  Est. package −90 / +30, tests ≤ 0. **Greps:** `git grep -cE "_bench_readings|_sticky_llm_calls" --
  promptpotter/domain/dashboard_fold.py` → 0; `git grep -cE "class (BackendWarning|LoopWarning)\b" --
  promptpotter` → 0 (a warning is served as its record); `ArmElection\.of\(` 3 → 1 (one `ArmReading` builder,
  on `Round`). The bench bracket (`_around_bench`) and the per-launch reset stay: say "since this launch" once on
  the cycle fold. A live fold and a disk fold agree at every offset (the offline run's legs hold it).
- **Link 2 (the readout prints rows):** every record kind's terminal line is its `Narrated` row; the block tally
  and the look-ahead line become narration rows; the arm box and the round table render served rows.
  **Owns:** `application/views/readout.py` · `domain/narration.py` · `application/views/render/{ansi,phase,
  candidate,sample}.py` (minus ONETEXT's defs, head table) · the greps on `readout.log` in
  `.claude/skills/potter-run/` and `.claude/skills/potter-self/`. Est. package −125 / +30, tests ≤ 0.
  **Greps:** `git grep -cE "def (_handle_\w+|on_\w+)\(" -- promptpotter/application/views/readout.py` 15 → the
  number you state, each kept one named with why (it lays out a served row, never words a record);
  `served_rounds\(` in `readout.py` → 0; `_formula` in `readout.py` → 0; one `Said` → line function.
  **Decided:** the readout is the headless UI (a no-browser device reads the run folder): every fact a deleted
  line carried is still a line, in the narration row. `readout.log` text changes; no wipe.

The survey's reading of both links:

#### U1. One holder per cycle fact (new; the centre)

`infrastructure/CLAUDE.md` says "A cycle is ONE fold, `CycleState`". It is one class holding several folds that
each keep the same fact. The N things (`DF` = `domain/dashboard_fold.py`, `CS` = `domain/cycle_state.py`,
`NA` = `domain/narration.py`):

| Fact | Holders |
|---|---|
| a round's bench reading | `DF::DashboardFold._bench_readings` (l.338, set l.387–390 and `_pass_graded` l.495–496) · `CS::BENCH_READINGS` (l.1080–1093) · `CS::ClosedBenchFold` (l.836–848) |
| the last LLM call per node | `DF._sticky_llm_calls` (l.339, 413–415, 614–618) · `CS::CycleState._audit` `_calls` (l.577–578) |
| which arms are announced, and their rows | `DF._announced` (l.344, 508) and `DF._samples` (l.345, 530–535) · `NA::Narration._arms`, `take` (l.292–312) · `CS::_step` (l.651–663) |
| the run's standing error | `DF._take` l.416 + `_run_phase` l.431–439 · `CS::_fact` l.214–216 (the DF comment cites it) |
| the bench bracket is open | `DF._around_bench` (l.348, 464–487) · `CS::BenchOpenFold` (l.857–870) |
| a flight's `waiting.since` | `DF._take` l.403–407 · `CS::LedgerClock.feed` l.1034–1037 |
| the running-max stamp skipping heartbeats | `CS::_Ray.feed` l.431–442 · `CS::LedgerClock.feed` l.1027–1033 |
| an `ArmReading` from (arm, fold, caught, election) | `domain/round.py::Round.arm_readings` l.260–278 · `DF::build_candidate_rows` l.107–142 · `infrastructure/store/lineage_queries.py::read_cycle` l.178–193 (`ArmElection\.of\(` 3/3 (m)) |
| a warning | `DF::BackendWarning` l.145–157 copies `records/provider.py::BackendWarningRecord` field for field (`_backend_warning` l.441–454) · `domain/round_audit.py::LoopWarning` copies `RoundWarningRecord` with `timestamp` renamed `ts` (`CS::_audit` l.579–588) |

- **What reading `cycle_state.py` narrowed (l.563–590, 836–870, 1052–1093):** not every row above is a copy.
  `ClosedBenchFold` holds one value (the last declared `BenchScore`) and `BenchOpenFold` one bool; they are
  narrow reader views by design, and `DF._around_bench` holds the phase to restore, which neither has.
  `BENCH_READINGS` is keyed `(round, arm)` down a fork line from `PassGradedRecord`; `DF._bench_readings` is
  keyed by round, per launch, and also fed by `BenchScoredRecord`. They overlap, they are not the same fold.
  **Plain copies:** the last LLM call per node (`CS::_audit` l.578 builds the same `build_node_block` DF l.414
  builds), the two warning models (`LoopWarning(...)` l.580–587, `BackendWarning(...)` DF l.442–453, each a
  field-for-field copy of its record), the error clear, and the three `ArmReading` builders.
- **Becomes:** `composed` reads the node calls and the round's bench reading off `CycleState`; one `ArmReading`
  builder on `Round`; a warning is served as its record. The bench bracket and the per-launch reset stay.
- **Seam:** `83967b2b4` (a walk files each cell once; one rule stands an arm's cell), `5a4ea7c6d` (a walk is a
  filed subject), `92ee8c632` (descent folds once per read).
- **Counted:** [est] −90 / +30: the two copy models and their copiers (about 55, read), the sticky-call and
  bench-reading accumulators (about 15, read), two of the three `ArmReading` builders (about 20; counted, bodies
  not compared). My first figure (−150) counted the views as copies; it was wrong.
- **Wipes:** none. `dashboard.json` is a checkout nothing reads back. Served: `BackendWarning` takes the record's
  shape, `LoopWarning.ts` becomes `timestamp`.
- **Risk:** the dashboard fold resets per launch (`_launch`, l.342) and the cycle fold does not, so each moved
  fact needs "since this launch" said once on the cycle fold. A live fold and a disk fold must still agree at
  every offset.

#### U2. The readout prints the fold's rows (new)

`application/views/readout.py::ReadoutProjection` already prints the narrated row for 8 kinds (`_SAYS`, l.165–174,
through `_say` l.446–453). For the rest it keeps its own handlers and its own state beside the fold it holds as
`self._cycle`:

- `_handle_phase` (57 lines), `_handle_run_phase` (25), `_handle_sample_started` (27), `_handle_sample_scored` (9),
  `_handle_arm` (21), `_handle_race_standing` (16), `on_sample_order` (30), `on_arm_measuring` (20),
  `on_arm_concluded` (22): 227 lines (m: spans between def lines, `git grep -nE "def (_handle_\w+|on_\w+)\(" --
  promptpotter/application/views/readout.py`).
- The same records are worded in `NA::Narration._run_phase` (25), `_arm` (15), `_sample_scored` (24), `_phase`.
- State of its own that is a fold of the ledger: `sample_counter`, `_sample_lookahead`, `_block_racing`,
  `_block_decided`, `_standing_printed_for`, `_order_shown`, `_formula` (l.190–210). `_formula` restates
  `CS::_init_formula` (l.184–188).
- `served_rounds(…, {}, {})` is recomputed at l.372 and l.661 although `DF::composed` l.626–628 composed them
  (`served_rounds\(` 4/3 (m)).
- A `Said` becomes a line two ways: `render/primitives.py::said_text` l.24–28 and `readout.py::_say`.

- **Becomes:** every kind's line is its `Narrated` row (the chat serves the same row); the block tally and the
  look-ahead line are narration rows; the arm box and the round table render served rows (`ServedArm`, `Round`).
  A view words rows and decides nothing, and the terminal is a view.
- **Seam:** `34abc92fc` (a stop words its own record), `4c5875307` (a launch's summary is its readout's header),
  `097de5955` (a started cell files whether its press expires), `ddf83dfa8`.
- **Counted:** [est] −125 of the 227 handler lines plus the state, +30 for three new narration rows. The stop
  line's wording is fenced and stays.
- **Wipes:** none. `readout.log` text changes; `/potter-run` and `/potter-self` read that file, so their greps
  are checked in the same chain.
- **Risk:** the readout is the headless UI (no-browser devices read the run folder): every fact a deleted line
  carried must still be a line.
