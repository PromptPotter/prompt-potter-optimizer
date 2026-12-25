# mx1: which prompt stands after a round, and which one is handed over

## In five sentences
The number a crown is shown with is mostly luck: on the public sets a crowned prompt reads 13.6 points above the one it replaces on the 20 rows that chose it, and 2.9 ± 1.0 on rows that did not. That luck costs almost nothing, because taking the best-looking prompt is still the right bet: every stricter rule for the crown loses points in the replay, and every statistical refinement of today's rule changes a round by less than half a point. Looking again at the end over every prompt that was ever crowned gives 0.0 ± 0.5 points, with or without extra rows. What is there to take is money: after each crown the loop buys about 50 to 60 answers that no decision reads, 7 to 11% of a public run's bill with today's potter. The own-rule sets, on which the optimizer itself is tuned, run with a much stricter crown than the released one and give away about one point at a run's end.

## The table
Errors are over datasets. "Both halves" = the sets split by the hash of their name.

| Mechanism | What it does | Points at a run's end | Cents a run | Both halves? | Where, lines |
|---|---|---|---|---|---|
| **1. No overlap pass** | do not ask each crowned prompt the start's rows again | 0: no decision reads them | **−0.18 (ship), −0.22 (ds, K)** public; −0.03 small sets | a count, not an estimate | default of `origin_panel_cells` → 0: 1 line; the whole pass removed: `measure_overlap` and its readers |
| **2. The released crown on the tuning sets** | drop the sign-test crown of `promptpotter-self/family.yaml` | about +1 (a round: +1.3 ± 0.2 at 60 of 80 rows) | about +0.05 (more prompts graded on hidden rows; my estimate) | yes: +1.2 ± 0.4, +1.3 ± 0.3 | `family.yaml:155`: −1 line |
| 3. A second look at the best two | after the race, 10 more rows for the best two and the standing prompt | +0.3 ± 0.1 **a round** (own-rule sets, from 20 rows) | +0.1 a round public | yes, own-rule sets only; public (5 rows more, from 10) +0.3 ± 0.2 | the race's end; not worth building yet |
| Any last look at the end | hand over the best by pooled evidence | 0.0 ± 0.5 public, 0.0 elsewhere | 0 | nothing there | – |
| Any stricter crown | margin, sign test, probability | −0.1 to −2 a round | 0 | loses on both | – |

## Where today's loop stands between the two ends
| | public | small (`d_*`) | own-rule (`g_*`) |
|---|---|---|---|
| Lift of a crown: seen / on unseen rows | +13.6 / +2.9 ± 1.0 | +22.2 / +13.1 ± 0.3 | +23.8 / +21.6 ± 2.1 |
| Lift a round against the standing prompt: today (never crowning = 0) | +2.3 ± 0.6 | +10.5 ± 1.1 | +9.1 ± 1.1 |
| A perfect crown would add, a round | +4.0 ± 0.2 | +4.4 ± 0.4 | +2.2 ± 0.2 |
| Lost a round by crowning a worse prompt | 0.9 ± 0.1 | 0.2 ± 0.1 | 0.0 |
| A perfect pick at the end, among start and crowned | +2.4 ± 0.4 | +0.5 ± 0.2 | 0.0 |
| Final prompt truly worse than the start (by 3 points or more) | 19% (10%) of runs | 0% | 1% (0%) |

Unseen rows = the start's 20 rows less those the choice read (public, small), the 150 hidden rows (own-rule). All but the first row are the claim of a fitted model (prompt + row + noise, a prompt's prior centred on its parent; sizes fitted on the first half of the sets), given every cell, hidden rows included. The perfect ends need answers nobody has bought: with the rows at hand no rule reached any of the 2.4 points.

The curse follows the number of rows: about 11 points at 20 rows, 2 at 80 rows with a strict crown. By round on public sets the true lift of a crown is +5.3, +3.5, +0.3, +2.3 (rounds 1, 2, 3, 4 and later; errors 0.7 to 2.4), while the seen one stays between +12 and +16.

## What I recommend
**1. Stop buying the overlap rows.** *Rule:* `origin_panel_cells` defaults to 0, or the pass goes altogether. `runner/measure.py::measure_overlap` says of itself that no election, crown or stop reads it, and `verdict-resolution.md` calls it a monitor. In the table not one of its cells was reused by a later walk of the same run. *Replaces:* a pass, its reading and its display; the final check on hidden rows already gives the honest number. *Can go wrong:* a run shows no lift over the start until its final check. The number that goes is itself optimistic. I also tested giving the rows a job, as evidence for the final pick: nothing (10 rows more for every crowned prompt: −0.5 ± 0.5). *Paid test:* none needed; a run's decisions must come out identical in the offline run.

**2. One crown everywhere.** *Rule:* delete the line `paired_election: {config: {crown: "sign_test(…)"}}` in `research/datasets/promptpotter-self/family.yaml`, so that inner runs crown as the released potter does. 32% of the 168 `g_*` runs end on an uncrowned prompt that reads above the one handed over, by 4 points on average; at the shrinkage measured on graded crowns that is +1.1 a run (an extrapolation: those crowns looked stronger). *Replaces:* an override; the tuning sets then measure the optimizer that is shipped. *Can go wrong:* the comment on that line reports 11 crowns that fell below their start; that was on another family and with fewer rows. Here 1% of the final prompts are below the start. More crowns also mean more hidden rows to grade. *Paid test:* grade the 54 uncrowned last leaders of the `g_*` runs once on their 150 hidden rows: 8,100 answers, **about 6 cents**, no new run. It settles the sign and the size.

**3. Leave the rest of the crown alone.** On right/wrong grades `wins > losses` says the same as `lift > 0`, so the second half of the crown's text only matters for graded scores.

## Tried and dropped
Crown, points a round against today's rule. Public = decided on 15 rows, judged on 5 / own-rule = decided on 60, judged on 20:
- Always crown the leader: 0.0 ± 0.4 / −0.5 ± 0.3.
- Margin of 2 net wins: −0.7 ± 0.2 / −0.1 ± 0.1. Of 3: −1.6 ± 0.3 / −0.3 ± 0.1.
- Margin on wholly unseen rows, public, summed over a run: refusing one-net-win crowns +0.5 ± 0.8, refusing two as well −1.4 ± 0.9. One-net-win crowns are truly worth −1.5 ± 1.7: harmless, not useful. Not confirmed.
- Sign test p < .15: −1.7 ± 0.4 / −0.6 ± 0.2. p < .075 (about what the tuning sets do): −2.1 ± 0.4 / −1.3 ± 0.2.
- Shrinking toward the standing prompt (empirical Bayes), round's rows: −0.4 ± 0.3 / 0.0 ± 0.1. Shrinking toward the round's mean cannot reorder prompts asked the same rows.
- The same with the standing prompt's whole record and the rows' hardness: −0.3 ± 0.3 / 0.0 ± 0.1.
- Probability of being better above .7: −0.9 to −1.2 / −0.1. Above .85: −1.7 to −2.0 / −0.3 to −0.4.

End of the run, public, points against handing over the last crown:
- Best raw mean −0.2 ± 0.9; adjusted for the rows +0.1 ± 0.8; posterior mean 0.0 ± 0.5; the same only when clearly better (z > 0.5, z > 1): +0.1 ± 0.3, 0.0 ± 0.1.
- 10 more rows for the best 2, 3 or all: −0.4, −0.5, −0.5 (± 0.5), for 21 to 41 answers.
- Back to the start if the evidence puts the last crown below it: 0.0 ± 0.3. The same on half of the final check's own rows: 0.0 ± 0.3; only when an error below +0.2 ± 0.2. A perfect guard would give 0.8 ± 0.2, so there is no cheap guard worth its rule.
- The crown before the last: −1.4 ± 1.4 public, −7.1 ± 1.1 small, −20.4 ± 2.4 own-rule. Later rounds do carry a run on.
- Prompts given up by a restart (`p_ship`, `p_old`) against the final one: −4.8 ± 6.0, 29 runs. No sign that something good is lost.

## How far to trust this
- About 45 variants. I printed both halves side by side instead of hunting on one and opening the other later; only the model's sizes were fitted on the first half alone. The small sets have one set in the second half, so nothing is confirmed there.
- Candidates the race stopped could not lead, as in the loop. The survivors' other rows are therefore a little flattered, which favours loose crowns. On complete public rounds alone (92) the stricter rules read −0.5 to 0.0 ± 1.1, no clear loss; on complete own-rule rounds (104) the sign test still loses 1.9 ± 0.5.
- A replay cannot say what later rounds would have proposed from another standing prompt. Carrying two prompts on is tested only as a second look inside one round.

## Wrong in the table or the docs
- **`cells.py::held_out` does not return the prompts in the order they were crowned on the `g_*` sets: the final check files the newest first. Taking `[-1]` as the final prompt is wrong in 67 of 168 runs, and the gains `cells.py` prints there are 1 to 14 points too low** (`g_la` +30.4 is +41.3, `g_cd` +16.9 is +30.8). The order of `rounds` agrees with `labels.end_gain` in every run. The `p_*` reference numbers are not affected and reproduce. The other mx studies read the same function.
- **`p_old` names its sets with a seed suffix (`banking77-8b-s1`): 33 names for 11 sets.** The hash split then puts seeds of one set in different halves; I strip the suffix.
- **The brief says today's crown is "highest mean, more wins than losses"; on the `g_*` sets it was a sign test.**

Scripts in `scripts/mx1/` (they need `cells.py` and `data/` of `briefs/mech` beside them; each runs in under a minute): `curse`, `strict`, `margin`, `crown` + `crownp`, `final`, `playoff`, `guard`, `two`, `two2`, `forks`, `lastleader`, `ceiling`, `cents`, `order`.
