# Candidate Elimination

**Method:** stop a candidate once its posterior probability of being the round's best drops below ε.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/round-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/round-light.svg">
    <img src="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/round-light.svg" alt="One round: a parent is mutated into three candidates, each is measured sample by sample, the third is cut after 7 of 34 samples, and the winner becomes the next parent." width="880">
  </picture>
</p>

Each generation an LLM writes a new version of the parent, or several (the picture shows three); every individual walks the same samples, and at each checkpoint they share a posterior asks *what is the probability this candidate ends up the round's best?* Below the threshold, measurement stops; the survivor breeds the next generation.

## Setting

*N* individuals a round (one as shipped, `l1_generate.n_variants`), each measured on a shared query set **Q** of size *K* (potter's `adaptive_queue.sp_budget_round`), per-sample score in `[0, 1]`, mean fitness. *N* × *K* backend calls dominate wall clock; the population is pre-enumerated, so the job is comparison, not search. The model (Rasch θ/δ, graded response, `√φ`) and the **round order** are [`verdict-resolution.md`](verdict-resolution.md)'s; the one property used here is that the order is *shared, never re-ranked per candidate*.

## Why the comparison has to be paired

PoBB (Russo 2016) assumes i.i.d. observation; here arms stop at different depths of one shared order, so unpaired, a leader that ran an easy prefix reads as unbeatable. **PoBB priors are sample-keyed, and the leader is backfilled onto the candidate's upcoming samples before each comparison.**

- **Sample-keyed priors**: a prior holds a cell it SCORED, so an errored one is caught up again. A prior's caught-up cells are rows of its round reading too, so the race and the election read one sheet.
- **The adopted pick races**: it opens beside the arms as one more walk of the round's draw (`runner/measure.py::measure_population`) where its selector reads it on that whole draw anyway, so racing it buys no cell more. It is never cut and stands no bar. Under capo-pobb it races as a member of the population; round 1's origin, read on one block alone, races only where the panel is that block.
- **Reactive backfill, per sample**, committed once the cell is taken, so a backfill for an untaken cell is paid and never written. Each (prior, cell) pair is measured once and lands in `measurements/` for every future round, stamped with the PRIOR's identity — never a cell of the panel walk that bought it.
- **Cost: roughly one extra candidate-equivalent of LLM spend per round** — the price of validity. It also removes lucky-prefix inflation mechanically.

## The θ rule

PoBB is a **block race** (`race.py::PBestTest`, the toolkit race's `p_best` test): every arm walks the panel at once and, at each checkpoint they share (potter's block is the larger of `elimination_n_min` and a tenth of the round's draw, `potter/members.py::AdaptiveQueue.draw`: a 20-row race looks at 6, 12 and 18 rows at the shipped `elimination_n_min` of 6, at 4, 8, 12 and 16 where a dataset lays 4), the field — the adopted pick and every arm still standing — is read together (`race.py::PoBBCheck.check`):

1. The cells read are every answered cell of the draw, on the ruler or off it ([`verdict-resolution.md`](verdict-resolution.md) § The round order), that every standing arm scored. No arm is cut before there are `elimination_n_min` of them, and ε(n) ramps on their count. A rival with no row on a cell is **excluded there, never zero-filled**: the fit reads each member on the cells it answered.
2. One hierarchical Rasch fit of the whole field on those cells, θ and δ together (`rasch.py::fit_rasch`), a graded score's θ at its own spread, never a coin toss's, and a Monte Carlo over its θ draws, seeded by the read and drawn in the field's own order, never by an arm's name (`rasch.py::p_best_shares`): `p_best` is each arm's posterior probability of being the field's best. The shares sum to 1, so the multiplicity of a wide field is inside the statement and no slot is favoured. A pairwise cut depends on the slot or, raced against every sibling, cuts a better arm more often; the joint fit cuts a planted better arm 4.7% of the time at ε 0.05, flat by slot.
3. Stop when `p_best < ε(n)` — eliminated (graded by depth: `epsilon_floor`; under `stops_on: p_best`, as shipped). A round the adopted and k arms open is tied at 1/(k+1), so an ε at or above it cuts a tied leader, and the config check names it (`race.py::PoBBKnobs`, `epsilon_at_a_tied_share`). **An arm that ran its panel joins the priors** (`runner/measure.py::_conclude_arm`), so it stays in the field a later arm races; an eliminated one never does. **ε bounds each look, not the walk:** an offline A/A run of capo-pobb (every arm the same) cut 5 of 25 arms at ε 0.05 (x14-world, 12-02), each at a posterior of 2–3.5%. **The per-walk bound is `stops_on: e_process`**: the same fit still orders the rows, and an arm is cut when the adopted's e-process over it on the fitness cells both scored crosses K/α, and stops `locked_in` when its own over the adopted does (K the arms racing, 1 − α the selector's admission); it stops later, reads neither ε, and files a `race_bound_stop` record of the flips it read. `stops_on: p_best` reads the adopted, the priors and the standing arms, `stops_on: e_process` the standing arms alone, once each way. Each side is bounded at α, so a level arm's cut-or-lock is bounded at 2α; the seeded rule fact reads it under α.

**The race and the election read one row set, the round's draw, on one ruler**, the scale the round opened on; the round's cells join δ after its election (`domain/round.py::Round.rows`). Whether a pick beats C0 is the held-out grade's to say (the ceiling stop pools the adopted's own re-reads, `run_stop.py::ceiling_floor`).

**Admission** (potter's `paired_election` `admission`) is the confidence `sign_test` and `e_process`
read a separation at — never PoBB's ε, which says when to stop BUYING an arm, not when to promote
one. An `admission` below `sign_posterior(1, 0)` = 0.75 is refused, so one discordant cell never
promotes. **A round reads the line's unseen rows** (`potter/members.py::unseen_prefix`, [`verdict-resolution.md`](verdict-resolution.md) § The between-round draw):
a row the line was selected on holds the luck the selection kept, so no later round's draw reads it
while the split holds one the line never read. **Evidence is bought in one
place, the round's race, up to the round's cap**: a leader short of the bar there is not crowned, a
false negative the bar accepts. A round ends one of three ways (`round_ending.py::RoundEnding`, filed
as `domain/round.py::Election.ending`; `run_standing.py::line_reference` reads it): crowned, moved onto its
uncrowned leader, or held, the line staying on its parent. **Every arm is read against the adopted**
(`run_standing.py::declared_selection`, the last crown), never the line's parent, which only the
proposer mutates: a step onto an uncrowned leader never lowers the bar a crown must clear. Potter's
`paired_election` `next_parent` picks between the last two: `not_lost` (the default) steps onto the
round's leader unless the run's goal reads it worth less than the adopted; each round reads a fresh draw from one row population,
so expected paired lifts telescope (the paired-lift ladder, `run_standing.py::lift_levels`, which
every decider past the election ranks on) while single readings need not order: the line may stand on
a child its own parent beats, while the pick stays the last crown;
`leading` always steps onto a leader the goal did not refuse (comma selection); `crowned` keeps the parent (plus
selection). `RoundWinner` replays `[ending, leading]` (`potter/election.py::RoundWinner.decide`).

**One rule picks the winner, for every optimizer** (`domain/round_ending.py::chosen`). Each arm has a lead in
right answers over the prompt in hand (right and within each limit the goal sets: `RunGoal.lead`),
and the run's `goal` names the one thing that counts next, `then`: the price, or the time.

- An arm is worth its `lead` less `n/100 · log2(factor)` (`RunGoal.charge`): *n* is the goal's `more_right`, 3 as
  shipped and 0 where it is null, and *factor* what the arm takes over what the prompt in hand takes, each the middle
  one of the rows both answered (`RunGoal.taken`): by the mean, a new text's first answers, billed before a host caches
  it, charged it 2.6 right in 100 too much, over 106 winners' final tests (2027-01-01). A factor under 1 adds: half the
  price is worth what twice the price costs.
- The arm worth the most leads; of two level, the cheaper (or faster); level again, the one read on more cells, then the first walked.
- It is crowned where it is worth more than the prompt in hand, or as much and cheaper (or faster). With fewer right
  it is `Election.traded`, in words. One with no fewer right that is worth less, or as much and dearer, is
  `Election.refused`, in words, and the line does not step onto it; a round held over one closes `TOO_DEAR`, which
  counts as a round without progress as any held round does, and no layer re-elects it.
- A crown won on what it takes gains no right answer, so its reading does not separate (`RoundAdvance.NOT_SEPARATED`)
  and the count of rounds without a gain goes on.
- An amount no backend reported decides nothing: the arm counts as taking what the prompt in hand does. A price of 0
  beside any other has no ratio: it wins from as right on and pays for no wrong answer, and any price beside 0 loses
  to it under a number. A time under the answer time counts as that time.
- With no prompt in hand (capo's first round) what they take speaks between equals alone. An L4 outer run asks none.

The election files the goal and each arm's amounts, so a replay decides from what was filed. What stays an
optimizer's own is no winner: capo's survivors, gepa's pool and its parent draw, levi's cells. A peer's lead is its
level less the incumbent's (`optimizer_contract.py::RankedWinner`), capo's over every cell of the line, while the
factor is the round's. A plugin's own `Selector` that is no `RankingSelector` picks by its own rule.

Potter's lead is an arm's paired lift, and its `paired_election` `crown` may ask more of a winner: `any_gain`
(shipped) asks nothing, else a yes-or-no text of the evaluator's language (`potter/knobs.py::ElectionKnobs`), read
over every readable arm of the round at once: `adopted` is the last crown, `rivals` the round's subjects. Each
arm's evidence is the bench's one pairing
(`scoring/paired.py::RoundPairs.over_reference`) of the arm over the adopted on that part's column, on the round's draw: the round files it as `Election.vs_reference` and the replay re-pairs the
banked rows the same way (`potter/election.py::RoundWinner.pairings`): its lift is the green bar's point and its
`FlipCounts` the cells won and lost; an arm read on fewer than two shared cells is no subject.
Under `any_gain` the lift's interval is information, which the advance reads, so a point crown whose interval spans
zero closes `NOT_SEPARATED` and the line moves all the same. The election floors coverage on the pairing's scored
cells: no θ rides the round's statement. Two ablations of the crown: `sign_test(fitness, over=rivals)`, the exact
paired sign test on the discordant verdicts, Holm-corrected across the round's arms, and
`e_process(fitness, over=rivals)`, a uniform-mixture e-value on the same discordance at `arms / α`, valid
wherever the race stops.

**The crown's bar is the advance**: a crown whose text calls a row read at the admission (`sign_test`,
`e_process`) advances the line as crowned, and the round files that admission
(`Election.crowned_at`); under any other, the shipped one included, `round_ending.py::round_advance` reads `Election.crown`, the
crowned arm's `vs_reference`, separated where its interval clears, on rows no line member read (§ The θ
rule's unseen draw), so L1's patience paces on the election's own evidence, never a second read; L1's
EVOLUTION, the advance's words and the served `ServedRound.crown` say the same.

## Who answers a block's calls

Every survivor answers the same next `block_size` rows of the draw, and the race decides once every call it
sent is back, each decision closing a block (`race.py::Test.decide`, the race's one answer to the loop:
the stops it cuts, each survivor's row order and the calls it sends). Under `row_choice: informative` a block
takes the rows an answer tells θ most about: the Fisher information a²p(1−p) (`rasch.py::most_informative`)
summed over the survivors, each at its θ in PoBB's last fit, the adopted's until one fits; a tie keeps the
sampler's order. The adopted walks the round's whole draw whatever the arms take, and that walk is its
round reading (`optimizer_contract.py::Selector.adopted_cells`); the next round's writer reads what its parent got wrong and every question set aside or
already raced, with the right answers, so a round whose arms were all cut, or that walked none, still hands it
fresh evidence.

**The press bounds every call a run has out** (`turns.py::_ScoringPhase.may_send`), one while nothing is pressed, inside
the connector's ceiling, the machine's room and the money left. Calls a decision sent go first, in read order; **past
them the press sends ahead of the decision** (`walk.py::Walk.sendable`), on rows the next decision may still take, so a
race's cut wastes at most the press.

## What a race in step is worth

Potter ships a block of the larger of `elimination_n_min` and a tenth of the draw. The reading below is from before a
round had one candidate: ε 0.05, 20 rows, 5 arms, 57 recorded draws (2026-12-24). A race that decided on every
returned answer gained nothing: 3.00 against 3.04 points of true lift a round, at 86% against 87% of an unraced round's cells. In step,
ε 0.02 bought no lift either (3.01), at 95% of them. The race saves little: about 12% of an inner run's dollars,
under a cent.

## Two regimes

- **Early — high-signal.** A field member clearly behind loses its share within a few rows; the first cut can come at row 6 (`elimination_n_min`; Wilcoxon needed ≥8 at α=0.2, being variance-agnostic).
- **Late — low-signal.** Gaps ≤0.02; near-ties share `p_best` evenly, ride to the cap, and the election picks on their paired lifts.

## Tunable knobs

- potter's `pobb` `stops_on` — the statistic the stop reads: `p_best` (shipped), `e_process` or `off` (capo-pobb reads the same `pobb` config; its selector declares no admission, so `e_process` is refused there: `e_process_without_admission`).
- potter's `pobb` `epsilon` (`0.2` in its manifest, shipped on whole runs: with one candidate a round and a start of 20 rows, 41% less for as many points over 12 rounds; the planted-arm bar of § What a race in step is worth held at 0.05 and missed at 0.10, for a field of several), under 0.5. A stopped arm stays in the crown's Holm family, whose size its cut never shrinks, and leads no round, by crown or by move (`domain/arms.py::is_leader_eligible`): a lift on its few rows never ranks beside a sibling's on the whole draw. **A stopped arm buys no cell after its stop**: the election reads it on its draw (`runner/measure.py::measure_population`).
- potter's `paired_election` `admission` (`0.85` in its manifest) — the election's own bar (§ The θ rule).
- potter's `pobb` `epsilon_floor` — ε at `elimination_n_min`, ramping linearly to `epsilon` over the next `elimination_n_min` cells read (`PoBBCheck.epsilon_at`). As shipped `0.1`; equal to `epsilon` = a flat bar. **The bar ramps IN only, and nothing guards the tail** — else every late loser spends its budget; the price is that a stopped arm leads no round. Aggression belongs here, never in `elimination_n_min`; a floor above `epsilon` goes flat and `epsilon_floor_inverted` reports it.
- `OptimizationConfig.elimination_n_min` (default `6`) — the one min-samples floor, gating PoBB **and** ruler warmth (δ≡0 ⇒ θ = logit-fitness until this many grade-A samples bank): difficulty and ability become trustworthy at one threshold. A dataset-scope measurement log fits its ruler only where every cycle that bought its graded answers runs on one value, a fork's own beside its root's (`views/measurement_log.py::_campaign_made`).

## The full elimination ladder

Four mechanisms, fixed order, each owning its memory field and display annotation:

| # | Mechanism | Fires | `n_min` | Candidate fate | Memory | Source |
|---|---|---|---|---|---|---|
| 1 | **Validation skip** — a fatal `Proposal.validation_failures` (`Proposal.invalid`) | pre-score | — | opens no walk: no cell, no backend call, keyed by its slot | `ArmState.validation_failures` → `l1_failures` | `runner/measure.py::_walk_population` |
| 2 | **`DegradationCheck` — fatal fast-path** — latest query's `classify_result()` returns a fatal code | every query | **1** | eliminated; `RuntimeFailure` | `runtime_failures` | `scoring/classification.py` |
| 3 | **`DegradationCheck` — rate-based** — `degraded_rate >= threshold` | every query | **3** | eliminated; `RuntimeFailure` | `runtime_failures` | `scoring/classification.py` |
| 4 | **`PoBBCheck`** — the field's `P(best) < ε(n)` under `stops_on: p_best`; under `e_process` the arm's flips against the adopted past K/α | every checkpoint | `n_min` | eliminated, or `locked_in` on the bound; records `elimination_cut` or `race_bound_stop` | — | `optimizers/race.py` |

The first signal ends the candidate: fatal beats rate beats PoBB.

**`DegradationCheck` answers the row it is SURE to cut at** (`StopRule.earliest_stop`), read off the answers back, one out of order included; a walk launches nothing past it, so a backend breaking mid-pass costs the calls then out, at most the press. The race's decision bounds no launch: a walk has at most the press's cells out, on the order the last decision ranked, each re-seated by its sample where the next decision moves its row, so a cut there discards at most the press. A pause, skip or budget stop keeps what is paid for and starts nothing; an in-flight call is cancelled only where that stops its bill; no cell starts that the spend book cannot hold at its bound.

**One comparator, one stop rule — do not add a fifth.** No unpaired answer-collapse cut: one label on an `n_min` prefix is no reading against the parent, which the posterior already takes; one answer where the parent answered apart on the same cells is refused at the election instead (`domain/arms.py::is_electable`). No paired-margin futility gate: discordant binary wins are a second comparator beside the θ ruler, re-encode the election's bar, and go inert on a graded backend. Futility, if bought, is one gate **on the θ ruler**.

## CAPO's race — the `blocks` sampler and the `paired_t` eliminator

CAPO's survival selection (arXiv 2504.16005 §4, App. B) takes PoBB's row 4 for its own manifest. A **block race**, as PoBB's: each decision cuts the arms its paired t loses together and sends every survivor its next block: the one race (`race.py::Race`) on its `paired_t` test, in the sampler's order. `DegradationCheck` still runs per arm.

- **`blocks` (sampler)** — `block_size` (b), `max_blocks` (z_max): the first `max_blocks` whole blocks of the search split in bank order, the same every round, never shuffled (App. C.4); `RoundSamples.block_size` hands the boundaries over; a pool short of one block refuses.
- **`paired_t` (eliminator)** — `alpha`, `beaten_on` (a pair-scope text of the evaluator, `optimizers/race.py::PairedTKnobs`), and μ = the `population` selector's `size` (one knob). At each block's close every live arm meets every other: `beaten_on` reads, per rival, `outscored_p(x, over=rival)`, a one-sided paired t (`shared/statistics.py::paired_mean_t`) of a cell score x over the cells both walked; arms that μ others significantly beat are cut together off pre-cut readings — App. B's `n_sig_better ≥ μ` (§4's prose says "more than") — with no multiple-test correction, as CAPO races. At μ or fewer the race is settled (`locked_in`), and only then or at `max_blocks`: a survivor set above μ walks the next block (App. B, `while |P| > μ and i < z_max`). A first block that cuts the set to μ settles the race there, as CAPO's does — with c offspring and μ parents a common case, since γ makes an offspring longer than a parent it ties on fitness significantly worse on every shared cell — so `max_blocks` binds only where cuts come slower. `Elimination.context.gate` reads `outscored` / `settled`, with its `block` and `raced_against`; the stream's `p_best` is the smallest `outscored_p` over the rivals.
- **Departures.** No arm is stopped, cut or settled, before it holds `elimination_n_min` cells, whatever a block holds: one short of it walks the next block (the shipped 30-row block never reaches it). A race starting at ≤μ arms still walks one block so the selector can rank (App. B races none). A constant paired difference reads no t: its band is the exact bound on the share of cells that could disagree and its p the sign test's (`statistics.py::constant_band`). A budget-cut round is a holed panel under `optimization.panel_gate`: `strict` unwinds it (a raised-ceiling `resume` re-runs it); `off` elects on the blocks paid for among arms at the coverage floor (`optimizer_contract.py::Selector.covered`, the selector's own count), the parent read on cells the archive holds, as the run's last round; no arm at the floor, or a parent with none of its cells, unwinds.
- **Each cut is a ledger decision**, `paired_t_cut`, REPLAYED (arm, each arm's cells as walked so far, rivals, its `text`, and its `reading`'s one term every rival shares, the divisor it read), so a changed evaluator re-reads the same test.

**CAPO races on its own cell score; the bench scores it on the campaign's.** The shipped `beaten_on` charges each cell `fitness − γ · target_prompt_chars / max(target_prompt_chars, rows=initial)` (§4), unclamped, γ = 0.05 (App. C.4) standing in the text an operator tunes. Both sides of the ratio are measured: `rows=initial` is every arm `initial_population` made in the last standing round that began with no population (`domain/round.py::initial_round`), each to the cells it holds, so the divisor is the longest initial prompt that was sent; an errored cell states its length too. Where no such round stands or no cell states a length, the reading is absent, the race cuts nothing, and the round's `cut` line says so. The campaign's fitness never takes CAPO's term — it is the ONE evaluator every optimizer's arms, election and bench headline are scored under.

## CAPO's population and operators

The manifest (`assets/optimizers/capo/pipeline.yaml`, every value cited there): `mating` draws two random parents per offspring (c per round), `capo_crossover` merges prompts, `shot_crossover` samples shots, `capo_mutate` rephrases, `few_shot` mutates shots, `population` keeps the race's survivors best-first as promptolution's CAPO ranks them — mean raw score (no length penalty) over every cell each was read on, earlier rounds' included — cut to μ; its winner is the `ranked_winner` decision every ranking selector files (`optimizer_contract.py::RankedWinner`), REPLAYED off the line's rows. The population rides `optimizer_state` (resume and fork re-seat it); the round advances when its best is not the incumbent. Departures from the paper:

- **The prompt** is the individual's whole text: an operator reads its fields as rendered (`OptSearchPoint.render`) and its reply replaces them, riding `instruction` with every other field emptied (`rewritten`).
- **The shots** render the demo row's ground truth (paper: a reasoning chain, label as fallback, §4).
- **The task description** is the campaign's framing and the reply form the origin renders (`OptSearchPoint.reply_asked`: the evaluator's where it declares one; paper: hand-written, App. D.1).
- **The initial instructions** come from `capo_init`, the `initial_population` pipeline walked before round 1's `default` (`before_default`), on the campaign's optimizer model (paper: once, Claude Sonnet 3.7, App. D.2); `size` drawn, each with 0..`k_max` random shots (Alg. 1), raced beside round 1's offspring.
- **One model for optimizer and target** (§5) is an overlay; `max_tokens` is the model's floor (paper 2048, App. C.1); temperature 1.0 is vLLM's default (the paper states none).
- **The length** counts characters of the scored prompt, framing included (paper: tokens, §4).
- **The 5M-input-token budget** (§5) is `budget.tokens`, which counts output too.
- **A reply without `<prompt>` markers**, or whose last block is never closed (`optimizers/rewrite.py::prompt_blocks`), is an invalid arm costing no cell.
- **The incumbent is re-scored** each round on `Selector.adopted_cells`; from round 2 it races as a member, and round 1's (the origin) is read on the first block alone, so a round-1 lift pairs on one block. From round 2 it stands in every election unless its race cut it: where no arm of the round is it (an operator's own arms alone, or it was stopped), on its own cells, earlier rounds' included.
- **A repeated request samples afresh** (the paper's T = 1.0): each call is seeded by round, node and call off the run's `run_seed` (`Cycle.rng`), so only a resume or fork replays a reply; a clamped seed pins every call.

## LEVI mapping and deviations

LEVI (arXiv 2605.09764) races nothing: its manifest (`assets/optimizers/levi/pipeline.yaml`, every value cited there) has no eliminator, and its selector is an archive. Round 1 is Phase 1 (Alg. 1), the **calibration round**; every later round is one paradigm-shift period (Alg. 2).

| Paper | Node · config |
|---|---|
| Seed pass `M_l.DIVERSESEED`, 4 seeds (Alg. 1, Table 5) | `levi_seed`, the `initial_population` pipeline the bench walks as round 1, `n_diverse_seeds: 4` |
| Calibration matrix on the discovery set, N_init = 5 (§3.3, App. A) | round 1 scores the origin (its parent) and the seeds on `proxy_css.discovery`, the pool's first 150 in bank order (App. I) |
| Proxy by greedy column subset, K_proxy = 30, (r, s, c) = (0.5, 0.5, 0.15) | `proxy_css`: `size`, `rank_weight`, `separation_weight`, `redundancy_weight`; `shared/statistics.py::greedy_column_subset`; a `proxy_selected` decision, REPLAYED |
| f restricted to the proxy (Alg. 1 line 11) | `proxy_css` draws the proxy (the `ranked_cells` slice), in one order, every round after calibration |
| Welford z-score + sigmoid, CVT with 50 centroids, TRYINSERT (§3, Alg. 1-2) | `map_elites`: `centroids: 50`; the statistics ride `LeviCalibration.stats` |
| Behavioural descriptors, input- and output-side (§3.1) | `map_elites.descriptors`, texts of the campaign's evaluator: a rows text (`average(target_prompt_chars)`) one coordinate, a cell text one per proxy cell |
| Refinement route: small model, ~90% of calls (§3.2) | `levi_refine`, `interval - 1` calls a round, `max_tokens` 16,384; the bench's one model, not the paper's Qwen3-8B (§4.2) |
| Parent ∝ exp(f / T), T ∈ {0.3, 0.7, 1.0, 1.2}; one inspiration, dropped 20% (App. B) | `levi_refine`: `sampler_temperatures`, `n_inspirations`, `inspiration_drop` |
| Paradigm shift every 10 evaluations, k = 3 clusters, `max_tokens` 4,096 (App. F) | `levi_paradigm_shift`: `interval`, `n_clusters`; the bench's one model, not the paper's Gemini 3 Flash (App. A) |
| Templates E.6 and E.7 | `resolved_prompts`, verbatim |
| Budget B; the best elite returned | the campaign's budget; the round selects the best elite unless it is the incumbent — a `ranked_winner` decision, REPLAYED |

Departures from the paper:

- **Rounds, not workers.** A period's `interval - 1` refinements and its shift are measured together and inserted in walk order, so no refinement sees another's insert (LEVI's four workers do, App. B).
- **The seed pass sends E.7** (E.1 is for code) over the seeds so far, **starting from the origin** (Alg. 1 starts from none) — App. A's five calibration prompts of Table 5's four seeds. A reply without `<prompt>` markers is an invalid arm.
- **No variants and no meta-advice.** The variant bursts (Table 5, App. F) have only a code template (E.5) and 80 variants exceed the paper's own budget (Table 2); the meta-advice template is unpublished.
- **Unstated values, chosen:** descriptors = prompt length (`average(target_prompt_chars)`) and each proxy cell's `fitness`; `feedback_failures` 3 (GEPA's reflection minibatch), a failure any cell under full fitness (`failure_below` 1.0); k-means at most `lloyd_iterations` 100 steps; centroids by k-means over `cvt_samples` uniform draws in the calibration bounds (Figure 2); temperature 1.0; a one-sided tie worth ½ in rank faithfulness; separation normalised by the widest column; inspiration and failures drawn uniformly.
- **Alg. 1 as printed:** calibration prompts enter the running statistics at line 13 and again at insertion, line 17.
- **A calibration spanning no descriptor volume halts the run** — every centroid would land on one point; the paper's CVT has no answer either.
- **The artifact** is the whole prompt, and `{problem_description}` CAPO's task description (§ CAPO's population and operators); shown failures ride `fence_untrusted`.
- **f** is the mean lead text (`RunGoal.lead`) on the proxy; the paper re-evaluates on the full set for late selection (§4.2), the bench scores on the bench set.
- **A repeated prompt samples afresh**, seeded as § CAPO's population and operators states.

## GEPA mapping and deviations

GEPA (arXiv 2507.19457) races children against their parents, not each other: its manifest (`assets/optimizers/gepa/pipeline.yaml`, every value cited there) runs one Alg. 1 iteration per round, its eliminator Alg. 1's acceptance test.

| Paper | Node · config |
|---|---|
| Split D_train into D_feedback and D_pareto (Alg. 1 line 1) | `minibatch.pareto_size` 50, a row count as the paper states each benchmark's (App. E.1); the Pareto set rides the `ranked_cells` slice (`optimizer_contract.py::RankedCells`), seeded at run init (`gepa/members.py::Minibatch.seed`) |
| P ← [Φ], Φ scored on D_pareto (lines 2-5) | round 1 mutates the incumbent, the origin; `pareto` seats it with its Pareto-set scores off the bench's re-score, which reads the Pareto set alone (`Selector.adopted_cells`) |
| SELECTCANDIDATE (line 7, Alg. 2) | `pareto`, at each round's close: per-cell fronts, the dominated removed, the next parent drawn ∝ cells led — `ParetoScores.parent_id` |
| SELECTMODULE, round-robin (line 8, §3) | an individual renders one prompt, so the module is its whole prompt every round |
| A minibatch of b from D_feedback (line 9), b = 3 (App. E.4) | `minibatch.size` 3, the panel's first block |
| Feedback, scores and traces on M through μ_f (line 10) | `gepa_reflect` runs the parent on the minibatch through the scoring gateway, filed as a parent's reading; μ_f's text is `row_diagnostics.py::cell_feedback` |
| UPDATEPROMPT (line 11, App. C) | `gepa_reflect/1`, verbatim but for the reply form the solver is also sent, shown as fixed; the reply's fenced block is the child's instruction |
| σ′ improved on σ (lines 13-14) | `minibatch_gate`'s one stage `lift(fitness, over=parent) > 0`: a child not strictly above its parent's mean fitness on the minibatch cells both hold is cut — a `stage_gate` decision, REPLAYED off the child's and the parent's rows in the round, both regraded |
| Φ′ added to P, scored on D_pareto (lines 15-18) | an accepted child walks the rest of the panel, the Pareto set; `pareto` admits it with its per-cell scores |
| Return the best average on D_pareto (line 21) | the round selects the best aggregate unless it is the incumbent; a tie holds — a `ranked_winner` decision, REPLAYED |
| The reflection on the system's own model: Qwen3 8B at 0.6, top-p 0.95, a 16,384-token window (App. E.2) | `gepa_reflect`, `temperature` 0.6, `top_p` 0.95, `max_tokens` 16,384, on the bench's one model — Qwen3 8B is retired on OpenRouter |
| Budget B in rollouts (Eq. 2), matched to MIPROv2's per benchmark (App. E.4) | the campaign's round, spend and token ceilings |

Departures from the paper:

- **No merge.** On a one-module individual Alg. 4's child IS the other descendant: the bench runs the paper's GEPA row, not GEPA+Merge.
- **The prompt** is the whole text (§ CAPO's population and operators); round 1 reads the origin's fields as one instruction.
- **Unstated values, chosen:** the Pareto set is the pool's first `pareto_size` rows in bank order (50; the paper sizes it per benchmark); the minibatch is drawn uniformly each round by the run's seed (the reference implementation walks a once-per-epoch shuffle); dominance as the reference reads it (dominated when every cell it leads another survivor also leads, lowest aggregate removed first); examples as its `# Example` / `## Inputs` / `## Generated Outputs` / `## Feedback` markdown inside the untrusted-content fence.
- **The acceptance test** compares means over minibatch cells both graded (the reference: sums); a parent perfect on the minibatch still reflects, as Alg. 1 has it (the reference skips).
- **A stage other than the paper's** is any flag of the campaign's evaluator: after its i-th block the gate reads `stages[i-1]` over every cell the child has walked (`optimizers/race.py::stage_of`), so `average(fitness) >= 0.6` is a fixed bar and several stages a cascade. Absent reads failed. A looser stage sends more children onto the Pareto set's 50 cells.
- **μ_f** is what the evaluator can say about a cell — its fitness, expected answer, each judge's banked reason (paper: per benchmark, App. E.1).
- **Top-k 20** (App. E.2) is not carried (no llm-node knob).
- **A reply without a fenced block is one refused child**, as every rewrite's out-of-form reply (`optimizers/rewrite.py::Rewrite`, its `form` `fence`; the reference takes it whole).
- **A repeated reflection samples afresh** at 0.6, seeded as § CAPO's population and operators states.
- **One model for reflection and target** is the campaign's overlay, as CAPO's.
- **A scored member carries a verdict on every Pareto-set cell**; one missing any is refused, a `candidate_refused` decision (ARCHIVAL). Where that is the incumbent, no child is admitted: the round holds, its `pareto_front` fact counts the cells short, and the next round reads the incumbent on the set again.
- **The draw moves to the close**: the next parent is drawn and banked at round close, so resume and fork re-seat candidates and draw together. Pareto-set scores bank at admission; an evaluator change re-grades none, as LEVI's elites.
- **`budget.rounds` counts rounds and a GEPA round is one proposal**, so the cap is the child count wanted; the runaway guard (`runner/loop.py::HARD_CAP_ARMS`) counts arms raced.
- **The incumbent is re-scored** on the whole panel each round, minibatch included.

## On-disk shape and replay

**A race record names every cell it read by address, once — no cross-round lookup, no backfill** — each side's cells the look held, the arm's and every rival's, reference's or racing arm's (`race.py::RaceRead.cells`), so a side that walked on after the look replays as the look held it. The round banks every side (the adopted on the walk it raced), so replay re-reads each off the round's rows: bit-for-bit on the fixed δ ruler absent an evaluator change, and under one every side is rescored alike. Why this family of stop rules: [`../research/landscape.md`](../research/landscape.md) § Why PoBB's family and not another. The fatal-classification rule table: `domain/results_health.py::classify_result`.
