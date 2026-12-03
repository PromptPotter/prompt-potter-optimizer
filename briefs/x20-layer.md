# x20-layer: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § LAYER below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-layer` and the report as `out/x20-layer-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § LAYER. L2 and L3 are one layer class with two rows
You build beside the seven chains the head names; your files (`optimizers/potter/`) are disjoint from all of theirs.
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so each holder
  is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling estimated from class
  outlines (not every method body was read); such estimates have run additions 1.7x and deletions 0.9x.
- **Decided:** L2 and L3 are operator-kept layers and both stay. This chain merges their CLASSES into one `Layer` member
  parameterised by its row (name, patience, extra panels, the fork slot); it never merges, drops or reorders a layer's
  behaviour. A decision a layer takes at BASE is the decision it takes at your tip: `scripts/offline_run.py --against`
  BASE's home reads decisions and requests UNMOVED on every leg (potter, L4 and crossover legs included). Any move is
  a bug in the merge, never an accepted change.
- **Link 1 (recon, no code):** read every method body of the pairs below and table, per pair, what differs (a value
  the row carries, or a rule that truly differs). A rule that differs stays a method the row selects, named. If fewer
  than half the method pairs are row-only differences, stop after this link and report the table: the merge would not
  pay.
- **Owns:** `application/optimizers/potter/members.py` (`L2Context`, `L3Plan`, the `consults` sets) ·
  `potter/dispatch/schemas.py` (`L2TerminatingOutput`, `L3TerminatingOutput`, `build_l2_response_model`,
  `build_l3_response_model`) · `potter/escalation.py` (`EscalationEvent`, `LadderAsk`, `l2_fired`/`l3_fired`,
  `L2EscalationTrigger`/`L3EscalationTrigger`, `ESCALATION_RULES` and the `decide_*` literals) · `potter/records.py`
  (`L2Memory`, `L3Memory`) · `potter/dispatch/layout.py` (the two panel lists). Read only: everything outside
  `optimizers/potter/`.
- **Greps:** `git grep -cE "class (L2Context|L3Plan|L2Memory|L3Memory|L2TerminatingOutput|L3TerminatingOutput|L2EscalationTrigger|L3EscalationTrigger)\b" -- promptpotter`
  8 → 0 (or the ones link 1 shows truly differ, named); `def build_l[23]_response_model` 2 → 1; the `consults`
  frozenset written 3 → 1; each `ESCALATION_RULES` name spelled once (the `decide_*` functions read it). Est. package
  −90 / +30.
- **Re-keys:** potter's behaviour key, and `assets/optimizers/potter/resolved_schemas.json` if a schema class name or a
  panel's order moves (both landing-owned: regenerate locally to check, report old -> new, never commit them); the L4
  word table moves with a schema name (one table, any-level wording: name its rows). No run-data wipe unless a filed
  record's shape moves (`L2Memory`/`L3Memory` are filed: if their merged form changes a filed field, name the wipe
  and the landing key's move).

The survey's reading:

- `optimizers/potter/members.py::L2Context` l.357–451 and `L3Plan` l.471–539 define the same six methods; their
  `parse` endings are identical; the same `consults` frozenset is written three times (3 (m)).
- `potter/dispatch/schemas.py::L2TerminatingOutput` l.413–414 and `L3TerminatingOutput` l.510–511;
  `build_l2_response_model` l.462–494 and `build_l3_response_model` l.514–522 end alike.
- `potter/escalation.py`: `EscalationEvent.stop_reason` l.66–68 equals `LadderAsk.stop_reason` l.164–166;
  `l2_fired`/`l3_fired`; `L2EscalationTrigger`/`L3EscalationTrigger`; rule names in `ESCALATION_RULES` l.96–107 are
  spelled again as literals in the `decide_*` functions.
- `potter/records.py::L2Memory` l.40–55 and `L3Memory` l.57–72; 12 of `l3_plan`'s 13 layout panels are on
  `l2_context`'s floor (`dispatch/layout.py` l.128–193).
