# mx7: hard rows by stage, for the CHOICE between candidates

You are chain **mx7**. Your whole instruction is `git show origin/brief/wave-5:briefs/mech-study.md` with this question.

**The operator's claim.** "Focusing on hard samples hurts in the short run only. You cannot get to 100% without solving hard samples, so it has to account for the stage: at 50% it should not focus on them, at 60, 70, 80 they get more and more weight. What counts is not whether a row is hard but whether it is helpful: the information it gives, the speed it gives us for getting up there. In the end the hardest are the most helpful, because all the others are solved." He expected the current mechanism to land there by itself, and asks whether it needs a guard rail.

An earlier study (`git show origin/out/mx2-report:report.md`) found "almost nothing to win by choosing rows" and harm from asking only hard ones. **It read all stages together**, and most of its rounds stood below 65%.

**A first look, made in ten minutes; try to break it** (level of the standing prompt read on rows outside the round judged; its misses against its hits; best split by Neyman, weighted back):
- below 65%: the best share of missed rows is nature's own;
- 65 to 80%: 33 to 43% instead of 28%;
- 80 to 90%: 21 to 31% instead of 15 to 17%;
- above 90%: 13 to 17% instead of 4% (own sets, 14 sets; the public sets have too few rounds there).
Much of the measured worth of a row there may be plain arithmetic (knowing the standing prompt's level from ALL its rows, and weighing its misses and hits by it), not the choice of rows. Keep the two apart.

**New in the table since that study:** `s_ship`, `s_K`: ten of the ordinary public sets again, one seed, but answered by DeepSeek V4.1 flash instead of Llama 8B, so they stand between 65 and 100%. The own sets reach 90 to 100% too.

**What to answer**
1. By level band (say 0-50, 50-65, 65-80, 80-90, 90-100; choose better ones if the data ask for it): how many blind rows is one row worth, for (a) candidate against the standing prompt and (b) candidate against candidate, with the best split, with nature's split weighed right, and with rows chosen by what is known of them beforehand (the standing prompt's own answers in earlier rounds, earlier candidates' answers, the difficulty ruler)? "Hard and hopeless" (nobody ever solved it, perhaps a wrong label) against "hard and helpful": can the two be told apart before asking?
2. What a miss COSTS to find at each level: at 90% ten rows hold one. The standing prompt alone can be asked more rows (one answer a row instead of one per candidate), its earlier rows are paid already. So: worth per CENT, not per row.
3. The rule. Compare at least: (a) as today; (b) *a round goes on until it holds k misses of the standing prompt, at most m rows*, the candidates asked those misses and a sample of its hits, weighted back: it needs no threshold and moves to harder rows by itself as the level rises; (c) the older draw by information at the standing prompt's level (`git show 14e11b5d8^:promptpotter/application/optimizers/potter/members.py`, `AdaptiveQueue.draw`; read in that commit's message and in `docs/methods/verdict-resolution.md` why it went); (d) anything better you find. Judged on hidden rows, by stage, and in a simulated run from 50% to where it stalls.
4. What today's `pobb.row_choice: informative` really does at each stage: how often a row in the draw has a known difficulty at all, how much it changes which rows are answered (a survivor answers the whole draw anyway), what would be lost with `random`.
5. If the claim holds: the smallest guard rail, what it REPLACES in today's code, the lines, and the paid test (runs, sets, cents) that starts at a HIGH level, where the effect should show. If it does not hold, say so as plainly.
