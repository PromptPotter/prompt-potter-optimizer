# s2-banked-arms-lost-producer: report (the writer's, relayed; its out/ branch was not pushed)

Holdout for R01's row "A banked answer reads `voided`". One commit on `6e2eb83bb`: `scn/r01f` @ `93168073f`.
`promptpotter/` +0/−0. Tests +38/−0; `offline_run.py` +129/−2, `offline-run.md` +1, `complexity_ledger.py` +2/−2.
`test_lines` 17742 → 17780, `test_facts` 224 → 225 (admitted loss: a wrong status on the command log).

## The leg
`potter/banked-arms` (`BANKED_ARMS`, `--banked-arms=leg`, `offline_run.py::run_banked_arms`): potter, one round past
origin, `arm_gate: review`.
1. The origin closes in-process and pauses (`step_rounds=0`).
2. A child (`lost_at_the_bank`) resumes the cycle; its `readout_sink` prints `gate` when the ledger's last line is the
   gate's `run_phase`.
3. The leg presses `SubmitArmsPayload(keep=[0])` through `_pressed`.
4. At last line `round_proposed` with `submitted: true`, the child prints `parked` with its half of the world's counts
   and blocks inside the bank's own append (before `take_submission`).
5. The leg kills it, `await_lock`s its producer token, checks `holder(hop) is None`.
6. It carries the child's sends (`_carried`) and resumes in-process; a resume that opens a second gate fails the leg
   (`gate_shut`).
Three runs: equal `trace.json` and `derived.json`. Windows only; the kill and token handover on Linux unverified.

**Departure:** the lost launch is a resume after a paused origin, not the first launch. Lost at the first launch, the
resume re-entered round 0, re-closed the origin, `round.py:109`'s digest no longer matched, the bank was dropped
and a second gate opened (ledger: bank at line 160, `round_entered 0` at 165, the new gate at 225).

## Red at base (verbatim; entry key, suffix and press id vary per build)
`…\potter\banked-arms\data: justlogic.d234__f3b550::cycle_a889dd04cd17/r1 closed on a banked answer, its presses
[('9404b0bf-4f4a-4f9a-bb0b-056d854d28a8', 'voided')]`. The command log: `accepted`, then `voided` ("the launch of
cycle_…"), from `void_inbox` at the resume's `enter_cycle`; the round closed on those arms.

## Gate
`--changed`: 12 ok; `journeys` 1 failed (this rule on this leg alone), 23 passed. `--against 6e2eb83bb`: every first
verdict `UNMOVED`, `potter/banked-arms` `no base`; `potter/l4-pin` `derived MOVED readout.log, served.json`, noise
(three builds, three readout digests; ledger 229 vs 238 lines; only `row N waiting — since …` lines differ).
No behaviour key, no wipe, `WORLD` unbumped.

## What r01f (link 4) must make true
- The press whose answer a round banked reads `applied`, whatever happens to the producer between bank and ack, and
  the banked arms are still taken; `gate_shut` fails the leg if the gate reopens.
- No void reaches a press whose answer a ledger bank holds: not `void_inbox`, not a released hold's `void_cause`.
- `RoundProposedRecord` names no command id: the rule pairs press and bank by time, as `standing_submission` does.

## Symptoms
1. **`domain/cycle_state.py:740` (`resumed_from_round`).** A launch lost at an arms gate resumes from the first round
   it entered, not the gate's round: re-closing those rounds moves the digest, `round.py:119`'s "a producer lost
   between them re-reads the answer" fails, and the operator is gated again. Suspected root: a producer lost while its
   last phase is `gate` reads `ABSENT`, not `SILENT` (`run_state.py:61–62`), so `declare_ended(PRODUCER_VANISHED)`
   refuses it (`campaign_store.py:200`), even under `run_campaign`'s sweep at `enter` (`embedded_run.py:62`); nothing
   unsets `_launch_entered`.
2. **`offline_run.py::_PROSE_CLOCK` / `derived_files`.** `potter/l4-pin`'s derived digest reads wall-clock
   `row N waiting — since HH:MM:SSZ` lines and the ledger lines behind them, so it moves with load.
