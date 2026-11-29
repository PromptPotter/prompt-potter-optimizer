# wr2-launch: a launch is three stages over `Hold` lines; the share code goes (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3 item 1 (N10). About 429 named lines stand, at most 522.

**Old code.** Account for every item:
- `application/jobs/holds.py::admit_and_share`, with its 8 locals;
- `application/jobs/holds.py::share_campaign_ceiling`, `::_reshare_campaign_ceiling`, `::_refuse_unshared`, `::_held_by_siblings`;
- `infrastructure/llm/spend_book.py::SpendMeter`. The plan marks this one "verify": read the money fold
  first and say whether a count there replaces it;
- `application/initialization/open_cycle.py::Admitted`, `::Launched`, `::HeldRun`;
- `application/jobs/launcher/held.py::HeldLaunch`, `::JobSpec`;
- `application/initialization/group.py::AdmittedHeadToHead`.

**The collapse.** A launch has three stages: request, admission and opening. Each is one type, so six stage types
become three. A campaign's ceiling and its cycles' shares are `Hold` lines with `parent` and `bound`
(`domain/records/money.py::Hold`). A share is read off the hold tree, never computed by a sharing routine beside
it. Of the six stage types' 162 lines, not all go; account for the ones that stay.

**Out of scope.** The group pot. The operator decided (2026-11-29, "ok c") that a head-to-head has no pot: its arms
keep their per-arm ceilings, and the total is shown as their sum. A retune pot is N13's. Delete the row "A group's
budget is no hold" whole; N13's brief holds its build notes.

**Also close** (same files):
- **A hold is re-spelled at each restatement**: `Hold.restated(bound)` replaces the third writer. Done when
  `git grep -c "Hold.unspent(" -- promptpotter/application` is 1.
- **Admission takes its gate twice**: the stand is a step of the one admission, and the gate is taken once per
  ask.

**Data:**
- `job` and `queued launch` are SURVIVOR rows: their bytes stay, or the move ships a one-shot migration under the
  landing (`docs/decisions.md` § 0011). Say which.
- `allotment` is no longer stored, so removing the share code reshapes nothing.
- No re-key is expected. Decisions and requests are unmoved on every leg, and so is each leg's spend line.

**Owns:**
- `application/jobs/holds.py`, `application/jobs/launcher/*`, `infrastructure/llm/spend_book.py`;
- `application/initialization/open_cycle.py`: the stage types only. wr2-context follows you on the rest;
- `application/initialization/group.py`: `AdmittedHeadToHead` only.

**Done when:**
- every item is accounted for;
- the money legs are unmoved: `charged`, `pressed` and the head-to-head under `--controlled`, plus every other leg;
- package lines are measured;
- the full gate is green.
