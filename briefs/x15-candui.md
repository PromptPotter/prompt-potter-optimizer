# x15-candui: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`0eb93b7e2` or later). It carries wave 1 (READS, RECS, OPT,
REFUSE, TERM, WORLD, GATE), x13-fold, x13-author, KEY, KERN and PAGEUI. Read `git log --oneline -12
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § CANDUI below and `common.md`; where they differ, this brief wins. § CANDUI was re-read at `0eb93b7e2`: a count or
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

Push `arc/x15-candui` and the report as `out/x15-candui-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § CANDUI. The Candidates card and charts print served rows
(Re-read at `0eb93b7e2`; (m) = measured there. Landings since touched `hierarchy_subtree.py` (descent folds `_descents`/`measured_before`, not the
candidate build l.~650) and `domain/hierarchy.py` (an import only); no link's def moved.)
- **Owner** (m): `application/served_dashboard.py::served_dashboard` (`line_arm`, `SampleCoverage.of`, `overlap_line_round/_n`),
  `domain/dashboard_rows.py` (`LineArm`, `LiveCandidate.open_cells`, `SampleCoverage`, `SampleRounds`), and, for the tree,
  `hierarchy_listing.py::{candidate_lines,cycle_entry (spawn, l.~309)}` + `hierarchy_subtree.py` (the `HierarchyCandidate` build, l.~650-690),
  `domain/hierarchy.py::{CycleSpawn,LensShift,CandidateFacts}`. `ARM_END_INFO`/`ArmReading.end`/`walked_short` already exist
  (`domain/arms.py`, `arm_reading.py`): read them, never edit (NODEUI reads the same).
- **Owns** (m): `webapp/components/candidates/{useCandidatesModel.ts,useCandidateBars.ts,SampleSetControl.tsx,Forest.tsx,
  DendrogramStrip.tsx,FitnessRankSummary.tsx,lineage-tree.ts,series.ts,CandidatesCard.tsx,FitnessChart.tsx}` (`lineage-tree.ts` is under
  `components/candidates`, not `lib/derivations`; `series.ts`/`FitnessChart.tsx` hold `count`/`inFlightIndices`), `webapp/lib/derivations/candidate-views.ts`,
  `webapp/lib/types/candidate.ts` (`openCells`), `webapp/app/styles/domains/candidates.css` (`.ss-cell.everywhere`, `.cand-dendro-dot.eliminated`),
  the served defs above, and their tests
  (`components/candidates/__tests__/{Forest,lineage-tree,FitnessChart,series}.test.*`, `lib/derivations/__tests__/candidate-views.test.ts`;
  python in `tests/test_archive.py`, which holds the hierarchy/dashboard tests; not one of the four shared files).
  Collides with another chain: `hierarchy_listing.py` (FEED `store_version`/`entries_version`/`cycle_entry` l.~361, `list_hierarchy`;
  DECIDED `_bench_row`): edit only `candidate_lines` and the spawn rows, in your own hunks. No read-only file is edited.
- **Greps** (m, `webapp/components`): `openCells\.length|everywhere` 4/2 (unchanged); `roundCount|r\.round === lineRoundNum` 3/2
  (Forest 281, 309; `useCandidateBars.ts:27`); `"eliminated"` 1/1 (`DendrogramStrip.tsx:97`; l.92 is the unquoted twin);
  the fourth re-cut to `\?\? PLACEHOLDER` over `components/candidates` (`FitnessRankSummary.tsx:35`); the old wide cut
  meant nothing. New: `TRIGGER_GLYPH|DIRECTION_GLYPH|spawn\??\.(trigger|direction)` 7/2.
- **Links**: (1) KEPT. `LineArm.open_cells` is served, but the client counts it (`useCandidatesModel.ts:112` `inFlightIndices`, carried as `CandidateBar.openCells`)
  and compares `seen === of` (`SampleSetControl.tsx:47`): serve the in-flight flag on the arm and a per-sample `everywhere` on `SampleRounds`; both go. Server holders
  of `open_cells` (`served_dashboard.py` 386-402 `SampleWalk`, `dashboard_fold.py` 113-139/598-612) stay if they still read it.
  (2) RE-POINTED, half true: figures are already `Worded` rows (`figureOf(cycle,"state"|"selection"|"lives")`), so only `trigger`/`direction`
  remain: `CycleSpawn` carries bare enums and the client words them (glyph tables in `lineage-tree.ts:239-249`, `steered`/`supersede` sentences in `Forest.tsx:299-304`); serve them as a `Said`
  on the cycle, and the round count `Forest.tsx:281` as a served figure. (3) KEPT, re-pointed: the end IS served (`ArmReading.end`, `walked_short`, `ARM_END_INFO`
  with label/sentence) and a `verdict` tag exists (`arm_verdict`, l.654), but the strip ignores both and titles every unselected arm "eliminated" (`DendrogramStrip.tsx:86-97`), and
  `candidate_lines` still says "proposed and measured" for a refused arm (`CANDIDATE_STANDING_INFO`): serve the end as a candidate `Said`, the strip prints it. "Measured" is no `ArmEnd` (end null): a served word
  for it comes from the verdict. (4) KEPT: `LensShift` serves addresses and counts; `FitnessRankSummary.tsx` words "top fitness flips A → B", "moved up", and `labelOf(...) ?? PLACEHOLDER`: serve the lines with labels.
  `FACET_LABEL` (the snippet library's four facets) is NOT this chain's: the library read is NODEUI's, which serves facet words or leaves the closed constant. Leave `SnippetLibrary.tsx` untouched.
  (5) KEPT, narrowed: the EP 08 UI-E is CLOSED (`_bench_row` l.172-178 always states "n of N rows, stopped short"); UI-F stands: `Forest.tsx` title prints a level with no n, the `bench` series in `series.ts:99-105` has no `count`, and the overlap
  join `history.find(r => r.round === lineRoundNum)` re-derives what `overlap_line_round/_n` name: serve each level's n and `walked_short` beside it (the client already reads `walked_short` in `partialPanel`, `series.ts:137`).
- **Red at base** (m): the four greps above nonzero (green: 0 for greps 1-3 and the new 7/2; 0 `?? PLACEHOLDER` in `candidates/`). Tests to write: (L3) python in `tests/test_archive.py`: an arm with `end="refused"` has a `candidate_lines` row naming
  `ARM_END_INFO["refused"].label` (at base its only line is the standing sentence); webapp `Forest.test.tsx`/DendrogramStrip: a refused arm's title reads "refused", at base "eliminated". (L1) a `SampleRounds` for a sample seen in every round serves it. (L5) a walked-short arm's node title carries n of N.
- **[est]** package `+50 / −10`, webapp `−200`. **Deps**: READS landed (same served files; its re-key of `hierarchy_subtree.py` is in the tip). **Wipes**: none (no on-disk shape).
