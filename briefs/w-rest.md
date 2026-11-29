# w-rest: what is left of the one wipe (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`, which is batch 6's landing. b6-seat and b5-node are in it.

**Design.** `briefs/w-design.md` § 3 is this chain's design. It was written at `935d07f6f`. Follow its three links in
its order (1, then 2, then 3) with their Owns, done-when greps, sizes and data lines, and re-count each at your
BASE.

**Decided by the operator (11-29):**
- **Link 2, the steer:**
  - The steer gets its own roster on `OptimizerPhase.steers`: `{temperature, n_variants, layout}`.
  - The cap is a knob, `L1GenerateKnobs.n_variants_steer_cap`: optional, default 3. An install's
    `optimizers/*/pipeline.yaml` is a SURVIVOR and must load unchanged.
  - It is laid on the round's selection only, never into `cycle.config`. If `Treatment.digest`, `resolved_overrides`
    or the resume drift check moves, stop.
- **Link 3:** "wound" becomes "failure map" and "Failure 1–4" in the domain. The offline leg `wounded/` becomes
  `unhealed/` (`UNHEALED`, `--unhealed`, `.unhealed`).

**Data, accepted:**
- Link 1 is a RUN wipe of `cycle_final`. Name the trace's two moved paths, old → new.
- Link 2 is a RUN wipe of potter's `optimizer_state` and a re-key of potter's fingerprint. Potter's fingerprint at
  your BASE is `49419e8c6ef7deed`, not the note's. Name it old → new, and name any other fingerprint that moves with
  the bound name that moved it.
- Link 3 moves no data.
- Run `land-data --dry-run` as § 3's proof says.

**Stops (from the note):** link 1 stops if `readout.py` cannot reach the closes where it renders the final.

**Link 2a is done.** `briefs/recon7.md` § Q1 partitions `Cycle.optimizer`'s 29 reads at `af7b0a825`: 17 STEERED, 11
CONFIG, 1 CANNOT REACH. Re-check it at your BASE.
- The one CANNOT REACH, `runner/measure.py:109` `round_origin_panel`, takes the context its caller (`:385`) holds.
- The STEERED reads take the round's selection, and the CONFIG reads stay on `cycle.optimizer`.
- `BenchLineage.reelected` (CONFIG) reads `cycle.optimizer.plan.reference.permanent`. Leave it unless the plan of
  the round it re-elects in is in reach.
- `optimizer_manifest.py::_refuse_unheld_steers` leans on `laid_config` filtering out knobs. Link 2 owns that check:
  it reads the steer roster `OptimizerPhase.steers`, not the knob/call split.

**Shared.** b7-io owns `views/readout.py::_mirror`; yours there is `_handle_cycle_final` alone. b7-tests owns the test
rows of the slow-tests report. N7's chains own `domain/cycle_state.py` except `CycleFacts`' `final` read, which is
yours.

**Done when:** § 3's greps read 0, the sizes hold, every leg is unmoved except the named moves, and the full gate is
green.
