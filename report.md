# r21b report (run 2)

[base] TAKEN `e8bc8e1ea` (origin/scn/h21b); origin/main last commit Sat Dec 12 01:54:04 2026 +0100. Run 2 continued from `wip/r21b` `a5767208f`. Run 1's report (`wip/r21b-run1-out`) stands for the census, link 1/2 probes, the seat, the plan-time refusals and the class; nothing there moved.
[link 1, link 2] TAKEN as run 1 reported (probes, the seat's said string, both ids equal, stamps `outer_arm`).
[link 3] TAKEN: `domain/stop.py::RunEnd.refused`, set by `run_stop.py::run_end` for a `PotterError` that is no `RUN_STOPS` raise (a declared or budget stop and an interrupt are none); `runner/entry.py::run_job` hands it to `Opening.refused`; `Opening._end` releases with it after the stop is declared, so `JobRegistry._end` files `Refusal.of` it. Never re-raised, no time join. `_run_line` needed no edit: `run_end` already reads every raise it closes.
[symptom 1] NOT one edit: `_resolve_inner_cell`'s `campaign_id` (so `resolved_overrides`) is read by the read doors too (`cell_hop`, `_seated`). Row below (R21, chain r21c). On the run path a raise there already reaches `measure_sample` as a row.
[link 4] **STOPPED** (files): the door already marks the author (`OperatorSeat.variation_mode = "operator"` on the child's `IndividualLineage.variations`, via `round.py::author_arm`), but the seat holds the measured arm by id alone (`run_scope().measured: MeasuredPass(individual_id, role)`, built at `scoring/walk.py::open_walk` from `WalkOpening.measured: str`, at four openers: `runner/measure.py:362`, `bench/line.py:127`, `bench/node_context.py:183`, `scoring/turns.py:115`). Carrying the author needs those and `domain/paired_reading.py`; reading it back off the outer's ledger by id is a join. Not built: the lead to brief.
[h21b's rule] `journeys` green at the tip, both clauses (base: `its job refused []`, run 1).
[judge hunk] `scripts/offline_run.py`: `banked` takes `ends: StopReason | None`; `run_l4_seat_refused` drops its early return and banks with `ends=INPUT_REFUSED`. The leg did send requests (its origin, round 1's L1); the trace was missing because `banked` refused every nonzero end, not for want of a request.
[--against e8bc8e1ea] 97 legs `UNMOVED; derived UNMOVED`; `potter/l4-seat-refused` MOVED (`decisions.harness.stop_reason`, `llm_calls`, `ledger.*`): the outer now stops at round 1 `input_refused` where base ran on over six banked cells, the move h21b's rule asks for. Box logs: only that leg's moves (its outer job's END line now carries the refusal).
[gate] 32 checks; red only `equals-main`, on that one leg (ruff-format fixed after the run).
[keys] `--digests` tip = base: potter `914f9529255acdbb`, estimator `e0fa60466fbdbb3b`, capo `7ea7909a2388c935`, capo-pobb `ce74c16be9bee767`, gepa `045470ed6fd28203`, levi `b24bd7c82c9c56bd`. Landing key as run 1 (`9943b7c03b521b20` → `587dc2a6adabc509`, one step). Link 3 moves no key.

Commit: `arc/r21b` `21b633c8b`, one squash. promptpotter +112/−61 vs base (links 1–2 +88/−49 with generated files; link 3 +18/−7: the field, its setter, its hand-off). Tests +0/−0; test_lines 17891→17891, test_facts 240→240; package_lines 109494, surface-ledger green, no BASELINE raise.

## CHANGELOG lines
- "In a self-optimization run, an edit the outer optimizer proposes that the inner optimizer cannot run is recorded as that candidate's failure, and the record now says what the inner optimizer refused."
- "A problem in your own settings that shows up while an inner run is being set up or run (a missing pack, an archived inner campaign) now stops the run and names itself, and the run's job record carries the refusal. It could be recorded against a candidate before."
- "An inner run's settings page shows a value the outer run's candidate set as set by the outer run's arm. Inner runs recorded before this release keep showing those values as set by this campaign: the old records do not say which values a candidate set."

## Rows closed
**An inner seat's selection refusal is typed the operator's**

## Rows to file
- (R21, chain r21c) **A seat's arm is resolved outside its door**: `inner/spawn.py::_resolve_inner_cell` selects the unarmed inner and resolves the arm (`inner_campaign_id` → `resolved_overrides`) in the outer task, read by `cell_hop` and `_seated` too; a raising `resolved_levers` goes unbanked on the read doors.
- (R21, for the lead) **An operator's arm is typed the optimizer's at the seat**: link 4, stopped above, with its files.
- R13 (chain r13g), § Nits (R10 → r10f, R16 → r16f), the R29 timing row (r29c): as in run 1's report, filed by the lead.

## Symptoms
- `inner/spawn.py:161-173`: Symptom 1 above.
- `scoring/walk.py:585`: `MeasuredPass` keeps the arm's id, not who wrote it (link 4).
- `tests/journeys/served_leg.py:891` cites `arm_layer`: the lander re-points it to `arm_edit`.
