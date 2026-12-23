# fm1: a miss row says which keyed readings it lost

You are chain **fm1**. This file is your whole brief; read it beside `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`). This file wins over both.

- **ROOT: R32** (a campaign's evaluator is one map of named expressions; a reader keeps only its choice), and
  `docs/specs/roadmap.md` § L4 closure item 10: **L1 reads which fields a miss failed.** One link.
- **Model: Opus. BASE: `0ac7a0245`** (`origin/release/next`). Start with `git checkout -B arc/fm1 0ac7a0245`.

**The defect.** On a target graded field by field, the cell holds each field's verdict as a keyed part
(`GradedCell`'s `parts`, e.g. `fields: {name: 1.0, address: 0.0}`), and the terminal prints them
(`application/views/render/candidate.py`, `fold.keyed("fields")`). Potter's own miss row
(`application/optimizers/potter/dispatch/injections/panels.py::{_miss_row, _miss_outcome}`) shows the reply and the whole gold
alone, so L1 and the critique guess which field was lost.

**Decided**
1. The row names each key of a keyed part the cell read below its top, after the gold: ` | missed: address, zip`. A key read
   between bottom and top states its level. No key missed, or no keyed part: the row is byte-equal to base.
2. **Keyed on what the evaluator is, never on the word `fields`:** the parts whose value is a map, in the evaluator's order; with
   more than one, each under its name. Reuse the def that tells a keyed part today; add no second one.
3. An unread cell or an unscored part is said as unknown or left out as the row's neighbours do, never as a miss.
4. The keys are dataset text: the row stays `UntrustedText`, fenced as the gold is. Bound the list with the caps the module
   already has; a cut list says how many it left out.
5. A labelless target (`_verifier_outcome`) follows the same rule if its cells hold a keyed part.
6. No new injection, panel, knob or prompt sentence. If a prompt describes the row's format in words, that one clause follows.

**File set:** `panels.py`, and the one prompt clause of 6. `docs/concepts/dispatch-hub.md` if it states the row. Any other file is a cut.

**Proof**
- A printed throwaway, base and tip: a cell with two fields, one lost; all lost; none; three keys past the cap; a cell with no
  keyed part; an errored cell.
- **Which offline leg grades by field?** Name it, and print one moved request's diff. None does: say so. Add no leg and no test.
- `gate.py --against 0ac7a0245`. Requests may move only on legs whose cells hold a keyed part, by this clause alone (and by decision
  6's clause); then what a scripted reply does with it, named per leg. A decision that moves on any other leg is a stop.
- `--digests`: potter's behaviour key and treatment move; no other built-in's.
- Known red at base: `test_a_waiting_send_names_holds_that_were_open`.

**Lander's lines, in your report:** delete roadmap § L4 closure item 10; CHANGELOG `### Changed`: "When a dataset is graded field by
field, Potter now sees which fields a wrong answer missed."

**Push:** `wip/fm1` after every commit, then `arc/fm1`, `out/fm1-report`. No paid call, no xdist, no WSL gate, never `--no-verify`.
