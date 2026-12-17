# r02c report

[base `2edb72be855f6be176e9a9477ddd741a72aa3f34` TAKEN; origin/main last commit Sat Dec 12 01:54:04 2026 +0100] [census 1-8 TAKEN: every base count as the brief says (C1 7, C1b 2, C2 4, C3 4, C4 11, C5 3 callers + 3 cites); tip C1 3, C1b 1 (`run_phase_control.py`), C2 1 (`spawn.py:321`), C4 4 (`measuring.py:51,65,72,80`); no new hits] [P1 TAKEN: 1 line → nothing] [P2 TAKEN] [P3 TAKEN: 7 passed] [P4 TAKEN: `open_diagnostic` entered at both; see below] [P5 TAKEN: `verify_candidate` 54 lines under `controlled`; `around_spawn` 1 under `potter`, 1 under `nested`] [P6 TAKEN, with one flake named: see below] [`doc-claims` green] [BASELINE: `package_lines` 109319→109313, `test_lines` 17765→17760; no raise] [diff stat: 8 files, +35 −46]

**Commit** `81d8eff10` refactor(control): a control holds the cycle it is for, armed at one door. `promptpotter/` +29/−35; tests +4/−9. `test_lines` 17765 → 17760; `test_facts` 238 → 238. No fact added, none deleted; two re-pointed (`test_pass_cancel.py::_held_pass`, `identity_world.py::inner_seat`).

**P4** (throwaway `tests/edges/test_zz_p4_probe.py`, deleted before the commit; a `PauseCyclePayload` dispatched at `Door.HOST` while `paid_pass(BENCH)` held a `world.minted()` cycle). The press was accepted at both. Base: `run_control().pause_requested()` True; `cycle == subject(hop)` False; `hold == job` False (the shadow). Tip: True; `run_control() is run_scope().pause` True; cycle True; hold True. The fallback (the shadow hand-built beside `run_scope().pause`) read True/True at both. The pass ended `PassStoppedError: The bench pass stopped: pause by default…` at both. (Its `RunPhase` print failed on `read_run_state`'s signature; the door accepted.)

**Stop-if `hold`**: a temporary `assert control.hold == granted.job_id` in `arm_run_controls` ran through `pytest tests --ignore=tests/journeys` (rc 0) and a full `offline-run` (green), then came out before the commit.

**P6** `gate.py --against <BASE>`. First run: 95 legs UNMOVED. **`potter/l4-forked-in-walk` read MOVED** (`decisions.harness.llm_calls`, `decisions.inner[0]`, `inner_requests`; one l1_critique 11000→12000 tokens). The same code (tip plus the temporary assert, workspace `6a9ecce6…`) had already built that leg byte-equal to the base's on its l1_critique lines. Rerun with that leg's tip cache moved aside: **96/96 UNMOVED; derived UNMOVED**, `equals-main` ok. That includes `controlled*/…` (10 legs), the five `potter/l4-*` and `nested/potter/l4`. So the leg is nondeterministic at one tree, not moved by this link (no verify record in any of the three workspaces). Per the gate's own words that is a gate defect, not a pass: filed under Symptoms. `behaviour_keys.json`, `landing_key.json` and `served_contract.py` unchanged; `--digests` base = tip. Full `gate.py` green (31 checks).

**Decided in-run:** I treated the one MOVED read as a flake, not a stop. Reasons: the same semantics read base-equal twice, and the rerun read all legs UNMOVED. The lander may hold it as a stop.

## CHANGELOG
"The verify a run sends on its own when its best candidate scores perfectly now follows the run's controls like the rest of the run: a skip pressed while it runs now ends that verify instead of cutting the next candidate, and pausing an L4 outer run also stops its inner runs' verifies."

## Rows closed
**A scoring pass names its cycle where a run names the runs around it**, whole. R02 is DONE: the § R02 heading and its table row read DONE, `0 rows`, its probe count as it stands, keys as moved by r02b; closed by r02b and r02c.

## Rows to file
None of my own; § Lander's checks 3 (R13, r13g) and 4 (R23, r23f) carry the lead's two, verbatim.

## Symptoms
- 1–7 of the brief: fixed (1 `scoring_scope.py::open_diagnostic`; 2 the saturation verify now runs under the run's control; 3 `around_spawn`; 4 one writer of `cycle`/`hold`; 5 `RunBoundary` docstring; 6 `verify_candidate`'s `acting`; 7 `_held_pass`).
- `scripts/offline_run.py::pausing_inside_l4_round` (`:1916`): leg `potter/l4-forked-in-walk` is nondeterministic. It read MOVED once and UNMOVED twice on the same code. Suspected root: the watcher polls the ledger under `asyncio.sleep(0)` while inner runs' threads (`asyncio.to_thread`) write. Where the pause lands in round 1 then depends on wall timing, and so does how far an inner run got. Holdout, not this chain's.
