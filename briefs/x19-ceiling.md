# x19-ceiling: wave 5 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`f2eb5d4f7` or later). It carries waves 1-3 (READS through NODEUI,
LEDGER, SCHEMA, ACCT, L4MENU, ENVDOOR links 1-2, SMALL, CONN, BENCHROWS, SNIPFORK). Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § CEILING below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at
the commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own, numbered after the file's last `# N.` section and with no chain id in it. A leg change in
  `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs it; name it in the report.
- **Two other chains build beside you** (UNREAD, SCORER and DBPAY, minus you). They share only these files, and each
  touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/read_params.py` | UNREAD `CycleEventsParams` · SCORER `DatasetCellsParams.logged` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_identity.py` | SCORER its four named lines only |
| `tests/test_{world_edges,scoring,connectors}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § CEILING outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x19-ceiling` and the report as `out/x19-ceiling-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

The section below was read at `00bfbb4f8`. In BASE since: UNREAD moved `round_cells_ceiling` out of
`DashboardFacts` into `LiveDashboard` (a fold input, never served) and SCORER moved the session's
scorer; re-read every line number at BASE before you edit.

## § CEILING. A round's cell ceiling is a bound, or it stops claiming to be one
- **Fact** (m, at `00bfbb4f8`): `optimizer_manifest.py::round_cells_ceiling` (l.378) says "the most cells one round buys",
  but on the offline world a round BUYS more: potter `rebased` 8 of 9 rounds (max 121 > 80), potter `skipped` 83 > 80,
  `controlled-bare` forks 97 > 80, the example plugin 4 of 4 (85 > 60); a walk's cells exceed it more widely (potter
  straight 88 > 80, capo-pobb a-a 130 > 125). Source: the BENCHROWS report (`git show origin/out/x17-benchrows-report:report.md`,
  "Rows to file" 3 and the Appendix's `bought_within_ceiling`) and the roadmap row "INVESTIGATE — a CAPO arm is admitted on its
  round CEILING" (`docs/specs/roadmap.md` l.85, § bench — head-to-head rows). The number counts one thing: arms x panel plus
  the parent's reads past theirs (`_walk_ceiling` l.382: `walk_arms(walk) * panel.cells + min(read, panel.cells)`).
- **What a round buys beyond it** (read at the tip, m): `application/runner/measure.py::measure_population` l.369-384 reads
  every member (each arm past the coverage floor, and the parent) on the ORIGIN PANEL cells its draw left
  (`read_origin_panel` l.110: `gaps` per member), and `measure_overlap` (l.~190-250) tops up every best-line step and every
  `panel_triggers` member of earlier rounds on it too (`owed`). The panel is `origin_panel(...)` (`domain/origin_panel.py`
  l.319): up to `size` cells PER BENCHMARK, `size` = `CampaignConfig.origin_panel_cells` (`campaign_config.py` l.291), else
  `round_cells`. Those rows close as `RoundClosedRecord.panel_cells` (`records/rounds.py` l.46), beside `cells` (the arms'
  own walks). The ceiling reads none of it. The terms: (a) the arms' and parent's walks, counted; (b) the members' own
  draw gaps on the panel: boundable only with `origin_panel_cells` and the benchmark count, which `SelectedOptimizer`
  (built from `config.optimization` alone, `select_optimizer`, 10 callers in `promptpotter/` (m)) never holds; (c) the line
  steps and fired members topped up: they grow with the round's index, which no admission knows (`Budget.rounds` may be
  `None`, `domain/spend.py` l.207; `head_to_head_price.py::_search_bought` raises on a budget that bounds no round).
  A rebased or re-entered round re-reads off the archive (`replayed`, not bought) except where its panel moved, so it is
  (c), not a separate term [U: the red's split in link 1 decides].
- **Owner**: `optimizer_manifest.py::SelectedOptimizer._walk_ceiling` (l.382) under `round_cells_ceiling` (l.378, the only
  def that computes the number; it did not move). Readers (m, `git grep -n round_cells_ceiling 00bfbb4f8 -- promptpotter
  tests scripts`: 11 hits in `promptpotter/`, 3 in `tests/`, 0 in `scripts/`): `preflight.py` l.91 (`check_cap_funds_round`:
  `cells = selected.round_cells_ceiling(search)`, `need = cells * price`) and l.119 (`check_search_split_holds_round`: `> 0`
  only), `head_to_head_price.py` l.293 (`per_round`, basis `"ceiling"`), `initialization/wiring.py` l.287
  (`RunWiringRecord(round_cells_ceiling=...)`), `domain/records/run_wiring.py` l.75 (the field), `domain/dashboard_fold.py`
  l.214, 280, 292 (a served-key list), 588 (`most = s.round_cells_ceiling`, the live cells-in-flight bound), `tests/factories.py`
  l.753, `tests/test_spend.py` l.2235, 6682, the docstring `optimizer_contract.py` l.809. Generated, landing-owned: `openapi.generated.json`
  (2), `events-asyncapi.generated.json` (2), `webapp/lib/api/types.generated.ts` (1), `webapp/lib/served-values.generated.ts` (1).
- **The field is READ and must not be deleted**: `RunWiringRecord.round_cells_ceiling` is read by `dashboard_fold.py` l.588,
  `preflight`-side admission through the def, and by the invariant below. Another chain (UNREAD) deletes unread served
  fields: this one is not on its list; a rename here is this chain's, never a delete.
- **Never enforced in the loop**: the number informs admission and price; no walk is cut by it (that would move decisions).
  Equals-main therefore holds on every leg by construction.

- **Link 1 (the red: `bought_within_ceiling`)**: add the invariant to `scripts/offline_run.py::INVARIANTS` (l.2629, append
  only: another chain appends there; add yours as the last entry), per the BENCHROWS appendix but yielding the SPLIT:
  per `round_closed` with `round > 0`, bought = `sum(not replayed)` over `cells` (arm walks) and, separately, over
  `panel_cells` (origin-panel reads), compared with the last `run_wiring`'s `round_cells_ceiling`; the message names both
  (`r{n} bought {walk}+{panel} > {ceiling}`). No code under `promptpotter/` moves in this link.
  **Fact (red at BASE):** the legs named in the Fact (potter `rebased`, `skipped`, `controlled-bare` forks, the example
  plugin) yield a line each. The split settles the [U] above: if any leg's `cells` alone exceed the ceiling, link 2 counts
  that term; if only `panel_cells` do, link 2 is empty and link 3 is the whole fix. Est. +20/-0.
- **Link 2 (count what the walk's own members buy, where it is boundable)**: for each walk-side term link 1 shows over
  the ceiling (a race catch-up past the draw, the parent's catch-up read, a block-rounded draw: `DrawSize.block_size`),
  `_walk_ceiling` counts it from what it already holds (`panel`, `walk`, the selector's and proposers' `parent_read`);
  each such term is at most `panel.cells` per arm, so it is boundable. Never a margin factor, never a clamp in the loop.
  **Decided:** the origin-panel reads (b) and (c) are NOT counted: they depend on `origin_panel_cells`, the benchmark count
  and the round's index, which a def of `(selected, search)` cannot hold; widening the signature would put a config knob
  beside the sampler's ask (a second mechanism) and still leave (c) unbounded. **Fact (red at link 1):** a unit fact in
  `tests/test_spend.py` under a heading of your own, built on `tests/world.py` (as the BENCHROWS fact at l.~6650 is): a
  round of the potter and capo worlds whose `sum(not replayed over cells.values())` is at most `round_*_ceiling` for every
  closed round. Est. +6/-2, or 0 where the split shows no term.
- **Link 3 (the name says what it is)**: because the origin-panel reads stay outside, the number is the bound on the round's
  ARM WALKS, not on the round. **Decided:** rename the def and the field `round_cells_ceiling` to `round_walk_cells_ceiling`
  (grep the new name for a collision first: `round_walks`, `round_cells`, `round_panel` exist and mean other things), with
  the docstring "the most cells one round's arm walks and the parent's reads buy on the panel; the origin-panel reads
  that follow are priced by what ran, never bounded here". The invariant is rescoped to the arm walks (`cells` only);
  the `panel_cells` bought is not asserted (it is unknown before the walk, so no number stands for it). In
  `preflight.py::check_cap_funds_round` (l.78, yours): the refusal reads "the cap funds not even the round's arm walks"
  (its docstring and `need`, no new field on `CapUnderRound`: `domain/phase_acts.py` l.132 is read-only, report any wording
  there that still says the round); l.119 follows the rename. The head-to-head price (`head_to_head_price.py` l.293): an
  arm no campaign has measured is priced at a figure that is NOT a bound on a round, so its price should read `None` past
  what was measured. **That is not built here** (the file is out of Owns): report the line, `per_round=` at l.293 and
  `rounds_basis="ceiling"` at l.~311 (the `ArmPrice` basis would read `"unmeasured"` and `usd`/`search_cells` `None`).
  **Decided (exception, identifier re-points only, no price logic):** the rename forces one-token edits at
  `head_to_head_price.py` l.293, `tests/test_spend.py` l.2235 and `tests/factories.py` l.753, and the 4 sites in
  `dashboard_fold.py`, `run_wiring.py`, `wiring.py`, `optimizer_contract.py`; without them nothing imports. Name each in the
  report. **Fact (red at link 2):** `git grep -n "round_cells_ceiling" -- promptpotter tests scripts` is empty and the
  `bought_within_ceiling` rescoped invariant holds on every leg. Est. +8/-8 over ~14 sites, plus the three generated files
  the landing regenerates (`openapi.generated.json`, `events-asyncapi.generated.json`, `types.generated.ts` /
  `served-values.generated.ts`).
- **Wipe:** link 3 renames a `run_wiring` field, a persisted shape (the ledger line `run_wiring`): it wipes run data, with
  no reader of the two names. Count first: `ls .promptpotter/projects/*/campaigns`; name the count in the commit; the
  landing key (`application/maintenance/landing_key.json`) is regenerated. Links 1-2 wipe nothing.

- **Owns**: `scripts/offline_run.py` (the `INVARIANTS` tuple and your function only), `application/optimizer_manifest.py`
  (`round_cells_ceiling`, `_walk_ceiling`: 2 defs), `application/preflight.py` (`check_cap_funds_round` l.78-103 and l.119,
  the exception), `application/initialization/wiring.py` l.287, `domain/records/run_wiring.py` l.75,
  `domain/dashboard_fold.py` (4 hits), `application/optimizer_contract.py` l.809 (docstring), `tests/factories.py` l.753,
  `tests/test_spend.py` (add under a heading of your own; l.2235 and l.6682-6687 are the exception's lines: l.6684-6687 assert
  measured cells below the ceiling and price an unmeasured arm on basis `"ceiling"`, which the rename follows; the
  `held.cells < ceiling` vacuity guard stays true), and one token at `application/head_to_head_price.py` l.293.
  Read, never edited: `domain/phase_acts.py`, `application/runner/measure.py`, `domain/origin_panel.py`, `domain/records/rounds.py`.
- **Deps**: none upstream. Collides by file with: UNREAD (`dashboard_fold.py`, `run_wiring.py`, a served-field list at
  `dashboard_fold.py` l.292: keep your field out of any deletion list), SCORER/WALKEND/ENDINGS where they touch
  `scripts/offline_run.py` (append-only `INVARIANTS`), `tests/test_spend.py` and `dashboard_fold.py`. Order: link 1 lands before
  anyone appends after it only by position in the tuple, which is order-free.
- **Re-test**: `git grep -n "round_cells_ceiling" -- promptpotter tests scripts` is empty and
  `git grep -n "round_walk_cells_ceiling" -- promptpotter` names the def, its 4 readers (`preflight` 2, `wiring`, `dashboard_fold` 4,
  `head_to_head_price` 1) and the field; the offline run's invariants pass on every leg (`python scripts/offline_run.py`, your
  leg set per `docs/developer/offline-run.md`); `bought_within_ceiling` red at BASE on the four named legs.
- **Close** the roadmap row "a CAPO arm is admitted on its round CEILING" as: admission reads the arm walks' bound, named as
  such, and the unmeasured arm's price reads unknown (the reported `head_to_head_price.py` line). **File**: "the origin-panel
  reads (`panel_cells`) of a round are unbounded before the walk; root: `origin_panel_cells`, the benchmark count and the
  line length are not on `SelectedOptimizer`; re-test: `price-head-to-head <plan.yaml>` against a finished cycle's
  `rounds/round_NNNN.json` `panel_cells`."
