# wv-holds: a job hold has one writer and admission one gate (cloud · Opus)

**Binding.** `briefs/wv-shared.md` binds you (BASE `3c3fde9bb`).

**Root.** `jobs/holds.py::change_budget` restates a hold with its own `Hold.unspent(...)`, a writer beside
`hold_job`; `admission.py::admitted_ask` takes the admission gate and `admit_and_share` takes it again.

**Kill list:** every `Hold.unspent(` call in `promptpotter/application` but one (5 now; the restatement is
`Hold.restated(bound)`); the second gate entry in `admit_and_share` (71 span; open it and report what the stand's
share needs). The stand is a step of the one admission.

**Closes:** **A hold is re-spelled at each restatement**, **Admission takes its gate twice**. **Delete the row
"A group's budget is no hold" whole:** the operator decided (2026-11-29, "ok c") that a head-to-head has no group
pot; each arm keeps its equal budget and the total is shown as their sum.

**Owns:** `jobs/holds.py`, `jobs/launcher/admission.py`.

**Done when** `git grep -c "Hold.unspent(" -- promptpotter/application` is 1, the gate is taken once per ask,
charges are unmoved to the cent on every leg, every leg unmoved, full gate green.
