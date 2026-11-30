# b9-dock: the run control's words are served (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `94820ce74e6b`.

**Why.** This is E1 (`.scratch/endstate/BACKBONE.md`). The one run control spells two words in the browser that the
server decides. Both are in `webapp/lib/hooks/useRunControl.ts`:
- `label` (`:82`) is a ternary over `admission.offers` that spells "Pause run", "Resume run" and "Start run".
- `pausingNote` (`:78`) is a template over `ServedDashboard.pause_waits_on` (`served_dashboard.py:429`). Nothing else
  reads `pause_waits_on`.

**Decided.**
- `RunAdmission` (`domain/hierarchy.py:99`) serves `label: str | None`: the offered verb's words, null where it offers
  none. The words are one table keyed by `RunAction` (`domain/command_kinds.py:30`), beside it in `hierarchy.py`.
  `RunAdmission.of` fills it.
- `ServedDashboard.pause_waits_on` becomes `pausing_note: str`, the whole sentence. It is built at
  `served_dashboard.py:870` from `state.optimizer_step or PHASE_PAUSE_WORDS[state.phase]`. Update the comment at
  `domain/dashboard_fold.py:246`.
- The hook reads both as served: its two derivations go, and `pausingNote` is `dash?.pausing_note ?? ""`.
- Regenerate the generated types. Any webapp test that spells the words reads the served field.

**Links.** One commit.

**Done when:**
- `git grep -nE "Pause run|Resume run|Start run|will pause after" -- webapp/lib webapp/app ':!*.generated.*'` is
  empty.
- `git grep -n "pause_waits_on" -- promptpotter webapp` is empty.
- The full gate is green, including `webapp` and `walk-world`, and the digests are equal at base and tip.

**Owns:** `domain/hierarchy.py::RunAdmission` and its word table, `served_dashboard.py:425–435,870`,
`domain/dashboard_fold.py:246`, `webapp/lib/hooks/useRunControl.ts`, the generated types, and the webapp tests that
read the two words.

**Not yours:** `application/free_tier.py` and `jobs/launcher/admission.py`'s refusals, which belong to b9-selection.

**Data.** This is a wire change only: `export.json` and the dashboard read rename `pause_waits_on`. No SURVIVOR shape
changes.
