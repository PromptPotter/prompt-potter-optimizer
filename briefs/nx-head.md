# nx-head: one Result, always with a number

Base: `origin/base/roots89`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `webapp/components/CLAUDE.md`, `webapp/CLAUDE.md`, `promptpotter/application/CLAUDE.md`. Work on `arc/nx-head`. You own `hierarchy_listing.py` (its figures), the words of `domain/bench.py`, `domain/run_standing.py`, `webapp/components/shell/masthead/`, `shell/FigureRow.tsx`, `shell/families.tsx` (the door map), the sidebar's rows and their card, the stage page's figures, the chat's closing summary, `ingest/SetupFields.tsx`. Another chain, `nx-fix`, edits `mint.py`, `origin.py`, `spend_rows.py`, `openai_compat.py`, `rewrite.py`, `potter/members.py`, `runner/round.py`: stay out of those.

**Root.** A run that has not been tested shows no score. Its head says "Final result: not tested yet", "Lift vs start: unknown until the final test" and a leader's internal name, three figures that hold no answer, while the page knows a fair estimate: over 84 ended runs the training score stood 1.5 points above the later test. The operator's words: "It should show the numbers that we estimate, and then just have instead another flag saying this wasn't measured on the real test set, or like a confidence interval. We make it too chaotic, too messy with too much information. We probably chose to display the wrong values. So we need to rethink our system, our schema of that."

**The end.** One figure, **Result**, served once and drawn the same at every place that shows a run's score: the head, the sidebar's cycle row, its hover card, the stage page, the chat's closing summary, `cycles` and the export's line in the terminal. "Final result", "Lift vs start" and "Leader" leave the head as figures; Result is the door to the Leader view, and the leader's name stays in that view.

| The run | Value | Small word beside it | Hover |
|---|---|---|---|
| start being asked | — | | "12 of 20 start questions answered" |
| running, or ended and not tested | **10% → 68%** | estimate | "Between 51% and 81%, from 40 training questions. Each round asks other questions. The test set has not been asked." |
| final test running | **80% so far** | 51 of 100 | what it is asked |
| tested | **34% → 70%** | | "100 test questions. Gain +36 points, between +25 and +47. Winner: C4.1, round 4." |
| no test set | **10% → 68%** | estimate | as above, and "This run has no test set." |
| nothing kept | the start's level alone | estimate, or nothing once tested | "No prompt beat the start." |

- Percent or plain number follows the grader, as today. An estimate never shows a gain in points: start and leader answered different questions.
- The small word is drawn quiet, in the place a figure's `sub` has; one mark for "estimate" everywhere, never a sentence beside a number.
- The two levels come from the one place that already reads them: the leader's is `RunStanding.level`; the start's own stands beside it there. No second computation in the page or the terminal.
- The offer row ("The final test costs about …" and its three buttons) stays as it is.
- While the final test runs the head says what the Leader view says.
- What the three figures leave without a reader goes in the same commit: keys, words, styles, door entries, `_lift_over_start`, `unread_bench` where nothing else asks it. `READING_STATE_INFO`'s sentences stay for the hover.

**Second, a sentence beside a field is a hover.** `SetupFields.tsx::noteOf` prints each field's explanation beside it. The operator: "the explanation is helpful, but it should be more like a hover info and not by default shown there all the time"; "a very small icon that we use throughout the code base, and then one can hover over it". So the field's name stands alone, the explanation opens on the one small info mark the page already has for such things (find it; where there are two, keep one), reachable by keyboard and by a tap on a phone. A note that is a warning, or that says what blocks the start, stays visible. Same for a group's note.

**Not in this job:** the order of the views, the doors, the Dashboard's columns, Leader's inside. They wait for the operator. Apart from the above, place, size and colour of things stay as they are.

**Pictures.** Build the page and photograph before (base) and after, on a run of the offline world, at 1440 and 390 wide, light and dark for the head: running after a round, ended and not tested, final test running, tested, no test set; the sidebar with four runs; the setup's Run step with and without a hover open. Put them in `out/nx-head-report` under `pictures/`, each named `<state>-<width>-before.png` / `-after.png`, cropped to what changed.

**Rules.** At most two commits (the figure, the hovers). Hand-written lines go down in total, browser and package each at most +0. No new test unless the loss is silent and cannot be undone. A journey or judge that reads an old figure's key: re-point the name, never the judgement, and list it. Whole `gate.py` green; generated files and keys rebuilt. No edit of `CHANGELOG.md`.

**Report** (at most 40 lines): the lines before and after; each sentence old and new; each place that shows the figure; what a person can no longer see at a glance; what you left out and why.
