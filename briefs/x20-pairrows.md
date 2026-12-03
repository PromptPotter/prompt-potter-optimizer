# x20-pairrows: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § PAIRROWS below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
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

Push `arc/x20-pairrows` and the report as `out/x20-pairrows-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § PAIRROWS. A price is what was measured (links 1-3), and one builder per bench row (links 4+)
Links 1-3 are § PRICE below as written. Links 4 on are the survey's U7 after it: each a deletion with its grep.
- **Decided (exception):** in `tests/test_spend.py`, PRICE's link 1 edits the two defs it names, and adds its table
  under a heading of its own; nothing else there.
- **Links 4+ Owns:** `application/bench/held_out.py` · `application/bench/line.py` (`_bench_member`,
  `pair_on_bench`, `bench_line`; ONEWORLD's defs there are its own, head table) · `application/scoring/paired.py::RoundPairs` ·
  `application/scoring/closed_rounds.py::LineCells` · `application/bench/node_context.py::own_rows` ·
  `application/evidence/head_to_head.py::_read` · `application/evidence/read.py` (the `MemberRows(` build and the
  rounds-closed count). Est. package −70 / +20 (with PRICE about −85 / +30).
- **Links 4+ greps:** `git grep -cE "MemberRows\(" -- promptpotter` 4 → 1; `PassGradedRecord\(` builds → one
  builder; `individual_cells\(` 4 → 1 (one sheet of an individual's rows over a line); `read_pair` wrapped 3 → 1;
  `evidence/head_to_head.py::_read` re-reads nothing `bench_line` read (`live_cycle`, `drawn_partition`; if its
  `LINE_SPEND` read is a spend line's, it is fenced: leave it and name it).

## § PRICE. A price is what was measured: an unmeasured arm reads unknown, and the walk bound's pool term is its selector's
- **BASE**: `release/next` holding the x19 landing (ceiling + walkend). Read here at `ddf83dfa8` plus that landing (m); line
  numbers drift, so each owner is named by def and its grep is re-run at BASE before link 1.
- **Fact**: three rows in `docs/specs/code-debt-cleanup.md` § 12 (x19-ceiling, 12-03), filed from the CEILING report
  (`git show origin/out/x19-ceiling-report:report.md`, "Rows to file" 1-2 and "Symptoms" 2). (1) `head_to_head_price.py::_arm_price`
  prices an arm whose treatment closed no round here at `per_round=selected.round_walk_cells_ceiling(search)` with
  `rounds_basis="ceiling"`; that number bounds a round's arm walks, never its origin-panel reads, so the price is a bound
  presented as a price (architecture §0: the unobserved is unknown, never a bound). "Unmeasured" is `measured is None`, i.e.
  `held is None` (no campaign of the treatment called its optimizer here) or `held.cells is None` (it called it, no round
  closed). (2) A round's `panel_cells` have no pre-walk bound. (3) `optimizer_manifest.py::_walk_ceiling` adds
  `min(arms * panel.cells, panel.pool)` for every selector, though only the default `Selector.parent_cells`
  (`panel.read_on(rows)`, which reads each pool row an arm took) reads pool rows; capo's and gepa's overrides read none.
- **What a measured price already counts** (m): `domain/cycle_state.py::_RoundsBought.feed` folds `cells` and `panel_cells`
  (not replayed) into `LINE_CELLS_BY_ROUND`, which `optimizer_round_price` means as `OptimizerRoundPrice.cells`; the fact
  `tests/test_spend.py::test_a_round_is_priced_at_the_cells_its_treatment_bought_where_one_closed` asserts it. So a measured
  arm's price carries its origin-panel reads; only the unmeasured arm reads a bound.
- **Rules**: `tests/CLAUDE.md` charter (a test only if behaviour-coupled, silent and unrecoverable; a fact green at BASE stays
  only if a named mutation turns it red; "moves no decision" is proven by `scripts/offline_run.py --against`, never a test).
  Root `CLAUDE.md`: no backward compatibility (no reader of two shapes), the root never the patch, the five entry points share
  one orchestration layer (the price is one `ReadKind` row, `read_params.py`, every door serves it).

- **Owns** (m): `application/head_to_head_price.py` (`ArmPrice`, `_arm_price`, `_search_bought`; `git grep -n '"ceiling"'
  -- promptpotter/application/head_to_head_price.py` 2 hits: the `Literal` and the basis); the price's terminal renderer
  `presentation/cli/commands/launch.py::_arm_line` only (it formats `rounds:>3` and `search_cells:>5`; no launch verb in
  that file is touched); `application/optimizer_contract.py::Selector.parent_read` and the `DrawSize.pool` comment;
  `optimizers/capo/members.py::PopulationSelector.parent_read`, `optimizers/gepa/members.py::Pareto.parent_read`;
  `application/optimizer_manifest.py::_walk_ceiling` (`git grep -n "parent_read" -- promptpotter` 6 hits/4 files: the
  contract's two defaults (`Proposer`, `Selector`), the one call in `_walk_ceiling`, capo 1, gepa 2 (its proposer, its
  selector)); `tests/test_spend.py` defs `test_a_planned_head_to_head_is_priced_to_within_a_send_of_each_arms_ceiling` and
  `test_a_round_is_priced_at_the_cells_its_treatment_bought_where_one_closed`, plus a table under a `# N.` heading of your own.
  Read, never edited: `preflight.py` (`check_cap_funds_round` keeps the arm walks' bound: it is admission's own, and
  `ArmPrice.refused` reports it unchanged), `domain/phase_acts.py::CapUnderRound`, `domain/cycle_state.py`,
  `runner/measure.py`, `domain/origin_panel.py`, `domain/dashboard_fold.py`, `read_params.py`, the example plugin's
  `Keep` (it inherits the default). Generated, landing-owned: `docs/specs/openapi.generated.json`,
  `webapp/lib/api/types.generated.ts` (the served `ArmPrice`). No webapp reader of `ArmPrice` exists (m: `git grep
  -n "rounds_basis\|search_cells" -- webapp/app webapp/lib webapp/components ':!*.generated.*'` is empty).

- **Link 1 (row 1: the unmeasured arm reads unknown)**. **Decided:** `rounds_basis: Literal["measured", "unmeasured"]`;
  for an unmeasured arm `search_cells`, `usd`, `wall_clock_s`, `serial_s` are `None`, and `rounds` is `budget.rounds`
  where the point names rounds and no `usd`, else `None` (a usd-bound point's rounds depend on the cells a round buys,
  which no campaign measured); `bench_cells` (`2 * bench`) and `refused` stand. `_search_bought` takes `per_round: int |
  None` and its two refusals (`budget_unpriced`, `budget_unbounded`) stay for every arm: they are the point's, not the
  arm's. `ArmPrice`'s field descriptions say what `None` means; `HeadToHeadPrice`'s sums already read `None` through
  `_in_turn`. `_arm_line` prints `?` for a `None` count and the basis word as served. **Red at BASE:**
  `test_a_round_is_priced_at_..._where_one_closed`'s unrun row reads `("ceiling", origin + 2 * ceiling)`; it becomes
  `("unmeasured", None)` (the row's own re-test). **The other fact is about ceiling pricing**: `_billed_optimizer` files
  no round close, so `held.cells is None` and every arm of
  `test_a_planned_head_to_head_is_priced_to_within_a_send_of_each_arms_ceiling` is ceiling-priced at BASE. What it holds
  that stays true is `_search_bought`'s arithmetic (a round cap buys no other round; a usd point stops within one send of
  its usd; an unopened round costs nothing) and the refusal (`refused` set iff `usd < round_walk_cells_ceiling * cell.usd`).
  Rewire onto the tier below: a table over the pure `_search_bought` (rows: usd-bound, rounds-bound, both, origin over
  the usd, a round left unopened for its optimizer call) plus one refusal row; the fact and its wall-clock lines go (a
  restatement of `_arm_price`'s two lines). Named mutation for the table: drop `if left < optimizer_usd` and a row
  reads one round too many. Est. package `+12 / -9`, tests `+25 / -55`.
- **Link 2 (row 3: the pool term is the selector's)**. **Decided:** `Selector.parent_read(panel: DrawSize, arms: int)
  -> int`, the most cells `parent_cells` names that no arm's walk buys: the default returns `panel.cells +
  min(arms * panel.cells, panel.pool)` (the panel, then each pool row `arms` races may take past it); capo returns
  `panel.block_size`, gepa's selector `panel.cells - panel.block_size`, each taking `_arms`. `_walk_ceiling` becomes
  `arms * panel.cells + min(read, panel.cells + panel.pool)` with `read = selector.parent_read(panel, arms) +
  sum(p.parent_read(panel) for p in walk)`: the union of the parent's reads lies in the panel's cells and its pool rows,
  and the selector says how many pool rows it reads. `Proposer.parent_read(panel)` stays as it is (a proposer's
  `Parent.measure` reads on the panel). **No red at BASE** (m: `git grep -n "DrawSize(" -- promptpotter/application/optimizers
  examples` 6 sites; only potter's `AdaptiveQueue.drawn` passes a pool, positionally, `max(search - n, 0)`; capo, gepa,
  levi and the example name none): potter's selector `PairedElection` takes the default; `capo-pobb` swaps capo's race
  only; crossover adds proposers; L4 inner seats carry potter's pool as potter does. Every shipped selection's number is therefore unchanged (potter: `cells + min(arms * cells,
  pool)` both ways; capo, gepa, levi and the example plugin: pool 0). **Proof:** `--against` reads decisions, requests
  and derived `dashboard.json` UNMOVED on every leg (`dashboard_fold.py` serves the ceiling as the look-ahead's `most`),
  and `bought_within_ceiling` stays green. It must not grow `promptpotter/`. Est. `+3 / -4`.
- **Link 3 (row 2: the origin-panel reads)**. **Decided: no pre-walk bound is built.** After link 1 no reader prices or
  admits on one: `round_walk_cells_ceiling` is read by `preflight.py` (2, worded as the arm walks', `CapUnderRound`),
  `initialization/wiring.py` (1) and `dashboard_fold.py` (4), none a price. A bound would be computed at the read (no
  wipe, no landing key), but it would have no reader, and counting it into admission would make stricter the CAPO
  admission the roadmap's INVESTIGATE row already calls too strict ("a budget point must fund the worst case").
  **Measured, nothing landed:** with a throwaway invariant (reverted before the commit), the report tables per leg the
  largest `panel_cells` bought in one round against the panel's size (`OverlapReading.positions`, `domain/origin_panel.py`
  [U: where the closed round files it]) times the members read on it, so the operator sees the gap a bound would close.
  The row's re-test is replaced: no served price or admission figure claims to bound a round's origin-panel reads
  (`rounds_basis` holds no `ceiling`, `CapUnderRound` words arm walks). Est. `0 / 0`.

- **Wipes / keys**: none. `ArmPrice` is computed at the read and never filed; no persisted shape moves; the landing key
  is unmoved. `behaviour_keys.json` (landing-owned) moves only if link 2's lines are on the offline world's run trace
  (`_walk_ceiling` runs at wiring): report old -> new.
- **Deps**: none upstream. Shares `optimizer_contract.py` with KNOBROW and `bench/line.py` with ONEWORLD, by def
  (head table).
- **Re-tests**: `git grep -n '"ceiling"' -- promptpotter/application/head_to_head_price.py` 2 -> 0 and
  `git grep -n "round_walk_cells_ceiling" -- promptpotter/application/head_to_head_price.py` 1 -> 0 (its refusal reads the
  bound inside `preflight.py`, unchanged);
  `git grep -n "min(arms \* panel.cells, panel.pool)" -- promptpotter/application/optimizer_manifest.py` 1 -> 0 and the
  term is in `Selector.parent_read`'s default; the unrun arm reads `("unmeasured", None)`; `--against` UNMOVED as above.
- **Done when**: each link's fact red then green (link 2 by its proof), the greps above, `python scripts/gate.py --changed`
  green except landing-owned files (`scripts/complexity_ledger.py::BASELINE`, the generated spec and types, keys,
  `CHANGELOG.md`, debt and roadmap rows), and equals-main per link.
- **Rows it closes**: "An arm no campaign measured is priced at a bound that bounds no round" (link 1); "The walk bound's
  pool term is the optimizer's, not its selector's" (link 2); "A round's origin-panel reads are unbounded before the
  walk" (link 3, by its decision: name it in the report so the operator can overrule). **Report for the landing**: the
  roadmap's "INVESTIGATE — a CAPO arm is admitted on its arm walks' bound" sentence "an unmeasured arm still reads the
  bound" turns false at link 1.


The survey's reading for links 4+:

#### U7. One builder per bench row (RUNS residue)

- `MemberRows(` is built at `scoring/paired.py::RoundPairs.member` l.97–117, `bench/held_out.py::verify_member`
  l.134–157, `bench/line.py::_bench_member` l.321–340, `evidence/read.py` l.601 (4/4 (m)).
- `PassGradedRecord(` at `held_out.py` l.384, l.442, l.529 and `line.py` l.575 (7/5 (m) with imports).
- An individual's rows over a line are folded at `domain/round.py::InRunCells.sheet`, `scoring/closed_rounds.py::LineCells.sheet`
  l.56–58, `held_out.py::read_verify.folded` l.205–206, `bench/node_context.py::own_rows` l.118–123
  (`individual_cells\(` 4/4 (m)).
- `read_pair` is wrapped three times (`RoundPairs.read`, `line.py::pair_on_bench`, `held_out.py::verify_reading`).
- `evidence/head_to_head.py::_read` l.559–656 calls `bench_line` and then reads `live_cycle`, `drawn_partition`
  and `LINE_SPEND` again.
- **Seam:** `83967b2b4`, `f2eb5d4f7` (the scorer derives from the resolution). **Counted:** [est] −70 / +20.
  **Wipes:** none. **Risk:** these files took the x19 landing (in BASE); re-read them there.
