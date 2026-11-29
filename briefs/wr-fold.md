# wr-fold: the live dashboard and the readout are views of the cycle's one fold (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
These are the four batch-7 rows W carried (`docs/specs/code-debt-cleanup.md` § 03, filed by bb-fold and
bb-cycle). Each root is the same: a projection keeps its own fold beside `domain/cycle_state.py::CycleState`.

**The collapse (build it first).** A projection reads the one fold, so a projection that joins mid-ledger
holds every line before it.
1. "The readout narrates rounds beside the cycle's fold": `views/readout.py::ReadoutProjection` renders off
   `CycleState.narration`; its own `Narration` and `_handle_round_closed`/`_handle_round_entered` go.
   Re-test: `git grep -cE "def _handle_round_(closed|entered)" -- promptpotter` is 0.
2. "A phase record moves the live round without an entry": the live round is the fold's round entry alone.
   Re-test: `git grep -c "_move_to_round" -- promptpotter` is 0.
3. "Run limits are a fold dressed as a projection": `RunLimitsProjection` becomes a `CycleState` field that
   `run_limits_at` reads. Re-test: `git grep -c "class RunLimitsProjection" -- promptpotter` is 0.
4. "A facts-only read folds the rounds too": the facts have their own accessor on the one fold, which builds no
   rounds snapshot. Re-test: `git grep -c "view(CycleState).facts" -- promptpotter` is 0 (6 now).

These are one collapse in four sites. Build 1 and 2 first; they are the narration and the live round.

**Identity.** The readout and the dashboard are derived files: they may move only where a projection that
joined mid-ledger read differently. Name each such leg. `readout.log` on a fresh run stays byte-equal; if not,
stop and name the line. Decisions and requests are unmoved. No RUN record reshapes.

**Owns:** `views/readout.py`, `projections/live_dashboard.py`, and `domain/cycle_state.py` (wr-shared's region),
plus the six facts-only call sites.

**Done when** the four re-tests pass, a fresh run's `readout.log` is byte-equal, package lines are measured
(this one should be net negative), and the full gate is green.
