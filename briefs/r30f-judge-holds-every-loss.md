# r30f: the judge holds every loss an edge fact held, and the suite's wall is proven work

**Model: Sonnet.** **BASE: 7f99a0a37**, the release/next tip. Every `file:line` below was read at `d34d53dd2` (the tip
being landed): recount each at your base and cite ledger rows by their bold title. `briefs/common.md` binds you;
where this brief differs, this brief wins. **It differs in five places:**
1. THE HOLDOUT IS YOURS here. This chain's whole purpose is to change the judge (`tests/journeys/served_leg.py`,
   `scripts/offline_run.py` leg rows and knobs, `scripts/gatehouse/`, `scripts/gate.py`, `equals-main`). You edit them
   only through the hunks the links below name, each hunk named in its commit body.
2. TWO COMMITS A LINK, in this order: **A** the judge gains the check (green at `7f99a0a37`'s tree, red under the link's
   falsifying edit); **B** the edge fact it replaces is deleted, with the docs that cited it. A never deletes a fact;
   B never adds a check. Nothing else moves before A is pushed.
3. A link's **falsifying edit** is run, never described: apply the one-line edit to engine code, run the check, copy
   the red line into the report, revert (`git checkout -- <file>`), and show `git diff --stat` empty before you commit.
   The edit is never committed. A check that stays green under its edit is not done: it stops that link.
4. No paid call, no live server. No new test function but the ones a link names (an invariant has one fact in
   `tests/journeys/test_served_leg.py`, the judge's own shape).
5. The co-author line names the model you run as.

**FRESH BUILD:** `git fetch origin && git checkout -B arc/r30f 7f99a0a37`; if `origin/wip/r30f` exists, continue from it.
**Not landed:** `git log --oneline --grep "r30f" origin/release/next` prints nothing. If it prints a line, stop.
ENV as `common.md` (uv pin, `npm ci` in `webapp/`). The gate: `python scripts/gate.py`; the venv is the repo's.

> ## READINGS ARE OWED, AND THEY ARE THE LAST LINK (Link 9)
> Two predecessors (r30d-2, r30d-4b) ended with readings untaken. **Link 9's checklist is at the end of this file and
> is part of "done".** You may not push `arc/r30f` as final, write the report, or say "R30 closes" until every row of
> that checklist reads TAKEN with its command and number, or is named NOT TAKEN **in the first line of the report**
> with the reason. Read Link 9 now, before link 1, so that nothing you build breaks a reading (the new leg, the new
> invariants and the lint change the suite's wall and the legs the store holds).

## ROOT IT CLOSES
**R30 · The gate and the suite cost only what they guard: a check keys on the blobs it reads, and a test exists only
where the charter admits one** (`docs/specs/code-debt-cleanup.md:600`). Its rows (both stand at `d34d53dd2`):
- **The judge misses losses an edge fact holds today** (`:621–637`): eight fixes; this chain builds seven (links 1 to
  6 and 8, each its own link, in the row's order). **Link 7 (`equals-main` always reads derived money, `--derived`
  deleted) is OUT of this chain** (operator decision): it waits on R29's row "`potter/l4-pin`'s derived digest moves
  with load", which chain r29d closes first; a one-link follow-up lands it after. **R30 therefore stays PARTLY after
  this chain, with that one bullet standing.** Link numbers stay as the ledger reads them: there is no Link 7 below.
- **The suite's wall is work, not waiting** (`:608–620`): code-complete; Link 9 takes its owed readings, no code unless
  a reading fails.

**The file set (every file this chain may edit; a holder outside it is cut, one line under "rows to file"):**
`tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`, `tests/journeys/test_potter_wire.py` (deleted),
`tests/journeys/conftest.py` (one docstring cost, Link 9 only), `tests/edges/test_fork.py`,
`tests/edges/test_admission_holds.py`, `tests/edges/test_measurement_log.py`, `tests/edges/test_optimizer_members.py`
(trimmed to the one assertion nothing new reaches, Link 5), `tests/rules/test_row_policy.py`,
`tests/rules/test_scoring_formula.py`, `scripts/offline_run.py`
(`run_one`, one leg's runner, `potter_legs`, `leg_flags`, two criterion constants), `scripts/build_specs.py`,
`scripts/matcher_verdicts.py` (new),
`scripts/complexity_ledger.py` (`BASELINE` only), `promptpotter/application/optimizers/potter/dispatch/schemas.py`,
`promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py`,
`promptpotter/application/optimizers/race.py`, `promptpotter/application/optimizers/gepa/members.py` (only if it reads
`bar_test`), `webapp/eslint.config.mjs` and the eleven webapp files of § Link 6,
`webapp/components/candidates/__tests__/series.test.ts` (one fact deleted), `docs/specs/matcher-verdicts.generated.json`
(new, generated), `docs/developer/offline-run.md`, `docs/operations/gate-readings.md`, and these ledger hunks only
(named in each commit body): `docs/specs/code-debt-cleanup.md` § R30 and its table row (`:51`), and R27's probe
citations (`:48`, `:515`, `:630`).

## Decisions made once, binding every link (operator's charter: `tests/CLAUDE.md` § When a test exists)
- **An assertion goes when the new check reaches it, never before.** The row names an edge fact; the fact may hold
  assertions beyond the loss the row names. For each fact: list every `assert` in it (the census below does), name for
  each the check that now reaches it, and delete exactly those. A fact left with no assertion is deleted whole; a fact
  left with some **keeps them, trimmed, and the report says so under that link**. Never delete an assertion nothing
  reaches, to make the row read closed.
- **A new invariant runs on EVERY leg** (`tests/journeys/conftest.py:97–121` applies each `rule` to each root); the
  `legs` tuple of its `Invariant` only names the legs that feed it a case, so none holds it vacuously. It must yield
  nothing on a leg with no case, and print nothing.
- **An invariant never compares two folds** (`served_leg.py:3`): it reads ledger lines and archive rows raw.
- Complexity ledger: this chain adds three facts (one per new invariant) and deletes more (§ census). After each
  link's B commit run `python scripts/complexity_ledger.py`; where a row rose, `--rebaseline` in that commit and put
  the reason in its body. Never raise a ceiling without the reason.

## Census (first, at `7f99a0a37`, before any edit; each number into the report)
1. `git grep -c "^def test_" -- tests/journeys/test_served_leg.py` (12 at `d34d53dd2`); `git grep -c "Invariant(" --
   tests/journeys/served_leg.py` (13: the class and 12 rules).
2. `python scripts/complexity_ledger.py`: `test_lines`, `test_facts` (BASELINE `scripts/complexity_ledger.py:106–107`
   reads 17579 and 224).
3. `git grep -cE "\?\? 0" -- 'webapp/*.ts' 'webapp/*.tsx'` prints 13 lines in 11 files at `d34d53dd2`.
4. (Link 7's census is out with it: no `derived` line is read or edited here.)
5. Re-test of each row's fact, by name, that it still exists (a fact an earlier chain deleted is named, not planned).
6. (Out with Link 7.)
7. The legs and the readings' "before": do NOT take Link 9's readings here; take only
   `python scripts/gate.py --only offline-run` once (it builds the store at your base) and its wall.

## Symptoms (what the judge misses at base; each one a loss a deletable edge fact holds today)
1. A fork may redraw its holdout and no invariant reads it: `tests/journeys/served_leg.py:793–812` lists twelve rules,
   none over `bank_partition` lines; only `tests/edges/test_fork.py:70`
   `assert drawn_partition(store, applied) == drawn_partition(store, hop), (...)` holds it.
2. A served spend cap may read short of its book's stop count: no rule reads `ServedDashboard.caps`
   (`served_dashboard.py:274`, `CapReading` at `domain/dashboard_rows.py:243`); only
   `tests/edges/test_admission_holds.py:192–196` (`spend.used == pytest.approx(counted)`) and `:235–243` hold it.
3. A dataset log may grade a cell under a campaign's criterion that did not buy it: no leg holds two campaigns of two
   criteria on one dataset (`git grep -n "scoring" -- scripts/offline_run.py` prints nothing), so only
   `tests/edges/test_measurement_log.py:53–72` holds `measurement_log.py:349` (`if len(under) > 1: raise
   ConflictError(... code="log_criteria_differ" ...)`).
4. An unbounded array may ride the wire: only `tests/journeys/test_potter_wire.py:23–36` walks the sent requests of
   four legs for `maxItems`; the import-time check at `dispatch/schemas.py:539–554` (`_leaky`) holds descriptions, not bounds.
5. GEPA's per-arm gate bar is reachable only through a walk: `race.py:500`
   `if (test := bar_test(self._knobs, self._bars, cid, walk.taken, self.block_size)) is None:` is the one call that
   pairs an arm with its own bar, and only `tests/edges/test_optimizer_members.py:20–41` (a round opened by
   `opened_round`) reaches it.
6. `?? 0` over a served value renders an unobserved number as 0: `webapp/components/measurements/MeasurementsPane.tsx:201`
   `` `${body?.measured_samples ?? 0} measured · ${body?.unmeasured_samples ?? 0} unmeasured` `` is one; the only guard
   is `webapp/components/candidates/__tests__/series.test.ts:59` (`draws a null level blank, never 0`).
7. (Out of this chain: `equals-main` leaving derived files out, `offline_legs.py:98`; see "Not in this chain".)
8. A matcher's verdicts are pinned by hand: `tests/rules/test_scoring_formula.py:191–198` (`_VERDICTS = {("label_match",
   1): "d0894d33", ...}`), compared at `:221`; a revision bump needs a hand-typed digest.

## Owns (every def the chain edits, with every holder; recount each at your base with `git grep -nw`)
- `served_leg.py::INVARIANTS`: holders `tests/journeys/conftest.py` (`otherwise_than_filed`, `:97–121`),
  `scripts/gatehouse/optimizer_plugin.py:22` (a comment), `docs/developer/offline-run.md:72`, `tests/CLAUDE.md:41,68`.
  Each new rule is imported by `tests/journeys/test_served_leg.py:11–24` (one fact each).
- `offline_run.py::run_one` (`:605`): holders `run_child_leg` (`:2846–2849`), `run_controlled` (`:1580,1586`),
  `leg_flags` derives a flag off every keyword-only knob (`:2790–2800`); `RUN_KNOBS`.
- `offline_run.py::potter_legs` (`:2648–2692`) and `Leg` rows; `docs/developer/offline-run.md` table (one row a leg).
- `race.py::bar_test` (`:454`; the arm-to-bar pairing is already inside it, `bars.get(arm)`, `:470`; `gate_tests` adds the
  loop only): holders `race.py:500`, `tests/rules/test_row_policy.py:32,107,185,196`,
  `docs/methods/candidate-elimination.md:251`. `race.py::BeatsBarTest` (`:481`): holders `gepa/members.py:30,271`.
- `dispatch/schemas.py::_leaky` (`:540–554`, module level, deleted by nothing; the new check sits beside it).
- `tests/rules/test_scoring_formula.py::_VERDICTS`, `_HOSTILE_GOLDS` (`:53`), `_STATED` (`:55`): holders in that file only
  (`:161,165,166,168,169,214,217,218,221`).
- `webapp/eslint.config.mjs` (one new block); run by `scripts/gatehouse/web_tools.py::eslint` (check `eslint`,
  `graph.py:469`), which already keys on that config (`web_tools.py:18`), so no gatehouse edit.

---

## Link 1. A fork's partition is its parent's (`diverged/`, `rebased/`)
- **Wrong (at base):** Symptom 1. The loss: a fork that redraws its holdout reads its bench lift on rows its parent
  never held out (`test_fork.py:70–72`). `domain/records/partition.py:15` files a `bank_partition` line in the ledger a
  mint draws it in; a fork "reads its parent's off the chain" (`pipeline_resolve.py:592`, `campaigns.last(hop,
  PartitionRecord)`), so a fork's own ledger must hold none.
- **The decision:** (A) one rule `fork_stands_on_its_parents_partition(leg: ServedLeg) -> Iterator[str]` in
  `served_leg.py`, registered `Invariant(fork_stands_on_its_parents_partition, ((FULL, DIVERGED), (FULL, REBASED)))`
  (import `DIVERGED` beside `REBASED` from `offline_run`, `served_leg.py:18–36`). For each `cycle` in `leg.cycles`:
  read its `cycle_minted` line (`next(line for line in cycle.own if line["record_type"] == "cycle_minted")`, the same
  read `served_leg.py:181` makes); a cycle whose mint has `parent is None` yields nothing. For a fork, yield
  `f"{address} files a bank_partition of its own"` for each `bank_partition` in `cycle.own`; and yield
  `f"{address}'s chain holds {n} distinct partitions"` where the `bank_partition` lines of `cycle.chain`, each reduced
  to `(dataset_hash, search_ids, bench_ids, demo_ids)`, number other than exactly 1. Raw lines only; no fold. First
  print, for each of the two legs, how many forks the rule judged, and assert in the rule's feeding that at least one
  was judged on each (`yield "...held vacuously"` as `served_leg.py:512` does) so the legs are real feeders. Its fact:
  `test_a_fork_stands_on_its_parents_partition` in `test_served_leg.py`, one `_held` line like its neighbours.
  (B) in `test_fork.py::test_an_applied_scenario_forks_at_its_round_keeps_the_holdout_and_carries_its_criterion` delete
  lines `70–72` (the partition assertion) and the now-unused `drawn_partition` import (`:11`). **The fact keeps its
  other six assertions** (issuer `:69`, parent phase `:73`, claimer `:75`, trigger/cut/from_candidate `:80–84`,
  criterion `:85–88`, babysit `:93–107`): the row names the partition only and the census finds nothing else reaching
  them (`tests/edges/test_fork_mint_step.py:189` holds ask and laid config, not these). It is not deleted whole; the
  report says so.
- **Holders:** `served_leg.py` (the rule, the import, the registration), `test_served_leg.py` (one import, one fact),
  `docs/developer/offline-run.md:72` (no edit: it names no rule).
- **Probes:** `git grep -c "drawn_partition" -- tests/edges/test_fork.py` 2 → 0; `git grep -c "Invariant(" --
  tests/journeys/served_leg.py` 13 → 14. **Falsifying edit:** make a fork's mint redraw: in
  `promptpotter/application/bench/fork.py` `cut_fork` (`:100–124`), where the child's ledger is minted, file a second
  `PartitionRecord` copied from the parent's with `search_ids` reversed (one `append`). Run
  `python scripts/gate.py --only offline-run` then `python -X utf8 -m pytest tests/journeys/test_served_leg.py -k partition`:
  red on `diverged` and `rebased`. Revert.
- **Parity:** none reaches an entry point; the judge reads the legs every entry point's runs leave.
- **Keys:** none moved (`git diff 7f99a0a37 -- promptpotter/infrastructure/landing_key.json` empty).
- **Ledger:** strike the first bullet of the second R30 row.

## Link 2. A served spend count is its book's stop count (`capped/`, `unpriced/`)
- **Wrong (at base):** Symptom 2. `CapReading.of` (`domain/dashboard_rows.py:261–262`) sets
  `used = getattr(count.counted, axis)` where `count` is the book's `SpendCount` (`domain/spend.py:327`: `counted` =
  `billed + unreported + set_aside`); a cap served short of its book's count halts a run on money no door showed
  (`test_admission_holds.py:148`). `docs/developer/offline-run.md:72` already says `potter/capped/` holds "a run's total
  may pass its cap by what its calls out at its last admission bill".
- **The decision:** (A) one rule `served_cap_is_its_books_count(leg)` in `served_leg.py`, registered over
  `((FULL, CAPPED), (FULL, UNPRICED))`. For each `cycle` whose `dashboard` is a `ServedDashboard`, take the cap with
  `axis == "usd"` of `cycle.dashboard.caps.caps` (`ArmedCaps`, `dashboard_rows.py:300`). Judge only a campaign with a
  single cycle in `leg.cycles` and no `nested` lines (skip, yield nothing, otherwise: a forked or nested book needs the
  campaign's whole count, which the fact's clamped-cap block, `:247–259`, keeps). Yield where any of these fail, each
  read raw: (1) `cap.count.billed.usd_amount` equals, within `1e-6`, the sum of `price["usd"]` over the `bill`s that
  `ServedCycle.sends()` yields (it reads `chain` then `nested`; for the one cycle with no parent and no nested line
  this rule judges, `chain` is `own`) whose `price["read"]` is `"reported"` or `"rate_priced"` (`money.py:35`;
  `SpendCount.billed` is "sent and billed, or priced off the rate table", so `round_bills_as_filed`'s reported-only sum,
  `served_leg.py:366`, is NOT this one: a rate-priced send is in the cap's billed and out of the round's);
  (1b) `cap.count.unreported.usd_amount` equals the sum of the `bound.usd` of the holds (`cycle.book.holds`, keyed by
  the bill's `hold_id`) of the bills whose `price["read"] == "unread"` and whose sent tokens are above 0
  (`SpendCount.unreported`: "unpriced sends billed in tokens, each at the bound it was held at"); (2) `cap.used` equals
  `counted.usd_amount`, which equals `billed + unreported + set_aside` of `cap.count` (a self-consistency: it alone
  would pass a count short in `billed`, `unreported` and `counted` together, which is why (1) and (1b) read raw); (3) where
  the cycle's last declared stop is `StopReason.SPEND_BUDGET` (`stops(cycle.own)`, `served_leg.py:147`), `cap.used >=
  cap.armed` (the run's total may pass its cap by its calls out: `>=`, never `==`); read `SpendBook.exhausted` first
  and say whether it stops on `>=` or `>`. **First print, per leg, the four parts of `cap.count`** (`billed`,
  `unreported`, `set_aside`, `out`) and, beside them, the raw sums of (1) and (1b) per `price["read"]` class, so the
  report says which parts the legs feed. A clause (1), (1b) or (3) that disagrees with the served part on a leg at
  base **with no engine defect** (the raw read is the one that is wrong) is dropped from the rule and named in the
  report with its numbers, and the block it would have replaced **stays**. Its fact in `test_served_leg.py`.
  (B) delete from `test_the_served_spend_cap_reads_the_count_its_books_stop_reads`
  only the assertion blocks the printed parts show the two legs now reach. The priceless-cell block (`:148–196`: a
  held-bound, unpriced cell must be in the served count) is reached only by (1b), and goes only if `unreported` is
  non-zero on `unpriced/` or `capped/` and (1b) stands; the set-aside block (`:198–245`) is reached by NO clause (no
  raw read of `set_aside` is stated) and **stays**, and so does the clamped-cap block (`:247–259`, two cycles). The
  block's first lines `:130–146` (the paid bill, the vacuity assert) go with the priceless-cell block only if nothing
  after them reads them. If no block goes, that link deletes nothing and the report's line for Link 2 says "no fact
  deleted: the legs hold no unreported part" with the printed parts. The invariant still lands.
- **Holders:** `served_leg.py`, `test_served_leg.py`, `test_admission_holds.py` (`:36` imports `current_caps`: delete
  the import only if every use goes).
- **Probes:** `git grep -c "current_caps" -- tests/edges/test_admission_holds.py` 4 → the count left after B (say it).
  **Falsifying edit:** in `domain/dashboard_rows.py:262` change `used = getattr(count.counted, axis)` to
  `used = getattr(count.counted, axis) / 2`: red on `capped` and `unpriced` by (2) and (3). Second edit, the loss the
  fact names (a count short of its book's stop count): in `domain/spend.py` make `SpendCount.counted` (`:337–339`)
  read `(self.billed, self.set_aside)`, dropping `unreported`: it reds by (2) (the rule sums the served parts itself,
  so `counted` falls short of that sum) only where `unreported` is non-zero. Print whether each edit reds; where one
  stays green the report names the part no leg feeds and the fact block that therefore stays.
- **Parity:** the cap is served by the one `armed_caps` every door reads (`served_dashboard.py:416`); nothing to add.
- **Keys:** none. **Ledger:** strike the second bullet, or say it stays with the printed parts.

## Link 3. A dataset scope's cells grade under their buying campaign's criterion
- **Wrong (at base):** Symptom 3. No leg holds the case, so the invariant needs a **leg** first (the judge's
  scenario), which is this link's A1. The fact's helper `_origin` (`test_measurement_log.py:26–43`) is the model: two
  origin-only campaigns (`rounds=0`) on `DATASET`, one with `scoring = {"per_sample": f"1 - {_MATCH}", "dials":
  "tokens=0.5"}` at temperature 0.1, the other `{"per_sample": _MATCH, "per_cell": "fitness / 2"}` at 0.2 (the
  temperature keys the cells so each buys its own).
- **The decision:** (A1) a leg `CRITERIA = "criteria"`: `Leg("potter", CRITERIA, ("--criteria",), "one dataset, two
  criteria")` in the first block of `potter_legs` (`offline_run.py:2662–2665`, beside `BANKED_ARMS`, so it runs without
  `potter` rounds), a hidden flag `("--criteria", {"action": "store_true"})` in `leg_flags` (`:2809`), a branch
  `elif args.criteria: asyncio.run(run_criteria(workspace, rows=args.rows))` in `run_child_leg` (`:2838`), and
  `run_criteria` in `offline_run.py` beside `run_banked_arms` (`:1396`) running the two campaigns above through the
  same `run_campaign` call `_origin` makes, each `banked(...)`-filed as the other legs file their trace. The two
  scorings and temperatures move from the fact into constants of `offline_run.py` (`CRITERION_DIALS`,
  `CRITERION_HALVED`, each a `(scoring, temperature)` pair; `git grep -n "CRITERION_"` first, no collision), which
  `test_measurement_log.py` imports in place of its own `dials`/`_HALVED` (one home for the two criteria; the test
  already imports from `offline_run`'s scripts dir). Add its row to `docs/developer/offline-run.md`'s leg table, and the key knob to `leg_store.py` only if
  `git grep -n "BANKED_ARMS" -- scripts/leg_store.py` finds the banked leg there (it does not at `d34d53dd2`: the store
  reads `leg_table`, so no edit; verify).
  (A2) one rule `dataset_log_grades_under_its_buyers(leg)`, registered over `((FULL, CRITERIA),)`. For each dataset the
  leg holds (group `leg.stores.campaigns.list_campaigns(lifecycle="all")` by `dataset_name`, as
  `bench_counts_as_filed` does, `served_leg.py:614–617`): group its campaigns by the **raw** criterion each locked
  (the campaign's `scoring` read from its record on disk, compared as text, never through a `Scorer`; print one
  campaign's record first to name the key). With two or more groups, the dataset-scope read
  (`DatasetCellsParams(name=dataset, limit=...).answer(Caller(leg.stores))`, the sync call `test_measurement_log.py::_log`
  makes, so the rule needs no event loop) must raise `ConflictError` with `code == "log_criteria_differ"` whose
  `details["campaigns_by_scorer"]` values, sorted, equal the groups' campaign-id lists; with one group it must not
  refuse. Each campaign's own scope read (`scope="campaign"`, `campaign_id`) must serve `total_measurements > 0`
  where it has an archive row. Its fact in `test_served_leg.py`.
  (B) in `test_measurement_log.py` delete only what (A2) reaches: the `pytest.raises` block and the `named` assertions
  (`:57–60`, the refusal and its campaign-id lists) and the `ConflictError` import if unused. **The fact keeps** the
  campaign-scope reads and their equality `whole.total_measurements == halved.total_measurements` (`:61–62`; (A2)
  reads only `> 0`, never the equality, so that assertion is unreached), the whole deleted-campaign half (`:64–72`,
  which an invariant cannot do: it never deletes), and therefore `_origin` and `_log`, which it still builds its two
  campaigns with. Rename the fact (`test_each_campaign_scope_reads_and_a_deleted_campaigns_cells_are_served_ungraded`)
  since it no longer states the refusal; the report says so.
- **Holders:** `offline_run.py` (`Leg` table `:2648–2692`, `leg_flags`, `run_child_leg`, the two constants), `served_leg.py`,
  `test_served_leg.py`, `test_measurement_log.py`, `docs/developer/offline-run.md` (leg table, one row).
- **Probes:** `python scripts/gate.py --only offline-run` builds the new leg and the existing legs read `UNMOVED`
  (`python scripts/gate.py --against 7f99a0a37`, per leg). **Falsifying edit:** in
  `promptpotter/application/views/measurement_log.py:349` change `if len(under) > 1:` to `if len(under) > 2:`: the
  refusal disappears, red on `criteria`. Revert.
- **Cost, said:** the leg adds two origin-only campaigns to the offline run and a data root to `otherwise_than_filed`
  (`conftest.py:100` states "~53 s once"): Link 9 re-reads that line.
- **Parity:** none reaches an entry point. **Keys:** none (a new leg, a default-off knob). **Ledger:** strike bullet 3.

## Link 4. `dispatch/schemas.py` refuses an unbounded array at import
- **Wrong (at base):** Symptom 4. The wire of every potter node is built from four static models plus builders that
  bound lists dynamically: `l1_wire_schema.py:169` (`variants`: `minItems=maxItems=n_variants`), `:226` (`shots`:
  `maxItems: k_max`), `:237` (`targets_rows`: `rows_bound(marked)`), `schemas.py:310` (a cluster's `sample_ids`),
  `:469` (`recombinations`: `offer.children`), `:461` (`from_donor`), `layout.py:212` (a layout region), `:259`/`:273`
  (`failure_highlights`, `suggested_axes`). `edits` is bounded by its arm's `length_budget`, stated in prose
  (`l1_wire_schema.py:204–216`), the one exemption the fact makes (`test_potter_wire.py:12–20`).
- **The decision:** (A) a module check at import, in the module that emits the schema, beside the existing
  `_leaky` precedent (`schemas.py:539–554`): `_unbounded(node, at)` returning each array path of a JSON schema with no
  `maxItems` (the fact's walk, `test_potter_wire.py:12–20`, moves into the module, the `edits` key skipped, named in a
  comment). In `schemas.py` it is run, with `raise RuntimeError(...)` naming the paths as `_leaky` does, over
  `L1CritiqueOutput`/`L2ContextOutput`/`L3PlanOutput` as the builders emit them at their smallest offer
  (`critique_response_model(frozenset(range(CLUSTER_ROWS_MIN)), CLUSTER_ROWS_MIN)`, `build_l2_response_model(frozenset(),
  <the one-locus RecombinationOffer>, True, True, ("a",))`, `build_l3_response_model(terminating=True, forking=True,
  stand_on=("a",))`) and `recombinations_schema`; in `l1_wire_schema.py` it is run over `build_l1_response_schema(...)`
  called with the smallest legal arguments (one prompt node, `n_variants=1`, `marked=2`, `k_max=1`, a one-locus
  `recombination`). Name every argument you build; if the smallest legal call cannot be built at import without a
  runtime import cycle, stop this link and say which import. **One function, one home:** put `_unbounded` in
  `domain/optimizer_template.py` beside `wire_closed` (`:94`), which the two modules already import
  (`l1_wire_schema.py:23`; `schemas.py:30` imports `OptimizerResponseModel` from it), so it is not spelled twice.
  **Every import path:** both checks are module-level statements, run once per process on the first import of their
  module, whoever imports it; `l1_wire_schema.py` imports `schemas.py` (`:16`), so importing the wire module runs both,
  and `schemas.py` never imports the wire module (no cycle to add: `git grep -n "l1_wire_schema" --
  promptpotter/application/optimizers/potter/dispatch/schemas.py` prints only comments, `:116,123,133`). The gate
  reaches them with no pytest in the path: the gate check `schema-builds` (`graph.py:379`, `engine_probes.py:162–178`)
  imports every module of `promptpotter` by `pkgutil.walk_packages`, so an import-time `RuntimeError` in either module
  reds it. Each falsifying edit below must red `python scripts/gate.py --only schema-builds` (copy its red line), so
  the proof is the gate and not a test. The arguments you build must be literals in the module, none read from a
  file or the environment.
  (B) delete `tests/journeys/test_potter_wire.py` whole (its only fact), and re-point R27's probe citations
  (`code-debt-cleanup.md:48`, `:515`, `:630`) to "the import of `dispatch/schemas.py` and `l1_wire_schema.py`".
- **Holders:** `schemas.py`, `l1_wire_schema.py`, `domain/optimizer_template.py`, the deleted test, three ledger lines.
- **Probes:** `git ls-files tests/journeys/test_potter_wire.py` 1 → 0; `git grep -c "_unbounded"` over `promptpotter/`
  0 → 2 (the def and one call each in two modules: count and say); `python scripts/offline_run.py --digests` identical
  before and after (the wire bytes did not move); `python scripts/gate.py --against 7f99a0a37` reads every leg `UNMOVED`.
  **Falsifying edit:** delete `"maxItems": rows_bound(marked)` from `l1_wire_schema.py:237`: `python -c "import
  promptpotter.application.optimizers.potter.dispatch.l1_wire_schema"` raises, naming the path, and `gate.py --only schema-builds` reds with it. Second edit, for the `schemas.py` side: delete `"maxItems": offer.children` at
  `schemas.py:469`, the same two proofs. Revert each. **The one fact this deletes, `test_potter_wire.py`, also asserts
  `asked >= {the four output names}`** (`:34`): the four names are exactly the four models the import check walks, so
  that assertion goes with the file; the report says so.
- **Parity:** the schema is the engine's one wire for all five entry points. **Keys:** the wire bytes unmoved, so P
  unmoved: say `--digests` before and after. **Ledger:** strike bullet 4; R27 stays `DONE`.

## Link 5. GEPA's per-arm gate bar is a pure function; its fact is a rules row
- **Wrong (at base):** Symptom 5. `bar_test` (`race.py:454`) is pure, but the loop that pairs each arm with its own
  bar is `BeatsBarTest.cut` (`:497–513`), reachable only with a `NodeContext`; the fact (`test_optimizer_members.py`)
  opens a whole round (`opened_round`, `Router`, `cycle.emit`) to state one comparison: the weak arm (parent bar 0.1)
  passes, the strong arm (parent bar 0.9) is stopped, `check_result["parent_id"] == "p2"`.
- **The decision:** (A) a pure function in `race.py` beside `bar_test`:
  `gate_tests(knobs: BeatsBarKnobs, bars: Mapping[str, MinibatchBar], walks: Mapping[ArmKey, Sequence[GradedCell]],
  block_size: int) -> dict[ArmKey, tuple[MinibatchTested | ThresholdTested, bool]]`, holding the `for cid, walk in
  view.walks.items(): ... bar_test(...)` pairing and skipping an arm whose `bar_test` is `None`. `BeatsBarTest.cut`
  becomes `for cid, (tested, accepted) in gate_tests(self._knobs, self._bars, {c: w.taken for c, w in view.walks.items()},
  self.block_size).items():` followed by its existing replay and stop code; nothing else of `cut` moves. Then one
  rules fact in `tests/rules/test_row_policy.py` (it already imports `bar_test`, `MinibatchBar`, `BeatsBarKnobs`,
  `measurement`; `:26–32`): two arms, two parents' bars `{weak: MinibatchBar("p1", {"0":0.1,"1":0.1}), strong:
  MinibatchBar("p2", {"0":0.9,"1":0.9})}`, both walks at objective 0.5 over two cells (`block_size=2`): `gate_tests` returns
  weak accepted, strong not, and strong's `MinibatchTested.parent_id == "p2"`. Add it as a **row of the file's existing
  table** if one fits (`_gated`, `:103–109`, builds an arm's first block under a parent gate: add two `_gated` rows
  for the pair is the preferred shape); a new function only if no table fits, and say so.
  (B) in `tests/edges/test_optimizer_members.py` delete only what the new row reaches: the walk and its assertion
  (`level`, `walk`, `stops` and `assert list(stops) == [strong_child] ...`, `:36–41`), and the imports they alone use
  (`measurement`, `ArmKey`, `View`, `WalkView`, and `MinibatchBar`/`weak_child`/`strong_child` only if no line left
  reads them; keep the `bars` the gate is built with). **The fact keeps `assert race.priors == {}` (`:35`, "the gate
  paired a prior, so the bench would catch it up")**: `Test.priors` returns `{}` (`race.py:140`) and `BeatsBarTest`
  defines none today, but no check reaches a future override of it, so it is not deleted (a grep proving none today
  is not a check). Rename it `test_gepas_gate_pairs_no_prior` (its old name states the pairing, now the rules row's).
  Say in the report that the file stays with one assertion.
- **Holders:** `race.py` (`bar_test` stays; `gate_tests` new; one call site), `test_row_policy.py`, the trimmed file.
  `git grep -nw "bar_test\|MinibatchBars" -- tests promptpotter` before and after. The banking side the old fact also
  walked (`gepa/members.py:174`, `MinibatchBars(bars={proposal.individual.id: bar})` read back by the arm's id) is
  reached by every GEPA run of the offline legs: a bar banked under another key raises the `KeyError` of `bar_test`
  (`race.py:470–474`); say in the report that the GEPA straight leg ran green with it.
- **Probes:** `git grep -c "bar_test\|gate_tests" -- tests/edges/test_optimizer_members.py` 0 → 0 and `git grep -c
  "WalkView" -- tests/edges/test_optimizer_members.py` 1+ → 0; `python scripts/gate.py --against 7f99a0a37`
  every leg `UNMOVED` (GEPA's decisions did not move); `git grep -cw "gate_tests" -- promptpotter tests` 0 → 3.
  **Falsifying edit:** in `gate_tests` pass `next(iter(bars))` where it passes the arm key to `bar_test`: the new row
  reds. Revert.
- **Parity:** the optimizer's gate is the engine's, run the same through every entry point. **Keys:** none (a pure
  extraction; the equals-main line above is the proof). **Ledger:** strike bullet 5.

## Link 6. A lint refuses `?? 0` over `webapp/`
- **Wrong (at base):** Symptom 6. `git grep -nE "\?\? 0" -- 'webapp/*.ts' 'webapp/*.tsx'` prints 13 lines in 11 files.
  `@typescript-eslint/prefer-nullish-coalescing` (`webapp/eslint.config.mjs:81`) already turns a nullable `|| 0` into
  `?? 0`, so one selector over `?? 0` also closes `|| 0`.
- **The decision:** (A) in `webapp/eslint.config.mjs`, one block beside the `title-is-a-label` block (`:93–98`), no
  dependency installed: `files: ["app/**", "components/**", "lib/**"]`, `ignores: ["**/__tests__/**"]` (the test block
  at `:101–115` replaces `no-restricted-syntax` for tests, so they are outside this rule by construction),
  `rules: { "no-restricted-syntax": ["error", { selector:
  "LogicalExpression[operator='??'][right.value=0]:not(:has(CallExpression[callee.property.name='get']))", message:
  "A value the server did not serve is unknown, never 0: branch on the absence." }] }`. A **Map counter** (the left
  side calls `.get(`) is exempt: its absence is its count. The runner proves the selector parses and matches with one
  scratch file under `webapp/lib/` and removes it. The lint runs in the gate as `gate.py --only eslint`
  (`graph.py:469`) and needs no gatehouse edit.
  (B) fix the eight sites the selector now refuses, each so that absence stays absence (never a different number):
  `components/measurements/MeasurementsPane.tsx:201` (omit the "measured · unmeasured" sentence while `body` is null:
  the array above it is already `.filter(Boolean)`), `components/node-surface/NodeSurface.tsx:256` (`descriptions_open`
  read only where `tuning` is non-null), `components/node-surface/PromptFieldsEditor.tsx:167` (`own?.shots.length`
  where `own` is non-null), `components/candidates/lineage-tree.ts:88` (`barRound` returns `number | null`; its
  callers branch), `components/candidates/CandidatesPane.tsx:201` (`axis.centers[slot]` absent drops the row's centre,
  as the paired tree does for an absent slot: read `usePairedTree`), `components/criterion/Criterion.tsx:126,179`
  (branch on `m.name in weights`), `components/ui/ErrorBoundary.tsx:32` (a missing stamp is `null`, compared as
  `last !== null && ...`), `components/ui/Plot.tsx:585` (`(v ?? 0)` in a stack: a null value adds no height and the
  stack's top stays unknown for it). The five Map counters (`Plot.tsx:163`, `Plot.tsx:585`'s `stackTops.get`,
  `lib/derivations/time-ray.ts:107`, `lib/state/busy.tsx:14`, `lib/state/view-state.ts:167`) stay. Where a site's
  fix needs a type change, `npm run typecheck` is the proof. **Delete** the fact
  `webapp/components/candidates/__tests__/series.test.ts:59` `draws a null level blank, never 0` **only** if its
  falsifying edit (below) reds the lint where it reds the fact; its other assertions (`costSeries` unknown flags
  `:64`, `barPaths` counts `:67–68`) are not `?? 0` and **stay**; trim the fact to them, rename its `it` (its name
  states the null-level read it no longer holds) and say so. The lint reaches the `?? 0` spelling only, never a
  `|| 0`, a `Number(x)` or a ternary `: 0` that draws a null as 0 (`prefer-nullish-coalescing` turns only a nullable
  `|| 0` into `?? 0`): the report says so for this link, and `series.test.ts:59`'s first loop (`column(key, started)
  → [null]` for the four keys) is deleted only if the runner's second falsifying edit, `(v.withdrawn ? null :
  spec.valueOf(v)) || 0` at `series.ts:174`, also reds `gate.py --only eslint` (it does only if
  `prefer-nullish-coalescing` fires on it; otherwise that loop **stays** and the fact is not deleted). The python rows
  that read "None, never 0" (`tests/rules/test_arms.py:72`, `test_run_standing.py:112,119`, `test_fitness_fold.py:27`)
  test the server, not the webapp, and stay.
- **Holders:** `webapp/eslint.config.mjs`, the eleven files of census 3, `series.test.ts`; `webapp/CLAUDE.md` § Testing
  posture gets one sentence naming the lint (the rung-4 "a lint" the charter admits, `tests/CLAUDE.md:36`).
- **Probes:** `git grep -cE "\?\? 0" -- 'webapp/*.ts' 'webapp/*.tsx'` 13 lines → 5 (the Map counters); `cd webapp && npx
  eslint` (no install: it is a devDependency `npm ci` placed) 0 errors; `python scripts/gate.py --only eslint` and
  `--only tsc` green. **Falsifying edit:** in `webapp/components/candidates/series.ts:174` (the null-level branch) write
  `?? 0` in place of the null: `gate.py --only eslint` reds on the new rule. Revert.
- **Parity:** the webapp is one entry point; the lint reads its whole tree. **Keys:** none. **Ledger:** strike bullet 6.

## Link 7. (Out of this chain; the number stays so the ledger's order reads. See "Not in this chain".)

## Link 8. A hand-pinned verdict digest becomes a generated gate key
- **Wrong (at base):** Symptom 8. `_VERDICTS` (`test_scoring_formula.py:191–198`) is a hand-typed table of
  `(matcher, revision) -> digest` (`"d0894d33"`, `"e1fc8e32"`, ...); the fact (`:212–225`) recomputes each digest over
  `_HOSTILE_GOLDS`/`_STATED` (`:53,55`) and compares. A matcher whose verdicts moved without a `Matcher.revision` bump
  (`matchers.py:363`, R28's contract) reds only in pytest, and the hand-typed new digest is the whole of a bump.
- **The decision:** (A) a new module `scripts/matcher_verdicts.py` (tests already import `scripts/` modules; no other
  new module) holding `HOSTILE_GOLDS`, `STATED` (moved verbatim from the test) and `matcher_verdicts() ->
  dict[str, dict[str, int | str]]` (`{name: {"revision": r, "digest": stable_hash([...], length=8)}}`, the computation
  at `test_scoring_formula.py:214–220` unchanged). `scripts/build_specs.py::main` (`:150–163`) writes it as one more
  generated output `docs/specs/matcher-verdicts.generated.json` (the `_REGENERATE` description as the other three
  carry), and **refuses to rewrite a row whose `revision` is the same as the file's and whose `digest` differs**:
  `raise SystemExit("matcher <name> reads otherwise under revision <r>: raise Matcher.revision")` before writing any
  output. The gate's `specs` check (`graph.py:372`, `Hosted("scripts/build_specs.py", rewrote)`, reads `docs/specs/`
  and `code("scripts/build_specs.py")`) therefore reds on both a moved verdict without a bump (the refusal) and a
  bump without the regenerated file (`rewrote`). (B) in `test_scoring_formula.py` delete `_VERDICTS`, the `read` loop
  and its `assert read == _VERDICTS` (`:191–198`, `:213–224`) and import `HOSTILE_GOLDS`/`STATED` from the new module
  in place of the two private names (`:161,165,166,168,169`); **the rest of that fact stays** (the grader-id literals
  `:226–243`, `contract_revisions`, `cell_key`, `auto_scorer_id`): the key reaches only the digests.
- **Gate wiring (verify, do not assume):** no `specs` edit is needed, and the runner proves it. The `specs` check
  (`graph.py:372–378`) reads `code("scripts/build_specs.py")`, the static import closure
  (`gatehouse/import_closure.py::code`) of that script, so `scripts/matcher_verdicts.py` is in its key once
  `build_specs.py` imports it at module level (never inside `main`: the closure reads only statements it can parse
  up the tree; say which you used), plus `ENGINE_RUNTIME` (the matchers) and `docs/specs/` (the file); `rewrote`
  (`kit.py:46`) reds on any `wrote ` line, so a bump without the regenerated file reds it, and the refusal's
  `SystemExit(str)` is the host's rc 1 with the text on stderr (`engine_probes.py:43–48`). Probe (the key itself): `python -c "import sys;
  sys.path.insert(0,'scripts'); from gatehouse.import_closure import code; print('scripts/matcher_verdicts.py' in
  code('scripts/build_specs.py'))"` prints `True`. The generated file is tracked (`git ls-files
  docs/specs/matcher-verdicts.generated.json` prints it after your commit A); like its three siblings it is not listed
  by name anywhere else (`git grep -n "data-root.generated" -- scripts` prints only `build_specs.py`), so the one edit
  is `build_specs.py`.
- **Holders:** `test_scoring_formula.py`, `build_specs.py`, `scripts/matcher_verdicts.py`,
  `docs/specs/matcher-verdicts.generated.json`; `docs/developer/` has no citation (`git grep -n "_VERDICTS" --
  docs` prints nothing).
- **Probes:** `git grep -c "_VERDICTS" -- tests` 3 → 0; `git grep -c "d0894d33" -- .` 1 → 1 (now only in the generated
  file); `python scripts/build_specs.py` prints `wrote docs/specs/matcher-verdicts.generated.json` once then `unchanged`.
  **Falsifying edit:** change one `em_match` normalization line in `promptpotter/application/scoring/formula/matchers.py` without raising its
  `revision` (`:421`): `python scripts/build_specs.py` exits non-zero naming `em_match`, and `python scripts/gate.py
  --only specs` reds. Revert; then raise the revision and regenerate: green, the file moved. Revert both.
- **Parity:** none (the gate). **Keys:** none moved: the verdicts are unchanged and no `Matcher.revision` moves.
- **Ledger:** strike bullet 8.

---

## Link 9. THE READINGS (no code; the chain's last link; a reading not taken is named in the report's FIRST line)

**Take these on your own box (the cloud's 4-core Linux), on the tip of your branch (every link above landed), in
this order, one after another, none while another gate or pytest of yours runs** (a loaded box reads a wall wrong).
Print each command beside its number. Write the checklist as a table in the report, **every row with TAKEN or NOT
TAKEN**; a row without a number is NOT TAKEN. The desk's `% Processor Performance` reading is the lander's, not yours.

| # | Reading | Command (verbatim) | You report |
|---|---|---|---|
| R1a | pytest's wall vs its phases, rules and edges | `python -X utf8 -m pytest tests/rules tests/edges --durations=0 --durations-min=0 -p no:cacheprovider` | `passed in X s`; the phases' sum (below); their ratio; every phase at 2 s or more, each with the **line that states its cost** and `phase / stated` |
| R1b | the same over the journeys, on legs read once before | `python scripts/gate.py --only offline-run` (build the legs), then `python -X utf8 -m pytest tests/journeys --durations=0 --durations-min=0 -p no:cacheprovider` | the same four things |
| R3a | `equals-main` MB within its cap | `python scripts/gate.py --py --against <REV>` (the ledger's own command, R30's re-test (3)) | the `equals-main` line's seconds and MB, its cap (`graph.py`'s `"equals-main"` `mb=`), the revision you named, and each leg's verdict (`UNMOVED`, or `no base` for `criteria`) |
| R3b | the `offline-run` cold median of three | three times, each preceded by `rm -rf .gate_cache/legs`: `CI=1 python scripts/gate.py --only offline-run` | the three walls, the median, the spread |
| R2 | pytest and journeys walls and cpu/wall on your tip (owed again: your links added facts and a leg) | `CI=1 python scripts/gate.py --only pytest`, then `CI=1 python scripts/gate.py --only journeys` | each wall and its cpu/wall; pass line: each cpu/wall at least **0.9**; say whether each wall moved against 43.2 s (pytest) and 59.1 s (journeys), the predecessors' cloud medians |
| R4 | (taken by r30d-2; the store holds only named homes) | none | **Not yours to retake**; write `R4 not owed` in the table |

**The report's first line is exactly this, filled** (a row left unfilled is NOT TAKEN):
`R1a TAKEN|NOT TAKEN (reason) · R1b … · R2 … · R3a … · R3b … · R4 not owed`, then the pass verdict of each taken
row in the words `PASS` or `FAIL` beside its number (R1a/R1b: the under-5 % ratio and the 1.25× phases; R2: 0.9 cpu/wall;
R3a: MB within cap and the legs' verdicts; R3b: the three walls). **A row that is not in that line is NOT TAKEN.**

**R1 rules, exactly.**
1. `--durations-min=0` makes pytest list every phase, not only those over 0.005 s, so the sum is exact. Add up every
   `setup`, `call` and `teardown` second pytest prints (write a script to a file, e.g. `/tmp/sum_phases.py`, taking the
   pytest output file as an argument: **never feed Python its script on stdin**; the repo's hook refuses it). Save the
   pytest output with `| tee /tmp/r1a.txt`. Report `sum`, `passed in`, and `abs(passed_in - sum) / passed_in`; the
   pass line is **under 5 %** (the tail exit and collection fall outside: report them from pytest's own lines if the
   gap is more, and say which).
2. **Every phase at 2 s or more** must be one whose own line states its cost, and `phase_seconds / stated_seconds` must
   be at most **1.25**. The shared runs and where each states its cost (read the line; copy it into the report):
   `otherwise_than_filed`'s setup, `tests/journeys/conftest.py:100` ("~53 s once" at `d34d53dd2`: **this chain adds a
   leg and three invariants, so restate it from your reading if it moved past 1.25×, in a commit of its own that edits
   that one docstring**); `journeys/test_landing.py`'s plan (`:30`, "~12 s once"); a shared fixture of
   `tests/CLAUDE.md:117–122` (`line` ~1.7 s, `displaced` ~1.3 s, `origin_forks` ~1.0 s, `steered_line` ~0.7 s,
   `l4_outer` ~1.8 s, `refused_mid_walk` ~1.0 s); `tests/conftest.py:182` ("~0.5 s once"). **A phase at 2 s or more
   whose own line states nothing, or states a cost it exceeds by more than 1.25×, is a reading that FAILS**: name it,
   its seconds and its file, and do not "fix" it past a one-line restatement of the stated cost; the row then stands
   with the reading in `docs/operations/gate-readings.md`.
3. Run R1b's pytest **in the checkout the legs were built in**, never from a worktree (a worktree's pytest imports the
   checkout's engine and refuses "a read in place wrote its records": an r30d chain lost its reading to this).
4. If a reading cannot be taken (out of memory, a timeout, a leg that fails to build), re-run it once with nothing else
   running, then name it NOT TAKEN with the last 20 lines of output.

**R3a: which revision.** On a fresh clone every revision's leg-store entries are absent, so any commit qualifies. Name
the one used: use `7f99a0a37~1` (`git rev-parse 7f99a0a37~1`), whose entries your clone has never built; print
`ls .gate_cache/legs/*/` before the command, to show the store lacks it. The pass line is the line's MB within its cap
(`mb=175` for `equals-main` at `d34d53dd2`; read `graph.py` at your tip) and its verdict: every leg `UNMOVED` **except**
the legs your own links moved on purpose (Link 3's new leg reads `no base`; say each one).

**R3b: the cold median.** `rm -rf .gate_cache/legs` before **each** of the three runs, not once. Report the three walls
in seconds, their median and their spread (max − min). Predecessors reported 43.2 s for pytest and 59.1 s for journeys;
there is no stated "before" for `offline-run` cold: say "before: unknown" and never write 0.

**After the readings:** append one dated entry to `docs/operations/gate-readings.md` (one paragraph, the numbers,
the commands) and in `code-debt-cleanup.md` (a hunk named in the commit body) set R30's table row (`:51`) and heading to
what is true: R30 stays **PARTLY** after this chain, whatever the readings read, because Link 7's bullet (`equals-main`
reads derived money, `--derived` deleted) stands, waiting on R29's row; name it as the one standing bullet of the
judge row, and strike the other seven. The second row ("the suite's wall is work, not waiting") is struck only if every
reading is TAKEN and PASS. **Do not strike a reading not taken.**

---

## Proof at the tip, once
`python scripts/gate.py` (the full gate); then `python scripts/gate.py --against 7f99a0a37`, read per leg: every existing
leg `UNMOVED` (decisions, requests), the new `criteria` leg `no base`; `python
scripts/offline_run.py --digests` at `7f99a0a37` and at your tip, equal (no key moved, said). Report test lines and facts
added and deleted per link as `+added/−deleted`, never net alone, plus `test_lines` and `test_facts` before → after.

## Not in this chain (each with its reason)
- **Link 7, `equals-main` always reads derived money, `--derived` deleted** (`offline_legs.py:98`, `gate.py:79,132,
  133,170`, `selection.py:18,19`, `docs/developer/offline-run.md:76–80`): it waits on R29's row "`potter/l4-pin`'s
  derived digest moves with load" (the offline world's clock drives `cell_beat` lines, so a readout's `row N waiting —
  since …` line varies with load, `narration.py:484–485`), which chain r29d closes first; a one-link follow-up lands
  it after. Never carve out `potter/l4-pin` in the meantime (a flag by another name). R30 stays PARTLY with this one
  bullet. This chain edits none of those files for it.
- **R29's clock row itself** (`potter/l4-pin`'s derived digest moves with load): R29's root, r29d's, not this chain's.
- **The python "never 0" rows** (`test_arms.py:72`, `test_run_standing.py:112,119`, `test_fitness_fold.py:27`): they hold
  the server's values, which a webapp lint does not reach.
- **The other facts of `test_fork.py`, `test_admission_holds.py`, `test_measurement_log.py`** (issuer, claimer, trigger,
  babysit, the set-aside, the clamped cap, the deleted campaign's ungraded cells, the two campaign scopes' equal
  totals, and `test_optimizer_members.py`'s `race.priors == {}`): no check of this chain reaches them,
  so each stays (§ Decisions).
- **R31's `nested_reads_as_top` cost** (`served_leg.py:730`): the journeys' session read; Link 9 only reports its
  effect on `otherwise_than_filed`.
- **Shared with running chains:** `scripts/build_specs.py` is also edited by chain r18d (its `landing_key_table`
  function); this chain edits only the matcher-verdicts generator inside it (Link 8: the import, one entry of the
  `main` outputs, the refusal). Each keeps to its own function and the lander merges: never reformat, reorder or
  rename another hunk of that file. Chain r01e also runs and owns none of this chain's files. Chain r29d edits
  `scripts/offline_world.py` (which this chain does not own) and `docs/developer/offline-run.md`: there each keeps to
  its own rows (yours: the new `criteria` leg's row), and the lander merges.

## Report (first line is the one that matters)
**Line 1:** the filled line of Link 9 (`R1a … · R1b … · R2 … · R3a … · R3b … · R4 not owed`), then "Link 7 is out of
this chain (waits on R29's row); R30 stays PARTLY". Then, per link: the commits A
and B, `+added/−deleted` under `promptpotter/`, `scripts/`, `tests/`, `webapp/`, the falsifying edit's red line, the
assertions each fact kept or lost and the check that reaches each lost one, and `test_lines`/`test_facts` before →
after. Then the Link 9 table, every row TAKEN or NOT TAKEN with its command and number. Then: which of R30's rows close
and which stand, each with its number; rows to file in full (a holder outside the file set; three stop the chain).
