# mx2: which rows a round asks

1. There is almost nothing to win by choosing the rows of a round: the best rule we found does with 19 rows what 20 blind rows do.
2. The reason: on about 6 rows in 10 all prompts of a round answer alike, but which rows those are is only half visible beforehand, and rows the standing prompt gets wrong split two candidates hardly more often than rows it gets right.
3. Asking only, or mostly, hard rows does harm: the run then crowns prompts that fix hard rows and break easy ones, about 1 point a round worse on hidden rows.
4. Rows never asked before, drawn blind, as today, are right: in a simulation the same rows every round lose about 3.5 points over five rounds.
5. On the way we found money that buys no decision: re-asking each crowned prompt the start's rows costs 7 to 10% of a run on the public sets, and the code itself says nothing reads it; switching it off is sure to save that, and costs no points.

Method in short. (a) Noise: from 914 rounds (211 complete), the variance of the difference of two candidates on each kind of row; "R" = how many blind rows one chosen row is worth. (b) Choice: the hidden rows were answered in full by every prompt the runs crowned, so no race cut anything there: 36 sets, up to 4 candidates and a standing prompt, 20 rows chosen out of half the hidden rows, judged on the other half. (c) Several rounds: the same matrices, and a simulation where they cannot tell. Errors are over datasets (in the simulation: over runs). About 20 variants were tried on half 0 and run once on half 1.

**What there is to win** (points of the chosen candidate over the average one, 20 rows, both halves): no information 0; today 8.8; 40 blind rows 9.5; all 50 to 75 rows 9.8; choosing by the judge's own rows 11.3 (flattered, so the real ceiling is lower). These prompts differ more (11 to 15 points) than those of one round (public 7, own sets 10), so read the differences, not the levels.

## The table
Points marked "a pick" are one round's choice against 20 blind rows, half 0 / half 1; they are not run-end points. Cents: a `p_ship` run, 2.45 in all.

| mechanism | in one line | points | cents a run | error | second half? | where, lines |
|---|---|---|---|---|---|---|
| **Overlap pass off** | crowned prompts are no longer asked the start's rows again | 0 (no decision reads it) | **-0.18** (`ds` -0.22; own small sets -0.03) | ±0.6% of the bill | yes: a sum off the bill, not a replay | `campaign_config.py::origin_panel_cells`, 1 line; deleting the pass saves about 130 in `runner/measure.py` alone |
| Rows by bank and standing prompt | strata by how often earlier prompts were right and whether the standing one is, best split, weighted back | +0.29 / +0.79 a pick | about -0.06 at equal quality (R 1.07 / 1.06) | pick ±0.11 / ±0.69; R ±0.02 | R yes, pick no | draw, race and election would all need weights |
| Skip rows all or none got right | needs earlier campaigns on the same set | +0.19 / +0.90 a pick | none proven | ±0.11 / ±0.50 | no | the draw |
| Standing prompt's misses, half of the rows, weighted back | it is asked a larger pool first | +0.08 / +0.04 a pick (R 1.02) | dearer: it needs 30 to 55 more answers a round | ±0.05 / ±0.06 | yes: nothing | the draw, the election |
| Only the standing prompt's misses | | -0.65 / -0.48 a pick; what stands after the round -1.02 / -1.28 | same | ±0.23 / ±0.31; ±0.22 / ±0.46 | yes: harm | - |
| Same rows every round | the standing prompt's answers are already paid | about -3.5 at the end (simulated) | -0.23 | ±0.25 | simulated only | `members.py::unseen_prefix` |

## The one mechanism to build: no overlap pass
- **Rule.** `origin_panel_cells` defaults to 0. Better: delete the pass, its reading and its display.
- **What it is.** After an election, each crowned prompt is asked the start's rows it never saw (56 answers a `p_ship` run, 64 `p_ds`), to show a rate against the start. `measure_overlap`'s own text: "No election, crown or stop reads the reading". The self-optimization sets already run with 0 ("that pass buys cells no decision reads").
- **Share of the bill** (mean over sets): `p_ship` 7.1% ±0.6, `p_ds` 10.3% ±0.7, `p_K` 10.2% ±0.5; `d_*` 2.3 to 10.4%. The `g_*` runs never bought it.
- **What it replaces.** Nothing needs to come in its place: the final check on hidden rows is the unbiased number, and each round already pairs the crown with its predecessor.
- **What could go wrong.** A person watching loses the "against the start" line during the run. The bought answers stay in the archive, where a later campaign on the same set could use them to judge how hard rows are; I did not measure that use. I read the code and its text, I did not run it with 0.
- **Test.** No paid one is needed: `scripts/offline_run.py --digests` with the setting at 0 must leave every decision and every optimizer request as it was. 0 cents.

Everything else on the question: **leave as it is.** `AdaptiveQueue.draw` stays blind and fresh.

## The questions of the stub, answered
- **Where gains and losses happen.** Public: a candidate wins on 28% of the rows the standing prompt fails and loses on 21% of those it gets right; own rule sets 38% and 13%. But two candidates differ from each other on 26% against 23% (public) and 20% against 11% (own): that is what a choice lives on, and it is too even for a split to pay. Best split by group: R 1.01 public, 1.03 own; even with each set's own best split, fitted on the same data, only 1.02 and 1.11.
- **Rows earlier prompts disagreed on.** Best split R 1.04 ±0.01; crossed with the standing prompt 1.06 ±0.01 (complete rounds alone 1.06 ±0.01). So 20 rows become 19, 80 become 75. It works only on a set where other campaigns already answered; a first run has nothing to read.
- **Rows that separate good from bad prompts** (a two-parameter item model's idea, Birnbaum 1968): +0.14 ±0.24 / +0.99 ±0.66 a pick, not confirmed. Weighing blind rows by it: +0.00 ±0.13 / +0.30 ±0.11, not confirmed.
- **The same panel or fresh rows.** Seen rows do not flatter as such: 166 runs gained 0.6 ±1.4 points more on the start's rows than on hidden ones. Yet the same panel every round is bad: a prompt crowned by luck on those rows keeps its lucky score, and no child beats it. The replay on real prompts, 2 to 3 rounds, shows only -0.16 ±0.06 / -0.26 ±0.10, because its prompts are not children of the crowned one; the simulation has children and five rounds.
- **Does it bend toward hard rows?** Yes, when not weighted back. With 80% misses the pick gains +0.55 ±0.31 / +0.60 ±0.38 on hard hidden rows, loses -0.26 ±0.17 / -0.21 ±0.17 on easy ones, and what stands after the round is -0.35 ±0.14 / -0.74 ±0.32. Weighted back it does not bend, and does not help.

## Tried and dropped
- Misses at 65% or 80%, weighted back: -0.05 / -0.05 and -0.17 / -0.25 a pick (errors 0.06 to 0.12).
- Misses at their natural share, exact: +0.07 ±0.06 / +0.14 ±0.05 a pick; helps "crown or keep" (+0.23 ±0.06 / +0.24 ±0.08), as much as about 20% more rows, but the pool of extra standing answers costs more than those rows.
- In waves (standing prompt and two candidates first, the others where these differ): R 1.10 ±0.04 / 1.11 ±0.04, for the later candidates only, and the round then runs in two steps instead of one.
- The start's rows in two halves, turn about: -0.35 ±0.22 (simulated), and with about 2.8 crowns a run it saves only about 23 answers.
- Same rows, saved answers spent on 20% more of them: about -2.0 ±0.25 (simulated, 5 candidates).
- Fewer blind rows, for scale: 14 instead of 20 costs -0.43 ±0.09 / -0.46 ±0.07 a pick, 10 costs -0.81 ±0.10 / -1.12 ±0.17; 40 give +0.67 ±0.12 / +0.74 ±0.12.

## What this leaves open
- Hard rows also feed the critique. Whether more misses in front of it make better candidates, no replay can say. Test: critique reads 20 misses instead of what it reads now, 12 own sets x 2 seeds x 2 arms = 48 runs, about 14 to 22 cents; it can only show an effect of several points.
- Finished candidates only in (a): a cut one leaves its pair out. (b) has no cuts. Bank rules in (b) could be read on only 9 and 7 sets (2 public each half, no own small set), so they rest on the own rule sets; (a) covers all.
- The simulation is set to the public rounds (half right, spread 7.4 points); with a spread of 5 the same-rows loss is about 1.2, not 3.5.

## Wrong in the table or the brief
- **Finished candidates cannot tell who is better.** Between two halves of the same round's rows their scores do not agree at all: covariance -12 ±4 (public, x 0.0001; complete rounds -16 ±5), against +55 ±32 in the first block, before any cut. A candidate survives on its sum, so luck on one half goes with bad luck on the other. **Any study that picks on some rows of the complete rounds and judges on the others is biased against choosing.** The hidden rows are free of it.
- **`p_old` names each seed as its own dataset** (`…-s1`, `-s2`, `-s3`: 33 names for 11 sets). Split by name, one set lands in both halves, and errors look too small. I cut the suffix.
- **Not all public sets are solved by Llama 3.1 8B**: `justlogic/d234-held` runs on gpt-oss-20b, `legalbench-fods` on MiMo V2.6 flash.
- Reproduced first: `p_ship` 45.3 and 54.3, `p_old` 33.2 and 43.0, `p_ds` 45.0 and 52.4.

Scripts: `scripts/mx2/` (`lib.py`; `a_anatomy.py` noise, `b_replay.py` choice, `c_overlap_cost.py`, `d_panel.py` seen rows, `e_reuse.py` rounds in a row, `f_sim.py` simulation, `g_censor.py`).
