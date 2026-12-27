# rt-legs: the offline comparison costs what it proves (root R30)

Base: `813f927c58` on `origin/land/roots`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`, `tests/CLAUDE.md`, `docs/operations/gate-readings.md` § The gate and the suite. Here the JUDGE is the subject, so the holdout rule turns round: you change `scripts/` and `tests/journeys/`, and not one line of `promptpotter/`.

**Why now.** The operator: "pytest hygiene pass, performance! its taking our most bottleneck ... so many branches work at the same time". Measured on CI run 52117126941 (main c1b3cc6ec): `offline-run` is 626 s of the 743 s of `windows (legs)` and 462 s of the 553 s of `check`, at 3.1 to 3.4 cores each. Every other check together is a fifth of that. It is 110 legs, each its own process (walls in `briefs/rt_walls.txt`, taken on a busy desk: read them against each other, not as seconds). One plain potter leg alone on a desk: 17 s wall, 14 s of processor, although no model is ever waited for (`briefs/rt_profile.txt`): about 4 s before the first round (imports 2.7), 11 s the campaign, the rest the leg reading its own run back.

**The end state.** Each leg reads something no other leg reads. A cold `offline-run` costs at most HALF the processor seconds it costs at the base, `scripts/` ends at least 1,000 lines smaller, and no loss that a leg guards today goes unguarded unless you name it and say why it may.

**Links, one commit each**
1. **The census, as a table in the report, before any edit:** per leg its processor seconds (cold, your box), the facts of `tests/journeys/` that read it, the lines of `promptpotter/` ONLY it reaches (`ran_lines` and `unreached` already know), and the loss it guards in one clause. Then the verdict: stays, folds into leg X (which asserts the same on the way), or goes. Look hardest at:
   - the interruption square (warm, pressed, resumed, pressed-resumed, skipped, skipped-resumed) laid over all five optimizers. The pause, the press and the skip are the engine's. An optimizer's own part is that its memory comes back: which of the six proves that for `capo`, `capo-pobb`, `gepa`, `levi`?
   - the eighteen L4 legs, a quarter of the bill: an L4 leg nests whole campaigns, each a full leg. How few inner cells and rounds prove the outer's rule?
   - `controlled/`, `controlled-bare/`, `rebased`, `every-judge`, `diverged`: long for one fact.
2. **The legs that go or fold**, with their knobs, flags, `Knobs` fields, helpers, journeys and docs. Deletion first; a folded fact keeps its words.
3. **What each leg pays before and after its campaign:** the start, and the reading back (`extract`, `served_reads`, `derived_files`, `digest_names`). Read once, not per derived file; write what a judge reads and nothing else.
4. **Windows runs what Windows can break.** `windows (legs)` runs all legs again. Name what differs there (a rename over an open file, a lock, a process ended, a long path) and let that job run only the legs that meet it. The nightly or the push to `main` may still run all: say what you chose and why.
5. **The schedule:** with fewer legs, re-read `OFFLINE_RUN_WIDEST` and the memory lines that size it, and delete the walls bookkeeping if it no longer pays.

**Proof.** For every leg that stays: decisions, requests and digests equal to the base's (`gate.py --against`). For every loss of link 1's table: break the product on purpose in a scratch copy and show which leg turns red now; five such breaks, picked from the legs you removed, are enough. Report the processor seconds and the wall of a cold `offline-run` before and after, same box, and the same for `journeys`.
