# x15-decided: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`0eb93b7e2` or later). It carries wave 1 (READS, RECS, OPT,
REFUSE, TERM, WORLD, GATE), x13-fold, x13-author, KEY, KERN and PAGEUI. Read `git log --oneline -12
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § DECIDED-2 and § HELDARM below and `common.md`; where they differ, this brief wins. § DECIDED-2 and § HELDARM was re-read at `0eb93b7e2`: a count or
def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/wallet_store.py`,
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
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Four other chains build beside you** (ADMIT, DECIDED, CANDUI, FEED and NODEUI, minus you). They share only
  these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `optimizers/capo/members.py` | ADMIT `BlocksKnobs`, `ShotCrossover` · DECIDED the elected reading (`elects_on`) |
| `application/optimizer_contract.py` | DECIDED `RankingSelector.select`, `Ranking` · ADMIT one check at the `draws` validation |
| capo, gepa and levi manifests | ADMIT the `reasoning_effort: none` pins · DECIDED nothing |
| `webapp/components/node-surface/SnippetLibrary.tsx` | NODEUI alone (CANDUI leaves `FACET_LABEL`) |
| `application/hierarchy_listing.py` | CANDUI `candidate_lines`, the spawn rows · DECIDED `_bench_row` · FEED `store_version`, `entries_version` |
| `domain/cycle_state.py` | FEED `_fact` / `last_at` · DECIDED the `BenchReading` holder (l.~1080) |
| `domain/dashboard_rows.py` | CANDUI `LineArm`, `SampleCoverage`, `SampleRounds` · DECIDED the `BenchReading` join |
| `webapp/components/compare/channel-parts.tsx` | DECIDED the bench reading · CANDUI nothing |
| `webapp/lib/api/types.ts`, `scripts/build_ts_types.py` | NODEUI `Variant` / `L1Variant` · others none |
| `application/cycle_reads.py`, `application/read_params.py` | FEED its stamp rows, `feed_versions`, `_store_stats` · NODEUI none |
| `tests/test_world_edges.py`, `tests/test_scoring.py`, `tests/test_archive.py` | each chain appends facts under a heading of its own |

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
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

Push `arc/x15-decided` and the report as `out/x15-decided-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § DECIDED-2. Every selector files the reading it decided on
- **Fact, owner** (m, 0eb93b7e2): `domain/round.py::Election.deciding_pair` l.118. Only `potter/election.py` l.229 files
  it (`deciding_pair=` in capo/gepa/levi: 0 (m)). The three share ONE builder, `optimizer_contract.py::RankingSelector.select`
  l.889-915 (its `Selection(...)` sets none; `Selection.deciding_pair = None` l.770): the owner, so it is edited, not only
  the holders `capo/members.py` l.424 `PopulationSelector.rank`, `gepa/members.py` l.264 `Pareto.rank`,
  `levi/members.py` l.379 `MapElites.rank` (`elects_on` l.432/271/388, no pair). `Ranking` l.874 may carry the pair.
  Readers: `ansi.py` l.230-253, `phase.py` l.137, `dashboard_rows.py` l.621, `potter/escalation.py` l.295,
  `potter/dispatch/injections/layer_state.py` l.322.
- **Link 1**: as before. (m) `Election.vs_reference` (filled `runner/measure.py` l.457) already holds every arm over the
  parent as a `PairedReading` (`ReadPair | UnreadPair`, the typed non-pair exists), but it is the race's pairing, not the
  cells the ranking decided on: reusing it for a mean-ranked crown is the fabricated pair. **Decided:** a crown no pair
  decided (capo's mean rank, gepa's Pareto, levi's MAP-Elites) files the existing `UnreadPair`, naming the rule it ranked
  by (add that field to `UnreadPair` if it has none); no new type, never the race's pairing.
- **Link 2**: `domain/round.py::Round.ranked` l.288-298 still has `is_partial=reading.end == "skipped"` (m: 1 hit; `arms.py`
  `CutKind` "skipped" is an operator cut). `ArmReading.walked_short` (`arm_reading.py` l.313) is served and true for
  `eliminated` AND `locked_in`; `ArmSamples` (l.119) has no short flag (`own < expected` is the test). Caution: a
  locked-in race winner is short too, so it ties with an eliminated child and only `is_leading` or composite separates them.
  **Decided:** partial = short of its own walk (`own < expected`) and not `locked_in`: a winner that stopped by winning
  never ranks as partial. A fact holds both: the eliminated short child ranks below the full arm, the locked-in winner stays first.
- **Link 3**: DROPPED (`ansi.py` l.220 already prints `composite_fitness=`).
- **Fact test, red at base**: (a) the count `git grep -c deciding_pair -- promptpotter/application/optimizers` is 1 file
  (potter only) and a levi/capo/gepa crowned round has `election.deciding_pair is None` (test in `tests/test_scoring.py`
  beside l.5487); target: not None, or the typed non-pair. (b) `Round.ranked()` on a fixture with an eliminated child
  (end `eliminated`, own < expected, higher composite) and a full-walk measured arm below it: base ranks the child first.
- `+30 / −15` [est]. Wipes: `round_closed.election` for the three members; re-key capo, gepa, levi (with ADMIT's).
- **Owns**: `optimizer_contract.py`, the three `members.py`, `domain/round.py`, `domain/arm_reading.py`, `tests/test_scoring.py`.
  Collides: `capo/members.py` (ADMIT, in the head's table); `optimizer_contract.py` (check ADMIT/KERN edits, not in the table).
  No read-only file touched.

## § HELDARM. A held-out reading names the arm it graded (what REELECT must add)
- (m) `domain/bench.py::BenchReading` l.179-206 carries `round`, `sp_hash`: no arm name, no re-election mark.
  `bench/line.py::_adopted` l.217-224 takes `rr.head`, the re-elected arm included: still the right arm. (m) The pass
  already names it: `BenchPass.arm` is an `ArmName` (key, round, label; `domain/verification.py` l.30), and
  `_read_pass` l.172 builds the reading from `bench_pass`, so `arm` is copied, not derived; `round` then duplicates
  `arm.round` and goes. The `Reelection` is the round's (`Election.reelection`), not on the pass: it is read from the
  round `_adopted` returns.
- **Change**: as before; the held-out row is `hierarchy_listing.py::_bench_row` l.167 (not in `bench/line.py`), plus
  `views/render/primitives.py::bench_readout` l.37. Holders of `BenchReading`: `dashboard_rows.py` l.577-627 (joins the
  reading to an arm by `sp_hash`: becomes the key), `dashboard_fold.py` l.495, `cycle_state.py` l.1080,
  `webapp/components/compare/channel-parts.tsx` l.83. Red at base: `BenchReading.model_fields` has no `arm` or
  `reelection` (test in `tests/test_scoring.py` beside `_check_bench_row` l.2257): on a re-elected fork the reading
  names "C11.3" and "re-elected by L2". `+12 / −2` [est]. Wipes: `bench_scored` reshapes.
- **Link 2, rides the same wipe** (debt row `code-debt-cleanup.md` l.706). (m) `pair_on_bench` calls: 3 in `bench/line.py`
  (l.443, 479; def 332), 1 in `evidence/head_to_head.py` l.544 (`_read_alike`, via `_read_apart` l.498, once per
  request, per pair on one `bench_set`). Same change. Red at base: a spy on `head_to_head.pair_on_bench` counts 1 for two
  entries sharing a bench set (target 0; a test in `tests/test_scoring.py` beside l.4391). **Decided:** the banked pair
  files in the archive under the bank both passes measured (the archive is filed by dataset, never by campaign;
  `store/CLAUDE.md`), so either campaign's later read finds it.
- **Owns**: `domain/bench.py`, `domain/records/passes.py`, `bench/line.py`, `hierarchy_listing.py`, `render/primitives.py`,
  `dashboard_rows.py`, `dashboard_fold.py`, `cycle_state.py`, `evidence/head_to_head.py`, `channel-parts.tsx`,
  `tests/test_scoring.py`. `webapp/lib/api/types.generated.ts` is the landing's: report the edit. Others: none in the head's
  read-only list or its four shared test files.
