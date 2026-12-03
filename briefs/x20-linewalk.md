# x20-linewalk: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § LINEWALK below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-linewalk` and the report as `out/x20-linewalk-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § LINEWALK. One walk up a fork chain, one supersede line, one mint read
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Owns:** `infrastructure/store/read_model.py` (`_ran_by`, `supersede_line`, `_first_mint`, `_own_record`) ·
  `infrastructure/store/campaign_store.py` (`line`, `line_to`, `live_cycle` only) · `application/hierarchy_subtree.py` ·
  `application/hierarchy_listing.py` · `application/served_dashboard.py::_addresser` · `domain/hierarchy.py` ·
  `domain/run_standing.py` (minus `_per_unit_time`, ONETEXT's) · `domain/cycle_index.py`. Read only:
  `domain/cycle_state.py` (ONEFOLD's). Est. package −110 / +35, tests ≤ 0.
- **Link 1 (red first):** `_addresser` (by cut round) and `_ran_by` (by entered round) look as if they disagree
  on a round a fork re-ran below its cut (read, not run). Show it: the smallest world that re-runs a round below
  a cut (a rewind fork) and what each rule answers. If they disagree, one `line_owners` on the store's fold is
  the fix and this is its red fact; if they agree, say why and fold the three rules into one anyway.
- **Greps:** `git grep -cE "def (_ran_by|supersede_line|_first_mint)" -- promptpotter` → 1 walk rule and 1
  supersede line (state the defs left); `git grep -cE "\.live\(CycleState\)\.facts\.minted" -- promptpotter` 6 → 0
  (`CYCLE_FACTS.minted` is the one mint read); the "lifted" predicate written once; `\*\*dict\(` in
  `hierarchy_subtree.py` and `hierarchy_listing.py` → 0 (the deep read's facts are a model beside the listing's,
  never a re-validated copy); rounds-closed and crown rules: state each holder left and why.
- **Served:** the tree is a read model the browser renders as served; an address that moves for a re-run round
  is a visible change: name it, with the derived `dashboard.json` move.

The survey's reading:

#### U3. One walk up a fork chain (READS residue; `92ee8c632` said "a line's walks are keyed once")

- **Which cycle ran round r**, three rules: `infrastructure/store/read_model.py::_ran_by` l.1103–1112 (by the
  first round the ledger *entered*), `application/served_dashboard.py::_addresser` l.570–582 (by `cut_round`),
  `application/hierarchy_subtree.py::line_owners` l.90–102 (entered for candidates, stated for elections).
  **Smell, not verified by a run:** `_addresser` and `_ran_by` disagree on a round a fork re-ran below its cut,
  which `line_owners`' own docstring says exists.
- **The supersede line**, two defs of one name: `read_model.py::supersede_line` l.876–881 ("THE supersede walk")
  and `hierarchy_subtree.py::supersede_line` l.105–112 with `_superseding` l.392–402; beside
  `campaign_store.py::line`, `line_to`, `live_cycle` l.628–646 (`supersede_line\(` 4/3 (m)).
- **A cycle's mint**, three reads: `read_model.py::_first_mint` l.759–769, `read_line(_, _MINT)` l.834,
  `.live(CycleState).facts.minted` at `read_model.py` l.885, l.1107 and `campaign_store.py` l.580, l.676 (6/2 (m)).
  The "lifted" predicate `sibling_cycle_id(parent) is None` is written at `CS` l.740–746 and `read_model.py` l.884–888.
- **A round's crown**: `CS::StandingRounds.crowns` l.362–368, `domain/run_standing.py::pick_line` l.122–127 and
  `declared_selection` l.163–168, `hierarchy_subtree.py::_Read.crown` l.226–229.
- **Rounds closed**: `cycle_index.py::CycleIndex.rounds_closed` l.73–76, `standing.rounds_closed`,
  `evidence/read.py` l.845 (`len(standing)-1`), `evidence/head_to_head.py` l.645.
- **Entry facts built in two passes**: `hierarchy_listing.py::cycle_entry` l.321–336 writes 5 fields `None` and
  `hierarchy_subtree.py::_Build._cycle` l.629–637 rebuilds the model through `**dict(...) | {...}`; the same for
  `CampaignFacts` (l.506–518, l.548–556).
- **Becomes:** one `line_owners` on the store's fold that the dashboard's addresses, the audit read and the tree
  all take; one supersede line; `CYCLE_FACTS.minted` the one mint read; the deep read's facts a second model beside
  the listing's instead of a re-validated copy.
- **Counted:** [est] −110 / +35 from the def spans above. **Wipes:** none. **Risk:** the tree is a read model the
  browser renders as served, so an address that moves for a re-run round is a visible change (and probably a fix).
