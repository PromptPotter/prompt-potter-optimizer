# ep2: a pair of lever arms that share every request — DONE

**Status:** `arc/ep2` = ep1's link as it was (a407075, b470b29) + 60213ac96. `wip/ep2` (17a1f0c) is the same tree under a `wip:` subject. Base b470b291, on f58f37ca1, which is an ancestor of `release/next` (ep1's report says it is not; it is now). `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

**Link:** `scripts/offline_run.py::LEVER_ARMS` arm 3 is `transcript_rounds: 2` beside `l3_plan.layout: {problem_description: [task_context]}`, in place of `pobb.stops_on: off`; the comment says why. +5/-2, all in that one opened hunk. The test is untouched.
- **Why it holds at any epsilon:** only L3's prompt renders that layout. L3 fires after `l2_patience` (2) stalled asks of L2, whose first counts none, so never within two inner rounds; its other door is a refused L2 layout, which the scripted L2 never sends. Observed: 0 `l3_plan` calls in 38 inner runs.
- **The brief's candidate, `next_parent: crowned`, not taken (by reading, not run):** a round that crowns nothing but has a leader at lift >= 0 moves the line under `not_lost` and holds it under `crowned`, so round 2's requests can differ. That is a race's outcome again.

**The scenario still judges.** Seats whose sender turns with the order, of 12 (every seat reading alike):

| epsilon (floor equal, laid by hand) | seats | inner cells scored, authored / reversed |
|---|---|---|
| 0.02 | 8 | 1836 / 1484 |
| 0.05 | 8 (0 before the edit) | 1814 / 1466 |
| 0.15 | 8 | 1750 / 1414 |

Defect planted in `domain/l4/proxies.py::inner_step_tokens` (the run's own billed tokens for `incurred_tokens`): first assertion red, those 8 seats read apart. Planted in a scratch worktree, since removed.

**Gate** (`--py --web --against f58f37ca1`): 32 checks, 1 red, `equals-main`, the intended moves. `journeys` green.
- Against ep1's tip, potter's full entry: 2 of 54 traces moved, `l4-authored` and `l4-levers-reversed`. The rest are ep1's moves; straight capo, capo-pobb, gepa and levi are unmoved.
- Digests against f58f37ca1: `treatment:potter` alone, 67bad9599bdd13c1 -> c440f18e145fb106 (ep1's). Generated files: remade by the gate, no change.

**To know:** no L4 arm presses `pobb.stops_on: off` any more; one non-L4 potter leg in `offline_run.py` still lays it.
**Size:** promptpotter/tests/webapp +0/-0 by this link; `test_lines` 16908, `test_facts` 231, unmoved. Facts added, wipes, paid calls, rows closed, rows to file: none.
