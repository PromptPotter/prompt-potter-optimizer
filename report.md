# mx7: hard rows by stage, for the choice between candidates

## 1. In five sentences
1. The claim is right about the direction and wrong about the size: the better the standing prompt, the more its misses are worth, but choosing them makes a row worth only 5% more at 65-80% and 10 to 13% more above 80%, and nothing below 65%.
2. Finding those misses costs about as much as they bring: at the same bill the best possible mix turns a round of 20 rows into 20.1 to 21.8 blind ones, at every level.
3. On real answers and in simulated runs from 50% up, no rule that leans to hard rows reliably beats today's blind draw, and "go on until k misses" gets worse, not better, as the level rises.
4. So no guard rail is needed for the choice: leave the draw blind and fresh.
5. This is fairly sure for our own sets; the public sets have too few rounds above 80% to say it for them alone, and what hard rows do for the *critique* is chain mx8's question, not answered here.

## 2. The table
Points are one round's result against 20 blind rows **at the same bill** (standing after the round; hidden rows; half 0 / half 1 of the sets), and points at the end of a simulated 12-round run of 20 rows. They are not points of a real run.

| mechanism | in one line | one round, level 80-90 | one round, 90-100 | simulated end, start 50% (two seeds) / 80% (two seeds) | second half? | where, lines |
|---|---|---|---|---|---|---|
| today | 20 blind fresh rows | 0 | 0 | 0 | | `members.py::AdaptiveQueue.draw` |
| until 8 misses, at most 40 rows, weighed back | the operator's rule | -0.53 ±0.37 / -1.06 ±0.63 | +0.01 ±0.45 / -0.62 ±0.29 | -0.64, -0.01 (±0.28) / -0.40, -0.52 (±0.24) | no gain on either | draw, race and election all need weights |
| until 8 misses, at most 60 | the same, more patient | -1.71 ±0.68 / -1.83 ±0.99 | -1.02 ±0.67 / -1.22 ±0.73 | not run | harm on both | same |
| until 4 misses, at most 40 | the same, sooner content | -0.02 ±0.30 / -0.35 ±0.51 | -0.34 ±0.35 / -0.48 ±0.14 | -0.06, -0.24 (±0.19) / +0.22, +0.09 (±0.19) | no gain | same |
| best split for the level, weighed back | 50, 49, 38, 28, 11% misses by band | -0.11 ±0.23 / -0.42 ±0.26 | +0.08 ±0.41 / -0.33 ±0.12 | -0.87, -0.35 (±0.32) / -0.24, -0.18 (±0.21) | no gain | same |
| misses first, not weighed | hard rows only | -2.61 ±1.89 / -5.32 ±2.33 | -1.33 ±0.74 / -2.32 ±1.67 | -4.15, -3.21 (±0.44) / -0.26, -0.67 (±0.26) | harm on both | - |
| level known better, blind rows | 60 older answers of the standing prompt set the weights | -0.18 ±0.24 / +0.22 ±0.35 | 0.00 ±0.36 / -0.20 ±0.09 | +0.10, -0.30 (±0.25) / -0.03, -0.26 (±0.16) | no gain | election |
| few rows early, many late | same total, 0.5 to 1.5 times | - | - | -0.28, -0.41 (±0.24) / +0.28 ±0.14 | simulated only | `sp_budget_round` |
| 25 rows for 20 (dearer) | for scale | +0.27 ±0.20 / -0.04 ±0.21 | +0.10 ±0.35 / +0.09 ±0.10 | twice the bill: +7.2, +7.8 / +4.0, +3.9 | | |
| no information | a random candidate | -0.66 / -4.36 | -0.12 / -0.08 | -51, -49 / -39, -37 | | |
| every pool row / perfect choice | the other end | +0.46 / +1.49 | +0.65 / +0.57 | +20 / +10 | | |

About ten rules were compared. The shares of "best split" were read off all sets, which favours that rule; it still gains nothing. With a candidate's answer priced at 1.5 times the standing prompt's (measured: 1.57 ±0.10), the picture is the same.

## 3. The questions
**1. What a row is worth, by level** (802 rounds, rows every arm answered; "weighing" = the level is known exactly, rows stay blind; "choosing" = on top of it; errors over sets).

| level | rounds / sets | a candidate solves a miss / loses a hit | against the standing prompt: weighing, then choosing | candidate against candidate: weighing, then choosing | best share of misses (nature) |
|---|---|---|---|---|---|
| 0-50 | 465/40 | 0.28 / 0.31 | 1.99, 1.00 | 1.16, 1.00 ±0.00 | 0.63 (0.62) |
| 50-65 | 179/33 | 0.27 / 0.18 | 1.66, 1.01 ±0.01 | 1.11, 1.01 ±0.01 | 0.49 (0.44) |
| 65-80 | 153/35 | 0.34 / 0.10 | 1.61, 1.05 ±0.02 | 1.03, 1.06 ±0.03 | 0.38 (0.29) |
| 80-90 | 49/23 | 0.36 / 0.06 | 1.53, 1.09 ±0.02 | 1.14, 1.11 ±0.03 | 0.28 (0.17) |
| 90-100 | 87/21 | 0.50 / 0.02 | 1.58, 1.13 ±0.04 | 1.12, 1.12 ±0.04 | 0.11 (0.04) |

- **The first look holds**: its shares of misses come out again. And its suspicion holds: most of the worth is arithmetic, not choice.
- The arithmetic is itself mostly out of reach: it needs the level *exactly*. With 60 older answers, 20 rows are worth 25 to 27 against the standing prompt, but only 20 to 22 between candidates, and the replay shows no reliable points from it.
- "Choosing" by half of the sets, candidate against candidate: 80-90 1.13 / 1.10, 90-100 1.13 / 1.10. Rounds nobody was cut in: 1.11 ±0.04 and 1.18 ±0.07. So the direction is confirmed.
- **Hopeless or helpful?** Yes, if *earlier campaigns* answered the set: of the standing prompt's misses a candidate solves 9 to 10% where under a tenth of the earlier prompts were right (15 to 21% of the misses), and 20 to 70% elsewhere. **Not inside one run**: misses no earlier prompt of the run had solved were solved by the next crowned one in 51 to 65% of cases (50 to 90% level), about like the others (66 to 67%).
- Split by that knowledge and the standing prompt's answer together, a row is worth 1.06 ±0.04, 1.14 ±0.06 and 1.22 ±0.06 in the three upper bands (fitted on one half, read on the other, before the cost of finding misses). In the replay, drawing by the earlier campaigns' answers alone and weighing back is not confirmed: +0.23 ±0.54 at 80-90 and -0.28 ±0.44 at 90-100 (5 own sets each).

**2. Worth per cent.** With 4 candidates alive, the best mix at the bill of 20 rows, in blind rows:

| level | 0-50 | 50-65 | 65-80 | 80-90 | 90-100 |
|---|---|---|---|---|---|
| public: against the standing prompt / between candidates | 20.1 / 19.9 | 20.1 / 19.8 | 20.1 / 19.8 | 20.6 ±0.7 / 20.0 | 19.7 ±0.8 / 19.4 |
| own | 21.0 / 19.9 | 20.4 / 20.1 | 21.8 ±0.5 / 20.7 | 21.5 ±0.4 / 20.9 | 21.8 ±0.9 / 20.3 |

The best mix asks the standing prompt 22 to 33 rows, never 80: at 90% a round of 28 rows and one or two misses each is already the best that money buys. Its older rows are paid, but the candidates never answered them, and a prompt's crowning rows flatter it.

**3. The rule.** See the table. Why "until k misses" fails: every extra row the standing prompt reads is a row the candidates do not, and at a high level a candidate loses mostly by breaking hits, which only many hits can show. The older draw by information (needs earlier campaigns; not weighed back) costs 3.3 ±1.6 points below 50% and is within its errors elsewhere, except +0.79 ±0.24 at 90-100 on 5 sets, which its two halves cannot confirm (4 sets and 1). It went because it buys the standing prompt's misses, so the lift it reads is a lift on that slice; the "misses first" row shows the same harm.

**4. What `row_choice: informative` does today.**
- It only *reorders* the 20 or 80 rows already drawn blind. Whoever survives answers all of them, so it can touch only what a cut saves: 11 to 19% of the candidates' answers on public sets, 4 to 18% on own sets with 20 rows, 15 to 32% with 80.
- **Its difficulties are missing in a first run**: 0 to 3% of a draw's rows had been answered before by the same campaign, at any level, because the draw takes unseen rows first. Where no row has a known difficulty it keeps the draw's order, so it is `random` there. Another campaign had answered 84 to 100% of the rows, but the table does not say whether a run could see that archive.
- In the order the rows were really asked there is no steady trace of it: the correlation of place with (lack of) information lies between -0.19 and +0.19 with no pattern by round.
- With `random` I expect nothing to be lost. That is an inference from these three facts; I did not run the loop with it.

**5. The guard rail: none.** The claim does not hold strongly enough for the choice. What would be worth doing instead:
- **Optional, a deletion:** drop `row_choice: informative` and its `refit` for `random`. Places: `row_policy.py` (`send_rows`), `rasch.py::most_informative`, the rule in `race.py`, one test; about 40 to 60 lines (estimate; `per_round` and `rolling` still use the information). Gain: simplicity, 0 points. Risk: a set with many earlier campaigns, where the order can matter for cut candidates. Test: `scripts/offline_run.py --digests` with `random`, 0 cents, shows what moves.
- **When to ask again:** in the simulation the rule pays only if the new prompts are on average as good as the one they replace: from 80%, "until 4 misses" +0.89 ±0.12 and "until 8" +0.65 ±0.14 at the end. Today they are 2.5 to 4 points worse (mx0). First the writing, then this.
- **The paid test is not worth its money.** An effect of half a point needs about 100 times the pairs of a 5-point one: by mx5's figures some 6,300 pairs, about 130 dollars. If it is ever run: start prompts at 80% or more, own sets, "until 4 misses, at most 40" against today.

## 4. Tried and dropped
- More rows late, fewer early: see the table; many early, few late is worse, -0.99, -1.00 (±0.24) from 50% and -0.46 ±0.15 from 80%.
- Ten percent hopeless rows in the simulation (start 80%): "until 4" -0.06 ±0.15, "until 8" -0.55 ±0.21, misses only -1.33 ±0.24. Hopeless rows make hard-row rules worse, as feared.
- 80 rows a round, start 80%: best split +0.23 ±0.09, "until 16" (the rule scales with the round) +0.07 ±0.08, misses only -0.06 ±0.11. Real but tiny, and simulated only.

## 5. What this rests on, and what is wrong elsewhere
- **Replay.** The hidden rows, answered in full by every prompt a run crowned: no race, no cut. But these "candidates" are crowned prompts, not one round's children, and differ more (9 to 12 points at the pick, against a true spread of 6 to 8). Above 80% it rests on own sets only; fewer than 3 public sets qualify there.
- **Simulation.** Flips came out near the measured ones (level 85: 0.40 and 0.10 against 0.36 and 0.06; level 95: 0.37 and 0.03 against 0.50 and 0.02). It has no race and no restarts.
- **Cut candidates.** The noise tables use only rows every arm answered. The level of a standing prompt is read off hidden rows, else off its other rows without the round that crowned it.
- **mx2's "R 1.06" for earlier answers and the standing prompt together is an average over stages**; it hides 1.02 below 50% and 1.22 above 90%. Its conclusion stands, since the bill eats the difference.
- **`python cells.py` skips `s_ship` and `s_K`**: its last loop does not name the `SOLVER` group.
- Reproduced first: `p_ship` 45.3 and 54.3, `p_old` 33.2 and 43.0, `p_ds` 45.0 and 52.4. New: `s_ship` 67.0 and 78.2, `s_K` 66.1 and 78.5.

Scripts, `scripts/mx7/`: `lib`, `a_repro`, `b_anatomy` (noise by level), `c_price` (per bill), `d_known` (hopeless or helpful), `e_informative` and `g_order` (question 4), `f_replay` (rules on real answers), `h_sim` and `i_schedule` (simulated runs).
