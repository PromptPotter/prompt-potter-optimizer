# r14c: a frontier states its absence: a θ read on a sheet answers its reading, or the caveat and cell count that say why none stands, on every surface that serves or files a θ

## House rules
**Model: Opus. BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a fresh fetch at your claim
(`50807c6ac`, r02c's landing on r24f-2's `398f4b024` and r10e's `cabc247b2`, or later: r14b's landing may sit on
it). No judge is frozen for this chain and no `scn/r14c` exists: base on release/next itself. Record the sha and use
it everywhere. Every `path:line` below was read at `cabc247b2` and recounted at `50807c6ac`; the def is the cite,
recount each at your base. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test, no judge hunk, no designed red.** A red your link did not make (one `--changed` or the tip's
   `--against` traces to `<BASE>`) stops you, named. The proof is § Census, the link's probes and Proofs (by hand,
   never committed), `gate.py --changed`, `gate.py --web`, and the tip's `--against`.
2. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/roadmap.md`,
   `docs/specs/code-debt-cleanup.md`): rows closed, rows to file and CHANGELOG lines ride your report, verbatim.
3. **`gate.py --against <BASE>` builds the base's legs itself**: no `/tmp/base` worktree, no `/tmp/hb` run.
4. The co-author line names the model you run as. `scripts/complexity_ledger.py::BASELINE` and every generated file
   (`landing_key.json`, `*.generated.*`, the served contract, `behaviour_keys.json`) you regenerate on your branch by
   their scripts; the lander regenerates them again and merges none of their hunks.

**NOT LANDED** (on `origin/release/next`): `git grep -c "NO_CARRIED_CELL" origin/release/next -- promptpotter` prints
nothing, and `git grep -c "def caveat" origin/release/next -- promptpotter/application/bench/difficulty.py` prints 1.
Otherwise stop, named.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r14c <BASE>`; if `origin/wip/r14c` exists, continue from
it (read `git log` and `git show` on it first; its `<BASE>` is the sha its first commit body names, never a fresh
rev-parse). Push only `wip/r14c`, `arc/r14c`, `out/r14c-report`. Commit as soon as the link's first edit compiles,
push `wip/r14c` after every commit, a `wip:` commit at least every ~20 minutes. No xdist, no WSL gate, no paid call.

**WAITS-ON (content at `<BASE>`; any false: stop, build nothing):**
- r10e landed (it owned `optimizer_contract.py::Ruler` and `bench/node_context.py::BenchRuler`): `git grep -c
  "def _lever" <BASE> -- promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py` prints nothing (true
  at `cabc247b2` and `50807c6ac`).
- r24f-2 landed (it owned hunks in `views/render/ansi.py` and `views/render/phase.py`): `git grep -c
  "billed_beside_incurred()" <BASE> -- promptpotter/application/views/render/phase.py` prints nothing (1 at
  `cabc247b2`, nothing at `50807c6ac`).

**RUNS BESIDE** (each chain appends its own step at the `STEPS` tail and the lander re-chains the `leaves` keys; two
chains share at most ONE other file, defs named; generated files are the lander's). **Each check diffs a running
chain's branch from THAT chain's own base, never from `<BASE>`:** for each chain below whose `origin/wip/<id>` (else
`origin/arc/<id>`) exists, `git diff --stat <its base> origin/<that branch> --` over § File set prints nothing but
`steps.py` and generated files, and `git diff <its base> origin/<that branch> -- steps.py` holds no hunk inside a def
named yours below; otherwise stop, named. No branch: nothing to check, said.
- **r14b** (its base: `git merge-base origin/release/next origin/<its branch>`; landed in your BASE: nothing to check):
  the `STEPS` tail alone. You edit no line of `views/readout.py`, `session.py`, `records/run_wiring.py` or
  `campaign_store.py`. Where its step is in your BASE, your step leaves from its `enters`.
- **r16c** (its base: `origin/scn/r16d`, two judge commits on `2edb72be8`, before r10e and r24f-2): ONE shared file,
  `application/maintenance/steps.py`. Its: one step at the tail per link, `_wipe_cycles`, `on_top` (lifted out of
  `_fork_asks_are_starts`' closure) and `_ForkMend`'s wiped-take half. Yours: your step and its translator. You call
  `_ledgers`, `_MintedCycle`, `_stood_at_cut`, `_wipe_cycles` and `_ForkMend` as your BASE holds them and edit none of
  them. **The one def you may both touch is `on_top`:** where your BASE holds it lifted, you call it; where it does
  not, you make the same pure lift (§ File set), named in your report, and the lander keeps one. Your check's
  `steps.py` diff therefore allows r16c's hunks in `_wipe_cycles`, `on_top`, `_ForkMend` and `_fork_asks_are_starts`.
  A signature its landing moves under your call is the lander's re-point, named in your report.
- **r21b** (its base: `origin/scn/h21b`, the same commit as `origin/scn/r21b`): the `STEPS` tail alone (one step,
  `translate=None`). Its files (`pipeline_schema.py`, `pipeline_responses.py`, `datasets/authored.py`,
  `pipeline_resolve.py`, `optimizer_manifest.py`, `inner/spawn.py`, `scoring/sample_measurement.py`,
  `application/CLAUDE.md`) are none of yours.
- **r24h** (its base: `git merge-base origin/release/next origin/<its branch>`): the `STEPS` tail alone (one
  translator, one step), and a step home under `tests/edges/step_homes/<its BASE's key>/` that you never touch. Its
  files (`pipeline_schema.py`, `datasets/draft_patch.py`, `money_text.py`, `views/render/answers.py`, `library.py`,
  `scripts/build_ts_types.py`, three `webapp/components/` files) are none of yours.
- **r16g** (its base: `git merge-base origin/release/next origin/<its branch>`; it bases after r16c's landing): the
  `STEPS` tail alone (one step per link) and its own step home. Its files (`spend.py`, `spend_rollup.py`,
  `money_fold.py`, `records/money.py`, `money_text.py`, `money_admit.py`, `account_activity.py`,
  `views/render/answers.py`, `bench.py`, one judge hunk) are none of yours.

**The link ends:** its probes print what it says, `python scripts/gate.py --changed` and `--web` green, one commit
`type(scope): title` whose subject names `r14c link 1` and whose body keeps common.md's form (three one-line bullets
under 1000 characters: probes before → after; keys old → new and the step; smells fixed), and `<BASE>` in that body,
then `git push origin HEAD:refs/heads/wip/r14c`.

## ROOT IT CLOSES

**R14 · A fault is a filed fact some surface reports; no error ends in a log or a note**
(`docs/specs/code-debt-cleanup.md` § R14; read the row whole there). This chain closes ONE row, whole, with every
surface that row's state reaches:

- **A parent whose cells a warm ruler does not carry has no θ, and nothing says so** (h16d). At base,
  `difficulty.py::JudgingRuler.frontier` (`:62-84`), the one minting site, answers `None` for two causes: the sheet
  holds no scored cell, or a warm ruler carries none of its scored cells (`on` empty, `:70-72`). Every reader drops θ
  unsaid: potter's `detectable_move`, `measurand` θ clause and `confounds` θ line (`facade.py::parent_ability`), the
  filed level series (`LevelSeries.levels[rnd] = None`, read as no hold and `SeriesGap.UNREAD_ROUND`), the evidence θ
  table (`SubjectReading.ability`, a subject dropped from `EvidenceDetail.tsx::AbilityTable`), the export's `ability`,
  the L4 outer's transcript ("θ: no scored cell" of a level with scored cells) and the hard-samples frontier.
  **Re-test:** § Proof B: the second of two potter campaigns over one dataset names why its parent has no θ in its
  round-1 `confounds` blocks and its close-0 level series. Paused at round 0, its `series_reason`, evidence row,
  transcript level and hard-samples frontier name the absence, and its readout prints `unrated`.

R14's other row (a standing roster that no longer resolves) is r14b's. **R14's probe for the lander:** `git grep -c
"NO_CARRIED_CELL" -- promptpotter/domain/ruler.py` nothing → a count; `git grep -c "def caveat" --
promptpotter/application/bench/difficulty.py` 1 → nothing. With r14b landed, R14 reads DONE.

## Decided by the planner (build them; never reopen)

1. **The minting site answers the absence.** `domain/ruler.py::UnreadAbility(FrozenModel)`:
   `caveat: Literal[ThetaCaveat.NO_CARRIED_CELL] = ThetaCaveat.NO_CARRIED_CELL` (the one absence it states; the field
   keeps the name `caveat`, which the frozen trace reads) and `cells: int = Field(ge=1)` (the scored cells the sheet
   held, none on the scale); no validator. The name mirrors `paired_reading.py::UnreadPair` (a reading not read, for
   its one reason).
   `JudgingRuler.frontier(sheet) -> AbilityReading | UnreadAbility | None`; `None` only where the sheet holds no
   scored cell (nothing was read: no θ and no caveat), answered on an empty `scored` before `theta_caveat` is asked
   (its `None` also means "θ is ability"). **One predicate for the absence:** `frontier` asks `theta_caveat` once;
   `NO_CARRIED_CELL` answers `UnreadAbility(cells=len(scored))`, any other answer stamps the reading as
   today (any other answer means a scored cell is on the scale, so `fit_theta` answers: `rasch.py::fit_theta`
   returns `None` only when no response key is on the ruler). `JudgingRuler.caveat` deleted. No facade property, no
   second deriver.
   `optimizer_contract.py::Ruler.frontier` and `node_context.py::BenchRuler.frontier` take the annotation.
2. **`ThetaCaveat.NO_CARRIED_CELL = "no_carried_cell"`**, first in severity order (with no carried cell there is no
   θ, so no prior stops one: it wins over `PRIOR_DOMINATED`, whose words claim a θ). It withholds (`withholds`
   unedited). Its `THETA_CAVEAT_INFO` row: label "No θ: none of its samples is rated yet"; detail "No sample it
   answered has a difficulty rating yet: ratings come from other candidates' answers, and none of those covers these
   samples. Its fitness stands; θ appears once other candidates answer them."; tone `attention`. No `AbilityReading`
   carries it.
3. **`theta_caveat(ruler: DeltaRuler | None, rows: Collection[GradedCell]) -> ThetaCaveat | None` is total:** no
   scored key answers `None` first; a warm ruler carrying none of the scored keys answers `NO_CARRIED_CELL`; else
   today's order over the keys `JudgingRuler.caveat` reads today (`difficulty.py:57-60`: the scored keys as a list,
   `is_prior_dominated(rows)`), so no caveat a reading carries moves. `Collection`, never `Iterable`: it reads the rows
   twice. `frontier` passes `sheet.cells` (a `tuple[GradedCell, ...]`: `CellSheet` has no `__contains__`, so mypy
   refuses the sheet itself as a `Collection`). It imports `domain/cell_fold.py::is_prior_dominated` (Runs, as `ruler.py`; measured: no cycle) and
   `domain/scoring.py::GradedCell` (Pipelines, inward).
4. **Every reader states it from the value it already holds**; the type change reaches each in the one commit:
   - **potter:** `PotterView.parent_ability` takes the type; `_r_measurand`'s θ clause and `detectable_rows` read a
     reading alone (an absence is no θ); `_r_confounds` states the caveat of a reading or of the absence;
     `_caveat_measure`'s absence arm: " None of the parent's {cells} scored {units} carries a difficulty rating yet."
   - **`LevelSeries`:** `levels` typed and described; `level(rnd)` answers a reading alone, never withheld;
     `withholding` reads either's caveat.
   - **L4:** `proxies.py::series_reason` meets the absence in its withheld loop, so `UNREAD_ROUND` arises only with no
     scored cell; `inner_cell_facts`' `calibration_model` reads readings alone; `inner/transcript.py::_level` words the
     absence as a withheld θ by its label, and keeps "θ: no scored cell" for `None`.
     **`SERIES_GAP_HEAD[UNREAD_ROUND]` keeps its words** ("a round holds no scored cell on its series' δ scale"): true
     of a legacy value and the new one alike, and `series_reason` is filed in L4 outer rows (the `promptpotter`
     report's `InnerFacts`) that no step translates.
   - **Evidence:** `SubjectReading.ability` typed, its comment naming the absence; `comparison.py::_row_verdicts`
     takes its majority from readings alone, and an absence row reads `ruler_unstamped` as a null one does (an unread
     θ sits on no scale). `read.py:749` passes the type through unedited.
   - **Export:** `ExportMeasurement.ability` and `build_export`'s `level` typed, the comment naming the absence.
     `EXPORT_ARTIFACT_VERSION` stays 10 (its docstring: an old reader meeting the new arm fails validation, never
     misreads; a legacy `null` is translated by the step). `bench/export.py:67` unedited.
   - **Readout:** `ansi.py::render_round_verdict` takes the type; its `⚠ θ caveat` line reads the absence's caveat as
     a reading's. `phase.py::render_progress_table` prints `---` for `None` and `unrated` for an absence.
     A served round's `hold_withheld` is worded where its `hold_up` is: one def beside `phase.py::held_up_line`,
     `θ hold withheld: {label} [{value}]`, read by `render_round_block` (the round's own block, where a hold would be
     said) and by `render_holds` (the stop's list), each where `hold_up` is `None` and `hold_withheld` stands. So the
     readout names every caveat the served dashboard names (the frozen `offline_run.py::hold_up_doors` reads that
     parity; at base `render_round_verdict` names the round's OWN level's caveat alone, and a hold withheld by the
     adopted's goes unsaid). No second spelling of which caveat withholds a hold: the served value is read, and
     `views/readout.py` already calls both.
   - **Hard samples (kept):** `cell_rows.py::HardSamples` gains `frontier: AbilityReading | UnreadAbility | None`,
     the frontier's answer; `hard_sample_sorter.py::build_hard_samples` takes it and reads θ for `pick_score` only
     from a reading whose caveat does not withhold (at base `measurement_log.py:291` reads `frontier.theta` under any
     caveat); `measurement_log.py::cycle_hard_samples` hands it; `heatmap.py::render_hard_sample_heatmap` names the
     absence's or a withholding caveat's label where it stands. Its two other callers (`measurement_log.py:366,380`)
     pass `None` unedited.
   - **Webapp:** `EvidenceDetail.tsx::AbilityTable` keeps a subject whose ability is an absence: the θ cell its
     caveat's `THETA_CAVEAT_INFO` label (`Caveat`), its `cells`, model and ruler placeholders.
   - **OUT, not this root:** `read.scale is None` (`evidence/read.py:692,749`: a cycle with no level series) and a
     cold stamp in `cycle_hard_samples` (`measurement_log.py:283`: a flat scale, `pick_score` deliberately unread):
     both "no scale yet". `OuterSignalPanel.tsx` already words `hold_withheld` by `THETA_CAVEAT_INFO`: unedited.
5. **One translating step** (the operator, 2026-12-17: "its fine if any data is gone. we want a clean beautiful
   codebase."). A legacy `null` level is translated where the ledger's own facts prove its cause; where they do not,
   its cycle drops. Never a "cause unknown" member, never an empty step, never a reader of two shapes. § Link 1, the
   step.

## File set (every file this chain may edit; any other is a cut)
- `promptpotter/domain/ruler.py`: `ThetaCaveat` (member, docstring), `THETA_CAVEAT_INFO` (row, comment),
  `theta_caveat`, `UnreadAbility` (new), `AbilityReading.caveat`'s comment, `LevelSeries.levels`, `.level`,
  `.withholding`.
- `promptpotter/application/bench/difficulty.py`: `JudgingRuler.caveat` (deleted), `JudgingRuler.frontier`, imports.
- `promptpotter/application/optimizer_contract.py::Ruler.frontier`, `promptpotter/application/bench/node_context.py::BenchRuler.frontier`:
  the annotation and its import, each.
- `promptpotter/application/optimizers/potter/dispatch/facade.py::PotterView.parent_ability`;
  `.../potter/dispatch/injections/panels.py`: `_r_measurand`, `detectable_rows`, `_caveat_measure`, `_r_confounds`,
  the `:60` import.
- `promptpotter/application/evidence/subjects.py::SubjectReading.ability`;
  `promptpotter/application/evidence/comparison.py::_row_verdicts`.
- `promptpotter/domain/export.py`: `ExportMeasurement.ability`, `build_export`'s `level`.
- `promptpotter/domain/l4/proxies.py`: `series_reason` (if its typing asks), `inner_cell_facts`;
  `promptpotter/application/inner/transcript.py::_level`.
- `promptpotter/application/views/render/ansi.py::render_round_verdict` (annotation, import);
  `promptpotter/application/views/render/phase.py`: `render_progress_table`, `render_round_block`, `render_holds`, one
  new def beside `held_up_line`.
- `promptpotter/application/views/measurement_log.py::cycle_hard_samples`;
  `promptpotter/application/intelligence/hard_sample_sorter.py::build_hard_samples`;
  `promptpotter/domain/cell_rows.py::HardSamples`; `promptpotter/application/views/render/heatmap.py::render_hard_sample_heatmap`.
- `webapp/components/searchpoint/EvidenceDetail.tsx` (`Ability`, the θ columns, `Caveat`, `AbilityTable`).
- `docs/methods/verdict-resolution.md` (§ "States where θ is NOT ability", `:110-139`); `docs/concepts/dispatch-hub.md`
  (the `measurand`, `detectable_move`, `confounds` rows, `:213-215`).
- `tests/rules/test_estimator.py` (`:109-113,128-133`: they read `frontier(...)` as a reading; narrow to it, a
  re-point, never a new fact).
- `promptpotter/application/maintenance/steps.py`: one step at the `STEPS` tail and its translator; and, only where
  your BASE still holds `on_top` as a closure inside `_fork_asks_are_starts`, its lift to one module-level def that
  `_fork_asks_are_starts` calls, its body byte-for-byte (§ the step, item 4; r16c's link 1 makes the same lift).
  `BASELINE` and every generated file by its script.
- **Read, never edited:** `evidence/read.py`, `bench/export.py`, `domain/dashboard_rows.py`, `domain/l4/inner_facts.py`,
  `views/readout.py`, `OuterSignalPanel.tsx`, `tests/factories.py` (`level_series` builds readings and `None`); the
  judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
  `scripts/gatehouse/`, `scripts/gate.py`).

## Symptoms at BASE (read at `cabc247b2`, recounted at `50807c6ac`)
In your files, each fixed in the link:
1. `difficulty.py::JudgingRuler.frontier` answers `None` for two causes, so every reader drops θ unsaid (the row).
2. `difficulty.py::JudgingRuler.caveat`: a second spelling, private to the bench, of how a sheet becomes the deriver's
   input (deleted).
3. `ruler.py::ThetaCaveat`'s docstring, "read off the cells a θ was read on", which the new member breaks: "the cells
   a θ is read on, or would be".
4. `ruler.py:133`, `THETA_CAVEAT_INFO`'s comment, "A footnote to a θ, never an alarm: the reading stands": "…; 
   `no_carried_cell` says why no θ stands".
5. `ruler.py::theta_caveat` is not total: `theta_caveat(None, [], prior_dominated=False)` prints `cold_ruler`, a
   caveat of a parent that has no θ.
6. `panels.py::detectable_rows`' docstring, "``None`` with no parent θ", names no reader that says why: "(`confounds`
   says why)".
7. `measurement_log.py:291` reads `frontier.theta` for `pick_score` where the caveat withholds θ.
8. `subjects.py:128` ("null off it"), `export.py:106` ("``None`` where no scored cell sits on the series' scale"),
   `LevelSeries.levels`' description ("Null where it holds no scored cell on the scale"): each names the absence.
9. `EvidenceDetail.tsx:262` (`AbilityTable`) drops a subject with no reading unsaid.
10. `transcript.py:44` (`_level`): "θ: no scored cell" said of a level with scored cells, none carried.
11. `phase.py::render_round_block` and `render_holds` word a served `hold_up` alone; a served `hold_withheld` (any
    caveat) goes unsaid in the readout.

Elsewhere: none named; what you meet goes to the report's Symptoms.

## The keys
- **L** moves (one step, translating). Your base's key: `landing_key.json` `key`, equal to the last `STEPS` entry's
  `enters` (`9943b7c03b521b20` at `cabc247b2` and after r24f-2 and r02c, which move no L; r14b's landing moves it
  where it sits under you; unequal: stop). Measured over `scripts/build_specs.py::landing_key_table`'s parts (a trial
  edit at `50807c6ac`, the critique's): `ThetaCaveat` sits in five `KINDS` rows (cycle export, cycle ledger, draft
  export, draft ledger, workspace ledger), `LevelSeries` in the three ledgers, `AbilityReading` in all five; all three
  in `tables.record`; and `reports.promptpotter`'s `InnerFacts.series_reason` (`ThetaCaveat | SeriesGap`) gains a
  value (no step: Decided 4). A part outside those moving: stop, named.
- **P** moves: `ThetaCaveat`, `THETA_CAVEAT_INFO`, `SubjectReading.ability` (the new `UnreadAbility`),
  `ServedRound.hold_withheld`'s enum; the generated files by their scripts (`SERVED_CONTRACT` `127a734f975a85e4` at
  `50807c6ac`). `LevelSeries` and `HardSamples` are filed or internal, served nowhere (neither is in
  `docs/specs/openapi.generated.json` or `events-asyncapi.generated.json` at `50807c6ac`). A served model outside
  these moving: stop, named.
- **Webapp:** `EvidenceDetail.tsx` and the generated files; `gate.py --web` holds the shape.
- **B:** potter's fingerprint moves (`offline_run.py::unrun` keys `panels.py`'s and `facade.py`'s never-run
  statements and module-level import sets by AST). **The estimator is expected UNMOVED:** its held corpus
  (`promptpotter/assets/estimator_corpus.json`, the L4 leg's inner half, which `offline_run.py:3209-3215` writes as
  `inner.inner_half()`) holds 126 levels in 63 series lines over 21 inner campaigns at `50807c6ac`, none null (60
  `cold_ruler`, 66 `prior_dominated`), and its inner potter panels read the origin on a round-1 ruler that carried the
  same cells as each close-0 reading. It may move only where an inner level or an inner potter request now carries
  `no_carried_cell`, named with the request file and the level; any other estimator move stops, named. Every other
  fingerprint unmoved; another moving stops, named.
- **T:** `treatment:potter` moves with potter's fingerprint (`Treatment.behaviour` hashes
  `optimizer_manifest.py::behaviour_key`, which reads the fingerprint): `python scripts/offline_run.py --digests` at
  base, and at the tip AFTER regenerating, old → new. Banked potter cells are asked again, paid, and so is every
  banked L4 outer cell whose seat runs potter: an outer cell's key hashes its seat's treatment digest
  (`domain/l4/cells.py::cell_key`, built in `inner/spawn.py::panel_rows` from `plan.treatment.digest`), with the
  estimator moved or not. Any other treatment moving stops, named. An L4 instrument id embeds the estimator (`offline_run.py:2593`; `inner/spawn.py::_identity_config`
  keys an outer dataset's cells by it): where, and only where, the estimator moved by B's rule, every banked L4 outer
  cell under that instrument is asked again, paid, whatever its inner optimizer, said for the operator with the
  instrument ids old → new. With the estimator unmoved, every instrument id reads UNMOVED, said.
- **Legs under `--against`:** a leg may move only where:
  - (i) a level, a subject's ability, a hold or a potter `confounds` line now carries `no_carried_cell`, or an L4
    outer request words it (`inner/transcript.py::_level`, `series_reason`). Raw by nature (a ledger's level, a
    request's payload): each named with its line.
  - (ii) a promoted round whose served `hold_withheld` stands gains the `θ hold withheld` line in its round block and
    in the stop's list (the leg's `readout.log` lines), and every `holds.withheld` entry reads `True`. Any optimizer's
    leg, not potter's alone: every close files the level series (`runner/round.py::close_round`) and
    `dashboard_rows.py` serves `hold_withheld` off it for any promoted round.
  - (iii) a cycle whose hard-samples frontier withholds θ (or is the absence) serves no `pick_score`: its cells read's
    `order` falls to `difficulty` where it was `info_gain`, and its readout heatmap's leaderboard follows.
  - (ii) and (iii) move derived files alone: a raw move traced to either stops. Each move named with its leg and
    figures and counted by kind. A `holds.withheld` entry reading `False` stops the link (the judge is frozen); any
    other move stops, named.
- **`piece_edges`** and every other `surface-ledger` row: unraised (no new import crosses the piece order).

## What the planner trialled, and what it did not
At `2edb72be8` and `cabc247b2`, nothing committed. Measured: the landing-key parts above; `domain/ruler.py` →
`domain/cell_fold.py` makes no cycle; `offline_run.py::picked` reads a level dumped as `{"caveat": …, "cells": …}` as
`theta`/`se` `None` beside `cells` and `caveat` (`_at` answers `None` for a missing key, never raises); the step homes
hold one ledger with null levels (§ the step); `tests/edges/test_step_homes.py` asserts every translating step bites
on some home (that ledger is the bite) and a second walk counts nothing. **Row reproduced** at `2edb72be8` (a
throwaway test on the `world` fixture, Proof B's shape): two `await world.campaign("potter", rounds=1, rows=60)` in
one world; the first's round 1 read θ 0.518 on a cold ruler; the
second's read θ `None` on a ruler of 20 cells carrying 0 of the parent's 14 scored rows, admission 0.85 (h16d's
figures), and its round-1 `l1_critique` call filed no `detectable_move` and no `confounds` injection. At `rows=30`
and `rows=40` the second campaign's parent θ stands (`flat_ruler`): use 60. **The critique, at `50807c6ac`:** the
same figures; round 1 files `l1_critique` AND `l1_generate`. Run to its end, the second campaign holds the absence
in its close-0 series alone: its last close reads level 0 on 20 cells, so `series_reason` reads `flat_ruler`, the
served hold `prior_dominated`, the evidence and hard-samples frontier a reading. Paused at `step_rounds=0`, the
absence stands on every surface (`{0: None}`, `unread_round`, evidence `None`, frontier `None` over 14 scored,
"θ: no scored cell"); resumed, round 1 reads as unpaused. Hence § Proof B's pause. **The planner, at `50807c6ac`:**
a `rounds=1` campaign then a `rounds=0` one in one world: the second ends with series `{0: None}`, `export.json`
`measurement.round` 0 and `ability` `null`, and item 2's raw count 14 of 14 (§ the step's export half). **Not
trialled:** any edit; which
legs move; the estimator (expected unmoved from its corpus, not run); the desk home's null levels; that the resume's
round-1 requests are byte-identical to an unpaused run's (the figures match).

## Census (no commit; its output opens the report)
1. `<BASE>`; `landing_key.json` `key`, the last `STEPS` entry's `enters`, `SERVED_CONTRACT`; `piece_edges`,
   `test_lines`, `test_facts` from `scripts/complexity_ledger.py`.
2. Holders, each a `git grep -n` at `<BASE>` (a holder outside § File set is a cut):
   - `theta_caveat\|\.caveat(` over `promptpotter scripts tests`: 7 lines at `50807c6ac`: the def `ruler.py:177`, its
     comment `:320`, `difficulty.py:28,60,82`; `offline_run.py:2747` (a trace field's name) and `factories.py:550` (a
     docstring) hold no def or call: neither is a cut.
   - `\.frontier(` over `promptpotter tests`: `difficulty.py:195`, `node_context.py:367`, `facade.py:335`,
     `evidence/read.py:749`, `measurement_log.py:287`, `test_estimator.py:109,128,129`.
   - `\.ability\b` over `promptpotter`: `comparison.py:213,227,229`.
   - `\.levels\[\|\.levels\.` over `promptpotter`: `transcript.py:43`, `proxies.py:168,171,222`, `phase.py:108`,
     `readout.py:488`, `bench/export.py:67`, `ruler.py:378,390` (`proxies.py:206` is the bench curve's `levels`, no
     level series).
3. The RUNS BESIDE checks.
4. The step's census: per step home under `tests/edges/step_homes/`, its `level_series` lines and null levels by
   ledger (at `50807c6ac`: one ledger holds nulls, § the step); `level_series` lines in a workspace ledger (none;
   any: stop, named); draft ledgers among the homes (none); `export.json` files among the homes and their
   `measurement.ability` (one, `4bfc9499eab3e86b`'s, a reading).
5. Proof A's and Proof B's base halves.

## Link 1 [L, P, B, T, webapp]. A θ read on a sheet answers its reading or the absence that says why
Edits: Decided 1-4, by § File set. `docs/methods/verdict-resolution.md` gains a first bullet, **No carried cell**
(`no_carried_cell`), in the list's form: the state (no θ: none of the scored cells is on the judging scale), why it
withholds, that the reading is an `UnreadAbility` and not a θ, and that a second campaign over one dataset and config
meets it at its origin (the parent line's rows leave the fit, and the origin panel's cells had no other answerer).
`dispatch-hub.md:213-215`: `measurand` and `detectable_move` read `parent_ability`🧩 where it is a reading;
`confounds` reads its `caveat`🧩, a reading's or the absence's, with its number (the absence's `cells`🧩).

**The step** (Decided 5), over every `level_series` line of every cycle's and draft's ledger
(`steps.py::_ledgers(tree, "cycle_events.jsonl")`), each level `null` at round `r`:
1. **A cold stamp** (`series.stamp.id` starts `flat`, `RulerStamp.cold`): stays `null`. A cold ruler carries every
   scored cell, so the cause is "no scored cell", today's meaning.
2. **A warm stamp:** the round's ended-on individual at that close, read off round `r`'s `round_closed` line standing
   there (for the line's own round, the `round_closed` it is banked beside, filed right AFTER it): `election.leading`,
   unless `election.ending` is `held`, then `election.adopted.arm` (`domain/round.py::Election.ended_on`). `n` = the
   distinct sample keys among that individual's `cells[<individual id>]` entries (`[sample_key, answer, replayed]`,
   `domain/scoring.py::WalkedCell`; `replayed` filters nothing, as the fold reads it) in every `round_closed` standing
   up to the line (its own round's close included), each graded by the `sample_scored` line whose `result.answer` is
   that entry's answer. An entry whose answer no `sample_scored` line of the cycle's ledger or its mint chain files is
   a count the raw lines cannot make: item 4, never a silent `n` short. A key counts where any of its rows has `result.fitness` non-null and
   `result.error_category` absent or in the charged set, frozen in the step as `ERROR_CATEGORY_INFO` reads it at
   `50807c6ac` (`domain/phases.py`): `{"CLIENT", "PARAMETER_REFUSED", "PIPELINE", "HALTED", "UNKNOWN"}`. That mirrors
   `domain/scoring.py::GradedCell.scored` (an errored row's wire `fitness` is `0.0`, `_ERRORED`, so the category
   decides) and `CellSheet._standing` (one row per key, a scored row winning) over the rows
   `domain/round.py::InRunCells.sheet` folds. `n ≥ 1` ⇒ `{"caveat": "no_carried_cell", "cells": n}`; `n = 0` ⇒ stays
   `null`.
3. **A fork's** rows before its cut are its parent's lines up to `CycleMintedRecord.forked_at_offset` (the step file's
   `_MintedCycle` and `_stood_at_cut` read that cut): count them with its own.
4. **What the raw lines do not settle.** A `level_series` line no `round_closed` follows is read by nothing
   (`runner/round.py::close_round`: "a series no close stands on is read by nothing"): it stays as filed, counted.
   Every other line's rounds closed before it, in its own ledger or, below a fork's cut, its mint chain's, and every
   close's `cells` entry is built from a `sample_scored` line it walked (`domain/cycle_state.py::_walked_cell`). So
   the counts the raw lines cannot make are a fork's whose mint chain is not on disk (`_stood_at_cut` yields nothing
   for a missing ledger) and an entry with no filed answer (item 2): states no product act makes
   (`commands/cycle_acts.py::delete_cycle` removes an empty stub fork alone). Such a cycle drops with every cycle on
   top of it, wiped as `_fork_asks_are_starts` wipes: the set its `on_top` closure names, `_wipe_cycles` (tombstones,
   owned inner trees, the pointer moved) and `_ForkMend`'s wiped-take mend off a standing parent. `on_top` is a
   closure at `50807c6ac`, and r16c's link 1 lifts it (§ RUNS BESIDE): where your BASE holds it lifted, call it; where
   it does not, lift it (§ File set), named in your report (the lander keeps one lift). Where
   `_ForkMend` cannot mend a take without `_fork_asks_are_starts`' own mint translations, stop, named. An L4 inner
   cycle drops with the outer cycle that owns its tree. A draft that reaches the arm is removed whole as
   `infrastructure/store/draft_store.py::DraftStore.discard` removes one (its directory, by `rmtree_robust`, which
   `steps.py` imports), never by calling the store. Each counted in `tree.did`.
Read raw lines, never today's fold: a step is frozen code, and the app's fold moves away from it. Then each cycle's
and draft's `export.json` whose `measurement.ability` is `null` takes the translated level its ledger's last
`level_series` line holds at `measurement.round` (the series `bench/export.py` wrote it from, `standing.level_series`).
`Step(<your base's key>, <the regenerated key>, "r14c: a legacy null level with scored rows on a warm stamp is a
stated absence; an unsettled cycle drops")`.
**The step's proof** (by hand, uncommitted):
- **Raw counts on step home `tests/edges/step_homes/88d7a519e9b05eae`.** Its L4 inner cycle `cycle_57644f6532c1` lies
  under `.inner/promptpotter-self.smoke__4f54e6~cycle_62e00830a34a_fork_bb979a6c/default/campaigns/justlogic.d234__212392cf2ab3/cycles/`
  once r02b's step (`88d7a519 → 0502274c`, "an inner campaign lies in its asker's tree") has walked it (the committed
  home holds it under `~cycle_62e00830a34a`; its 4 nulls stand intact after the walk, measured with `walk_steps` on a
  copy at `50807c6ac`). Four null levels on warm stamps (`ddac3daf…`, `6635fb55…`): round 0 at closes 0 and 1, round
  1 at closes 1 and 2 (round 1 ended `moved` on `12e8473d…`; round 2 `held`, so it ends on the origin, which read θ on
  2 cells at that close). Print each translation from the raw lines alone (line, round, ended-on, `n`): origin
  `2ce97c49…` `n` 2 at close 0 and 4 at close 1 (its round-1 `adopted` re-reads join; its two `bench` rows sit in no
  close's `cells`), `12e8473d…` 2 at closes 1 and 2 (all-hit: `no_carried_cell` wins over `prior_dominated`). The home
  holds no archive (rows reach `InRunCells` only through `closed_rounds` → `walked_rows` → `stores.archive.answer`,
  so `_with_rows` raises `NotFoundError` there): no fold reads its rows. A null there falling to the drop arm stops
  the link, named.
- **Raw beside fold, on Proof B's base home.** At BASE, before any edit, copy the world's home at the pause
  (§ Proof B) to a kept directory and print `InRunCells(closed_rounds(...)).sheet(<origin>)`'s scored count (14)
  beside item 2's raw count over the copy's ledger (14). At the tip, walk the new step over that copy
  (`maintenance/migration.py::steps_from(<BASE key>, …)`, `maintenance/landing.py::walk_steps`): its close-0 level 0
  becomes `no_carried_cell` with `cells` 14, equal.
- **The export half.** No step home holds a `null` `measurement.ability` (§ Census 4), and a pause writes no export
  (`bench/export.py::ExportProjection.drain`: "a pause or a cycle no round closed has none"). An ended cycle whose
  winner's round reads a `null` level does (`level=series.levels[winner.round]`). So, in a second throwaway world:
  `await world.campaign("potter", rounds=1, rows=60)`, then `await world.campaign("potter", rounds=0, rows=60)`
  (`budget.rounds` 0 runs the origin alone, `domain/campaign.py::CampaignRunsWith.budget_rounds`), which ends and
  writes `export.json`. **Measured at `50807c6ac` (the planner's throwaway probe):** its series `{0: None}`, its
  export's `measurement.round` 0 and `ability` `null`, and item 2's raw count at close 0 is 14 of 14 entries (every
  entry's answer filed). At BASE copy that home and print the same; at the tip walk the step over the copy: the
  close-0 level and the export's `ability` both become the absence, `cells` 14. A base that does not print those
  figures stops the link, named.
- The step is idempotent (a translated level is no `null`: a second walk counts nothing, `test_step_homes.py`); its
  bite on `88d7a519e9b05eae` is the one `test_step_homes.py` asks of a translating step, so no new step home. Every
  other step home holds no null level (counted at `50807c6ac`): nothing translated there. The gate's `tests/edges`
  walks the step homes.

**Proof A** (by hand, uncommitted; sheets from `tests/factories.py`'s helpers): print `theta_caveat` and
`JudgingRuler(...).frontier` for (a)-(c) a 14-row sheet with mixed hits, (d) all-miss, (e) empty: (a) a warm
`DeltaRuler` over 20 keys, the sheet on 14 other keys: `no_carried_cell`, `UnreadAbility` with `cells` 14; (b) the same
with one key shared: `unmeasured_delta`, a reading with `unlinked` 13; (c) `ruler` `None`: `cold_ruler`, a reading;
(d) all-miss on (a)'s keys: `no_carried_cell`, `UnreadAbility`; (e) an empty sheet on a cold ruler: `None`, `None`.
Base half: (a) prints `JudgingRuler.caveat` `unmeasured_delta` beside a `None` frontier, the h16d state; (e) prints
`cold_ruler`.
**Proof B, the re-test** (by hand: a throwaway file under `tests/` on the `world` fixture, deleted before the commit):
`await world.campaign("potter", rounds=1, rows=60)`; then the second as
`paused = await world.campaign("potter", rounds=1, rows=60, step_rounds=0)`: read rows 2, 3, 5, 6, 8 and the
readout's round-0 table at the pause; then `second = await world.resume(paused.hop)` for rows 1, 4, 7. Run to its end
unpaused, the second campaign's last close re-reads the origin on 20 cells and the absence leaves every surface but
the close-0 series (§ What the planner trialled): the pause is what shows it. Wrap `panels.detectable_rows`
(monkeypatch) to print, per call, `b.parent_ability`, `len(b.ruler.delta_ruler.delta)`, the parent's scored rows, how
many the ruler carries, `b.bounds.admission`. Print base beside tip:

| # | Surface | Base | Tip |
|---|---|---|---|
| 1 | after the resume: round 1's `l1_critique` AND `l1_generate` `LIVE CAVEATS` blocks, verbatim from each `llm_call` payload | absent | the label and " None of the parent's 14 scored samples carries a difficulty rating yet." |
| 2 | at the pause: level 0 of the close-0 `level_series` line | `null` | the absence, `no_carried_cell`, `cells` 14 |
| 3 | at the pause: `proxies.series_reason(paused.result)` | `unread_round` | `no_carried_cell` |
| 4 | after the resume: served round 1 `hold_withheld` (`answer_read(CycleDashboardParams(...))`) | `prior_dominated` | `prior_dominated` (unmoved: round 1's own level withholds first) |
| 5 | at the pause: evidence origin subject `ability` (`subject_evidence(stores, [Subject(campaign_id)])`) | `None` (dropped from the table) | the absence, `cells` 14 |
| 6 | at the pause: `inner/transcript.py::_level(paused.result.level_series, 0)` | "θ: no scored cell" | "θ withheld: No θ: none of its samples is rated yet" |
| 7 | the readout: round 0's progress-table θ cell at the pause; after the resume, round 1's block and the stop's list | `---`; no hold line (round 1's verdict already prints `[prior_dominated]`) | `unrated`; the `θ hold withheld: … [prior_dominated]` line in both places. `[no_carried_cell]` appears nowhere in this world, said |
| 8 | at the pause: `cycle_hard_samples(...).frontier` | (the field is new; the frontier is `None` over 14 scored) | the absence; no `pick_score` |

Base half: at the pause, the base column of rows 2, 3, 5, 6, 8; after the resume, round 1 reads θ `None`, ruler 20,
parent 14, carried 0, admission 0.85, no `detectable_move`, no `confounds`. **If the base half does not reproduce the
state, stop the link, named, with the figures: the row stands** (Proof A alone never closes it).
**Probes:** `git grep -c "def caveat" -- promptpotter/application/bench/difficulty.py` 1 → nothing; `git grep -c
"NO_CARRIED_CELL" -- promptpotter` nothing → a count; `git grep -c "class UnreadAbility" --
promptpotter/domain/ruler.py` nothing → 1.
**Stop-if:** an import cycle at `ruler.py`'s new imports (never a function-local import); P unmoved; a key part,
fingerprint or treatment outside § The keys moving; a leg move outside § The keys' allowance; a step-home null falling
to the drop arm; Proof B's base not reproducing.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> arc/r14c` names only § File set; the judge's paths are empty; `views/readout.py` untouched.
2. Ledger § R14: the row **A parent whose cells a warm ruler does not carry has no θ, and nothing says so** deleted;
   the heading's probe line and counts from the report; R14 reads DONE with r14b landed (else PARTLY, next r14b).
3. The keys said to the operator old → new before the landing: the landing key and the step (its counts on the desk
   home by `land-data --dry-run`: levels translated, kept `null`, orphan lines kept, cycles dropped), the served
   contract, potter's behaviour key and `treatment:potter` (banked potter cells, and banked L4 outer cells whose seat
   runs potter, asked again, paid). The estimator and
   the L4 instrument ids: unmoved, said; only where the report names an estimator move (§ The keys B's rule), the
   instrument ids old → new and every banked L4 outer cell under them asked again, paid. The step's `leaves`
   re-pointed where another step landed first (r14b's, r16c's, r21b's, r24h's, r16g's), `landing_key.json`
   regenerated, the step homes walked again; where r14c lifted `on_top` and r16c's landing lifts it too, one lift
   kept.
4. A screenshot of the evidence θ table on a desk home holding a subject whose ability is an absence: a display field
   is not done until it is SEEN rendering (`webapp/CLAUDE.md`).

## Report (`report.md` on `out/r14c-report`, at most 400 words, then appendices)
First line, a checklist, each `TAKEN` with its number or `NOT RUN: <why>` / `STOPPED: <the stop-if>`: [base sha]
[census: holders, counts] [RUNS BESIDE checks, each against its chain's own base] [the step: the step home's four
raw translations; raw beside fold on Proof B's base home; the export half; other homes untouched] [Proof A, five
cases, base beside tip] [Proof B: the table, base beside tip, with the figures] [probes, three] [landing key old →
new, the parts that moved] [`SERVED_CONTRACT` old → new] [behaviour keys: potter's old → new; the estimator UNMOVED,
or its move traced to `no_carried_cell` with the request file and level and every L4 instrument id old → new; every
other unmoved] [`--digests`: `treatment:potter` old → new, every other] [`--against`: legs UNMOVED, count; each moved
leg named, with its kind (i)-(iii)] [`gate.py --web`]. Then: the commit, +added/−deleted under `promptpotter/`,
`webapp/` and in test code, `test_lines` and `test_facts` before → after (each unchanged); `on_top` lifted or called;
decided in-run. **For the operator:** the key moves, the step's counts, and which banked cells are asked again, paid:
potter's, every L4 outer cell whose seat runs potter (`treatment:potter`'s move), and, only where the estimator
moved, every L4 outer cell under the instrument ids it re-keys, named.
Appendices: **CHANGELOG lines** ("When a candidate or round has no θ because none of its samples is rated yet, the
evidence θ table, the export, the run's readout and the optimizer's own prompt now say so, instead of leaving θ
blank"; "The run's readout now names the caveat that withholds a promotion's θ hold, as the dashboard does"; "The
hard-samples view ranks by difficulty rather than information gain when the cycle's θ is not ability (a flat or
prior-pinned scale, or no rated sample), instead of steering by a θ that does not hold"; where `treatment:potter`
moved, "Banked potter results, and banked optimizer-tuning (L4) cells whose tuned optimizer is potter, are measured
again, and paid for, on their next run"; and ONLY where the estimator moved, "Banked optimizer-tuning (L4) cells
measured under the tuning instruments this release re-keys, <the instrument ids you report>, are measured again, and
paid for, on their next run", dropped when nothing moved); **Row
closed** (**A parent whose cells a warm ruler does not carry has no θ, and nothing says so**); **R14's heading**
(probe, counts, files); **Rows to file** (any cut); **Symptoms** (`file:line`, symptom, suspected root) for what you
met beyond this brief.
