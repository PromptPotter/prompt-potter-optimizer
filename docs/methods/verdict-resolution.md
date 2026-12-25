# Verdict resolution — the statistical model and the two sample-selection mechanisms

The model every score here is expressed in, and the mechanisms that decide **which** samples get
measured and **in what order**. They answer different questions, and the one the election reads is
blind to every outcome:

| | Question | Function | When |
|---|---|---|---|
| **Round draw** | Which samples does the round score? | `AdaptiveQueue.draw`: a seeded uniform draw, stratum-covered | **Between** rounds — ranks on no outcome and no ability; the line's unseen rows first (§ The between-round draw) |
| **Acquisition score** | Which sample is hardest to call? | `pick_value = decision_information_gain + delta_learning_gain` | the persisted hard-samples ranking alone |
| **Round order** | In what order do we score the round's samples? | `row_policy.py::send_rows` | **Within** a round — over the draw alone, never a row past it |

**Under `pobb.row_choice: random` there is no online per-sample re-fit** — every walk reads the draw
in its own order (§ The round order); potter's default, `informative`, reorders it by information,
and capo-pobb pins `random`, since capo's selector reads the draw in block order.
Which *candidate* wins is [`candidate-elimination.md`](candidate-elimination.md)'s.

**Holm corrects across PAIRS and cannot correct across METRICS.** Any surface reporting a pairwise
comparison must say so: trying several metrics and keeping the tightest is a comparison no column
prices. `p` is null where nothing was tested (below two shared cells) — not a test that returned 1.00.
**The floor gates the claim**: `p_value` is `max(p, p_floor)`, `p` the exact two-sided sign test
(McNemar) on a measurand declared binary (a part, by its evaluator: `scoring.py::PartFacts.binary`)
and Student-t on a graded one, and `side` is `spans` wherever
`p_value` reaches `alpha` (`paired_reading.py::interval_side`). `min_detectable_effect` (the
head-to-head's at Holm's first step) and `panel_precision` serve reads only. A level's band is
`shared/statistics.py::bounded_mean_interval`: Clopper-Pearson on a binary column, else a t on the
largest variance the support allows (20/20 reads [0.832, 1] binary, [0.820, 1] graded; both cover
p = 0.95 at n = 20 98.4% of the time, the Wald-t it replaced 64.1%).

**Scope:** fixed pipeline, labelled dataset, scalar fitness. θ is one latent ability per candidate,
so multi-objective fitness, open-ended synthesis and unlabelled tasks are not supported.

---

## The model — Rasch θ/δ

```
P(hit_{c,s} = 1) = σ(θ_c − δ_s)
```

Candidate ability × sample difficulty, fit jointly by MAP (alternating Newton, Laplace SEs,
`mean(θ) == 0`; `intelligence/rasch.py::fit_rasch`), re-fit as each round folds its cells AFTER its
election (`difficulty.py::DifficultyView.fold`), so a round's race and election read the scale it
opened on. Every reading holds δ fixed and solves θ alone, one arm at a time (`::fit_theta`), or the
scale moves under the round it judges. Each δ enters at its SE, its slope scaled by
`1/√(1+π·a²·se_δ²/8)` (`DeltaRuler.entries`).

`δ_s` selects samples and ranks hardness; `θ_c` is the race's instrument (PoBB's cut) and the level
L4 reads (`LevelSeries`). **No θ rides the round's statement**: the round is won on paired verdicts
over the adopted on shared cells, which differencing on one cell set makes subset-safe.

**Responses are graded, not Bernoulli.** `Observation.response` is the cell's composite part
read on its derived range, so it lies in [0,1] (`intelligence/rasch.py::responses_of`), never the per-sample fitness; the
cross-entropy MAP is valid for any `y ∈ [0,1]`, so a graded backend (reciprocal rank, the L4 outer
proxy) keeps its gradient, and a binary dataset whose formula carries a cost term is graded too and
fits a φ.

**θ's SE is corrected for graded variance.** The logistic information `Σ a²·p(1−p)` assumes coin-flip
variance and OVERSTATES a graded response's uncertainty — measured against θ̂'s true spread at n=28:
×1.02 binary, ×1.51 reciprocal-rank-of-20, ×4.66 on the L4 outer composite (which left the outer
election unable to crown). Both fits, `fit_theta` and the race's joint `fit_rasch`, scale an arm's SE by `√φ`, the Pearson
dispersion off that arm's own residuals (Wedderburn 1974) — **an estimate, not a knob**, shrunk toward 1.0 by an
inverse-gamma prior so `φ→0` cannot report infinite confidence; the joint fit's δ took part of the same residuals, so
each cell counts for the freedom its δ left it. **A sheet whose evaluator declares its composite part two-valued takes `φ = 1`** (`scoring.py::PartFacts.binary`, never read off the values: a 0.999 for a 1.0 is still Bernoulli): its residuals against a δ fit on the same rows read as
underdispersion (measured `φ = 0.10`, θ_se 0.28 where the information gives 0.89).

**1PL by default; a dataset graduates to 2PL where it wins held-out CV** (`rasch.py::graduate_ruler_model`).
2PL is the field default, so 1PL is what needs defending —
[`../research/external-constraints.md`](../research/external-constraints.md) § The preprint carries the
benchmarks. 2PL adds per-sample discrimination `aₛ`; it graduates per dataset, behind the same θ
interface, only when it clears a BIC gate and beats 1PL on held-out CV log-likelihood by a margin
(`intelligence/rasch.py::graduate_ruler_model`), so a thin dataset never regresses.

---

## Reading a round — which column is the verdict

**It does not grade its own homework.** With three arms and no real difference, *some* arm beats its
parent most of the time. PromptPotter promotes the best it saw and marks the round's
`RoundAdvance` (`not separated` where the lift interval spans zero) on its round, on screen and on
disk (`(ns)` beside its `p`). Degenerate candidates (a constant
answer, an evaluator-gaming shape) are caught before they count, and the layer that validates a fix is
never the one that proposed it.

**A promotion that does not hold is served, never inferred** (`dashboard_rows.py::ServedRound`): a
promoting round's `hold_up` is its pick over the adopted pick its round read it against
(`Election.adopted`) on the `LevelSeries` scale, each on its later rows too; a flat ruler withholds it.

**The paired lift is the verdict; a round's own fitness is not** — raw fitness moves without ability:

- **The subset moves.** `per_round_resubset` is on, so consecutive rounds are different exams.
- **Arms are truncated at different depths.** PoBB cuts a weak arm early, and under `informative`
  on the prefix its race chose, so a cut arm was graded on a slice, never the draw.

So **a winner with lower fitness than a rival or the previous round is normally correct** — the
election ranks on what potter's crown reads (`election.py::RoundWinner.decide`): the paired
verdict lift over the adopted on the round's draw. When an operator calls the election wrong off the
fitness column, say which column it used.

**No harness rule ranks rounds by their own readings.** The run has one ceiling stop: the declared
pick's own level pooled over the rounds that re-read it past its crowning (draws the line had not
read, so no selection rode them; `application/run_stop.py::ceiling_floor`), read at its one-sided
anytime-valid lower bound (`shared/statistics.py::anytime_level_lower` at `application/run_stop.py::_CEILING_ALPHA`), so a level
looked at every round spends no α it was not given; never a point estimate of a truncated draw, the
crowning round's own selected reading, the origin panel, or each round's composite high-water.
`halt_at_fitness` is its target; 9 of 9 bounds at 0.56, 20 of 20 at 0.77. A target set with no
re-read yet stands unarmed, and each round's readout says so. Potter's L2 and L3 patience count the round's stall as L1's does
(`escalation.py::_read_layer`), no high-water.

**States where θ is NOT ability, and the pushback above is wrong** — enumerated by
`domain/ruler.py::ThetaCaveat`, served so the screen and the optimizer's `confounds` panel read one
verdict, per level, per arm and per series (asked before differencing two levels); a sound round can
carry a pinned arm. In severity order:

- **No carried cell** (`no_carried_cell`). No θ at all: a warm judging scale carries none of the
  scored cells, so `fit_theta` reads nothing, and no prior stops a θ that was never read. It withholds
  as every state below but the footnote does; the reading is a `domain/ruler.py::UnreadAbility` (the
  caveat and its scored `cells`), never an `AbilityReading`. A second campaign over one dataset and
  config meets it at its origin: the parent line's rows leave the fit (`judging_ruler`), and the
  origin panel's cells had no other answerer.
- **Prior-dominated** (`prior_dominated`, per arm). An all-miss or all-hit arm has no edge to fit:
  its θ is where the prior stopped it, so a lift from it reads the prior. Not answer-collapse (one
  answer everywhere, which the election refuses): an arm can answer differently every time and be
  wrong every time.
- **A flat ruler** (`flat_ruler`). The ruler's own δ span is below `BAND_COLLAPSE_LOGITS`, so θ is
  fitness plus a constant. What an all-zeros fit looks like; checked before `collapsed_band`,
  whose ratio reads ~1 on a globally flat ruler.
- **A cold ruler** (`cold_ruler`). Too few rows from individuals outside the election: θ is
  logit-fitness, not a shared scale. The lift (on cells both answered) holds, the level does not.
  `calibration_model` `None` = cold; two θ are comparable only on one warm `ruler.id`, never cold.
- **A collapsed band** (`collapsed_band`). The round's cells span a sliver of the ruler (measured:
  28 cells over 0.63 logits on a ruler spanning 11.4), so θ = `logit(fitness) + c` and the parent's
  floor tracks the band's centre (one origin read `-0.340` on round 0, `-1.385` on the band).
  **Silent** — warm ruler, matching id, every number renders.
- **A prior-pinned round** (`prior_pinned`). At least `PRIOR_PINNED_RATIO` of the cells share a δ
  with another cell: ties are the PRIOR setting δ where no observation varied. The pin moves with
  the ruler's composition, so an unchanged prompt walks up the scale round on round. Silent too.
  **Read the LIFT, never the level, never a level across rounds** — the pin cancels within a round.
- **Unmeasured difficulty** (`unmeasured_delta`). A cell the judging scale does not carry; θ leaves
  it out. **A footnote, never a withholding** (`ThetaCaveat.withholds`, the one fact every reader
  asks): on one warm `ruler.id` a Rasch θ is item-free, so two levels read on different cells the
  scale carries still difference, and a skipped cell costs precision (θ's SE, `cells`), not the
  scale. Adaptive rows (`informative`) read different cells by design, and the parent line's last
  rows have no other answerer, so a withholding here would leave the default's own series unread.
  Every surface still shows it; a later round reads the cell once this round's rows fold in.
- **A ruler HOLE is never graded.** δ=0 is a position, not neutral: against a centre near +2.1 it
  scores an unmeasured cell as easiest and pulls θ down ~2 logits, so θ reads only cells the ruler
  carries.

**"Is the round-N winner better than C0?" is answered by the held-out grade**, both prompts on rows the
search never read, and never by θ. A second reading exists where a campaign turns it on
(`origin_panel_cells` above 0, shipped 0), or where a pick's own walks held every cell the origin's round
scored, so it cost nothing: the overlap reading
reads C0 and each declared pick on the ORIGIN PANEL — per dataset the origin's round sat, cells the origin
answered, cut and filed once — every member of the line bought the cells of it its walks
lack, once, in an `overlap` pass after the election (`runner/measure.py::measure_overlap`), so
every winner reads 1-to-1 on the same cells; a budget cut leaves it `pass_stopped`. No election, crown or
stop reads it: it is a monitor. It is a rate, needing no ruler —
readable when θ's scale has collapsed. The line read the panel's rows while it was selected, so the
reading is optimistic for every pick. Where it was not taken, the Lift figure, the round summary and the
readout say it was not measured.

## What an arm's lift is read against

Every arm's `vs_reference` reading (blocked lift, interval, matched floor) is read against ONE
individual, under every optimizer: the adopted (`run_standing.py::declared_selection`, the last
pick), re-scored on the round's draw and paired on cells both measured
(`scoring/paired.py::RoundPairs.over_reference`; a truncated arm keeps lift and interval, loses the
matched floor). The line's parent, which the proposer mutates, may stand apart from it: a step onto
an uncrowned leader moves the line, never the bar. A repair re-measures the arms, never the bar.

Potter crowns on this reading; CAPO on its own objective. The round advance reads the crown's
(§ What this is for — separability), and it drives potter's stall ladder.

**Every decider past the election ranks individuals on the paired-lift ladder**
(`run_standing.py::lift_levels`), never θ: the origin at 0, each arm at its adopted's level plus its
`vs_reference` lift; a fork's line holds its parent's rounds below the cut. A lift read under another
fitness formula sums onto no level: the ladder starts anew there, that round's adopted at 0 and every
earlier level unread. A rung is a pairing the round's election read (`domain/round.py::Election.rungs`): an arm it refused,
or one under its coverage floor, keeps its reading and stands on no rung. Draws are fresh rows from
one population, so expected lifts telescope and a level estimates a lift over the origin; single
readings need not order. A rung never read is unknown, never zero. θ stays a reported column.

**The crowning bar** is [`candidate-elimination.md`](candidate-elimination.md) § The θ rule's.

## A head-to-head's verdict: what graded, and what searched

One rule reads two campaigns apart (`evidence/head_to_head.py::pair_guard`), and each fact it names is in one tier:

- **What graded** (`differs_on`: instrument, bank, split, held-out rows, evaluator, target models as declared and as
  each pick runs them, one origin read apart): two quantities, so no verdict is served; the mint refuses such an arm before money. The evaluator is the one
  declared (`pipeline_resolve.py::Resolution.grading_id`): one weighing the objective by each origin's own rows is one
  evaluator over two origins, whose objectives then stand on two scales and are never read against each other.
- **What searched** (`uncontrolled_on`): one quantity, so the verdict is served, labelled `not controlled` with its first
  fact: origin and optimizer both apart, a search not fenced, the ruler version, the budget with its stopping and
  clamps, `bench_trigger`, `halt_at_fitness`, the defaults, the optimizer models, a human's steer or act, draws unpaired.

A contrast is `controlled` only where nothing is in either and exactly one of origin and optimizer differs. Two campaigns
alike in origin, treatment, declared run seed and draw are one measurement: the older counts, the other is named.

Two found prompts whose campaigns held no rows out are graded on one new set of rows by a start of their own, in a
campaign no root stands in yet; `--preview` prices it and starts nothing, and `evidence` prints each candidate's id:

```bash
python -m promptpotter new <dataset> --into <new-name> --max-rounds 0 --set config.dataset_split.bench=30 \
  --root a:from=<campaign>::<cycle>/r<round>/<candidate-id> --root b:from=<campaign>::<cycle>/r<round>/<candidate-id>
```

## One ruler, one clock

The tenant holds ONE δ ruler, keyed by sample content, versioned by tick: a round's grade-A rows fold
in after its walks and BEFORE its election. An election reads that version less every row of the
parent line — fit on the parent's rows, δ would be its hit pattern and θ would favour it every round.

**The clock is the task's memory scope**: an optimizing run reads the head at each round's open, and
each close re-reads every round on one stamp, so two levels difference wherever neither level's own
round caveat withholds. A head-to-head arm reads its head-to-head's frozen version plus its own campaign's lines; an L4
inner cell reads its own campaign's lines alone, so no other seat moves its cuts or its critique. Its rows' grade is so scoped too:
an optimizing run folds an answer on its buyer's grade, an arm or an inner cell on the grade of its own ask, whoever
bought it. **Every reading names its scale**,
so resume, replay and `verify` re-fit the scale a reading was taken on.

## What this is for — separability

Most candidates are dead; the job is to discover that in the fewest measurements. Per-sample
variance splits into **within-candidate** (re-run noise) and **between-candidate** (the signal an
optimizer climbs). Where the second does not exceed the first, optimization fails *silently*: an
unusable instrument reads as a stalled optimizer. Hence screening. The origin-*score* bar is
[`../research/benchmarks.md`](../research/benchmarks.md) § The admission bar's.

*Within* → the noise floor (`origin_replicates`), only where a repeat is a real second call (above the sample level
a re-ask replays the content-addressed caches, which is why the L4 panel carries no within-cell term).
*Between* → `aₛ`. **Screen a whole dataset before wiring it, then pick the subset inside one** — the
hard-sample leaderboard, `pick_value` below.

Source: **`p1`, [arXiv:2604.08801](https://arxiv.org/abs/2604.08801)** (its *system* / *user prompt*
= our *candidate* / *sample*) — justification for the open `aₛ`-weighted subset pick. **A small
high-separation subset beats a large one**, and **a later edition of a dated benchmark is a
contamination-resistant held-out set** (one year's AIME → the next; not a substitute for a canonical
split).

**Separability is read against the adopted, on rows the line never read.** A crown on a confidence bar
(`Election.crowned_at`, the admission a `sign_test` or an `e_process` read at) IS the advance: the round closes `advanced` on the bound
that crowned it, never a second one. A point crown, and a selector that declares no bar, closes
`advanced` only where the crown's pairing over the adopted (`Election.vs_reference`) clears zero
(`lift.side == "above"`: `domain/round_ending.py::round_advance`); one inside
the noise closes `not_separated`. It is the clock a result quotes (`rounds_to_separable`). A round that crowns no arm
and moves the line on to its leader closes `moved_uncrowned`; a layer's re-election after the round, on
rows the line already read, closes `reelected`. `Election.closed` derives
`Election.stall` (`domain/round_ending.py::RoundAdvance.stall`) from its `advance`, which L1 patience,
`rounds_without_advance` and the life bank read: `held`, `moved_uncrowned` and `reelected` stall; `not_separated`
follows `OptimizationConfig.not_separated_stall` (`counts` the default, `resets`, `skips`), for every
optimizer. Adoption is `improved`, the round crowned an arm (`Round.improved`). A pick whose
reading was not taken closes `unread` (neither reset nor stall); a panel with no pair lets the
promotion stand alone (`advanced_unpaired`).

---

## The acquisition score — `pick_value`, and it has two terms

For candidate `c` with 1PL posterior `(μ_c, var_c)`, seed `(μ_s, var_s)`, sample `s` with `(δ_s, se_δ_s)`:

```
pick_value(s) = decision_information_gain(s) + delta_learning_gain(s)
```

**Term 1 — `decision_information_gain`: will this sample move the verdict?** Mutual information
(nats) between the next outcome and `θ_c > θ_s`; in the means-known limit, Bernoulli Chernoff
information (Garivier–Kaufmann 2016, Track-and-Stop).

```
p0      = Φ((μ_c − μ_s) / √(var_c + var_s))                    # current verdict belief
μ⁺, v⁺  = update(μ_c, var_c, δ_s, se_δ_s, hit=True)            # posterior after a hit
μ⁻, v⁻  = update(μ_c, var_c, δ_s, se_δ_s, hit=False)           # posterior after a miss
p⁺      = Φ((μ⁺ − μ_s) / √(v⁺ + var_s))
p⁻      = Φ((μ⁻ − μ_s) / √(v⁻ + var_s))
p̄       = marginal_hit_probability(...)

decision_information_gain(s) = H(p0) − [ p̄ · H(p⁺) + (1 − p̄) · H(p⁻) ]
```

**Term 2 — `delta_learning_gain`: will this sample teach us the ruler?** Expected entropy drop in
`δ_s`: `½·ln(1 + se_δ²·p(1−p)/scale²)`, `scale² = 1 + π·se_δ²/8`.

**Term 2 is the "bias toward unsolved samples" and is not optional:** without it the first pick
degenerates to lowest `se_δ` and starves the unmeasured headroom. It peaks for under-measured coin
flips and decays to zero for well-measured and always-hit/always-miss samples. Together: a
closed-form **Knowledge Gradient** acquisition under Laplace.

## The between-round draw — blind, so the election reads the pool

**No acquisition term chooses a round's cells.** The election's rows must be the rows the held-out
bench would read: a draw ranked on θ or on the origin's headroom buys the parent's misses, and the
lift is a lift on that slice (measured: a θ-elected winner trailed its parent on the bench while the
iid panel's best arm went unchosen). **The draw is the line's unseen rows**
(`potter/members.py::unseen_prefix`): search rows no line member (an individual a round ended on,
the origin first, a rebase's discarded rounds' included) holds a cell on, then those read longest ago
(`bench/line.py::line_reads`), so no crown reads a row the line was selected on while the split holds
one it never read; a round's `seen_rows` fact counts the rows of its draw the line had read. Once the ruler is warm each
stratum is shuffled on the round's seed before that order (a resume redraws the same cells);
`adaptive_queue_mechanism.py::covered_prefix` fronts one cell per `source_pin` level some but not
all cells of a tier share, and the strata interleave, so a prefix a cut stops at reads each benchmark
as evenly as the draw allows. Every walk and the election read this draw and no row past it.

**Warm-gated.** `per_round_resubset` (default `True`): while δ is cold the subset stays the
campaign-start prefix (`bank[:budget]`), which warms the ruler fastest, thawing once it locks. Off →
that prefix all campaign, so accuracies compare directly.

---

## The round order — the draw's own, or the race's

Every walk opens on the round's draw (`RoundSamples.order`, which is `cells`) and takes no row past
it, so the race, the adopted's re-score and the election read one set of rows.

**`pobb.row_choice: random`** walks the draw in its own order: blind, strata interleaved.

**`pobb.row_choice: informative`** (potter's default): at every block's open the race
takes each walk's next rows of the draw by Fisher information (`rasch.py::most_informative`), δ read
off the ruler and θ by `pobb.refit`: `per_round` the adopted's on the ruler seated at the round's
start, `per_decision` (the default) the survivors' in PoBB's last field fit, linked onto that ruler
on the cells it carries (`rasch.py::theta_on_ruler`). A cold ruler tells every row alike, so the draw's
order stands. An arm cut short read the rows its race chose, no blind prefix; the election pairs it
with the adopted on the rows both answered. Every survivor answers the same next
row under `pobb.shape: per_candidate` (the default), rows of its own under `per_round`. The adopted walks the
draw beside them (`runner/measure.py::measure_population`), so PoBB's field holds it on rows the arms raced.

**PoBB reads every answered cell** (`race.py::PoBBCheck.check`), on the ruler and off it: an
off-ruler cell enters the field fit, and only the shift onto the ruler's scale reads the cells the
ruler carries.

---

## The round-boundary draw, and what it writes

The one end-of-round mutation is the round draw (§ The between-round draw), in memory only; no sample
is removed. Triage reads each failure streak: **zero-signal** is deprioritized by `p(1−p)→0`;
**chronically failing** goes to Critique and L2/L3; **intermittent** is kept — it discriminates.

**The hard-sample view fits nothing, and no file holds it**: folded per read off the ledger, on the
scale the cycle's last election read. A sample off the ruler is served with no δ and no pick score —
never 0.0. **Dataset scope** (no campaign owns it) anchors a ruler per request and serves δ with no
pick score.
