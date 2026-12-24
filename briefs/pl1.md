# pl1: potter leads on what it measured, edits what it was shown, and reads its line once

You are chain **pl1**. Roots **R34** (which arm is eligible) and **R27** (potter's wire), plus one fact of the line. Three faults the L4 pilots of 12-23 showed, each diagnosed on banked runs.
Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `9ad6245bf`** (`origin/wip/ln10`): `git fetch origin wip/ln10 && git checkout -B arc/pl1 9ad6245bf`.
- **Commits, one a link:**
  1. **An eliminated arm never leads a round, by crown or by move.** Today `race.py::PBestTest.stop_disqualifies` is False, so a cut arm joins `electable` (`runner/measure.py`), and
     `potter/election.py::RoundWinner.decide` ranks its raw lift on 20 rows against its siblings' on 120; `next_parent: not_lost` then moves to it. Seen: cut at 19 and 20 of 120, made the parent; on
     those same 20 rows both siblings read the same lift. **The rule:** `decide`'s `first` skips eliminated arms, live and on replay, by one predicate in `domain/arms.py` that
     `escalation.py::stand_decline` and L2's default branch pick (`mask/backprop.py`) read too. The arm **stays in the crown's Holm family**: do not flip `stop_disqualifies`, which shrinks the family and loosens
     the crown. Key it on the kind `eliminated`, not on `walked_short`, which a locked-in winner has too. `is_leader_eligible` then says what it means. Where every arm was cut, the round holds.
     Goes: the "never removes the candidate" sentence of `docs/methods/candidate-elimination.md`, the open question "whether a cut arm is a legal parent" in `docs/specs/roadmap.md`, `stand_decline`'s own cut check.
     The older failure this must not bring back: a margin gate that held four rounds while the lift was real (931fd24bd). It barred on a margin; this bars on the race's own verdict.
  2. **L1 is shown every field it is offered.** `injections/layer_state.py::_r_rendered_prompt` drops an empty field, while the reply's `at` enum (`dispatch/l1_wire_schema.py`) and the critique's axes name it.
     So L1 quotes another field's text as the anchor and is refused `edit_anchor_not_one_span`: 4 of 4 such refusals, one whole round lost. Render each open field; an empty one says in its label, as the
     held mark does, that it is empty and that an empty anchor takes the whole field. Never make `applied_edits` guess. Check `behavior_checks.py::_stale_prompt_field`, which reads these labels.
  3. **One definition of the line's reads.** `dispatch/facade.py::line_reads` folds a fork's standing rounds alone, while `bench/line.py` counts the discarded ones as spent. So a fork's first round
     draws the same rows as the round it replaces (120 of 120, twice), files `seen_rows = 0`, and crowns on rows the line was selected on. The rows read by the whole superseded line are one fact, folded from
     `line_spans`, on the lineage; the draw, `seen_rows` and `panels.py::_earlier_misses` read it. Order "last read" by rounds spent, not by round number, which repeats across a fork.
     Unrebased draws must not move.
- **Beside you:** `lv2` (R33, R34: the mask's eligibility, `optimizer_manifest.py`), `sr1` (R16: ruler, scoring turns), `of1` (the offline world, the judge). Keep `mask/` edits to the one reader you need.
- **Keys may move** (accepted by the operator): name each, its author, and every leg whose decisions moved with the round that moved. A leg that crowned or moved to a cut arm today is expected to move.
- **Proof:** each link shown on a leg or an invariant that fails before it (prefer a knob on a standing leg; `offline_run.py` is `of1`'s, so put a judge change in its own commit, small). Full gate
  `--py --web --against 9ad6245bf` at the tip, `--changed` between. No migration code. No paid call, no xdist, no WSL gate, never `--no-verify`.
- **Push:** `wip/pl1` after every commit, then `arc/pl1`, `out/pl1-report`, under 90 lines.
