# mx8: hard rows by stage, for what the critique learns from

## 1. In five sentences
1. The better the standing prompt, the fewer failures the critique has to learn from: with 20 rows a round it reads about 14 at a level below 50%, 6 at 65 to 80%, 2 to 4 at 80 to 90%, and often none above 90%.
2. These answers do not show that more failures bring better prompts: above 80%, rounds that read six or more did look about 4 points better, but the failures the critique never saw "predict" that as well as the ones it read, so it is the level of the prompt speaking, not the critique's lesson.
3. An effect of 3 points or more for twice the failures is unlikely; one of 1 to 2 points could be there unseen.
4. The operator is right about the end of the road: runs that reach 95% get there almost only by solving rows the start could not do, so hard rows are where the points are; but these answers do not say that *showing more of them* is what solves them.
5. So: build nothing now; the open question can be settled by replaying about 60 critiques for about 27 cents.

## 2. The table
Errors are over datasets. Prices: the median answer of each group in the table.

| mechanism | in one line | points | cents a run | error | second half? | where, lines (estimate) |
|---|---|---|---|---|---|---|
| **Today** | the critique reads every row its parent was asked as a candidate, as the start or as the adopted prompt | 0 | 0 | | | `panels.py::_misses`, `node_context.py::own_rows` |
| **Ask until 8 misses, at most 80 rows** (only the standing prompt) | few misses: fresh rows before the critique | **not shown**: x2 misses +1.9 a round by the plain fit, about 0 after the placebo | public 0.03, small own 0.01, unwritten rules 0.02, public sets on DeepSeek 0.23 | ±0.9 plain; ±1.7 placebo | **no**: -1.0 ±1.3, then +3.9 ±1.0 | a pass before the critique, in the place of `measure_overlap`; about 40 in, 85 out |
| **Let the critique read the overlap answers** | misses that are paid already and thrown away | not shown, same evidence | 0 while the pass is on (dropping the pass saves 0.18 to 0.22) | same | no | scope of `OVERLAP` in `pass_kinds.py`, merge in `own_rows`; about 5 to 10 |
| **Misses in reach first** | rows an earlier prompt of the run solved | x2 of them +0.7 a round | 0 | ±0.6 | no: -0.1 ±1.0, then +1.5 ±0.6 | `panels.py::_ordered_misses` |

The two ends: a round's proposals at 80% and above are on average about as good as their parent (-3 to +3); the best of a round (shrunk) is 0 to 7 above it. No information at all cannot be read here: every critique got its misses, 63 of 1,255 got none or one.

## 3. What would be worth building, if the test says so
**The rule.** Before a critique, if its parent holds fewer than 8 misses, ask the parent alone fresh rows, 4 at a time, until it holds 8 or 80 rows are spent.

| level of the prompt | rounds of 20 rows: fires | rows bought | cents a critique | rounds of 80 rows: fires |
|---|---|---|---|---|
| below 65% | 0 to 32% | 0 to 2 | under 0.005 | never |
| 65 to 80% | 62 to 100% | about 10 | 0.006 to 0.019 | never |
| 80 to 90% | 83 to 100% | 30 to 43 | 0.02 (small own), 0.05 (public), 0.10 (DeepSeek on public) | 10%, 2 rows |
| above 90% | always | 72 to 80 | 0.05 to 0.18 | 97%, 66 rows, 28% reach 8 |

- It needs no threshold on the level: it turns itself on as the prompt rises, which is the operator's stage rule. Above 97% it pays 80 answers for nothing (51 of 1,255 critiques); the stop at a crown read of 95% (mx3, C) would take those away.
- **It replaces** the overlap pass, which buys 17 answers of each crowned prompt that the critique may not see. Do not keep both.
- *Could go wrong*: the added rows are the parent's only, so they must stay out of the race and the crown; and the search rows run out sooner.

**The paid test** (settles all three rows of the table). Replayed moments, no whole runs:
1. 60 standing prompts at 75 to 95%: 45 on the own sets, 15 public ones on DeepSeek, from at least 20 sets. The table holds 94 different prompts at 80 to 97% on 28 sets.
2. Ask each until it holds 10 misses. Arm A: critique and proposer get 3 of them; arm B: all 10. Everything else in the request is the same.
3. Each arm's 5 proposals and the standing prompt answer the same 40 rows, unseen by both.
4. Read B minus A, mean and best of five, error over sets.

Price, my estimate: an arm 0.13 cents (own) or 0.34 (public on DeepSeek); two arms 22 cents, the standing prompt's rows 5: **about 27 cents**. Error about 1.1 points, so it finds a true +3; to find +2 takes about 65 cents. Build the rule only if B wins by 2 or more. A replay sees one round: whether a run ends higher needs whole runs after that.

## 4. The five questions
**1. How many misses.** Median misses read (rows read), 1,255 critiques:

| level | public | public on DeepSeek | small own | unwritten rules |
|---|---|---|---|---|
| below 50 | 14 (20) | 11 (20) | 70 (100, mostly the start) | 47 (80) |
| 50 to 65 | 9 (20) | 10 (30) | 8 (20) | 35 (80) |
| 65 to 80 | 6 (20) | 6 (20) | 6 (20) | 23 (80) |
| 80 to 90 | 3 (20) | 4 (20) | 2 (20) | 12 (80) |
| above 90 | 1 (one critique) | 0 (20) | 1 (20) | 2 (80) |

- 42 critiques were paid with no miss at all in front of them, 21 with one; the critique's own form needs two rows for a cluster.
- At low levels more misses would not even be shown: from about 20 to 35 on the request stops growing (5 to 23 tokens a miss, against about 100 before), because the panel is full (`MISS_PANEL_CHARS`).
- *Did a later prompt of the run solve them?* Mostly unknown: only 5 to 9% of the missed rows are ever asked again, because each round draws fresh rows. Of those, 55 to 72% were solved (94% above 90%). Over **all** runs of the same set and solver, 84 to 86% of the misses at 80% and above were solved by some prompt, at a mean rate of 34 to 39%; about one in five by fewer than one prompt in ten. On the public sets with DeepSeek it is the other way: only 3 to 5 in 10 misses there were ever solved.

**2. The natural experiment.** 1,061 rounds, 42 sets; level read on other rows, its noise taken out, set and experiment removed.
- Twice the misses: mean proposal +1.9 ±0.9, best of the round +1.9 ±1.1. **Not confirmed**: half 0 -1.0 ±1.3, half 1 +3.9 ±1.0. On complete candidates alone +2.2 ±1.2 (halves -0.6 and +3.9); on the first block, before any cut, +2.3 ±1.3 (-1.3, +4.8). The estimator is sound: made-up truths of 0 and 3 come back as -0.2 and 3.0.
- By stage, pooled level: 50 to 65 +1.2 ±2.5; 65 to 80 **-2.4 ±1.0**; 80 to 97 +1.7 ±1.1. No rise with the stage that one could trust.
- At 80 to 97%, six or more misses against fewer: +3.9 ±2.6 (halves +4.2 ±3.0 and +3.5 ±3.2).
- **The placebo.** 135 rounds at 70% and above (15 sets, none of the unwritten rules, which bought no overlap) whose parent also had about 17 overlap answers the critique never saw. Two more misses in 20 among the rows it *read*: +0.15 ±0.62 points. Among the rows it did *not* read: +0.59 ±0.59. Difference -0.4 ±1.1 (complete candidates -0.3 ±0.9; first block +0.7 ±1.8). For 3 misses becoming 6 that is -0.6 ±1.7.
- The purest luck, the same start prompt on other rows, is too thin: only 70 draws where luck varies, x2 misses -1.7 ±4.4.
- What moves along: a prompt that stood longer has more misses and **worse** proposals (-4.7 ±1.7), though it had more to read; those are the prompts that are hard to beat, so it proves nothing either way.

**3. The kind of miss.** Rounds 2 and later, 704 of them: twice the misses in reach +0.7 ±0.6, never solved in the run 0.0 ±0.7, broken by the last crown +0.5 ±0.5; misses other runs find 10 points easier -0.2 ±0.5. The halves disagree on the first (-0.1, +1.5). No kind stands out. Near misses cannot be read: the table holds no answers' text.

**4. How do prompts climb from 80%?** By solving hard rows. Hidden rows, crowned prompts:

| | runs | end | still missing: never solved | still missing: broken |
|---|---|---|---|---|
| ends at 95% and more | 38 (11 sets, 34 runs on own sets) | 98.4 | 1.5 | 0.1 |
| ends at 80 to 90% | 47 (19 sets) | 84.8 | 10.8 | 4.4 |

- A crown from 80 to 90% in a run that ends at 95+: +10.3 ±1.4 points solved, 0.8 ±0.4 broken; 99% of what it solves the start had missed too.
- The climbers' mark is the leap: one crown solves about 85% of what is missed, a stalled run's crown about 50 to 65%, while breaking 4 to 5 points. That looks like finding the rule, not like collecting rows. (Read after the fact, so no predictor.)

**5. The rule**: section 3. The answers cannot show it either way below 3 points; the test can.

## 5. Tried and dropped
- Level bands with a slope of their own: errors of 20 to 60 points, unreadable; the pooled form above took their place.
- Luck alone (misses over what the level predicts) at 80% and above: +1.5 ±1.5 for x2.
- The same parent's second critique against its first: +9.3 ±2.2 with 65% more misses. Not evidence: a parent gets a second critique only when the first one's proposals were bad.
- About 12 ways of reading the misses were looked at, on **both halves at once**, not first on one; the cut at 6 misses was chosen after seeing the bins. That makes the dropped effects weaker still.

## 6. Wrong in the table, the code or the page
- **The overlap answers do not reach the critique, though a docstring reads as if they did** (`node_context.py::own_rows`: "panel top-ups included"). `pass_kinds.py` files them for reports only, and the request does not grow with them (-45 ±17 tokens a miss, own rows +59 ±33). So the advice of mx0 to mx4 and mx6 to drop the pass stands. At 80 to 90% it holds 2.8 misses beside the 2.5 the critique read.
- **The prompt a round writes from is not always the adopted one**: after a round that ends `moved` (14% of critiques) it is that round's leader. `arms.parents` says so; `rounds.adopted_before` does not. Those rounds are in question 1 and out of 2 and 3.
- **`p_old` calls one set `justlogic-held`** that the others call `justlogic/d234-held`; by name it counts as two.
- "At 90% two misses" holds for rounds of 20 rows only; the unwritten-rule sets read 80.

Reproduced first: `p_ship` 45.3 and 54.3, `p_old` 33.2 and 43.0, `p_ds` 45.0 and 52.4. Stopped candidates enter with the rows they have, weighted by them. No model was called, no repository code changed, no gate run. Scripts in `scripts/mx8/`, each takes the folder `briefs/mech`; outputs in `results/`.
