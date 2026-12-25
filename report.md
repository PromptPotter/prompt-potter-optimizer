# mx3: when to stop a candidate, a round, a run

## 1. In five sentences
1. The race that stops weak candidates already keeps 99% of the winners; what is left to win there is **cents, not points**: a tenth of the candidates' answers for a loss we can hardly see.
2. Which statistic does the stopping hardly matters. A plain count ("can this one still catch up?") does the work of today's statistical fit with 7 to 9% fewer cents after the start (2% on the house sets, where the optimizer calls dominate).
3. The easiest money is neither: **every run on the public sets pays 7 to 10% of its bill for a reading that nothing in the loop uses**, and a setting that turns it off exists.
4. A whole run should stop when its crowned prompt reads 95% right or better: such prompts were truly at 96%, and on our own sets this saves 7 to 8% for 0.1 to 0.2 points. Stopping at the first round without a winner is a bad deal there (2 to 6 points).
5. The savings of 3 and 4 are read on real runs. That the saved money buys points again (28 rows a round instead of 20, at the same bill) comes from a model that runs too hot, so it needs a paid test.

## 2. The table
Points at a run's end. Cents are of the whole bill without the hidden rows (public ds 2.10, own 0.75 to 0.81). "real" = read on the recorded runs, "model" = simulated runs (§ 6). Errors are over datasets.

| mechanism | in one line | points at the end | cents a run | confirmed on half 2? | where, size |
|---|---|---|---|---|---|
| **A. no re-asks of the start's rows** | `origin_panel_cells: 0` | 0 (no decision reads it, real) | public **-0.22** (-10.2% ± 0.7), ship -0.18 (-7%), house -0.03 (-5%); already off on the unwritten-rule sets | not a statistical finding | one default in `campaign_config.py`; then `measure_overlap` (about 85 lines) and its readers in 8 files can go |
| **B. "can it still catch up?" 0.2** | cut an arm whose deficit would be made up with chance below 0.2 | model: public -0.00 ± 0.05, house +0.09 ± 0.20, unwritten -0.13 ± 0.07 | model: public about -0.13 (-7% after the start), unwritten about -0.07 (-9%), house -2% | yes: -0.03 ± 0.01 and -0.01 ± 0.01 a round, 10 to 14% of the candidates' cents | about 15 new lines in `formula/functions.py`, the text of `cuts_on`; the race no longer needs the fit |
| **C. stop at a crown read of 95%** | end the run when adopted reading + lift ≥ 0.95 | real: unwritten -0.1 ± 0.1, house -0.2 ± 0.2, public +0.5 ± 0.4 | real: -8.2%, -6.8%, -2.8% | yes: unwritten -0.2 ± 0.2, then -0.0 ± 0.0; public gains on both; house has one set there | `run_stop.py::standing_tripped`, replaces `ceiling_floor` (about 12 lines) |
| D. 28 rows and catch up 0.3 | harder race, the saving put into rows | model: public +1.2 ± 0.3, house +1.0 ± 0.5; perhaps +0.6 in truth (§ 6). Unwritten rules, 100 rows and C: -0.3 ± 0.1 | +3%, +2% | public +1.5 ± 0.2, then +0.6 ± 0.3; house not (+0.4 ± 0.3, then one set) | settings only, after B |
| today: `p_best`, 0.05 | Rasch fit of the field each block | 0 | 0 | | `race.py::PoBBCheck` |
| no race at all | | about 0 (+0.01 ± 0.00 a round) | +20 to 47% of the candidates' cents | | |

**The curve, candidates** (model worlds with known truth; lift lost a round in points against today, and the candidates' cents in % of today's):

| rule | public | house | unwritten rules |
|---|---|---|---|
| any arm, unasked / perfect choice | -6.0 / +2.8 | -4.2 / +2.7 | -7.9 / +0.6 |
| `p_best` 0.02 | +0.02, 113% | +0.01, 112% | +0.00, 113% |
| **`p_best` 0.05 (today)** | **0, 100%** | **0, 100%** | **0, 100%** |
| `p_best` 0.10 | -0.08, 80% | -0.13, 81% | -0.06, 85% |
| `p_best` 0.15 | -0.32, 64% | -0.42, 65% | -0.14, 74% |
| catch up 0.15 | -0.00, 93% | -0.00, 94% | -0.02, 90% |
| **catch up 0.2** | **-0.01, 91%** | **-0.02, 92%** | **-0.03, 86%** |
| catch up 0.3 | -0.08, 75% | -0.14, 77% | -0.10, 75% |
| failures first 0 (exact) / 0.1 | +0.01, 98% / +0.00, 85% | +0.01, 101% / -0.02, 85% | +0.01, 118% / -0.01, 93% |

**The curve, runs** (real; points lost at the end, cents saved; today = 0, 0):

| stop | unwritten rules | house | public (ds + K) |
|---|---|---|---|
| after round 1 | 10.7 ± 1.6, 74% | 10.0 ± 1.1, 66% | 3.8 ± 1.9, 62% |
| after round 2 | 3.6 ± 0.7, 39% | 2.4 ± 1.5, 35% | 2.6 ± 1.2, 46% |
| first round without a crown | 5.5 ± 1.1, 48% | 1.5 ± 1.0, 8% | 1.0 ± 0.8, 25% |
| two in a row without | 1.1 ± 0.4, 13% | 0.2 ± 0.2, 1% | 0.7 ± 0.4, 4% |
| last lift under 6 points | 5.5 ± 1.1, 48% | 1.2 ± 1.0, 14% | 2.1 ± 0.9, 39% |
| **crown reads ≥ 95%** | **0.1 ± 0.1, 8%** | **0.2 ± 0.2, 7%** | **-0.5 ± 0.4, 3%** |

What a cent bought: the last round of an unwritten-rule run gave 3.6 points for 0.31 cents (11 a cent). C gives up about 2 to 4 a cent, so money moved from finished runs to a further round elsewhere pays, if that round is worth even a third of the last one.

## 3. The three worth building
**A. Turn the re-asks off.** Set `origin_panel_cells` to 0 by default. *Replaces:* the `overlap` pass. *Risk:* the screen loses its "against the start, on the start's rows" line; the hidden rows give that number anyway. None of its answers was used again later in a run, so the saving is net. *Paid test:* none; one offline run must show the same decisions.

**B. The catch-up count.** After each block, for every live arm: D = right answers of the leader (the adopted prompt included) minus its own on the rows both answered; m = rows left; q = (rows where the two differ + 1) / (rows asked + 2). Cut if D > m, or if D > 0 and Φ(-(D - 0.5) / √(m·q)) < 0.2. This is stochastic curtailment ([Lan, Simon, Halperin 1982](https://doi.org/10.1080/07474948208836014)). *Replaces:* `p_best` as potter's cut. The fit itself can only go if `row_choice: informative` goes too: my replay drew rows in random order, and mx2 judges that order. *Risk:* it counts right and wrong, so a graded score needs a spread in place of q; the start check that refuses a bar above a tied share must not apply to it. *Paid test:* 24 unwritten-rule sets x 2 seeds x 2 versions = 96 runs, about 30 to 45 cents, sees cents to a few percent and points only to about ±3.

**C. Stop when the crown reads 95%.** At a round's close: adopted prompt's score + the crown's lift on the round's rows ≥ 0.95, then stop. It fired in 32 of 168 unwritten-rule runs, 6 of 48 house runs and 5 of 66 public ones; on the unwritten rules the prompts it kept scored 96.4% on hidden rows. *Replaces:* `ceiling_floor`, which is off by default and could not fire at 0.95 if it were on: with 80 re-read answers all right its bound is 0.935. *Risk:* on 20 rows a reading of 95% is one miss, and the few hidden readings there were lower (89% on 2 house runs, 84% on 1 public run); a set whose labels cap below 95% never stops. *Paid test:* none needed for the stop. For the money it frees: a 4th round on the 24 sets, resumed from finished runs, about 48 x 0.3 = 15 cents.

D is a setting, not a mechanism, and mx4 owns the shape. Seeing one point needs about 110 pairs of public runs (4 dollars) or 280 to 410 pairs of own runs (run ends on one set differ by 7.5 and 12 to 14 points), so I would not buy that test alone.

## 4. Tried and dropped (points a round against today; cents of the candidates)
- Successive halving ([Karnin 2013](https://proceedings.mlr.press/v28/karnin13.html)), 10 plans: public 5 to 2 arms at 8 rows about -0.2, 80%; unwritten 3 to 1 at 40 of 80 rows -0.18, 98%. Worse than any race at the same money.
- Always-valid tests (e-values, [Howard 2018](https://arxiv.org/abs/1810.08240)): safe and useless here, 120 to 135% of today's cents; they almost never fire in 20 rows.
- Paired differences alone, z above 1.5: ±0.00 at 94 to 111%; above 1.0: -0.07 to -0.19 at 73 to 83%. Same curve, no better.
- Racing against the adopted prompt only: 106 to 109% at 0.2; the siblings are the useful rivals.
- "Cannot catch up any more", exact: free, saves 3 to 5% against no race, but costs 117 to 139% of today's.
- Failures first (adopted prompt answers first, arms start on its misses, exact count): never changes a winner, as cheap as today on 20 rows, 18% dearer on 80, one waiting step more. With a 0.1 bar it ties with B on 20 rows and is worse on 80.
- One candidate after another until one wins: -0.4 to -1.8 a round. The best of five is worth more than the answers saved.
- Ending a round once its winner is certain: 0 to 1% more on top of failures first with exact counts.
- Stop after one round without a crown, last lift too small, adopted reading ≥ 0.8 or 0.9: see the curve, all dearer in points per cent than C or saving next to nothing.
- What the critique still finds: **not testable**, the table holds no critique text.
- Tried on the first half: 30 race rules, 18 run stops, about 25 whole-run shapes.

## 5. Wrong in the table or the docs
- **`docs/methods/candidate-elimination.md` gives the first look at 6 rows; the recorded 20-row races looked at 4, 8, 12, 16.** Blocks of 6 cost 3 to 4% more cents for the same lift.
- **The description of `halt_at_fitness` in `campaign_config.py` says it reads the lift's paired interval on the origin's panel; the code reads the level of the adopted prompt's re-reads.**
- **The table has a role the brief does not name: `verify`**, up to 920 answers in one experiment. I left it out.
- "The race throws out the round's best in 2.3% of the draws" fits: on fresh worlds today's race crowns another prompt than no race in 0.6 to 1.0% of rounds.

## 6. How it was done, and what stays open
- **Reproduced first:** 45.3 and 54.3 (`p_ship`), 33.2 and 43.0 (`p_old`), 45.0 and 52.4 (`p_ds`).
- **Stopped candidates.** A model of right and wrong answers (row difficulty, what a round's candidates share, each candidate's own strength) was fitted to every answer bought, stopped arms included. The race stops on answers it saw, so such a fit is not bent by the stopping. Rules were then replayed on fresh worlds drawn from it, where the truth is known. Raced with today's rule it gives back the table: cells asked 80 / 83 / 70% (table 79 / 82 / 72%), arms asked every row 65 / 70 / 55% (65 / 70 / 58%).
- **Complete rounds alone, no model** (45 public, 28 house, 104 unwritten): B loses 0.13 ± 0.05, 0.11 ± 0.06, 0.09 ± 0.04 a round against no race; today's 0.07, 0.03, 0.07; `p_best` 0.10 loses 0.54, 0.33, 0.17. These are the closest rounds, scored on the rows the winner was picked on, so all of it is overstated.
- **The simulated runs climb too high:** public +12.8 where the hidden rows say +7.5, house +35.5 against +30.2, unwritten +32.1 against +27.3. Differences between rules are safer than levels; cut D's gain by about half. Its cents ignore answers that came free from the bank.
- **The confirmation is not blind:** I saw the totals over all sets before I split them into halves.
- `p_ship` is missing from the run stops: 25 of its 33 runs restarted from an earlier round, which breaks the path. On the public sets the worth of a middle round is read on 40 rows, hence the wide errors.
- No replay can say what a longer run would have proposed. Only the 4th round under C settles that.

Scripts: `scripts/mx3/`. Order: `reproduce`, `fit_rounds`, `check_model`, `check_pbest`, `race` + `race_table`, `complete_rounds`, `more_rows`, `run_curve`, `run_stop`, `simulate`, `extras`, `overlap`, `overlap_net`, `ceiling`.
