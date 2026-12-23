# rc1: arms are compared at one depth, with the adopted pick in the field

You are chain **rc1**. Root: **a cut compares arms on the same rows, and the prompt they must beat is one of them** (file it in the ledger beside the race's rows, closed by you). Read `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`), `docs/methods/candidate-elimination.md`, `docs/methods/verdict-resolution.md`, roadmap § the race (rolling dispatch, "Owed after it: the ablation"). This stub wins over all.

- **Model: Opus. BASE: `7aa05bc98`** (`origin/arc/pl1`, which owns the same files and is done): `git fetch origin arc/pl1 && git checkout -B arc/rc1 7aa05bc98`.
- **Measured (12-23, 222 banked race rounds replayed on the ported rule, 219 ending at their filed depths):** potter's shipped race (`per_round`, `rolling`, ε 0.05, floor 4) saves about 12% of an inner run's dollars (under 1 cent)
  and cuts the round's leader wrongly in 3 to 5% of row orders. In 17 of 50 cuts one side held at least twice the other's rows; in 13 an arm with 8 or more rows was cut against a leader read on 4 or fewer.
  Arms in step, blocks of 12 rows, the adopted in the field, ε 0.02: the same bill (74.9% of rows against 75.5%), the leader wrongly cut in 0.5%. ε and the block were chosen on the rounds they are scored on: say so in the doc.
- **Two causes:** `row_policy.py::_hand_out` sends a safe arm its whole remaining budget (`_settles`) and `turns.py` queues in send order, so depths drift apart; and `2c1eebe15` (12-10) dropped
  `register_completed(own_rows, key=parent)` from the round's check, unsaid in its message, while both method docs still have the parent in the field.

## Links, one commit each, so that any one can be left out; `wip/rc1` after each
1. **The adopted pick is back in the field.** `runner/measure.py`: it opens as a walk of the race. Its rows on the draw are bought after the race today, so this buys none more: show that on a leg. It is never cut. `cuts_on`'s text
   names it, and the docs and the manifest say one thing. `declared_selection` (the last crown) is the arm meant, not the line's parent: use the docs' words for each.
2. **The block.** `potter/members.py::AdaptiveQueue.draw` and `drawn` pass a block of 1; make it the larger of `elimination_n_min` and a tenth of the panel (12 at 120 rows). No new knob. `elimination_n_min` keeps its other two
   meanings (the election's coverage floor, ruler warmth) untouched. At an outer L4 round the block is `elimination_n_min`.
3. **The shipped values:** `shape: per_candidate`, `dispatch: batch` (as `capo-pobb` ships them), `epsilon: 0.02`, in potter's `pipeline.yaml`. **Delete no knob and no code path:** the operator decides that, and his roadmap names
   rolling dispatch as a default to build toward. Write into the roadmap what the replay showed, as the offline part of the ablation it says is owed, and what is still open.
4. **A cut arm stays electable from 4 rows** (in 6 banked rounds the line moved onto one): `pl1` settled that a cut arm never leads. Confirm nothing is left of it; else nothing to do.

- **Speed:** under the full press all arms' blocks go out together, so a block of 12 over four walks fills the ceiling of 16. Show on an offline leg with a fixed latency that a round takes no longer than today's.
- **Beside you:** `sp2` (`turns.py::affordable`, `spend_book.py`, `rasch.py`), `cv1`, `lb1`, `ln12`. **Leave out:** the scale of graded scores in `fit_rasch` (`fit_theta` rescales, `fit_rasch` does not; it moves the estimator): file
  it as a row under the estimator's root, with this: an outer arm 0.20 worse is cut only after about 24 cells, one 0.10 worse never.
- **Keys:** potter's treatment and behaviour move (accepted); capo-pobb's only if shared race code it runs changes: say which. The estimator must not move.
- **Proof:** full gate `--py --web --against 7aa05bc98` at the tip, moved legs attributed to links. Tests only by the repo's own rule. No paid call, no migration code, no xdist, no WSL gate, never `--no-verify`.
- **Push:** `wip/rc1`, then `arc/rc1`, `out/rc1-report`, under 90 lines.
