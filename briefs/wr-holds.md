# wr-holds: the hold tree is the one money door, and a group is a hold (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
The spec is `briefs/backbone.md` § 4 row W part (c), and its decided 3: "one budget for many targets is a
draw-down under one group hold, origins first". It is the hold half of N13, built here so N13 adds no hold
shape. Read `out/w-money-report` first: the ask rides `StandingBudgetRecord.asked`, `parent` tells a ceiling
from a claim, and a job's marker is `node is None`.

**The collapse (build it first).** `docs/specs/code-debt-cleanup.md` § 06:
1. **"Admission's money half sits outside the hold tree".** `jobs/launcher/admission.py`'s money moves to
   `jobs/holds.py` (`admit_and_share`, `slotless_opening`, `paid_call`'s book), and admission asks the tree.
   Re-test: `wc -l promptpotter/application/jobs/launcher/admission.py` is ≤ 400 (603 now).
2. **"A job's hold has two writers".** There is one job-hold door that takes the nesting, in place of
   `holds.py::hold_run` beside `infrastructure/llm/spend_book.py::nested_hold`. Re-test: `admit_and_share` writes
   the job hold in one call, with no branch.

**Then the group level.** "A group's budget is no hold":
- A `Group` (`domain/campaign.py`; `purpose` is `compare` today) holds one `Hold` line, and each member
  campaign's ceiling is a child hold of it.
- The draw-down rule is bottom-up F4 (decided B): every member's origin is benched first. Then each member holds
  out of what the group has left, by the rule `holds.py::share_campaign_ceiling` already uses one level down
  (ceiling, less metered, less siblings' holds). A member with nothing to gain releases its share.
- Re-test: a compare group's arms draw down one group `Hold` line.

**Identity.**
- RUN reshape: the hold lines of a compare group's campaigns. Name the kinds.
- `job` and `queued launch` are SURVIVOR rows: their bytes stay, or you ship a one-shot migration under the
  landing (`docs/decisions.md` § 0011).
- Decisions and requests are unmoved. Charges are unmoved, to the cent, on every leg that spends: a moved charge
  is a stop.

**Owns:** `jobs/{holds,shares}.py`, `jobs/launcher/admission.py`, `infrastructure/llm/spend_book.py` (`nested_hold`
and its callers), `initialization/group.py`, `domain/campaign.py` (`Group`), and the head-to-head launch path.

**Done when** the three re-tests pass, charges are unmoved, `land-data --dry-run` on a base-built home refuses
nothing it should not, package lines are measured, and the full gate is green.
