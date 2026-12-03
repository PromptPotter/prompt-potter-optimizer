# x20-onetext: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § ONETEXT below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-onetext` and the report as `out/x20-onetext-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § ONETEXT. A served value carries its one text; one money and one duration formatter
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Owns:** `application/views/render/{evidence,export,primitives,answers}.py` ·
  `render/ansi.py::{render_bench_scored,_render_verify_graded}` · `render/phase.py::{fmt_elapsed,_minutes}` ·
  `presentation/cli/commands/measure.py::cmd_verify` · `shared/clock.py` · `domain/money_text.py` ·
  `application/app_visits.py::_span` · `domain/run_standing.py::_per_unit_time` · the inline duration in
  `domain/narration.py` (one line) · `domain/verification.py`, `domain/arm_reading.py` (the `Said` on each value).
  Fenced: the head-to-head spend lines. `hierarchy_listing.py::_bench_row` is LINEWALK's: it takes your text at
  the landing (name the edit). Est. package −130 / +40, tests ≤ 0.
- **Greps:** `git grep -cE "def (bench_readout|render_bench_scored|_render_verify_graded|_bench_readout)\b" --
  promptpotter/application/views` 4 → 0 (`BenchScore` carries its `Said`); `git grep -cE "verdict = \{True" --
  promptpotter` 2 → 0, and `presentation/` renders nothing itself (`presentation/CLAUDE.md`); `MeasuredLift`'s
  row built once (`_pair_row`, `_contrast_row`, `_pair_line` → 1); duration formatters 6 → 1; `:.4f` money by
  hand → 0 outside `money_text.py` (the fenced spend lines excepted: name them); `fmt_fitness\(` beside
  `UNIT_FORMATS["score"]` → one. A plain dict doing a `Worded` table's job, in your files → `Worded`.
- **Decided:** printed precision moves where a hand format disagreed with the unit's (one number, one text).
  Name each moved text in the report.

The survey's reading:

#### U5. A served value has one text (new)

- **`BenchScore`'s headline, five wordings:** `render/primitives.py::bench_readout` l.31–50,
  `render/ansi.py::render_bench_scored` l.442–460, `render/evidence.py::_h2h_row` l.298–310,
  `render/export.py::_bench_readout` l.317–321, `hierarchy_listing.py::_bench_row` l.168 (11/7 (m)).
- **`VerifyReading`, twice, once in `presentation/`:** `render/ansi.py::_render_verify_graded` l.427–439 and
  `presentation/cli/commands/measure.py::cmd_verify` l.112–134, both with the `{True: " — held", False: …, None: ""}`
  table (`verdict = \{True` 2/2 (m)). `presentation/CLAUDE.md` says every renderer is `application/views/`'s.
- **`MeasuredLift` row, three builders:** `render/evidence.py::_pair_row` l.658–669, `_contrast_row` l.473–490,
  `render/export.py::_pair_line` l.219–238 (`fmt_pvalue\(` 7/2 (m)).
- **Formatters:** six duration rules (`shared/clock.py::duration_words`, `render/phase.py::fmt_elapsed` and
  `_minutes`, `domain/run_standing.py::_per_unit_time`, `application/app_visits.py::_span`, inline at
  `narration.py` l.416; 12/7 (m)); money by hand at `:.4f` (17/6 (m)) beside `usd_text` (37 calls); fitness at 3
  or 4 places (`fmt_fitness\(` 5/3) beside `UNIT_FORMATS["score"]`'s 2.
- **Two table mechanisms for enum → words:** 62 `Worded(` tables in 38 files (m) and about a dozen plain dicts
  doing the same job (`_MINT_WORDS`, `_ROWS_RAN_WORDS`, `_KIND_TAGS`, `_OUTCOME_MARKS`, `GLYPH`, `_SELECTION_VERDICT`…).
- **Becomes:** `BenchScore`, `VerifyReading` and `MeasuredLift` each carry their one `Said`; a renderer lays out
  `Said` rows; one duration and one money formatter.
- **Seam:** `34abc92fc`, `3a446fac3` (a round is headlined by its deciding reading), `f2eb5d4f7`.
- **Counted:** [est] −130 / +40: four bench wordings (about 60), one verify (25), two lift rows (30),
  formatters (15). **Wipes:** none. **Risk:** printed precision changes where a hand format
  disagreed with the unit's; that is the honest-traces direction (one number, one text).
