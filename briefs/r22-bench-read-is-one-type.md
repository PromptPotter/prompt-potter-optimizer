# r22-bench-read-is-one-type: a bench read is one sum of two variants, one resolution reads it, one column row names its columns; the standing holds the pick's ladder level and never the origin panel

## House rules
**Model: Sonnet.** **BASE: <BASE>**, the release/next tip. Every `file:line` and count below was read at `d34d53dd2`
(release/next `7f99a0a37` differs from it by one ledger line only): recount each at your base and cite ledger rows by
their bold title. `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO ledger
row and no "rows to file" beyond § Not in this chain: what you cannot close stops that link on a pushed green prefix and
is said in the report, under R22; (2) you delete only the facts a link's census lists, never one you meet; (3)
`gate.py --against` takes a REVISION, your base; (4) no xdist, no WSL gate; the co-author line names the model you run as.
**NOT LANDED:** `git log --oneline --grep "r22" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r22-bench-read-is-one-type <BASE>`; if
`origin/wip/r22-bench-read-is-one-type` exists, continue from it instead (common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you):** r18d landed first (it adds one empty step to `STEPS`): `git log --oneline --grep "r18d" origin/release/next` prints a commit,
and `STEPS`' last `Step`'s `leaves` (the last entry of `promptpotter/application/maintenance/steps.py::STEPS`; `steps.py:2357` at `d34d53dd2`, where it leaves `145770652fd15082`) equals
`promptpotter/infrastructure/landing_key.json`'s `key` AT YOUR BASE. Call that key `K0`, read from your base and never typed from this brief: the one step you write ENTERS `K0` (§ The keys).
If either check is false, stop and say so.

**ROOT (R22, ledger `code-debt-cleanup.md:483`): a bench read is one type; the origin panel is a monitor that prices and
keys nothing.** **ROWS IT DISSOLVES (ledger :490–511), ALL FIVE, by bold title:** (1) **A line bench is read under two
resolutions**; (2) **A read bench is filed as optionals**; (3) **`RunStanding.climb` prices the panel's lead**; (4) **A bench
column's own level is read by name beside its grade map**; (5) **`RunStanding.vs_origin` still reads the panel**.

**SETTLED by the operator (2026-12-11, R24, superseding 2026-12-03): a served value a person acts on is SHOWN; one nothing reads and nothing acts on is DROPPED.**
"The panel is a monitor" means its reading DECIDES and PRICES nothing (no selection, stop, adoption, climb price or lift cost reads it). Per field link 4 touches, readers grepped at `d34d53dd2`
(`git grep -nw <field> -- webapp promptpotter ':!*.generated.*'`; RE-RUN each at your base and print it; a field that now reads nothing is dropped and named in the report):
- `RunStanding.vs_origin`: READ (`score_line`, `hierarchy_listing.py:172` the listing's panel `lift` row, `hierarchy.py:496` `standing_rate`, `run_standing.py:342` `changes`); its only PRICING reader, `_climb`, is cut. STAYS.
- `RunStanding.score_line` / `lead_line`: READ (`narration.py:205`, `readout.py:494`). STAY.
- `InnerCycleFacts.standing_rate`: READ (`candidate-views.ts:20`, the L4 inner-run bars since r24b). STAYS; the bar keeps drawing it.
- the listing's panel `lift` row (`_lift_row`): READ (shown). STAYS.
- `RunStanding.lift` (new): READ by `_climb`. A lift is ADDED beside the rate, never in its place.
So nothing link 4 touches is dropped; row (5)'s ledger Re-test (`origin_panel` in `run_standing.py` is 0) is REPLACED by § Link 4's probes: `_climb`, `LiftCost` and `lift` read the panel nowhere, though the standing still folds it to SERVE it.
**FILE SET (every file the chain may edit; nothing else):**
- `promptpotter/domain/`: `bench.py`, `run_standing.py`, `l4/proxies.py`, `cycle_result.py` (one comment, :51)
- `promptpotter/application/`: `bench/line.py`, `bench/held_out.py`, `commands/measuring.py`, `hierarchy_listing.py` (link 1 only),
  `origin.py`, `runner/entry.py`, `evidence/head_to_head.py`, `maintenance/steps.py`
- `promptpotter/presentation/cli/main.py` (one string, :651)
- judge-file hunks, named in the commit body, no others: `scripts/offline_run.py` :935 and :1943–1944 (§ Link 3)
- tests: `tests/factories.py` (the `BenchScore(...)` construction), `tests/rules/test_run_standing.py` (the climb block's expectations only, § Link 4); webapp: `components/searchpoint/BenchGradeAction.tsx`,
  `components/searchpoint/HeadToHeadVerdict.tsx` (the two `bench.status.state` / `status` reads; nothing else)
- generated, by their scripts only: `docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`,
  `promptpotter/infrastructure/landing_key.json`, `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`
- NOT in the set (the served shape stays, § Settled): `domain/hierarchy.py`, `views/readout.py`, `webapp/lib/derivations/candidate-views.ts`, `webapp/lib/types/candidate.ts`, `scripts/build_ts_types.py`
  (`BenchScore` is in no `_SERVED_TYPES` row, so the union needs no name there), `domain/export.py` (`EXPORT_ARTIFACT_VERSION` stays 9: `export.py:23` bumps only where an old reader would MISREAD, and a moved key reads absent, never wrong; say so in the report)
- docs: the R22 section and table row of `docs/specs/code-debt-cleanup.md`, and every `CLAUDE.md`/doc your census finds naming a deleted def
**All three stated:** the root, its whole file set above, and the five rows. The roadmap is the orchestrator's; never edit it.
**THE BAR:** readability first. Every design decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign. **No paid call.**

## Decisions the operator owes (recommendation first; decided below as recommended unless the operator says otherwise)
1. **The standing's lift is the cycle's own ladder, and a fork whose own closes place no rung for its pick serves `lift: null`.**
   `RunStanding.after` folds one cycle's closes (`records/rounds.py:86–89`); the store's ladder recurses into a fork's parent
   (`campaign_store.py:461–471`, `on=`), which a domain fold cannot. Recommend: fold `lift_levels(rounds)` over the closes it is
   given (the same scope `vs_origin` read), and serve null where it places nothing: stated, never a zero. A cross-fork level
   needs the standing built by the store: a different root, not this chain's. Report per fork leg whether `standing.lift` reads.
2. **`standing_rate` stays and the bars keep drawing it** (decided, § Settled: read by the webapp). A lift is not a level, so it cannot share the bars' fitness axis with arm bars; `standing.lift` is already served inside `facts.standing`, so no `standing_lift` field is minted. No webapp edit.
3. **The standing keeps serving the panel's pair and its two rates** (`vs_origin`, `score_line`): read, so shown (§ Settled). Only the PRICE moves off the panel.
4. **`EXPORT_ARTIFACT_VERSION` stays 9** (§ File set).

## Proof, tests and the holdout
- **No link adds a test function.** A link proves itself by its probes, `gate.py --changed`, the legs and equals-main
  (`tests/CLAUDE.md` § When a test exists). Tests that pin a replaced mechanism are deleted with the link (census below).
- **The holdout is not yours, beyond § Link 3's two `offline_run.py` hunks.** You never edit `tests/journeys/`
  (`served_leg.py::INVARIANTS`), a `Leg` row, `scripts/gate.py`, `scripts/gatehouse/`. `served_leg.py:640` reads
  `row.bench.origin`, `.selected`, `.vs_origin`: the sum keeps those three names on both variants, so it needs no hunk.
- **Census (run first, print it):** per def of § Owns the holders by `git grep -nw` with counts; each row's Re-test now
  and target; the facts each link deletes: `tests/rules/test_run_standing.py` (`test_a_run_stands_on_its_selection_read_against_the_origin_it_was_promoted_from`,
  :230–288, pins `vs_origin` (stays served) and `climb` priced on the panel) STAYS; link 4 re-derives only its climb block's six expectation tuples (:277–288) from the fixture's ladder lift (its `vs_origin` asserts are untouched); its sibling at :73 (the ladder) stays.
  `git grep -nE "bench_status|BenchStatus|GradedBench|\.graded\b" -- tests scripts` must name only `tests/factories.py`
  (2 hits) and `scripts/offline_run.py` (:935, :1943–1944 as `status.*`). A holder outside this file set is cut (one line, report).
- **B is proven by the GATE, not a scratch comparison.** After link 1 AND at the tip run `python scripts/gate.py --py --against <BASE>` (`<BASE>` a revision) and print its `equals-main` lines: every default leg's first verdict must read `UNMOVED`
  (decisions, requests, `world`), and `assets/behaviour_keys.json` and the estimator corpus byte-equal (the gate's `offline-run` regenerates them; a diff in either is a failed proof). Also `--derived` at the tip.
  **Unmoved:** every behaviour key, built-in fingerprint, the estimator, `WORLD`, every leg's decisions and requests. **Moved, named, expected (derived only, `--derived` is red on exactly these and no other file):** `dashboard.json`
  and `index.json` (the standing's new `lift`), `export.json` and the ledger's `bench_scored` bytes (flat `bench`), `readout.log` and `served.json` (the climb line now priced on the ladder). `derived` is no fingerprint's input
  (`docs/developer/offline-run.md` § Proving parity). Any other move, or any leg not `UNMOVED`, is a failed proof: stop the link. Paste the verdict lines in the report.
- **Owed proof for link 1 (scratch, nothing committed; the gate reading above is the proof that counts):** before deleting `under`, add a temporary check in `declare_line_bench` that
  `resolved(session.store, session.at).scorer.id == session.scoring.scorer.id` and that both resolutions' `cycle.config.bench_trigger`
  are equal, run every leg (`python scripts/offline_run.py`), report the number of declarations checked and that none differed, then remove it.
  A single difference stops link 1 and is reported with the leg.
- **Docs in the commit of the code they describe**; every ledger hunk named in its commit body.

## Order
Link 1, 2, 3, 4. Links 1, 2 and 4 move no key. Link 3 moves the landing key and writes the one step (one `Step` for the chain, never two). Between links the key check is `--changed` only, plus the gate reading after link 1.

## The keys (facts)
- **L (landing key): MOVES, once.** Link 3: `BenchScore` is filed in two row kinds, `BenchScoredRecord.bench`
  (`domain/records/passes.py:105–109`, the cycle ledger's `bench_scored` line: `steps.py:508` and `:614` already translate that line)
  and `PromptExport.bench` (`domain/export.py:131`, cycle and draft `export.json`, `steps.py:246` `_mend_export_benches`).
  Folding `status` into the variants changes the line's shape (the ledger line is a parsed kind; the export is `Parsed(PromptExport)`, `layout.py:~184`).
  Link 4 moves NO key: `RunStanding` is embedded only in `dashboard.json` (`dashboard_fold.py:206`) and `index.json` (`cycle_index.py:74`), both `FOR_A_PERSON` (`file_kinds.py:77`, "written for a person to read, never read back",
  Opaque, so in no landing-key hash and parsed by no landing walk) and `RoundClosedRecord` holds no standing. Both files are rewritten from the fold at the next record; an old closed cycle's keepsake keeps its old shape, read by no code.
  `scripts/build_specs.py` is the arbiter: run it after link 3 (its key is the step's `leaves`) and after link 4 (it must print the same key; a different one stops link 4 and is reported).
- **The one step** (`STEPS`, appended after the last entry): `Step("<K0>", "<key build_specs.py prints after link 3>", "r22: a bench read is one sum", _bench_read_is_one_sum)`; `K0` is read from your base's `landing_key.json` (§ WAITS-ON), never typed.
  **A pure translator**, line-local, through `_mend_lines(tree, _LEDGER, ...)` (as r01f's `_rounds_name_their_press`, `steps.py:2202`) and `_mend_export_benches` (`steps.py:246`), both over one shared flattening of a `bench` dict:
  `bench = {bench_size, scorer_id, headline, **bench["status"], origin, selected, vs_origin, cost}`, i.e. the
  keys of `bench["status"]` (`state, can_run, refusal, offered, subject, held_by, stop, scored, expected, reads_before`) move up beside them and
  `status` goes; a bench with no `status` key is left alone (so a second walk counts nothing); a bench with `state == "read"` and a null `origin` or `selected` refuses the landing, named
  (`StepRefusedError(ledger_or_export_path, ...)`), since the old type forbade it. Count each under `tree.did`. NO cache deletion: a fold checkpoint carries `read_model.py::_CODE` (a hash of the package source) and a pickle folded by other code
  is refolded and overwritten (`_CheckpointedTail` docstring), and `_fold_checkpoints_are_one_per_file` (`steps.py:1487`) retires the OLD `.cache/ledger-folds` dirs, not today's `FOLD_CHECKPOINTS_DIR`: do not copy it. `dashboard.json`, `index.json`, `readout.log`, `rounds/*.json` are never read back: not translated.
  **Proof (the cloud clone holds no real home):** `pytest tests/edges/test_step_homes.py` (the existing harness, adding no function): it walks `tests/edges/step_homes/437e5045d3700d5a` (its `bench_scored` lines file the nested `status`, verified) through every later step including yours, loads it, and a
  second walk counts nothing and moves no byte. Report the lines your step counted over that home and that the home's `bench_scored` lines read flat after. If the walk's `unbitten` assertion names your step, stop link 3.
- **B (every built-in's key, `WORLD`): UNMOVED, and why.** A fingerprint hashes a straight run's decisions and requests and the
  AST of member packages' code it cannot vouch for (`docs/developer/offline-run.md` § Proving parity). The chain edits no file under
  `application/optimizers/**`. The only bench value in a decision is `offline_run.py::extract` → `picked(bench.model_dump(), HELD_OUT)`
  (:2108): its output keys (`state`, `stop`, `scored`, `expected`, `origin`, `selected`, `vs_origin`) and values are unchanged by
  link 3 (only the source paths re-point). Link 1 reads the bench under the resolution the records name; the owed proof shows the two scorers' ids
  and `bench_trigger` equal on every leg, so no value moves. Row 3 reaches only the readout, narration, the listing's climb line, `dashboard.json` and `index.json` (derived), never a request or a decision
  (`RunStanding.climb` is read at `hierarchy_listing.py:142`, `readout.py:492`, `narration.py:205`, `answers.py:86`: displays; an optimizer imports only `rounds_without_advance` from `run_standing.py`).
  The ledger's "may move a leg's decisions" on row 1 is therefore not borne out by the code: the GATE reading (§ Proof) is what says so.
- **P, T:** no `optimizers/**` file, no treatment digest, cell address or bank cut is edited.

## Symptoms (what is wrong at base)
1. `application/bench/line.py:861` `score = cycle_bench(session.store, session.at, session.bound_resolution, launch=launch)` reads a line's bench under the
   launch's bound resolution (`wiring.py:256–287`, which takes `session.bank.verifier_graded` and today's `two_valued_observations`, `:261–262`), while
   `commands/measuring.py:84` `cycle_bench(stores, at, resolved(stores, at))` and `hierarchy_listing.py:419–420` read it under `pipeline_resolve.py:606` `resolved`,
   which takes the draw's (`PartitionRecord.verifier_graded`/`two_valued_observations`, `domain/records/partition.py:17–20`). One bench, two resolutions.
2. `domain/bench.py:484–486` `status: BenchStatus` beside `origin: BenchReading | None`, `selected: BenchReading | None`; `:490–494` `_read_holds_both`;
   `:501` `assert self.origin is not None and self.selected is not None`; `:466–468` `GradedBench` re-carries the pair; `:496–502` `.graded` is "the ONE test"
   while `status.state` is the other.
3. `domain/run_standing.py:326–335` `vs_origin = next(... rr.origin_panel.lead, *rr.origin_panel.earlier ...)`; `:224–271` `_climb` reads `standing.vs_origin`
   and `LiftCost.of(pair, usd)` (`bench.py:455–463`) prices the panel's lead per search dollar.
4. `domain/bench.py:142` `COLUMN_GRADE: dict[BenchColumn, CellGrade]` and `:171` `level=getattr(own, headline)`, `:185` `getattr(self, self.headline)`:
   a column's level read by name beside the map of its grade (10 `COLUMN_GRADE` hits in 4 files).
5. `domain/run_standing.py:283` `vs_origin: PairedReading = Field(description="... the newest origin-panel reading.")`, served on the wire (`webapp/lib/api/types.generated.ts:752`), is the ONLY value the standing holds of the pick's level: the standing holds no ladder lift, so the climb prices the panel. (The panel pair's other readers, `hierarchy.py:496–497` `standing_rate` drawn by `candidate-views.ts:20`, `:297–313` `score_line`/`lead_line`, `hierarchy_listing.py:126–138,172` `_lift_row`, `readout.py:494`, DISPLAY it and stay, § Settled.)
6. Sighting, not this chain's (§ Not in this chain, third bullet): `bind_resolution` binds today's `two_valued_observations` of the connector (`wiring.py:262`) on a resume, beside the draw's.

## Owns (every def the chain edits, with every holder; recount at base)
- `domain/bench.py`: `BenchScore` (31 hits over code, tests, docs, webapp; 6 files import it), `BenchStatus` (7), `_BenchStanding`, `ReadBench` (3), `UnreadBench` (5),
  `GradedBench` (3), `bench_status` (9: `line.py` 3, `tests/factories.py` 2, `bench.py`, `commands/measuring.py` 1 as `BenchStatus`), `PairedOutcomes`/`UnpairedOutcomes` (6 each),
  `LiftCost` (9), `COLUMN_GRADE` (10), `BenchReading.read`, `OwnLevel`, `BENCH_HEADLINE` (14, kept), `BenchColumn` (12, kept).
- `application/bench/line.py`: `cycle_bench` (6 hits; callers `line.py`, `measuring.py`, `hierarchy_listing.py`), `declare_line_bench` (7; callers `origin.py:146`,
  `runner/entry.py:80`, `commands/measuring.py:119`), `read_bench` (5; `line.py`, `head_to_head.py`), `_grade_line`, `own_level`, `_level`, `read_curve` :325.
- `domain/run_standing.py`: `RunStanding.vs_origin` (served, STAYS; readers: `_climb` (cut), `score_line`, `hierarchy_listing.py:172`, `hierarchy.py:496`, `run_standing.py:342`, `tests/rules/test_run_standing.py`), `score_line` (4, stays), `lead_line` (2: `narration.py:205`, stays), `_climb`, `Climb`; new `StandingLift`, `RunStanding.lift`.
- Read, so UNEDITED: `domain/hierarchy.py::InnerCycleFacts.standing_rate` (3 files + 2 generated), `application/hierarchy_listing.py::_lift_row` (4).
- Webapp readers of the bench read, THREE: `BenchGradeAction.tsx:12` (`facts.bench?.status`), `HeadToHeadVerdict.tsx:74–75` (`bench.selected`, `bench.status.state`),
  `HeadToHeadVerdict.tsx:90–97` (`bench.vs_origin`, `bench.cost`, `bench.bench_size`: unchanged names). `candidate-views.ts:20` reads `standing_rate`: not a bench read, unedited.
- **Readers of a bench read today:** served wire (`held-out` result `measuring.py:65`; `HierarchyCycle.facts.bench`; `HeadToHeadRow.bench`; `PromptExport.bench`; `BenchScoredRecord.bench`;
  `CycleResult.bench`, `stop.py:59`); the webapp (the three above); the CLI (`presentation/cli/commands/measure.py:72` `score.said` and `model_dump`); the L4 cell
  (`domain/l4/proxies.py:286` `result.bench.status.state`; `bench.curve` is `BenchCurve`, not the score); the readout (`readout.py:347` `bench.said`, `render/phase.py:95`,
  `render/export.py:279,289`, `hierarchy_listing.py:165`); the fold (`cycle_state.py:569–575` reads `record.bench.origin/.selected`); the offline judge (`offline_run.py:935,2108`).

## Link 1 — one resolution reads a line's bench [no key; row 1]
- **Wrong (at base):** Symptom 1.
- **The decision:** `cycle_bench(stores: Stores, at: CampaignCycle, *, launch: LaunchWord | None = None) -> BenchScore` reads `resolved(stores, at)` itself and its scorer is that
  resolution's; the `under: Resolution` parameter is deleted. `declare_line_bench(stores: Stores, at: CampaignCycle, *, launch: LaunchWord | None) -> BenchScore` is `cycle_bench` then
  `append_record(BenchScoredRecord(bench=score))`; it takes no `Session`. Callers re-point: `origin.py:146`, `runner/entry.py:80`, `measuring.py:119` pass `session.store, session.at`; `measuring.py:84` and
  `hierarchy_listing.py:419–420` drop `resolved(...)` (its `except ScoringFormulaError` stays: `resolved` raises it inside `cycle_bench` now); their unused `resolved` imports go.
- **Holders:** the Owns list above; `entry.py:78` reads `session.scoring.scorer` one line above the door: unchanged (not a bench read).
- **Probes:** `git grep -c "session.bound_resolution, launch=" -- promptpotter/application/bench/line.py` 1 → 0; `git grep -cE "cycle_bench\(.*(under|resolved)" -- promptpotter` n → 0;
  `git grep -c "under: Resolution" -- promptpotter/application/bench/line.py` 1 → 0. The owed proof (§ Proof) prints no difference, AND `gate.py --py --against <BASE>` after this link reads every leg `UNMOVED` (this link is the only one that could move a decision).
- **Parity:** the door is `cycle_bench`; the CLI (`held-out`), REST/MCP (`held-out` command, hierarchy listing), `/potter-run`, `embedded_run` (via `runner/entry.py`) and the webapp (reads the served listing) all reach it; none spells a resolution.
- **Keys:** none moves; `landing_key.json`, `behaviour_keys.json` and the three generated files byte-equal after this link.
- **Ledger:** strikes row (1) **A line bench is read under two resolutions** whole.

## Link 2 — one column row names a bench column's grade and its own level [no key; row 4]
- **Wrong (at base):** Symptom 4.
- **The decision:** in `domain/bench.py`, delete `COLUMN_GRADE`; add `class BenchColumnRow(NamedTuple): grade: CellGrade; of: Callable[[OwnLevel], Estimate | None]` and
  `BENCH_COLUMNS: dict[BenchColumn, BenchColumnRow] = {"fitness": BenchColumnRow("fitness", lambda own: own.fitness), "composite": BenchColumnRow("objective", lambda own: own.composite)}`
  (grep first: neither name exists). `BenchReading.read` sets `level=BENCH_COLUMNS[headline].of(own)`; `_level_is_the_headline_column` compares `BENCH_COLUMNS[self.headline].of(self)`;
  `BenchScore.lift` and `own_level` (`line.py:376–377`), `read_curve` (:325), `held_out.py:69`, `head_to_head.py:562` read `BENCH_COLUMNS[...].grade`. `OwnLevel`'s two fields stay (filed: moving them is a key move this chain does not buy).
- **Holders:** `bench.py` 4, `line.py` 4, `held_out.py` 2, `head_to_head.py` 2 (the hits of the probe below).
- **Probes:** `git grep -cE "COLUMN_GRADE|getattr\(own, headline\)|getattr\(self, self\.headline\)" -- promptpotter` 12 (4 files) → 0. (The ledger's own Re-test
  `COLUMN_GRADE\|getattr(own` also hits `domain/optimizer_template.py:177` `getattr(own, region)`, another thing, and misses `bench.py:185`: use this probe.)
- **Parity:** one table in `domain/`; every adapter reads the same row.
- **Keys:** none (no filed field moves; `OwnLevel`/`BenchReading` shapes equal).
- **Ledger:** strikes row (4) **A bench column's own level is read by name beside its grade map** whole.

## Link 3 — a bench read is one sum of two variants [LANDING KEY; row 2]
- **Wrong (at base):** Symptom 2, plus `bench_status` (`bench.py:355–423`) assembling `standing: dict[str, Any]` for two constructors and `read_bench` (`line.py:382–417`) building the score beside it.
- **The decision:** `BenchScore` becomes `type BenchScore = Annotated[ReadBench | UnreadBench, Field(discriminator="state")]` (the shape of `PairedReading`, `paired_reading.py:658`). A shared base
  `_BenchScore(PassAdmission)` holds `bench_size`, `scorer_id`, `headline`, the standing fields (`offered`, `subject`, `held_by`, `stop`, `scored`, `expected`, `reads_before`), `vs_origin: PairedReading` (an unread pair stays possible under a read bench: the selection IS the origin → `same_individual`,
  `line.py:431–437`; do NOT tighten to `ReadPair`; both variants carry it, so it and `lift(column)` live on the base) and `cost: LiftCost`.
  `ReadBench`: `state: Literal[ReadingState.READ]`, `origin: BenchReading`, `selected: BenchReading`. `UnreadBench`: `state: UnreadState`, `origin: BenchReading | None`, `selected: BenchReading | None`
  (one pass can read while the other does not, and `head_to_head.py`'s `read_bench(...)` call reads a line off its live cycle with a real pair AND both readings under `held_elsewhere`: keep it).
  `status`, `BenchStatus`, `_BenchStanding` (folded into the base), `GradedBench`, `.graded`, `_read_holds_both` and the assert at `:501` are DELETED. `said` is one short body on each variant
  (`ReadBench.said` = today's graded text; `UnreadBench.said` = `unread_bench(self.state)`). `ReadBench`/`UnreadBench` are existing names (`bench.py:325–333`, no holder outside the file): reused, not re-minted.
  `bench_status` becomes `bench_score(passes, ..., **line) -> BenchScore`, the ONE constructor: it keeps today's decision tree (`bench.py:357–409`, byte-for-byte in what it answers) and returns
  `ReadBench(...)` only on the arm where both passes read, handed the two readings and the pair; `PairedOutcomes` gains `origin_reading: BenchReading`, `selected_reading: BenchReading`, `vs_origin: PairedReading`,
  `UnpairedOutcomes` gains `readings: tuple[BenchReading | None, BenchReading | None]`; `bench_score` also takes `scorer_id`, the usd for `LiftCost` and, for the unpaired arm, the `CellSet | None` and instrument id its
  `UnreadPair` names (`line.py:401–406` moves into it); `bench_size` is already in `BenchLineFacts`, and it sets `headline=BENCH_HEADLINE` itself (no caller varies it, so no parameter). `LiftCost.of(vs_origin, usd)` is called there unchanged (link 4 re-types it). No `assert`, `cast`, `# type: ignore` or `dict[str, Any]` in it. `read_bench` (`line.py:382`) calls it once; `_grade_line` builds the outcomes with their readings.
  Re-point the readers: `head_to_head.py:365,374,391` `g.row.bench.graded is not None` → `isinstance(g.row.bench, ReadBench)`; `domain/l4/proxies.py:286` `result.bench.status.state` → `result.bench.state`;
  `commands/measuring.py:85–87` `status.refusal`/`status.held_by` → `score.refusal`/`score.held_by`; `hierarchy_listing.py:165`, `readout.py:348`, `render/phase.py:95`, `render/export.py:279,289`,
  `presentation/cli/commands/measure.py:72` read `.said`/`.scorer_id` (unchanged); `cycle_state.py:569–575` reads `.origin/.selected` on both variants (unchanged); `cycle_result.py:52` and `cli/main.py:651` reword "`bench.status`" to the field's new place.
  `tests/factories.py:632–665`: the one outside `bench_status(` call becomes `bench_score(...)`'s unread arm.
  **Judge-file hunks, exactly these:** `scripts/offline_run.py:935` `bench.status.state != "not_asked" or not bench.status.can_run` → `bench.state != "not_asked" or not bench.can_run`; `:1943–1944` the four `status.state|stop|scored|expected` Pick sources → `state|stop|scored|expected`
  (the picked output keys are unchanged, so the trace is). **Webapp:** `BenchGradeAction.tsx:12` reads `useViewedCycle()?.facts.bench ?? null` (its `can_run`/`refusal`/`offered`/`held_by` now sit on the bench); `HeadToHeadVerdict.tsx:75` reads `bench.state` (only that; `:74`'s `s === null` test STAYS: an unread bench may hold a non-null `selected` under `held_elsewhere`, which the row draws today, and narrowing by `state === "read"` would blank it); regenerate `types.generated.ts`/`served-values.generated.ts` by their scripts.
- **Holders:** Owns above; `git grep -nw "bench_status\|BenchStatus\|GradedBench" -- promptpotter scripts tests webapp docs` is the census (23 hits: bench.py, line.py, measuring.py, factories.py, offline_run.py).
- **Probes:** `git grep -c "assert self.origin is not None" -- promptpotter/domain/bench.py` 1 → 0; `git grep -cwE "BenchStatus|GradedBench|_read_holds_both|_BenchStanding" -- promptpotter` 12 → 0;
  `git grep -cE "\.status\.(state|refusal|can_run|held_by|offered)|facts\.bench\?\.status" -- promptpotter scripts webapp/components webapp/lib` n → 0 (ignore the generated TS until regenerated).
- **Parity:** the type is `domain/`'s; the five entry points read the same `BenchScore`: CLI `held-out` (`model_dump` shows the flat shape), `/potter-run` and the readout read the ledger line (translated by the step),
  `embedded_run` and L4 read `CycleResult.bench`, REST/MCP serve it, the webapp narrows by `state`.
- **Keys:** LANDING KEY MOVES (§ The keys): write the step now (`leaves` = the key `build_specs.py` prints after this link), prove it by `pytest tests/edges/test_step_homes.py`, regenerate the generated files and `landing_key.json` by their scripts. Every behaviour key UNMOVED (the gate reading at the tip); `HELD_OUT`'s output unchanged.
- **Ledger:** strikes row (2) **A read bench is filed as optionals** whole (its landing key half and its webapp readers: `BenchGradeAction`, `HeadToHeadVerdict`).

## Link 4 — the standing holds the pick's ladder level; nothing prices off the panel [no key; rows 3, 5]
- **Wrong (at base):** Symptoms 3 and 5.
- **The decision:** `RunStanding` GAINS `lift: StandingLift | None` (grep first: `StandingLift`, `standing_lift` do not exist) beside `vs_origin`, which STAYS (§ Settled). `class StandingLift(FrozenModel): level: float; measurand: Measurand`
  (description: the declared pick's level on the paired-lift ladder, origin 0, in the measurand its rung read; null where no rung of the closes folded read it: the origin pick, or a fork's pick whose rung sits in its parent's cut). In `RunStanding.after`:
  `rung = next((pair for rr in reversed(rounds) if (pair := rr.election.rungs.get(chosen)) is not None), None)`; `level = lift_levels(rounds).fitness_lift.get(chosen)`;
  `lift = None if rung is None or level is None else StandingLift(level=level, measurand=rung.headline.measurand)`. Null, never `0.0` (decision 1).
  `_climb` reads `standing.lift` ONLY (returns `None` where it is null): `lift_text(lift.level, unit)`, `over_origin = lift_versus("origin", None)`, `measurand = lift.measurand.key`, `unit = lift.measurand.unit`; its `standing.vs_origin` read goes.
  `LiftCost.of(lift: float | None, usd)` replaces `LiftCost.of(vs_origin: PairedReading, usd)` (`bench.py:455–463`); its other caller, `bench_score` (link 3), passes `vs_origin.headline.estimate.value` where `vs_origin` is a `ReadPair` and `None` otherwise (`CostAbsence.NO_LIFT`).
  Everything that DISPLAYS the panel stays byte-for-byte: `score_line`, `lead_line` (`climb.line`, then `score_line`), `standing_rate`, `hierarchy_listing.py::_lift_row`, `readout.py:493–494`, `run_standing.py:342` `changes`; no `hierarchy.py`, `readout.py`, `hierarchy_listing.py` or webapp edit in this link.
  `tests/rules/test_run_standing.py`: keep the test; re-derive only the climb block's expectations (:277–288: the `at_c0.climb is None and held.climb is not None ...` line and the six value tuples) from the fixture's rungs (the `crown` lifts), reporting each changed expectation with why; its `vs_origin` asserts are untouched. No new function.
  Regenerate `openapi.generated.json`, `types.generated.ts`, `served-values.generated.ts` by their scripts (`RunStanding` gains `lift`).
- **Holders:** `RunStanding` (readers in Owns above); `Climb`/`ClimbRate` (`run_standing.py`, `hierarchy_listing.py:141–145`, `readout.py:492`); `LiftCost.of` (`bench.py`, `run_standing.py:233`, `bench_score`; `tests/factories.py:657` is gone after link 3).
- **Probes:** `sed -n '/^def _climb/,/^class RunStanding/p' promptpotter/domain/run_standing.py | grep -c "vs_origin"` 1 → 0; `git grep -c "vs_origin: PairedReading, usd" -- promptpotter/domain/bench.py` 1 → 0;
  `git grep -c "standing_rate" -- promptpotter webapp/lib webapp/components ':!*.generated.*'` 3 → 3 (kept); `git grep -c "def score_line" -- promptpotter/domain/run_standing.py` 1 → 1 (kept). **R22's probe (mint, ledger rule 7; `origin_panel` is dropped from it, the standing still folds the panel to serve it):**
  `git grep -cE "session\.bound_resolution, launch=|assert self\.origin is not None|COLUMN_GRADE|getattr\(own, headline\)|getattr\(self, self\.headline\)" -- promptpotter/application/bench/held_out.py promptpotter/application/bench/line.py promptpotter/application/evidence/head_to_head.py promptpotter/domain/bench.py`
  is 14 hits over 4 files at `d34d53dd2` → 0.
- **Parity:** the standing is `domain/`'s; the CLI/readout (`readout.py`), `narration.py`'s `lead_line`, the REST/MCP hierarchy listing (`climb`), `embedded_run`'s standing and the webapp (`facts.standing.lift`, already served inside the standing) all read the one `RunStanding`.
- **Keys:** NONE moves (§ The keys: `index.json` and `dashboard.json` are Opaque); `build_specs.py` prints link 3's key. Behaviour keys unmoved; `derived` digests move on `dashboard.json`, `index.json`, `readout.log`, `served.json` (named in the report).
- **Ledger:** strikes row (3) **`RunStanding.climb` prices the panel's lead** whole, and row (5) **`RunStanding.vs_origin` still reads the panel** whole with its root met as stated (the standing now holds the pick's ladder level; the panel pair stays served as the monitor, § Settled): name that sentence in the commit body's ledger hunk. File no row.

## Not in this chain
- `domain/export.py:199` `vs_origin=winner.origin_panel.lead` (`ExportMeasurement`: "the optimizer's own reading on the rows that chose it: not an estimate"), `application/bench/node_context.py:293` (a replayed round carries its panel),
  `served_dashboard.py:636,676`, `dashboard_rows.py`, `render/phase.py:141`, `arm_reading.py::on_origin_panel`, `lineage_queries.py:126`, `round.py::arm_readings`: these DISPLAY the panel (the monitor); none prices a lift or keys a decision. They stay; R22's heading says so.
- `OwnLevel`'s two fields becoming one keyed map: a filed shape (`PassGradedRecord.reading`, `BenchScore`, webapp `own.composite` readers); no row wants it once the column row exists.
- A resume binding today's `two_valued_observations` (`wiring.py:262`) beside the draw's (`partition.py:20`): after link 1 the bench is read under the draw's, the run's own cells under the bind; which wins on a panel change is a decision, not a deletion. Report as a sighting under R23.
- A cross-fork ladder level in the standing (decision 1).
- `run_standing.py:342` `changes` tests the origin by the panel pair's state (`vs_origin.state is SAME_INDIVIDUAL`) rather than the pick's identity: a display reading of the monitor, kept; name it in the report as a sighting.
- `BenchCurve` (`bench.py:530`): its `state` beside `area` is validated (`_area_where_read`), a different type read only by L4's curve; kept.
- **Shared with running chains:** filled by the orchestrator.

## Report
First line, a checklist each answered yes/no: (a) link-1 scorer-id check run, N declarations, none differing; (b) `gate.py --py --against <BASE>` run after link 1 and at the tip, every leg `UNMOVED` (paste the lines), behaviour_keys.json/estimator corpus byte-equal; (c) `pytest tests/edges/test_step_homes.py` green, the step counted N lines over the 437e home, a second walk counted nothing; (d) `--derived` red on exactly the named files; (e) per field link 4 touches, readers re-grepped, all stay. Then, each with its command: per link the commit and +added/−deleted under `promptpotter/`, tests and webapp
(`git diff --shortstat <BASE> HEAD -- promptpotter tests webapp`), `test_lines`/`test_facts` before → after; each Re-test and probe before → after (the ledger's five, the R22 probe 16 → 0); link 1's check (declarations checked, none differing);
the landing key before → after (link 3 only; unchanged after link 4); `gate.py --py --against <BASE>` and `--derived`: per optimizer whether decisions, requests and fingerprints moved (expected: none), which `derived` files moved; per fork leg whether `standing.lift` reads
(decision 1). Appendices: Rows closed (the five bold titles), the R23 sighting in full (the resume binding, `wiring.py:262`; filed by the lander, not by you) and the `changes` sighting, Symptoms (`file:line`, symptom, suspected root).
