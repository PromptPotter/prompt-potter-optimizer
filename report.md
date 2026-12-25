# mx4: where a run's money goes best

## 1. In five sentences
The released shape (5 candidates, 20 rows, about 4 rounds) already sits on a flat top: with up to 5 candidates, no other split of the same money is clearly better, and the best ones are within about one point. Halving the bill costs about 3 points of the 13 the model expects (about 2 if it is corrected to the 8 the hidden rows show).
One thing can go for nothing: after each crown the run asks the new prompt the start's rows again, which is 7 to 11% of the bill on the public sets, and by the code's own words no decision reads the answers.
The own-set experiments (3 candidates, 80 rows) are the badly split ones: choosing on 20 rows instead of 60 loses only about 0.6 points a round, so 5 candidates on 20 to 30 rows should end at least as high for 30 to 45% less money (DeepSeek as optimizer).
The saving is certain and the loss from fewer rows is measured on both halves of the sets; that 5 candidates make up for it on those sets is the model's claim, not the record's.

## 2. The mechanisms
Lead = points at the run's end over the shape in use. "Corrected" = the model shifted until today's shape ends where the hidden rows say. Error = spread over 8 redraws of the datasets, simulation noise included.

| mechanism | what it does | points at the end | cents a run | error | second half? | where, how many lines |
|---|---|---|---|---|---|---|
| **A. No second look at the start's rows** | a crowned prompt is not asked the start's rows again | 0 (no decision reads them) | public: -0.18 of 2.45 (ship), -0.22 of about 2.1 (ds); small own sets: -0.03 of 0.72 and of 0.30 | none: read off the bill | not needed | setting exists, `origin_panel_cells: 0`: 1 line; deleting the pass and most of `origin_panel.py` (135 lines) saves more |
| **B. Own-set experiments: 5 candidates x 30 rows, not 3 x 80** (3 rounds both) | rows into candidates | +2.6 (corrected +2.4) | ds 0.93 to 0.66; ship 1.42 to 1.17 | 0.5 | yes: +2.3 / +1.2 | two settings, 0 lines of code |
| B, cheaper: 5 x 20, 3 rounds | same | +0.9 (corrected +0.6) | ds 0.93 to 0.53; ship 1.42 to 1.03 | 0.5 | yes: +1.0 / +0.5 | same |
| *Today, public sets* | 5 x 20, 4 rounds | 12.8 (corrected 7.9) | 2.55 ship, 2.00 ds (model) | | | |
| *No information* | a random candidate is crowned each round | 2.3 | | | | |
| *Best possible choice* | the truly best candidate, if better | 20.1 | | | | |

The same two ends on the own sets: 7.4 and 32.9 around today's 31.3 (3 x 80), so better choosing has only 1.6 points left there; on the small own sets 25.4 and 36.9 around 31.5.

### Answers to the question (at most 5 candidates and the rounds the record has, unless said)
- **Cheapest shape that ends as high as today's.** Public: none that matters (5 x 30 for 3 rounds: 2.35 against 2.55 cents ship, 1.98 against 2.00 ds, -0.3 points, corrected +0.4). Small own sets: 5 x 45 for 2 rounds with the dear optimizer (0.59 against 0.73, -0.4), 5 x 12 for 3 rounds with the cheap one (0.26 against 0.31, -0.4; second half -2.3, so **not confirmed**).
- **Best shape at today's bill.** Public ship: 5 x 45, +0.1 (corrected +1.1); ds: 5 x 20 itself or 5 x 30. Hunting on the first half picks 5 x 20.
- **How flat.** Public ship, at most 5 candidates: 7 of 29 shapes are within one point of the best. The simplest shape wins: leave it.
- **One large round or several.** Several. One round of 5 x 110 costs 1.70 cents and ends 3.5 points lower (corrected -0.9; the second half says +3.2, so not settled).
- **First round large.** With 5 candidates (5 x 40 first) nothing on the public sets, +0.6 on the small own sets with the ship optimizer. With 20 first candidates +2.1 there, but -1.1 on the second half.
- **First look on few rows, second on many.** 5 x 10, then the best 2 to 40: -0.4 to +1.0 against today. The race does this job already.
- **Half and twice the bill, public.** Half: -3.2 (corrected -1.2 to -1.8). Twice: about +3 to +4, which needs more rounds than the record has.

## 3. What to build

**A. `origin_panel_cells` defaults to 0.** Rule: after a crown, ask nothing. Evidence: 56 (ship) and 63 (ds) of a public run's roughly 480 and 540 answers are this pass. `runner/measure.py::measure_overlap` says "No election, crown or stop reads the reading", and the paid self-optimization runs already turn it off for that reason.
- Smallest place: the default in `domain/campaign_config.py`. Root form: delete `measure_overlap`, most of `domain/origin_panel.py` and its views. It replaces nothing and removes a second way to state "how far over the start"; the paired-lift ladder and the final check on hidden rows say it already.
- What could go wrong: people lose one line of the dashboard (every winner on the same rows), which the docs call optimistic anyway. A later round could reuse a few of those answers; I did not price that.
- Under the 2.5-cent cap the freed money buys about 0.3 of a round: +0.2 to +0.4 points by the model.
- Paid test: none needed.

**B. The own-set experiments ask 20 to 30 rows, with 5 candidates.** Smallest place: `sp_budget_round: 80` in `research/datasets/promptpotter-self/screen/dataset.yaml`, and the number of candidates beside it. It replaces a special size by about the released one.
- From the record alone (24 sets, same rounds, judged on rows not used to choose): 20 rows against 60 loses 0.56 ± 0.08 points with 1 candidate, 0.62 ± 0.09 with 2, 0.43 ± 0.18 with 3; both halves lose. 30 rows lose 0.36 ± 0.07, 10 rows lose 1.31 ± 0.13.
- From the model only: that 5 candidates on these sets are as good as the 3 recorded. **Fewer rows without more candidates is a loss**: 3 x 20 for 3 rounds ends 3.0 lower, 3 x 30 1.7 lower.
- What could go wrong: the critique sees a quarter to a third of the failing rows, which no replay can price. Comparing two optimizers does not get noisier: runs of one set differ by 14.5 points at 3 x 80 and at 5 x 30, 15.2 at 5 x 20.
- Paid test: 24 sets x 2 seeds x both shapes, DeepSeek in both roles: 96 runs, about 75 cents and about 25 more for the hidden rows. Its error is about 3 points, so it can rule out a loss of 6, not show a gain of 2.6; four seeds (about 2 dollars) bring the error to 2.

No third one: nothing else beat today's shape on both halves and in every version of the model.

## 4. Tried and dropped (52 shapes, each read at 1 to 8 rounds)
- **8 or 12 candidates.** The model's favourite: 12 x 30 at the public bill +1.3 (corrected +2.3, halves +0.6 / +4.5). But the record stops at 5 candidates; with stopped candidates left out it turns to -1.5; and one reply holding 12 different ideas is an assumption. In its favour: later slots of a reply are as good as earlier ones on the public sets (-1.4, -1.9, -1.6, -1.6, -1.8), less so on the own sets (2.3, 0.6, 0.1). A test of 8 x 30 against 5 x 20 is the one worth paying for after B.
- 3 candidates on the public sets: -0.9 to -1.9 at equal money.
- 12 rows on the public sets: -1.2 to -1.4 with 5 candidates.
- One or two candidates over 6 to 8 rounds on the small own sets: +1, but -0.9 to -9.4 on the second half.
- Two-step look (sequential halving, [Karnin et al. 2013](https://proceedings.mlr.press/v28/karnin13.html)) on the own sets, 3 x 40 then the best 2 to 80: -1.0.
- No race at all: within 0.7 points at the same shape; the race saves rows and costs next to nothing.

## 5. The model, and what it rests on
A candidate's true lift = a level of its dataset - b x (points already gained) + a part its round shares + its own part; the rows add noise. Fitted by likelihood on whole datasets.

| | public (11 sets) | small own (6) | own rules (24) |
|---|---|---|---|
| next candidates fall, per 10 points gained | 3.9 | 3.6 | 1.2 |
| candidates of a round differ (sd), first / later | 8.0 / 5.7 | 10.0 / 1.0 | 16.1 / 7.0 |
| rounds differ as a whole (sd), first / later | 1.3 / 1.3 | 6.5 / 5.6 | 14.6 / 6.8 |
| end gain, model / hidden rows | 12.8 / 8.0 ± 4.3 | 31.5 / 30.2 ± 3.5 | 31.3 / 27.3 ± 3.5 |

- **What the table shows.** The reference numbers reproduce (45.3 to 54.3, 33.2 to 43.0, 45.0 to 52.4), and so does the bill. What sinks a later round is mostly the gain already made, not its number. On public sets the candidates of a round are nearly independent; on the own rules about half the spread is the round's. A crowned prompt's measured lift is mostly luck on public sets: 14.2 as read, 4.4 after correction, 2.9 ± 2.8 on the next rounds' fresh rows.
- **What the model claims.** Anything past 5 candidates, 5 rounds (3 on own sets), or 5 candidates on the own rules. Own rules by round, model 19.5, 25.9, 31.3 against hidden 16.5, 23.7, 27.3: it runs high, hence the corrected column. For the same reason I do not recommend "5 x 20 and more rounds", which it puts at +7.6 for the same money.
- **The bill.** One answer costs 0.34 to 0.37 cents per hundred on public sets. A round's optimizer calls cost as much as 60 answers (ship) or 10 (ds); on the small own sets 350 or 60. One more candidate in the reply costs 3 answers or less on public sets, about 20 at most on the own ones.
- **Stopped candidates** stay in, with the rows they have: stopping depended only on answers the fit also sees. On complete candidates alone today's end is 13.0 (public), 34.4 (small own), 31.2 (own rules); 5 x 30 at today's bill then reads -0.6 on public sets, and on the own rules still +2.0 (ship) and +4.1 (ds).
- **Weak spots.** The halves are 6/5, 5/1 and 13/11 sets: the small own sets have no real second half. The older release (`p_old`) is not in the fit of the shapes: the model reads 2 points there against 9.8 hidden. A replay cannot say how the critique changes with fewer rows. The race is imitated, tuned to stop about as many candidates as the recorded one (36, 30 and 44% against 34, 30 and 42%).

## 6. Wrong in the table or the docs
- **`cells.py::held_out`: on the own-rule sets (`g_*`) its last entry is often not the prompt the run ends on.** `python cells.py` therefore prints too small a gain (`g_la` +30.4, truly +41.3; `g_cd` +16.9, truly +30.8). The last *crowned* prompt, taken from `rounds`, matches `labels.csv.gz` on all 12 of those experiments; this report uses it.
- **The public runs do not all solve with Llama 3.1 8B:** `justlogic/d234-held` ran on gpt-oss-20b and `legalbench-fods` on MiMo v2.6 flash.

Scripts: `scripts/` (Python and numpy; `MECH` = the unpacked `briefs/mech`, `OUT` = where `search.py` writes). Order: `fit`, `check`, `ladder`, `bill`, `replay`, `paired`, then `search` per group and world, then `analyse`, `equal`, `one`, `inrange`, `spread`.
