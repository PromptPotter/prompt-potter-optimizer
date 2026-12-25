# Mechanisms that buy much for little: a study on banked answers, no paid call

The operator's words: "maybe we can find a mechanistic way … that would give us a lot more performance with adding only minimal complexity, like statistics … The model has absolutely critical effects. Then early abortion, and also hard samples … maybe there are other things which are super critical as well, that are testable." And for everything that follows: **cost first**, then points, then speed.

You take one question (your stub), answer it on answers that are already paid for, and come back with at most three mechanisms worth building, each with its measured worth, or with the plain news that there is nothing there. **No code of the repository is changed, no model is called.** Model: Opus. This page wins over `common.md`; of that page only § ENV FIRST, § ECONOMY and § FOREGROUND bind you.

## The loop you study (`git show origin/release/next:…`)
Potter, the default optimizer: each round a critique reads failing rows, a proposer writes candidate prompts, every candidate and the standing ("adopted") prompt are asked the same rows, a race stops candidates that look lost, the best is crowned and stands for the next round. Code: `promptpotter/application/optimizers/potter/` (`members.py`, `election.py`), `promptpotter/application/scoring/{turns,walk,paired}.py`, `promptpotter/application/intelligence/`, settings in `promptpotter/assets/optimizers/potter/pipeline.yaml`. What is written about it: `docs/methods/candidate-elimination.md`, `docs/methods/verdict-resolution.md`. Read those two first: some of what you will think of is there already, on or off.

## The table (`git show origin/brief/wave-5:briefs/mech/…`)
`cells.py` (the reader; `python cells.py` prints one line an experiment) and `data/<experiment>.{runs,cells,arms,rounds,calls}.csv.gz`, `data/labels.csv.gz`: 327,000 graded answers, each with its row, candidate, round, place in the log, tokens and price. No dataset text. Fetch them with a short script (`git archive origin/brief/wave-5 briefs/mech | tar x`).
- `p_ship`, `p_ds`, `p_K`: 11 ordinary public datasets x 3 seeds, solver Llama 3.1 8B; up to 5 rounds, 5 candidates, 20 rows a round, 40 rows for the start, 100 (hidden from the search) for the final check. `ship` = potter as released (optimizer model MiniMax M3.1 flash), `ds` = the same with DeepSeek V4.1 flash as optimizer, `K` = `ds` with a rewritten critique. `p_old` = the previous release on the same sets.
- `d_*`: 6 own small sets x 2 seeds, four optimizer models, solver DeepSeek, shipped sizes.
- `g_l*` (8 variants of potter, 12 sets), `g_c*` (`ds` and `K`, 12 other sets x 2 seeds), `g_s*` (`ship`): own sets with an unwritten rule, solver DeepSeek; 3 rounds, 3 candidates, 80 rows a round, 150 hidden rows graded at every adoption.
- **A candidate the race stopped has fewer rows**: about 65% of the public candidates and 57% of the others were asked every row. A cell's `cached` = 1 was answered from the bank and cost nothing in that run. A run that restarted itself from an earlier round has two cycles (`runs.forked`). Role `overlap` = the crowned prompt asked the start's rows again, `bench` = the hidden rows.
- Reproduce first, before anything else: mean over sets of the first and last hidden-row score, `p_ship` 45.3 and 54.3, `p_old` 33.2 and 43.0, `p_ds` 45.0 and 52.4.

## What is measured already
- Whole bill of a run without the final check: ship 2.45 cents (469 answers 1.56, optimizer calls 0.89), ds 2.09 (1.93 + 0.16), previous release 2.11. On the own sets a run costs 0.3 to 1.6 cents.
- Candidates of one round truly differ by 6 to 8 points; a comparison on 20 rows has a noise of about 11 points a pair. Twice the rows at the choice gave about +0.8 points a round, a stricter test for the crown gave nothing.
- The race throws out the round's best in 2.3% of the draws now (4.6% before), on 57 recorded draws.
- Plain examples in the prompt gave +1.1 to +2.4 points (error 3): off.

## Rules of a replay
1. A mechanism may use only what is known at the moment it decides: earlier rounds, the rows asked so far, prices, tokens. It is judged on answers it did not see: the round's other rows, or the hidden rows.
2. **The dataset is the unit.** Every number carries an error over datasets (bootstrap whole datasets, not rows). Public and own sets are read apart, then together.
3. Hunt on one half of the datasets, confirm once on the other: split by `int(hashlib.sha1(name.encode()).hexdigest(), 16) % 2` of the dataset's name. Say how many variants you tried on the first half. A finding that stands on one half only is "not confirmed".
4. Stopped candidates are censored, not missing at random: say how you treat them, and repeat the main number on the complete ones alone.
5. A replay judges one decision; it cannot say what later rounds would have proposed. Say what that leaves open, and name the smallest paid test that would settle it (runs, sets, cents: a run on the own sets with DeepSeek in both roles costs about 0.3 to 0.45 cents).
6. Always beside your mechanism: what the loop does today, and the two ends (no information at all, and the best possible choice), so one sees how much there is to win.
7. The list in your stub is a start, not a fence. An idea that is better than the question is welcome; so is a published method (say which, with its link).

## The report: `report.md` on `out/<id>-report`, under 110 lines
1. Five sentences a person who does not know the code understands: what there is to win here, what wins it, what it costs, how sure.
2. One table: mechanism | what it does in one line | points at a run's end | cents a run | error | confirmed on the second half? | where in the code, and how many lines it would take or save.
3. For each mechanism you recommend (three at most): the exact rule, the smallest place it lives in, what of today's code it REPLACES (a mechanism that comes beside an old one is half as welcome), what could go wrong, the paid test.
4. What you tried and dropped, one line each with its number.
5. Something in the table or the docs that is wrong: say so in bold.
Your scripts beside it (`scripts/`). Push `wip/<id>` after each part, at the end `out/<id>-report`; no other branch, no pull request. The repository is public: nothing about any installation or person. Trailer on each commit: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
