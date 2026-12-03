# x20-oneworld: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § ONEWORLD below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-oneworld` and the report as `out/x20-oneworld-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § ONEWORLD. One world builder; a fact a leg asserts has no pytest twin; legs are rows
Links 1-5 are § BANKED below as written. Links 6 on are the survey's U9 after it, widened: the world's builders, the
leg twins, the leg table and the status table.
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Decided (exception):** you alone edit existing tests and helpers in `tests/factories.py` (`opened_round`,
  `launched_bank`, `l4_panel`, the bench-line and bench-score builders), `tests/test_identity.py` (`_opened`, the
  status rows), `tests/test_security.py` (the status rows), `tests/test_archive.py` (`gated` and its resume test),
  `tests/test_scoring.py` (BANKED's facts and helpers, and the twins named below), `tests/world.py`,
  `tests/CLAUDE.md`, `scripts/offline_run.py`, `scripts/offline_world.py`. **Fenced:** `tests/test_spend.py` (its
  re-mint `_opened` and its partial twins stay: name each with its line).
- **Links 6+ (each a deletion, each with its named mutation):** (6) the leg table: a leg is a row `(name, knobs,
  checker)` that `main`, the read and the count iterate; `run_one`'s knobs spelled once; (7) one world: `opened_round`
  and `launched_bank` are thin doors on `World`, one `ByCallIdentity` + `FakeBackend` + `Router` build; the local
  re-mint in `test_identity.py` takes `World.minted`; (8) a fact a leg asserts leaves pytest: the full twins go,
  each partial twin keeps only what no leg asserts, each deletion naming the mutation that turns its leg red;
  (9) the (code, status) rows asserted once as a table over `shared/errors.py::_SERVED_BY_STATUS`.
- **Greps:** `git grep -c "if rc := leg.result()" -- scripts/offline_run.py` 13 → 1; `help=argparse.SUPPRESS` 25
  → 0 (or the knobs' one spelling, named); `ByCallIdentity(` constructions across `tests/` and `scripts/` → 1;
  `def (opened_round|launched_bank)` bodies build no overlay, cut or family copy of their own; the `gated` fixture
  in `test_archive.py` → 0; BANKED's re-tests. Est. (with BANKED) tests −370 / +110, scripts −150 / +50 plus
  BANKED's legs; package about −15 / +18.
- **Re-key:** every offline digest once if the world's script moves: report old -> new. **Lands last** in this
  wave: restructuring every leg is a rebase for any branch that adds one, so the landing takes it after the others.

## § BANKED. The bench's facts ride a leg or a rule table, never a hand-walked bench line
- **BASE**: `release/next` holding the x19 landing (ceiling + walkend). Read here at `ddf83dfa8` plus that landing (m);
  each owner is named by def, and its grep is re-run at BASE before link 1.
- **Fact**: three debt rows, filed from the WALKEND report (`git show origin/out/x19-walkend-report:report.md`, "Rows to
  file" and "Symptoms" 1): § 14 "The bench's walked facts still ride `banked_line`", § 04 "`BenchLine.dataset` has no
  reader" and "A read bench with no pair is unrepresentable only by an assert". At BASE (m), in `tests/test_scoring.py`:
  `git grep -c "execute_round("` 2 (`_banked_bench`, and the authored-round fact), `git grep -c -E "_banked_bench|banked_line"`
  15. Seven facts walk a hand-driven CAPO round (`_banked_bench`: `_peer_bench`, `execute_round(cycle, 1)`, a bench pass
  outside the loop) to reach one decision each; `tests/CLAUDE.md` § Three tiers forbids it ("a journey is never replayed
  by hand in pytest"). Goal: each becomes a leg (`scripts/offline_run.py::run_one`'s knobs), a rule table over a pure
  function (`optimizers/row_policy.py::send_rows` is the model) or a deletion, and `tests/` lines go DOWN.
- **Rules**: `tests/CLAUDE.md` charter (a test only if behaviour-coupled, silent and unrecoverable; a fact green at BASE stays
  only if a named mutation turns it red; "moves no decision" is proven by `--against`, never a test). Root `CLAUDE.md`: no
  backward compatibility, the root never the patch (a rule a test reaches only through a walk is exposed in production as
  its own function, never a test seam), the five entry points share one layer (`bench_selection` has two callers,
  `commands/measuring.py` and `runner/entry.py`; neither is edited: signatures stay).

- **Per fact (def, BASE line) -> tier, and the mutation that turns the kept form red:**
  1. `test_a_spent_budget_stops_the_bench_pass_and_the_held_passes_beside_it_stand` (l.5028) -> table (link 3) on
     `domain/verification.py::BenchPasses.with_selection`: every other selection's pass stands by identity. Mutation:
     `selections={key: taken}` (the end pass then re-sends a held pass: misspend). Its other assertion (the stop names
     `spend_budget`) is deleted: the stop's cause is the walk's, which `capped_leg` holds on a search walk [U: confirm
     `_send_on_bench` walks through `scoring/turns.py::run_walks`; if it does not, report the seat and keep that line].
  2. `test_a_refusal_mid_walk_banks_the_cells_the_pass_held_never_zero_over_paid_rows` (l.5047) -> leg (link 4).
     Mutation: a pass a non-pause stop ends banks none of the cells it replayed.
  3. `test_a_member_whose_point_moved_banks_its_pass_refused_and_the_roster_grades_on` (l.5089) -> table (link 3) on
     the roster rule. Mutation: a refused member stops the roster. Its last half (`_read_pass` reads a refused key
     `MEMBER_UNSCOREABLE`) is deleted: the fold re-derives it at every read (recoverable, rule 3).
  4. `test_every_adoption_sets_aside_one_pass_per_selection_it_will_grade` (l.5128) -> table (link 3) on the set-aside
     arithmetic. Mutation: drop `passes *`. The pass count is `_adoptions`'s roster, which `adopted_leg` already holds
     to one pass per adoption.
  5. `test_an_authored_round_measures_the_operators_arm_and_asks_no_proposer` (l.5156) -> link 5, assertion by assertion.
  6. `test_a_ranked_crown_files_the_rule_it_ranked_by_never_a_pair` (l.5456) -> invariant (link 3). Mutation: CAPO's
     selector files the race's pairing as `deciding_pair`. (The trace carries `deciding_pair`, `offline_run.py`'s
     `"deciding": One("deciding_pair", PAIR)`, but `--against` only compares; the invariant asserts.)
  7. `test_a_held_out_reading_names_the_arm_it_graded_and_its_re_election` (l.5473) -> deleted: it asserts a string
     (`graded_text`, charter rule 1). [U, not the ground for deleting] whether every reader re-derives the re-election
     (`_grade_line` reads `line.run.reelection`; `views/render/ansi.py` and `hierarchy_listing.py` read `graded_text`
     off what they are handed): report any that reads the filed record's.
  Helpers that go with them (m: each used only by these seven): `_Bench`, `_banked_bench`, `banked_line`, `_bench_at`,
  `_bench_cycle`, `_outside_pass`, `_graded`, `_pause_mid_pass`, `_adopting_twice`. Stay (the noise-band facts at
  l.4955-5024 use them): `_peer_bench`, `_BENCH_BANK`, `_bench_says`, `_bench_solves`, `_peer_round`.

- **Link 1 (row: "`BenchLine.dataset` has no reader")**: delete `bench/line.py::BenchLine.dataset`, its write in
  `bench_line` (`dataset=campaign.dataset_name`) and `tests/factories.py`'s `"dataset": "d"` in the bench-line builder.
  Red at BASE: `git grep -n "dataset=campaign.dataset_name" -- promptpotter/application/bench/line.py` 1 -> 0; pyright
  names any reader. Est. `0 / -3`.
- **Link 2 (row: "A read bench with no pair is unrepresentable only by an assert")**: `read_bench`'s `assert
  isinstance(status, UnreadBench)` guards that `vs_origin is None` only where the status is unread. Read (m): READ needs
  origin and selected READ (`domain/bench.py::bench_status`), and `_PassReading.reading` is non-`None` exactly when its
  `outcome.state` is READ (`_read_pass`), so both members stand and a pair stands. It may read `same_individual`
  (`_grade_line` pairs the origin's pass with itself where the selection is the origin), so the type to carry is "a pair
  stands", never "a pair read". **Decided:** the one function deciding READ, `bench_status`, returns the status with its
  `vs_origin` (the pair it is handed for the READ branch, else `UnreadPair.of(state, ...)`), so `read_bench` restates no
  rule and the assert goes, with no assert, `raise` or `cast` standing in for it in `bench_status` either. Its other
  caller, `tests/factories.py`'s bench-score builder (`status=bench_status(`), follows the signature. **Stop rule:** if
  that cannot be typed without one, or the reshape grows `promptpotter/` past `+8` net, revert, report the line and the
  sizes; the row stays a symptom. Served `BenchScore` unchanged. Re-test: the assert is gone (`git grep -n "assert
  isinstance(status, UnreadBench)" -- promptpotter` 1 -> 0) and pyright holds the pair's type.
- **Link 3 (facts 1, 3, 4, 6: tables and one invariant)**. **Decided:** `bench_selection` keeps its I/O and reads its
  roster from a pure `bench/line.py::selection_sends(adopted, rebuilt, answered) -> (sends in order, refused by key)`,
  where `rebuilt` maps each member to its `JobSearchPoint` or the `BankedSearchPointError` text, and `answered` is the
  set whose held pass answers (`BenchPass.answers`). `reserve_selection_pass` reads a pure
  `selection_set_aside(passes, bench_rows, costs) -> float | None` (`passes * (bench_rows * fmean(costs) + max(costs))`,
  `None` where no cost was read). Grep the two names for collisions first. Tables under a `# N.` heading of your own in
  `tests/test_scoring.py`: the roster
  (moved member refused and unsent, the rest sent in order, an answering held pass skipped), `with_selection` (held
  stand, a refusal cleared by a later pass), the set-aside (1 and 2 passes, no cost read). Fact 6: append `ranked_crown`
  to `scripts/offline_run.py::INVARIANTS` as its last entry: every `round_closed` a `RankingSelector` crowned (capo,
  capo-pobb, gepa, levi legs) files `deciding_pair` in state `ranked` with its `ranked_by` [U: green at BASE on gepa and
  levi; report any that is not, and assert capo's alone if so]. Est. package `+18 / -12`, tests `+40 / -110`, scripts `+12`;
  the nine helpers go with the last fact that uses them: tests `-145`, counted once, wherever they leave.
- **Link 4 (fact 2: a stopped bench pass banks what it replayed)**: a TWIN of the bench-paused leg (its own workspace
  name; `bench_paused_leg` and its leg are untouched, so they stay UNMOVED): paused inside the bench pass as that leg is,
  its resumed pass meets a refused bench cell after it replays the paused cells; the twin asserts the stopped pass's
  cells hold every cell the paused pass banked, and the stop names its cause. [U] the run's end: `banked()` exits on a
  stop whose outcome carries an exit code, so read what the run ends on when its end pass is refused, and assert that
  end in the twin instead of letting `banked()` fail it. [U] the door: the world's backend answers a scripted fault per path
  (`scripts/offline_world.py::FakeBackend.faults`); NO_RATE itself is raised only by the send meter (not this chain's), so
  the leg uses the stop a scripted cell fault produces (any non-pause stop takes the same banking in `bench_selection`).
  What settles it: script the fault on the bench pass's Nth cell and read the leg's `pass_graded` records; if no
  non-pause stop is reachable without editing a file outside `scripts/`, stop at recon and the fact stays under its own
  heading. Est. scripts `+25`, tests `-20`.
- **Link 5 (fact 5: an authored round)**: `run_one` gains `arm_gate` and an `authored` leg (potter, one round) whose act
  answers the hold with one `SubmitArmsPayload` through `CommandDispatcher(stores)` at `Door.HOST`, as the fact does.
  [U] the trigger: `run_one`'s acts fire on `backend.before_answer`, and a round holding for the operator answers no cell
  (`runner/round.py::hold_for_operator` polls on the loop's clock). What settles it: an act armed at the origin's first
  answered cell starts a task awaiting `run_state(hop).run_phase is RunPhase.GATE`, then submits; if that needs a
  wall-clock wait, stop at recon and keep the fact slimmed to (d) and (g). [U] the script: `run_one` exits where
  `harness.llm.off_script()` names a scripted call not sent, and an authored round sends no proposer call, so the leg's
  script declares round 1's critique alone (read how `text_templates(config)` scripts a round). The leg asserts (d) every LLM call of the
  authored round is the critique's, (g) round 1's one arm is the submitted text, measured, lineage mode `operator`. The
  fact's other assertions, each read and decided by tier or deleted with its mutation or reason: (a) earned blocks reach
  round 0's critique window, (b) a seed walking ahead of L1 states no opening of its own (`announce_opening`), (c) arms
  submitted before the hold refuse `ConflictError` (an edge: keep it at most ~10 lines on `world.campaign(rounds=0)` if
  red under a mutation), (e) a resume re-seats the pool its banked round names, (f) an empty L3 replan clears the plan.
  Est. scripts `+60`, tests `+10 / -110`.

- **Owns** (m): `application/bench/line.py` (`BenchLine`, `bench_line`, `read_bench`, `_Graded`, `_grade_line`,
  `bench_selection`, `reserve_selection_pass`, and the two new defs); `domain/bench.py::bench_status`;
  `domain/verification.py::BenchPasses` (read; edited only if the table needs a builder); `tests/test_scoring.py`
  (the seven facts and nine helpers above, your new heading); `tests/factories.py` (the bench-line builder's one line);
  `tests/CLAUDE.md` (the `banked_line` row of the world's run table goes); `scripts/offline_run.py` (`run_one`'s
  signature and docstring, `campaign_config` where `arm_gate` lands, the two new legs (the bench twin, the authored
  leg) with their acts and readers, never `bench_paused_leg` itself, the
  `INVARIANTS` tail); `scripts/offline_world.py::FakeBackend` (read; edit only per link 4's [U]); `tests/factories.py`'s
  bench-score builder (its `bench_status(` call, link 2). Read, never edited:
  `commands/measuring.py`, `runner/entry.py`, `runner/round.py`, `bench/held_out.py`, the send meter.
- **Wipes / keys**: none. `BenchLine`, `_Graded`, the roster and the set-aside are computed at the read or in memory;
  `PassGradedRecord` and `BenchPasses` keep their shapes; the landing key is unmoved. `behaviour_keys.json`
  (landing-owned) may move where an edited `bench/line.py` line is on the world's trace: report old -> new.
- **Equals-main**: decisions and requests UNMOVED on every existing leg (`--against` BASE's home); the new legs and the
  new invariant are named as added, never compared. Report `tests/`, `scripts/` and `promptpotter/` lines separately.
- **Deps**: none. Shares `bench/line.py` with PAIRROWS by def (head table).
- **Re-tests**: in `tests/test_scoring.py`, `git grep -c "execute_round("` 2 -> 0 and `git grep -c -E "_banked_bench|banked_line"`
  15 -> 0; `dataset=campaign.dataset_name` 1 -> 0; the assert 1 -> 0; each kept form red under its named mutation.
- **Done when**: the re-tests, `python scripts/gate.py --changed` green except landing-owned files
  (`scripts/complexity_ledger.py::BASELINE`, generated specs, types and keys, `CHANGELOG.md`, debt and roadmap rows), and
  equals-main as above.
- **Rows it closes**: "The bench's walked facts still ride `banked_line`" (links 3-5; partly, if a [U] stops at recon:
  name what stands), "`BenchLine.dataset` has no reader" (link 1), "A read bench with no pair is unrepresentable only by
  an assert" (link 2, or reported per its stop rule). **Report for the landing**: § 14's "A fact the world has no door
  for is hand-seated" names `banked_line` under "A bank on `campaign`", and "Smells the test-shape split left" points at
  the closed row; both sentences turn stale.


The survey's reading for links 6+:

#### U9. Tests and the offline world (BANKED and the doors rows are debt rows; the rest is new)

Measured: test lines +3,289 / −411 since v0.9.0 (`git diff --cached --shortstat 8089a8b29 -- tests`); 27 of
the 29 commits that touched `tests/` added more than they removed (the two that did not: −8 / +6 and −12 / +10). `parametrize` is 0 by rule (the house form is a
`for` table), so "merge into a table" means one function with a table, not a decorator.

- **Three world builders.** `tests/world.py::World` sits on `offline_run.py::campaign_config` and `stand_in_fetch`;
  `tests/factories.py::opened_round` l.654–702 and `launched_bank` l.576–596 rebuild the same overlay, the same
  `record_cut` and the same family copy; `offline_run.py::Harness.installed` l.583–598 and `World._answer`
  l.228–236 both build `ByCallIdentity` + `FakeBackend` + `Router`. `tests/CLAUDE.md` already says no fact seats a
  cycle by hand.
- **Local re-mints.** `tests/test_spend.py::_opened` l.502–525 and `tests/test_identity.py::_opened` l.2940–2965
  redo `init_services → laid_session → resolve_cycle_plan → mint_now`, which is `World.minted`.
- **A test whose fact a leg already asserts.** Full twins: `test_archive.py`'s `gated` fixture and its resume test
  (l.2908–2937) against `offline_run.py::run_gated` l.1222–1293 (`_passes` is the same code as `passes`);
  `test_scoring.py` l.4955–4968 against `replicated_leg`. Partial twins: `test_spend.py` l.1007–1040 (`skipped_leg`),
  l.2738–2751 (`capped_leg`), `test_scoring.py` l.5128–5151 (`adopted_leg`), the five `_cut_after` tests l.4714–4750.
- **BANKED.** `banked_line|_banked_bench` 15 in `test_scoring.py` (m); `execute_round\(` 2 (m), at l.4808 and
  l.5224. The two largest tests in the suite are hand-driven rounds: l.5156–5264 (109 lines, three facts in one)
  and l.5343–5435 (93 lines, a line seated by `set_cycle` and two `close_round`).
- **A table restated row by row.** `test_identity.py` l.1649–1674 restates (code, status) for 19 doors and
  `test_security.py` l.5802–5806 three more, against `shared/errors.py::_SERVED_BY_STATUS` l.119–167.
- **The legs have no table.** `offline_run.py`: 12 hand-written checkers each opening with the same
  `if rc := leg.result()` block (13 (m)); each leg is wired in three places (26 `spawn(` calls, the read at
  l.4270–4295, the `tasks` arithmetic l.4144–4152); each of `run_one`'s 24 knobs is spelled three times
  (signature l.605–628, argparse l.4060–4080 with 25 `help=argparse.SUPPRESS` (m), passthrough l.3986–4011).
- **In-file helpers are a fifth of the suite:** 259 helper defs, about 4,150 lines, in the five large files
  (m: spans between `def` lines per file). `tests/CLAUDE.md` § Budget says a file's helpers count against its tests.
- **Becomes:** one world (`World`), `opened_round` a thin door on it; a leg row `(name, knobs, checker)` that
  `main`, the read and the count all iterate; a fact a leg asserts is deleted from pytest by a named mutation;
  the status table is asserted once as a table.
- **Counted:** [est] tests −420 / +120 (the twins about 130, BANKED's seven facts and its fixture about 330 less
  the tables they become, the status rows about 30, the re-mints about 50); scripts −150 / +50 (the knob triple
  about 70, the checker preamble and wiring about 80).
- **Re-key:** every offline digest once if the world's script moves (as WORLD did). **Risk:** a leg carries a
  fact only if a named mutation turns it red; each deleted test names its mutation in the commit.
