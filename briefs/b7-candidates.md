# b7-candidates: the Candidates card renders served facts and derives none (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`.

**Design.** `origin/out/b6-candidates-report:report.md` is this chain's design. It was written at `935d07f6f`. Follow its
links in order (L0 … L8) with their done-when greps, target sizes and Owns, and re-count each at your BASE. Every
data line is wire only: no SURVIVOR is touched and no link needs W.

**Decided by the operator (11-29):**
- **F1 (L5): live arms only.** `ServedDashboard.line` serves the live arms, `line_count` counts that same line, and
  the browser filters nothing. A superseded cycle's retired tail leaves this card. The lineage tree still draws it.
- **F2 (L7): one served label.** `cycle_entry` serves `label`: the dataset for a root, the task for an inner cycle
  that has one, otherwise `_cycle_label`. Every surface reads it, the sidebar included.
- The note's "Decided here" list binds too:
  - `forkedFrom` stays;
  - the replay count is taken over the served line;
  - a null level draws blank;
  - UI-chrome words stay in the browser;
  - `LensFork` is one model.

**Not yours.**
- `candidate-search-point.ts::{nodeConfigs,authoredOutputSchema,authoredAnswerFields}` guard
  `ServedArm.resolved_params`, which is W's territory.
- A narrowing that would reshape a persisted record (the note's row 102 remark on `dashboard_fold.py:257`).
- `node-config.ts` and `search-point.ts`: b5-node landed those.

**Done when:**
- Every link's grep reads its target and the sizes hold.
- A vitest per served fact shows the card reads the field.
- Every leg is UNMOVED. Regenerate the served values, which the offline run checks.
- The full gate is green.
