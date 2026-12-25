# mx0: where the points of a run are lost

## 1. In five sentences
1. The most is lost in the **writing** of prompts: from round 2 on the average public proposal is 2.5 to 4 points worse than the prompt it was meant to improve, and if a round's proposals were merely as good as their parent on average, a public run would end about 10 points higher and an own-set run about 5.
2. Second is the **choice**: a loop that always knew the truly best prompt would end 7 points higher on the public sets and 4 on the own ones; the race, the restarts and the start's re-reads cost or bring next to nothing.
3. One cheap mechanism wins part of the choice back: at the end, ask the three best prompts of the whole run 20 new rows each and ship the best, paid by dropping the re-read of the start's rows after every crown, which no decision uses. Worth +1.6 ± 0.3 points on the public sets and +1.5 ± 0.2 on the six own sets that ran with 20 rows a round, at about the same bill; with 80 rows a round almost nothing.
4. More candidates are the only cheap lever on the writing that these answers show: +2 points for twice the candidates where rounds have 20 rows, and at 80 rows a round it pays to halve the rows and double the candidates.
5. The order of the stages is sure (it holds under two noise models); the size of the candidate gain is not, because it comes from a simulation, and it needs the paid test below.

## 2. The ranked list: "if this stage were perfect, a run would end N points higher"
Simulated loop with later rounds built on the better prompt; ± is over whole sets only, not over the model. Own = 6 `d_` + 24 `g_` sets. Rows overlap, so they do not add up. The `g_` runs crowned by a stricter test than today's default, which alone cost them 1.4: under today's crown about 1.6 of their 3.0 is left.

| stage made perfect | public | own `d_` | own `g_` | own, all |
|---|---|---|---|---|
| start already 10 points better (two thirds of it arrives) | +6.8 ± 1.0 | +5.5 ± 0.4 | +6.2 ± 0.4 | +6.1 |
| **proposals on average no worse than their parent** | **+9.9 ± 1.9** | +2.7 ± 0.4 | **+6.0 ± 0.7** | **+5.4** |
| **choice: always the truly best prompt of the round** | **+7.2 ± 0.8** | **+7.0 ± 0.4** | +3.0 ± 0.2 | **+3.8** |
| last pick over every prompt of the run (part of the choice) | +4.8 ± 0.5 | +4.4 ± 0.2 | +2.4 ± 0.1 | +2.8 |
| - never crowns a truly worse one | +2.2 ± 0.4 | +1.2 ± 0.1 | 0.0 | +0.2 |
| - never leaves a better one uncrowned | +1.5 ± 0.2 | +1.0 ± 0.1 | +2.5 ± 0.1 | +2.2 |
| - of several better ones, crowns the best | +1.4 ± 0.1 | +3.5 ± 0.2 | +0.4 ± 0.1 | +1.0 |
| one round more (own: beyond what was ever run) | +0.9 ± 0.3 | +3.2 ± 0.5 | +5.2 ± 0.3 | +4.8 |
| race never stops the best | +0.2 ± 0.1 | +0.2 ± 0.0 | +0.1 ± 0.0 | +0.1 |
| restart (real runs, restarted ones only) | 0.0 ± 1.1 | none | none | none |

For scale: crowning at random ends 12 points lower (public), 8 (`d_`), 21 (`g_`).

**Counted on the real runs, nothing simulated** (posterior truth, points):
| | public | own `d_` | own `g_` |
|---|---|---|---|
| true level, start -> shipped | 45.8 -> 53.8 | 36.2 -> 67.3 | 43.0 -> 69.7 |
| best prompt any run ever made on the set, above the shipped | 12.1 ± 1.6 | 18.3 ± 2.9 | 16.5 ± 1.7 |
| perfect last pick over the prompts made | 5.8 ± 0.7 | 5.1 ± 0.9 | 2.4 ± 0.3 |
| the same over candidates asked every row (stopped ones left out) | 5.5 ± 0.7 | 4.7 ± 0.9 | 2.3 ± 0.3 |
| lost at the choices, summed over rounds: crowned a worse one / missed a better one / took a lesser one | 4.2 / 2.7 / 4.7 | 1.2 / 2.2 / 6.5 | 0.0 / 4.6 / 0.7 |
| of that, the best was stopped by the race | 1.0 ± 0.3 | 1.0 ± 0.4 | 0.2 ± 0.1 |

**How good the proposals truly are**, against the standing prompt:
| | round | level | mean | spread inside a round | chance one beats it | best of the round | what the crown brought |
|---|---|---|---|---|---|---|---|
| public | 1 | 46 | +0.6 ± 2.2 | 5.9 | 56% | +7.5 | +4.8 ± 2.7 |
| | 2 | 51 | -2.5 ± 1.1 | 6.5 | 42% | +5.0 | +2.3 ± 1.1 |
| | 3 | 54 | -3.8 ± 1.2 | 6.3 | 33% | +3.6 | +0.5 ± 1.0 |
| | 4 | 54 | -3.7 ± 1.4 | 6.4 | 37% | +3.9 | +1.1 ± 0.6 |
| | 5 | 55 | -4.3 ± 1.6 | 5.9 | 31% | +3.0 | 0.0 ± 0.9 |
| own | 1 | 42 | +7.9 ± 2.3 | 9.5 | 64% | +19.0 | +17.1 ± 2.5 |
| | 2 | 59 | +1.8 ± 1.3 | 6.0 | 59% | +9.3 | +7.1 ± 1.0 |
| | 3 | 66 | -1.0 ± 1.1 | 5.2 | 52% | +5.5 | +3.3 ± 0.6 |

By level reached, the mean public proposal falls from +7 (standing below 30%) to -1.4, -4.1 and -5.5 (above 70%). Public crowns in rounds 3 to 5 are truly better only 51 to 62% of the time. Own runs stop while they still climb.

## 3. The mechanisms
| mechanism | what it does | points at a run's end | cents a run | confirmed on the second half? | code |
|---|---|---|---|---|---|
| **A. last pick on new rows** | 3 best of the run x 20 new rows, ship the best; replaces the start's re-reads | public +1.6 ± 0.3, `d_` +1.5 ± 0.2, `g_` +1.1 ± 0.2 (simulated: only +0.2 over today's crown) | public about 0, `d_` 0, `g_` +0.05 | public yes: 1.4 then 1.9 ± 0.6; `d_` has one set there (1.4 then 1.7) | the run's close; `runner/measure.py::measure_overlap` goes; my guess about even in lines |
| A, with 40 rows each | the same | public +2.0 ± 0.4, `d_` +1.7 ± 0.2, `g_` +1.3 ± 0.2 | public +0.24, `d_` +0.04, `g_` +0.11 | public yes: 1.8 then 2.3 ± 0.7 | the same |
| **B. candidates before rows** | 80-row rounds: 6 candidates x 40 rows instead of 3 x 80 | `g_` +6.8 over today's crown (+4.1 under the plainer model) | answers -0.13, generator text about +0.05 to 0.3 | simulated only: 7.0 then 6.4 | settings only, 0 lines |
| B, at 20 rows | 10 candidates instead of 5, rows kept | public +2.0 ± 0.8, `d_` +2.4 ± 0.2 | public +0.73, `d_` +0.08, plus +0.06 to 0.5 generator text | public weak: 2.7 then 1.2 | settings only |

**A, the rule.** When the last round closes, estimate every fully asked prompt from all answers of the run at once (level + row difficulty, a child drawn towards its parent: `scripts/mx0/pool.py`, 10 lines); take the best 3; ask them the same 20 rows the run has not used; estimate again; ship the best. *Replaces* the `overlap` pass: its own docstring says "no election, crown or stop reads the reading", and `origin_panel_cells: 0` already switches it off. *Could go wrong*: the "better than the start?" reading loses its rows (the last pick can carry the start as a fourth prompt for 20 answers); a run stopped by its budget must keep 60 answers back. *Not covered*: only shipped prompts have hidden rows on the public and `d_` sets, so an uncrowned winner's worth is the model's word.
*Paid test*: both picks graded inside one run on the same 150 hidden rows; 24 own sets x 4 seeds at the shipped size (5 candidates x 20 rows), DeepSeek in both roles, about 45 cents, expected error about 0.5 to 0.7 points (my estimate).

**B, the rule.** Where a round would buy 80 rows a candidate, buy 40 and twice the candidates (other splits between 20 and 80 rows: only 3 x 80 -> 5 x 48 tried, +5.0); at 20 rows leave the split as it is (halving to 10 rows gains nothing: public 0.0 ± 0.7, `d_` -0.3). Where answers are cheap, 10 candidates. *Replaces* nothing. *Could go wrong*: one reply asked for 6 or 10 prompts may repeat itself; up to 5 it does not (the fifth is as good as the first: +0.4 ± 0.3 public, -0.1 ± 0.2 own), above 5 nobody has looked.
*Paid test*: `g_` sets, 3 x 80 against 6 x 40, 24 sets x 3 seeds each, 144 runs, about 50 cents; runs of one set differ by 14 points, so the error is about 2.3 against an expected 4 to 7.

**What a replay leaves open.** Both judge decisions on proposals drawn from the fitted model or already made; whether the proposer writes differently after another crown, or in a longer reply, only the paid tests say.

## 4. Tried and dropped
- Free last pick from the run's own answers, no new rows (15 variants): public +0.9 ± 0.6, own +0.8 ± 0.3 (mostly the stricter `g_` crown put right); hunt half alone not clear of zero on public. It is step one of A.
- The same estimate as the crown of every round: public +0.6 ± 0.2, `d_` -0.1 ± 0.1. Adds to nothing.
- Twice the rows at the choice: +1.8 public, +1.9 `d_`, +1.3 `g_`, for 250 to 615 answers: on public and `d_` A buys most of that for none. This agrees with the +0.8 a round measured before.
- No race at all: 0.0 points, +55 to +210 answers. Leave the race alone.
- Spreading the same bill otherwise (more candidates in round 1 only, one round fewer): public +0.6 ± 0.2 for 46 answers, else -0.3 to +0.3; one round fewer alone costs own sets 4 to 7 points, public 1.0 ± 0.5.
- Telling good proposals apart unasked: size of the change, length of the prompt, place in the reply: nothing on public. On own sets edits of `instruction` beat the average of their round by 0.8 ± 0.2 and `thinking_style` falls 1.1 ± 0.3 short; public shows none of it (0.0, -0.3), so not a rule.
- The stricter crown of the `g_` runs (about z >= 1.9): costs 1.4 ± 0.1 against today's "any lift"; today's setting is already the better one.
- Restarts: shipped minus standing before the restart +0.4 ± 1.3 (25 of 33 `p_ship` runs), +0.7 ± 1.6 (`p_old`). No gain, no loss that these runs can show.

## 5. Wrong in the table or the page
- **`cells.py`: the last prompt of `held_out` is not the shipped one in 67 of 168 `g_` runs.** They grade all crowned prompts at the end, often latest first. The printed "held-out gain at the end" is too low: the `g_` sets end at 69.5, not 62.6. The last *crowned* prompt equals the filed `end_gain` in 168 of 168.
- **A prompt id is not the same measurement under the previous release**: the same start scores 0% in `p_old` and 48% today on banking77, 9% and 51% on medmcqa, 36% and 56% on sharc. `p_old` must not be pooled by id, and part of 33.2 against 45.3 is a start whose answers were not read.
- **The solver is not Llama 3.1 8B on all 11 public sets**: legalbench-fods ran on MiMo v2.6 flash, justlogic on gpt-oss-20b.

## 6. How it was measured, and how far to trust it
- Reproduced first: `p_ship` 45.3 / 54.3, `p_old` 33.2 / 43.0, `p_ds` 45.0 / 52.4.
- `scripts/mx0/model.py`: row difficulty, prompts tied to their parent, a shared effect a round, a heavy tail; 400 draws. "Best of n" is taken inside each draw, so luck does not count as quality. Stopped candidates enter with the rows they have; the race read only those rows, so nothing needs correcting.
- Check: fitted **without** the hidden rows it puts shipped prompts at 52.1 (public) and 74.3 (own); hidden rows say 51.1 and 73.4. Raw search scores say 56.3 and 75.8. (Previous release included here.)
- The simulated loop ends 1.2 (public), 2.5 (`d_`), 2.7 (`g_`) points above the real one. Without the heavy tail it overshoots public by 7, so that model is worse, but the order of the two big stages and the race stays (choice 7.9 / 6.4 / 3.0, proposals 9.2 / 3.1 / 5.5).
- The noise model saw all sets, so the second half tests a mechanism's choice of variant, not the model itself. For the same reason the errors of the simulated numbers, over sets only, are too small.
- No model was called, no repository code changed; the gate was not run, there is no code to gate. Run order: `model.py` (`main`, `main2` with `--seed 2`, `nobench` with `--drop-bench`, `gauss` with `--gauss`), then the others; outputs in `scripts/mx0/results/`; each takes the folder `briefs/mech` first.
