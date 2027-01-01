# nx-compare2: two campaigns are compared in one place

Finished: `arc/nx-compare2` at `682cbbad`, one commit on `origin/base/roots87` (`a03ad4f6`). Root closed: one pair of campaigns, answered twice.

**Size** (`complexity_ledger.py`, base → tip): package_lines 104045 → **103945 (−100, exactly the bar)** · functions 6524 → 6521 · types 1761 → 1758 · tests_lines 9894 → 9852 · tests_functions 492 → 489 · browser_lines 30219 → 30210. Gone: `Comparability`, `ArmReplicate`, `SubjectMember`, `_RowVerdict`, `ComparabilityReason`, `replicates`, `comparability`, `stamp_comparable`, `mean_lift`, `GuardMember.arm`. Come: `subjects.py::Side`, `comparison.py::levels_apart`, two `GuardDifference` members.

**Checks.** Whole `gate.py`: 28 checks green, exit 0. Traces and requests against base: 578 files, 0 differ; 32 bills differ in random ids alone. `--digests`: all six equal; no behaviour key moved. Holdout: no hunk. Both trees also read copies of ONE `controlled` leg home: every head-to-head row, verdict, contrast and figure is equal; only its notes' prefix moved.

| # | before | after |
|---|---|---|
| 1, 2 | ends of capo and gepa: −0.238 on 21 search cells, beside the test rows' own contrast | the test rows alone; no cross-campaign pair (five campaigns: 10 pairs → 0) |
| 3 | 2 "replicate" sentences, one (`fbabfaab`, the census's `5856b222`) over the foreign campaign and root `potter`, two starts | 1, the true one (`186290d3`); false replicate 1 → 0 |
| 5 | silent (read off the code) | `dataset_hash` named (one row's bank moved by hand in a probe; no leg has two versions) |
| 6 | "Comparability NO" beside a served verdict | "These levels …" and "This lift, …" |
| 7 | 10 Holm tests beside the contrast's 1 | 1 |
| 8 | `differs_on` in two meanings | a pair's is `settings_changed` |

4 follows from 1: a model apart between campaigns is the guard's alone. One campaign's pairs (origin to end, five of five) are unchanged.

**Sentences, old → new**
- "Comparability YES — …" → "These levels compare: one difficulty scale read them all."
- "Comparability UNKNOWN — …" → "These levels may not compare: one does not say which difficulty scale it used."
- "Comparability NO — … different difficulty scales …" → "These levels do not compare: their difficulty scales differ, or one is too new."
- "Comparability NO — … several datasets …" → "These levels do not compare: the searches drew different rows, so each saw other questions."
- A note per row ("Do not compare this level …", "Measured on …") → "These levels stand apart: (names)." with the same reason.
- "`dataset_hash`: … could learn from training questions another never had" → "This lift, `dataset_hash`: the searches drew different rows, so each saw other questions"; every note of a guard opens "This lift,".
- "Arm 186290d3 ran 2 times" → "Arm 186290d3 on 15e5b3 ran 2 times" (the start is named).
- "One subject read — a pairwise comparison needs two." → "This table needs two points of one search. Campaigns compare in the head-to-head."

**What a user notices.** The pairwise table holds one search's points. A pinned *candidate* of another campaign pairs with nothing and does not join the head-to-head: pin its campaign or cycle. Levels from two draws or dataset versions now say they do not compare. Seen on the built page (Leader, two pins): no failed request. REST, terminal and MCP lose `comparability`, `replicates`, `comparable_note`, `cycle.arm_id`, `subjects[].models`.

**Decided in-run.** Variance and power are unchanged: a planning figure, over the whole roster. `tests/edges/test_served_reads.py` (1 test) is deleted with the mechanism it pinned; nothing replaces it. **Owed:** nothing. **Rows:** none closed, none to file.
