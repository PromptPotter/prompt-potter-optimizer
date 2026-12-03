# x20-flagfield: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § FLAGFIELD below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-flagfield` and the report as `out/x20-flagfield-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § FLAGFIELD. A read's flags are its fields; a written verb spells only what its payload cannot
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Owns:** `domain/terminal_grammar.py` · `presentation/cli/main.py` (`READ_VERBS`' users and the `verify`,
  `held-out` and `compact-archive` verbs; the launch verbs are fenced) · `presentation/cli/commands/{reads,
  writes}.py` · `presentation/cli/commands/measure.py` (the flags of `verify` only; `cmd_verify`'s rendering is
  ONETEXT's) · `application/read_params.py` (each read's wire fields move to a `domain/` input model) ·
  `domain/command_payloads.py` (the address mixin, `dataset_name`'s bound). Est. package −170 / +45, tests ≤ 0.
- **Greps:** `READ_VERBS` holds no `help=` for a declared field: `git grep -c "help=" --
  promptpotter/domain/terminal_grammar.py` 27 → the verb-only flags, each named; the three public written
  verbs' `help=` restating a payload field → 0; `dataset_name`'s bound in `command_payloads.py` 3 → 1; the three
  address fields (`CampaignPayload`/`CyclePayload`, `_CycleAddressed`) declared once.
- **Decided:** `--help` stays lazy: it imports no `application/` model (which is why the field models live in
  `domain/`). Show it: `python -X importtime -m promptpotter <verb> --help` imports no `promptpotter.application`.
  The five entry points read the same models (root `CLAUDE.md` § entry-point parity): the REST query and the MCP
  tool argument come from the same row; name any that does not.

The survey's reading:

#### U6. A flag is its field (reads half is a debt row, § 12 "A read's terminal help repeats…")

- `domain/terminal_grammar.py::READ_VERBS` l.47–237: 190 lines, 19 `Arg(`, 27 `help=` (m), restating the field
  descriptions of `read_params.py::EvidenceParams` l.703–782 and `HierarchyParams`. It was moved there by
  `4c5875307` out of `cli/main.py` (+237 / −214 across the two files, so the table moved and did not shrink).
- Command flags already derive from field descriptions (`cli/main.py::_field_args` l.704–740): 27 kinds derived.
  The 16 `_WRITTEN_VERBS` (l.269–697, 428 lines, 68 `help=` (m)) re-spell payload fields for 11 kinds: `verify`
  (main l.509–554 + `measure.py::cmd_verify` l.90–110 against `VerifyCandidatePayload`), `compact-archive`
  (main l.565–599 + `writes.py` l.169–191 against `CompactArchivePayload`), `resume`, `new`, `head-to-head`,
  `held-out`. The campaign flag is spelled five times.
- `CampaignPayload`/`CyclePayload` (`command_payloads.py` l.126–150) and `read_params.py::_CycleAddressed`
  l.230–233 hold the same three fields; `cmd_read` and `cmd_command` build fields the same way.
- `dataset_name`'s bound repeats three times inside `command_payloads.py`.
- **Scope:** the reads, and the written verbs `verify`, `held-out` and `compact-archive`. `new`, `resume`
  and `head-to-head` are fenced (head § Rules).
- **Becomes:** each read's wire fields are a `domain/` input model its `ReadParams` extends and its verb derives
  from (the debt row's root); a written verb declares only the flags its payload cannot spell (`--set`, `--arm`,
  `--steer`); one address mixin for commands and reads.
- **Counted:** [est] −170 / +45: about 140 of `READ_VERBS`' 190 lines, about 30 of the three public written
  verbs' restated flags. **Wipes:** none. **Risk:** `--help` must stay lazy (it imports no application model), which is why the
  field models go to `domain/`.
