# mx5: the cheapest instrument to compare two versions of the optimizer

## 1. In five sentences
A run's end is a lottery: the same version on the same task ends about 10 points apart from one try to the next, because it either finds the hidden rule or does not. So a comparison on 12 tasks, today's `screen`, notices a version that is truly 5 points better in only about 3 of 10 cases, and misses one that is 10 points better in 1 of 3.
No cleverer reading of a run fixes that: the plain last score on the hidden rows is as sharp as anything tried, and early signs are far worse. What helps is cheap bookkeeping: grade only the last prompt, keep the standing version's runs and use them against every challenger, and stop as soon as the answer is clear; a true +5 is then found in 4 of 5 cases for about 23 cents a challenger (after 58 cents once), against about 130 cents with today's reading at a fixed size.
How sure: the noise is measured (error about 12%), the savings are arithmetic and simulation on it, and one warning outweighs them all: **a win on our own small sets did not carry over to the public ones.**

## 2. The table
Reproduced first: `p_ship` 45.3 -> 54.3, `p_old` 33.2 -> 43.0, `p_ds` 45.0 -> 52.4; the filed area and end grades of all 168 `g_*` runs recomputed from the answers without one mismatch (`labels.csv.gz` holds 36 more rows whose runs are not in the table).
"Finds +5" = at most 5% false alarms (one-sided), a true +5 found in 4 of 5. Cents are list price, DeepSeek in both roles, on the unwritten-rule sets (`g_c`: 0.75 a run + 0.09 for 100 hidden rows). None of this adds points to a run; it makes true points visible.

| mechanism | in one line | what it needs for +5 | cents | error | second half? | where, lines (estimate) |
|---|---|---|---|---|---|---|
| no information | toss a coin | - | 0 | - | - | - |
| **today, `screen` as it is** | 12 pairs, mean of the curve, every adoption graded | finds +5 in 27%, +10 in 66% | 24 (35 with the shipped models) | sd of a pair 14.5 +- 1.8 | sd 11.6 / 17.8 | - |
| today's reading, enough runs | the same, fixed size | ~63 pairs | ~130 (~185) | +- 25% | - | - |
| 1. last score only | grade the last prompt, not every adoption | ~54 pairs | ~100 | the curve's mean has 0.92 of its sharpness (0.81 to 1.04) | yes: 1.00, then 0.83; never sharper | `read_curve`, saves ~15 to 30 |
| 1 + looks | a look every 12 pairs, quit or go | 33 pairs on average (28 if equal, 38 if +5) | ~60 | simulated | holds on redrawn real differences | the outer election, ~20 |
| **1 + 2. standing bank + looks** | 60 kept runs of the standing version, a look every 12 challenger runs | 25 runs if equal, 30 if +5, 13 if -5; at most 72 | **~23 a challenger**, 58 once | variance with another seed x1.03 +- 0.26 | not settled: 1.8, then 0.8 | seats and `panel_precision`, ~40 |
| 1 + 2, loose (20% false alarms) | 36 kept runs, one or two looks | 14 to 15 runs | ~12, 35 once | simulated | - | the same |
| 1 + 2 on the small `house` shape | 5 candidates, 20 rows, 100 hidden | the same number of runs | ~8, 19 once | sd of a pair 14.6 +- 2.0 | 13.3 / 18.5 | a panel file |
| best possible | both versions' true means known | 0 runs | 0 | - | - | - |

"1.8, then 0.8": the variance of a pair with two different seeds over that with one seed, hunt half then confirm half. It scatters around 1: no seed effect is seen, but one of 25% is not excluded.

**How many runs, on which kind of set** (sd = spread of one pair's difference in the last score):

| sets | sd of a pair | run lottery alone | set x version | pairs for +5, 5% | pairs, 2.5% | cents a pair | cents, 5% |
|---|---|---|---|---|---|---|---|
| unwritten rules, 80 rows x 3 rounds | 15.4 | 11.8 | not seen (0 to 3) | 59 | 74 | 1.8 | 106 |
| `house`, 20 rows x 3 rounds | 14.6 | 9.1 | 5.6 (0 to 7) | 53 | 67 | 0.6 | 32 |
| public, Llama, up to 5 rounds | 9.6 | 6.3 | 3.6 (0 to 5) | 23 | 29 | 4.5 | 103 |

- For +3 multiply the pairs by 2.8 (about 145 at sd 14.5). The recommended design finds a true +3 in 43%.
- "Equally good and a quarter cheaper": the cents are easy (6 to 15 pairs show -25%). "Not 5 points worse" costs as much as finding +5, so that half sets the bill.
- Hidden rows: a pair carries 43 points of noise a row, so 150 rows leave 3.5 points and the lottery 14. Anything from 60 to 150 rows is within about 3% of the cheapest; 100 is fine.
- Rounds: a run cut after 1, 2, 3 rounds has 0.67, 0.83, 1.00 of the sharpness (80%: 0.48 to 0.91, 0.68 to 0.98) for 33%, 65%, 100% of the cents. Per cent of money that is nearly a wash (x1.35, x1.06, x1), and it flips between the halves (one round: x1.75, then x0.31). Keep three.
- New seeds are as good as new sets where set x version is small. With a spread of 5 there, false alarms rise from 5% to 9%.

## 3. What to build
**1. The last hidden score decides.** Rule: a run's grade is the hidden score of the prompt it ends on; two versions on one set are compared on that. The origin's grade cancels in the pair, so the comparison need not buy it (once a set, if the lift is to be shown). Replaces the area in `application/bench/line.py::read_curve` and the refusal of any `bench_trigger` but `every_adoption` in `application/inner/tasks.py`; `at_end` exists already. Risk: the area also rewards getting there sooner; wanting that for its own sake is a choice of goal, not a better instrument. Paid test: none needed.

**2. The standing version keeps a bank, and challengers are read against it, set by set.** Rule: 12 sets; the standing version holds 5 runs (seeds) on each. A challenger runs once on each set (12 runs), then again with the next seed. After each 12: `m` = its mean minus the standing mean (sets weighted alike), `se` = sqrt(105/60 + 105/n) points. **Quit when (5 - m)/se > 1.6; go when m/se > 2.05; stop at 72 runs.** Re-estimate the 105 (10.25 squared, one run's variance) from the bank itself. Replaces: pairing on the same seat alone, and the outer race between seats (`pobb`, `epsilon` 0.15 from 4 seats on), which decides on a noise it cannot see through.
What could go wrong: a crowned challenger was partly lucky, so after a crown the new standing version needs a fresh bank (58 cents again); a provider that changes its model silently makes the bank stale; the seed finding is loose (+- 0.26).
Paid test: `ds` to 5 seeds on the 12 `g_c` sets, 2 of them banked: 36 runs, about 35 cents. It gives the bank and one run's spread to 10%.

**3. Check the ruler before using it: does a win travel?** (section 5). Rule: a crown on own sets counts only once about 23 pairs on the public sets (103 cents) do not contradict it. A step in the procedure, no code. Paid test, smallest first: `K` on the 6 `house` sets x 2 seeds (the `ds` side is banked): 12 runs, about 4 cents, error about 4 points. `K` gave +10.9 and +20.8 on the rule sets and 0.0 on the public ones; this shows whether the cheapest shape sees what the dear one sees.

**The cheapest design that finds a true +5 in 4 of 5**: 1 + 2, on the `house` shape about 28 runs and 8 cents a challenger after 60 runs and 19 cents once; on the unwritten-rule sets 23 and 58 cents. **Today's reading needs about 126 runs and 130 cents**, 185 with the shipped models; `screen` buys a fifth of that. The `house` figure rests on paid test 3.

## 4. Tried and dropped
Tried: 24 readings besides the last score, 3 run lengths, 3 cuts for flat sets, 1 price cut, a grid of stopping rules. Sharpness = effect over spread, averaged over three contrasts (K on each rule family, ds-ship), the last score being 1.00; brackets are 80% ranges over sets.
- Round 1 alone, hidden: 0.67 (0.45 to 0.87); mean of round 1's proposals: 0.39 (0.15 to 0.59); share of them that beat the standing prompt: 0.32. On the second half the last two point the wrong way (-0.13, -0.15).
- Does round 1 foretell a run's end within a set? Correlation of the hidden score 0.82 on one rule family, 0.43 on the other; of the proposals' mean 0.70, 0.32, 0.33 on `house`, -0.13 on public. Not reliably.
- Every proposal's quality over all rounds: 0.76 (0.59 to 0.92). The best proposal of the last round, shrunk, with no hidden row at all: 0.89 (0.76 to 1.04), second half 1.01. Usable, but hidden rows are only a tenth of the bill.
- The standing prompt's answers on the next rounds' fresh rows (free, and the same rows for both versions): 0.79 (0.61 to 0.95).
- The last score mixed with any of these: 0.85 to 0.98. Corrected for the start's level: 0.95 (0.93 to 0.98). Log scale 0.79. "Won or not" 0.70.
- Stopped candidates do not touch the last score. Proposals are paired on the rows each was asked; on only the rows that all of a round's candidates saw, sharpness moves by up to 0.23 in round 1 and 0.07 in round 3: same verdict.
- Dropping sets that never separate: information a cent x1.6 to x2.4 on the first family, x0.4 to x6 on the second, too few sets left in the confirm half: **not confirmed**. `calc-cake-price`, `calc-vet-slot` and `rule-next-bike` moved for almost nobody and are the ones to look at.
- Only the cheaper half of the sets (0.40 against 0.72 cents a run): x1.24 (0.8 to 2.15), halves 1.77 and 1.14: right direction, not confirmed.
- Several challengers at once: with 3, dropping the worst at a quarter and at half the way saves 26% of the runs (205 against 276); with 7, 38% (342 against 552). Good, but the bank with looks gives more and is one rule.
- A change that acts only from round 2 on (the `R` versions) replays round 1 free, and its pairs spread by 2 to 7 points instead of 15. That works today by itself.

## 5. Wrong or worth a warning
- **A verdict depends on the kind of set.** K minus ds: +20.8 +- 6.2 and +10.9 +- 3.1 on the two rule families, **0.0 +- 2.8 on the public sets**. ds minus ship: **+5.4 +- 2.3** on rules, **-5.1 +- 3.3** on `house`, -1.9 +- 1.3 on public. Solver, sizes and sets differ together, so the table cannot say which of them turns it.
- **`docs/concepts/l4.md`, "Mean, not endpoint: the quieter instrument at identical spend", does not hold on this table**: slightly quieter (15.8 against 16.4 for K-ds), but the effect shrinks more (7.0 against 10.9), and it grades more prompts.
- **The same file, "CRN is the variance control, and the only one"**: sharing the seed shows no gain here (x1.03 +- 0.26); sharing the set is what a pair needs.
- **The outer race may cut from 3 or 4 seats on** (`screen/dataset.yaml`, `family.yaml`): 4 pairs carry an error of 7 points.
- **The study page's "0.3 to 0.45 cents a run"** holds for the `house` shape; the 80-row shape costs 0.8 to 1.1 when nothing is replayed.

What a replay leaves open: the versions here changed the critique, the proposer's prompt or the model. One that changes the race or the row budget may alter the lottery itself, and then the 105 must be measured anew.

Scripts: `MECH=<briefs/mech> python base.py`, then `metrics.py`, `contrasts.py`, `shape.py`, and in any order `readings.py`, `kinds.py`, `power.py`, `simulate.py` (after `shape.py`), `pairing.py`, `bank.py`, `censored.py`, `check.py`; numpy, pandas, scipy; no model is called.
