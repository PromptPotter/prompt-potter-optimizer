# nx-head: one Result, always with a number

Base `64436c36` (`origin/base/roots89`; not an ancestor of `release/next`; `origin/main` last moved Mon Dec 28 15:51:58 2026 +0100). Pushed: `arc/nx-head`, two commits.

Hand-written lines: package 103526 → 103526 (git +118 / −118), browser 30201 → 30195 (git +30 / −36 in `webapp/`), tests 9669 → 9669, none added or deleted.
Functions 6424 → 6424. **Types 1744 → 1745** (`Asking`: how far the pass a run waits on is).
Gone: `_lift_over_start`, `bench_said`, `unread_words`, `BenchScore.final`, figure keys `bench` and `selection`, `TERMS.masthead_best`. Come: `result_said`, `Asking`, `BenchScore.untested`, `CycleState.asking`, `RunStanding.start`.

**Checks at the tip.** `gate.py`: `28 checks green in 66.3s (120.5s of checks), 6 unchanged since green`. `--digests` equal to the base for every optimizer; `behaviour_keys.json` unmoved. No journey or judge read an old key; none was edited.

**Sentences, old → new**
- Ended, untested: "Final result: not tested yet", "Lift vs start: unknown until the final test", "Leader: C4.1 (round 4)" → "Result 29% → 95%", *estimate*; hover "Between 75% and 100%, from 20 training questions. Each round asks other questions. The test set has not been asked."
- Tested: "20% → 90% of 10 test questions", "+70.0 pts [+35.4, +104.6]" → "20% → 90%"; hover "10 test questions. Gain +70.0 pts, between +35.4 and +104.6. Winner: C4.1, round 4."
- Final test running: "running" → "100% so far", *5 of 10*; hover "C4.1 is being asked the test set."
- Start being asked: "not tested yet", "unknown until the final test" → "—"; hover "6 of 14 start questions answered".
- No test set: hover ends "This run has no test set." Nothing kept: "50%", hover ends "No prompt beat the start."

**Where it shows.** Seen: head, sidebar cycle row, hover card, stage page, `cycles`, `optimized.txt`, the readout's closing line. By code alone: the lineage tree's lane title, `final-test`'s answer, the completion box, and the chat's closing summary (the hover card's own `SummaryBlock`).

**Setup.** The Test set sentence, the dataset's answer note, the sheet name and "answers on its own key" open on a small ⓘ; hover, Tab and tap checked on the Test set, and on the group with an injected text. The mark stands after the box: inside the label, a phone's tap went to the field. On a folded group a tap also turns the fold. A column's "unset" / "inferred" stays visible, now in its title: "Input column (inferred)" (not seen drawn).

**No longer at a glance:** the leader's name; the gain and its band; "at full marks on N questions, not checked on fresh ones" (gone everywhere); "held elsewhere" on a cycle beside the line; "re-elected by" after the winner's name.

**Differs from the brief**
- Gains read "+36.0 pts", the page's one format, not "+36 points".
- "Each round asks other questions" is fixed text, untrue where a run turns `per_round_resubset` off.
- `unread_bench` stays, because the campaign comparison asks it. "Final result" is still its word, and the per-prompt export's.
- A fork's final test can be filed under its parent's name for the prompt (C1.1 for C1.2); the hover uses the fork's own.
- Touched outside Owns: `cycle_state.py`, `hierarchy.py`, `head_to_head.py`, `bench/export.py`, `render/phase.py`, `readout.py`, `launch.py`, `measure.py`, `draft_build.py`, `Forest.tsx`, `Stage.tsx`, `HeadToHeadVerdict.tsx`, `ui/Term.tsx`, three docs. None is on nx-fix's stay-out list.

**Pictures** (`pictures/`): seven run states at 1440 and 390, light and dark, the theme in the name; `-hover-after` is the open card. Sidebar at 1440 only, five runs; `sidebar-rows` opens its cycle rows. `setup-run*` is the Run step. Rows closed, rows to file: none.
