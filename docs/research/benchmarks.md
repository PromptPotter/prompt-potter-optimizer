# Benchmark Methodology

What we measure on, the bar a dataset passes, and what a number may claim. Model pins and selection
criteria are [`../operations/datasets.md`](../operations/datasets.md)'s; the BBEH head-to-head
protocol is [`../../paper/bbeh-comparison/README.md`](../../paper/bbeh-comparison/README.md) § The
protocol's; peers are [`landscape.md`](landscape.md)'s.

> **Nothing here is a result.** Every origin figure is an admission screen; no head-to-head number is
> published while the peers and PromptPotter do not call the same model. The roster is a dated
> screening log, not a scoreboard.

## The admission bar — `gpt-oss-20b` must not already solve it

Every candidate is screened against **`openai/gpt-oss-20b @ reasoning_effort: low`**, `temperature:
0.0`, 30 rows of origin passes — the cheapest model a campaign ships on. Rows dated 2026-10-14/15 were
screened under `meta-llama/llama-3.1-8b-instruct` (then L4's cheap solver) as well; the verdict
names the solver.

- **Saturated** = near ceiling, so every optimizer ties. A saturated dataset is not tested, so **an
  absent dataset is usually saturated, not overlooked**.
- **A low score is not admission either** — near zero has no reachable headroom.
- **The band — an origin with room to climb above its floor — is an approximate, unproven estimate: a lower origin is better, but one at 60–70% still
  leaves room to climb** (operator, 2026-11-10).
- **Floor** = the best constant answer on the same rows. A seat needs a settled gap over the floor
  ([`../operations/datasets.md`](../operations/datasets.md) § Selection criteria, 1b); the origin
  round serves it, paired (`domain/scoring.py::constant_answer`).
- Literature anchors from older proxies **underpredict `gpt-oss-20b @ low` by 10–20pp**; bias every
  sub-20B prior upward. Headroom admits a dataset, never ranks it
  ([`external-constraints.md`](external-constraints.md) § L4).

## Order of use

| # | Dataset | Role |
|---|---|---|
| 1 | **BBEH** | Headline; carries the head-to-head. Its 28% was measured at `gpt-oss-20b @ low`, **not the model the dataset runs** — re-measure before quoting. The wrong *iteration* target: at the bar every cycle ties at noise. |
| 2 | **HotpotQA** | `hotpotqa`, distractor validation, `em_match`; MIPROv2 / GEPA / adv-CoT all use it. |
| 3 | **AIME 2025** | 30% at origin, wired; 30 problems, no split. |
| 4 | **Chess puzzles (imec)** | Candidate, **not wired, unmeasured at the bar**: 1,118 Lichess puzzles, 559 / 559 split, exact match on the move ([arXiv 2610.00416](https://arxiv.org/abs/2610.00416), [repo](https://github.com/imec-ailabs/Automatic-Prompt-Optimization-with-Chess), Apache-2.0 / CC0). Six DSPy optimizers published on that split across eight models, `gpt-oss-20b` not among them, so the risk is the floor. |
| — | **`justlogic/d234`** | The **focus instrument** — the optimizer's own behaviour, round over round. |
| — | **`justlogic/d234-held`** | The head-to-head's bench instrument (`justlogic/d234-held/README.md`). |
| — | **`reactome-typeql-42`** | TypeDB's query-writing benchmark under their harness; outside the head-to-head. |
| — | **GSM8K** | **Saturated at the bar** (90–100% on 30 rows under `gpt-oss-20b` and `-120b`); CAPO's 78.1 → 93.7 is a 7B-class solver's home turf. `gsm_hard` is the seat. |

## Every dataset we measured

One row per dataset: origin at the bar / on the 8B (floor), verdict. What a campaign on a seat then
did is the campaign tree's `readout.log` and `evidence`; earlier rows are
`git log -p -- docs/research/benchmarks.md`.

| Dataset | Origin | Verdict |
|---|---|---|
| `gsm_hard` | 57% bar · 37% 8B (floor 3%) | ✅ pool seat under both |
| `hotpotqa` distractor | 60% bar · 27% 8B (floor 3%) | ✅ pool seat under both; bar reading on the band's top edge |
| `hotpotqa-closedbook` | 14% bench | ❌ no paragraphs, no retriever: 82% of misses are missing knowledge; the best literature arm reached 0.21 |
| `hotpotqa-gepa` (GEPA's cut, gold + 8 distractors) | 0.625 (floor 0.100) | ❌ near GEPA's *optimized* 69.00, not its 38.00 baseline: supplied paragraphs remove the retrieval half |
| `logic-fld` (`hitachi-nlp/FLD.v2`) | 60% bar · 55% llama (floor 43%; hedge 68%) | ✅ nearest JustLogic twin, with the hedge-to-UNKNOWN lever |
| `logic-proverqa` (`opendatalab/ProverQA` hard) | 58% bar · 43% llama (floor 43%; hedge 70%) | ✅ candidates move the panel 0.10–0.25 on both |
| `logic-logicnli` (`tasksource/LogicNLI`) | 70% bar · 15% llama | 🟡 top edge at the bar; llama has the headroom — a one-round 20-row lead did not carry to held-out rows |
| `logic-proofwriter` (`tasksource/proofwriter`) | 98% bar · 40% llama | 🟡 in band on llama; ❌ at the bar (mostly depth 0) — screen a depth ≥ 3 cut |
| `bbh/word_sorting` · `instruction-induction` | 73% / 80% bar · 40% / 57% 8B · 0.467 / 0.500 `ministral-8b` | ✅ 8B seats; in band on both 8Bs — the cross-solver transfer pair |
| `bbh/multistep_arithmetic_two` · `mgsm/te` · `arc_challenge` | 100% / 83% / 97% bar · 60% / 57% / 60% 8B | ✅ 8B pool seats (`mgsm/sw`, `/bn`, `/th` above band) |
| `trec` · `bbh/salient_translation_error_detection` | 77% / 63% bar · 60% / — 8B | ✅ held-out bench seats (`trec` on the 8B, salient at the bar) — graded, never drawn |
| `planbench-bw-t1` · `naturalplan-meeting` | 33% / 60% bar (floors 3%) · 0% 8B (invalid plans) | ✅ pool seat / held-out bench seat at the bar |
| `bigbench/word_unscrambling` · `legalbench-function_of_decision_section` | 40% / 47% bar · 20% / 47% 8B | ✅ pool seats under both |
| `banking77` · `bigbench/operators` · `last-letters` · `wikitq` · `hi-tom` · `medmcqa` | 77 / 97 / 77 / 77 / 63 / 67% bar · 40 / 57 / 43 / 50 / 47 / 53% 8B | ✅ 8B pool seats; `banking77` on `gemma-3-4b` 0.51 → 0.59, not separated, misses are neighbour intents |
| `bbh-dyck` | 15–18% `mimo-v2.6-flash` / `mercury-2.5` (floor 13%) | 🟡 ONE-KEY: a stack procedure reaches 65%, potter finds it in round 1 (0.23 → 0.72) — a smoke test, never the main instrument |
| `legalbench-fods` | 53% / 45% mimo / mercury (floor 25%); 30% / 38% on 3–4B | 🟡 nearest MULTI-CLUSTER seat: seven confusable roles |
| Headroom screen, natural origin on mimo / mercury (2026-10-24) | `bbh-multistep-arithmetic`, `bbh-tracking-seven`, `clinc150`, `banking77` (mteb), `legalbench-abercrombie`, `last-letters`, `bbh-word-sorting` | ❌ above band — both solvers reason unprompted |
| BBEH mini | 28% bar · 0% 8B (floor 7%) · 44% `@ medium` · ~25% `@ high` | ✅ headline at the bar; ❌ 8B loops to the cap; 🟡 `medium` 1.8–220 s per sample; ❌ `high` exhausts the visible-token budget |
| `justlogic/d234` | 0.500–0.625 (floor 0.350); re-read off a noise floor (`origin_replicates: 3`) before quoting | ✅ focus instrument |
| `justlogic-d234-held` | 0.48–0.51 on 930–1,000 held-out rows | ✅ the instrument potter separates on (below) |
| `sealqa/longseal-12` | literature 26.3–33.0%, ceiling 39.4–44.7% (the bar cannot screen a judge-graded episode) | 🟡 templates only (`assets/panels/longseal/`): no definition reads them in the tree or its history; one harbor episode per cell |
| PlanBench `task_1` · NaturalPlan · MuSiQue · BoardgameQA `Main-depth3` | 36% · 36% macro · 60% (38% 3hop) · 64% | 🟡 PDDL validator needed · `meeting_planning`-only (43%) is the clean cut · 3hop held · class-collapse-recovery target |
| `bbh-geometric_shapes` · `bbh-logical_deduction_seven` · `bbh-tracking_shuffled_seven` · `bbh-dyck_languages` · `bbh-temporal_sequences` | 70–100% bar · 0–30% 8B, under their floors | ❌ |
| `ag_news` · `subj` · `aqua_rat` · `sst5` · `scone` · `counterfactual-arith` · `math-l5` · `boardgameqa-d3` · `lichess-puzzles` | above the bar, or on the floor on the 8B; `sst5` 37% (floor 33%); `lichess-puzzles` 10% (floor 3%) below band | ❌ |
| `tempreason-l1` · `clutrr` | 83% / 27% bar · 0% 8B | ❌ the 8B zero is a grading-shape miss |
| `medqa-usmle4` · `2wikimultihopqa` · `bigbench-matrixshapes` · `knights-knaves-p78` / `-p23` · `stepgame` · `bigbench-logic_grid_puzzle` · `iris` · `bigbench-presuppositions_as_nli` · `folio` | 60–100% bar · at or under the floor on the 8B | ❌ |
| MMLU-ProX Swahili · JustLogic d≥4 / d6–7 · PopQA · BoardgameQA d2/3 · ExploreToM · AR-LSAT · FOLIO · MuSR · SATBench · GSM8K | 36% · 52% / 44% · 44% · 60% · 68% · 72% · 80% · 81% · 100% · 90–100% | ❌ wrong axis · label-bias coast / `Uncertain` floor · memorization coast · class collapse · ceiling · saturated |
| IFBench · CRUXEval-O · MuSR (2-subtask) | — | ❌ not measurable |
| [`public-tasks/`](../../research/datasets/public-tasks/README.md), `pool`: `vehicle-part` · `bill-area` · `question-type` · `news-section` · `workorder-urgency` · `tender-division` · `report-criterion` · `job-seniority` · `accident-defining-event` · `why-a-petition-was-refused` | not measured | 🟡 ordinary public tasks, defined 2026-12-25; may seat a campaign |
| `public-tasks/`, `proof`: `assistant-intent` · `wiki-class` · `cve-severity` · `answer-grade` · `symptom` · `defined-term` · `caller-request` · `museum-earliest-year` · `coin-moneyer-name` · `hurt-body-part` · `find-meeting-time` · `table-sum` · `maths-and-units` · `story-questions` · `relation-of-marked-nouns` · `clinic-talk-note-section` · `kind-of-text-edit` · `purpose-of-a-citation` · `kind-of-work-accident` · `food-class-of-a-description` | not measured | 🟡 put aside for a campaign's winner, never seated in a search |
| `clause-type` · `finance-topic` · `policy-answer` · `study-answer` | 87% · 2% · at the commonest answer's share · at the commonest answer's share, on a plain start prompt | ❌ left `public-tasks/` |

**Rejected without trial** — [`../operations/datasets.md`](../operations/datasets.md) § Rejected
without trial. An agent episode is a measured cell and an LLM-judge grade a banked observation, so a
*boundary* rejection there no longer holds.

**What the roster decided.**
- Potter's inner optimizer runs `minimax/minimax-m3.1-flash` (jl-optmodel-1, 2026-10-30): held-out
  **+0.073** [+0.001, +0.146] at **2.6 s** a call vs `qwen3.7-flash @ medium` +0.013 at 55 s — chosen
  on speed, the lift not separated (p 0.08); pinned to Together, since the `:nitro` host, whose the 2.6 s was,
  answered half of an outer `l1_generate` with a schema skeleton (`assets/model_catalogue.yaml`); neither was seen to
  think on that prompt. Every head-to-head arm runs it: one model, each peer's swap from its paper's a declared
  deviation ([`../../paper/notes/model-per-method.md`](../../paper/notes/model-per-method.md) holds the case against).
- `justlogic-d234-held` is where potter separates: **+0.130** [+0.100, +0.160] (h2h-1007, 1,000 rows);
  paired, Holm: LEVI − potter +0.096 (p < 0.001), GEPA ns, CAPO −0.107.
- `hotpotqa-closedbook` h2h-7 ($0.20 search per arm): potter **+0.050** [+0.007, +0.093], LEVI +0.040
  [−0.016, +0.096], CAPO −0.030.
- L4 inner cells: nothing separated; between-run SD 0.104 per pair, so ±0.05 needs ≈ 17 cells vs the
  5 a round draws; search θ predicts held-out lift weakly (Spearman ≈ 0.3).
- L4 panel C0 (`promptpotter-self/panel`, f589cbe9a, 2026-11-14, $0.24 billed): `composite_fitness`
  **0.533** over six cells, each cell's held-out lift on 20 rows: 0 on hotpotqa-distractor ×2 and
  justlogic-d234 ×2, +5 and +15 pts on legalbench-fods; in three legalbench-fods rounds L1 proposed
  only no-op variants. Re-measured on a3312e3e1 (cycle_524b6b54dcd5, $0.276 billed, $0.313
  incurred): **0.546** over six cells, held-out lift 0 / +2.5 on justlogic-d234, +10 / +15 on
  legalbench-fods, 0 / 0 on hotpotqa-distractor (mean +0.046); search θ +0.142. Re-measured on
  dcbb0f66e (cycle_d34546396419, $0.198 billed, $0.234 incurred): **0.518** over five of six cells,
  halted at the origin gate; held-out lift 0 / −1.3 on justlogic-d234, −5 on legalbench-fods, 0 / +15
  on hotpotqa-distractor (mean +0.017); θ +0.052. The sixth cell (legalbench-fods seed 1) elected in
  two rounds and was excluded (roadmap § Optimizer tuning — the standing board, item 4), so this
  reading covers a different cell set from the two above and is not comparable.
- L4 `run` C0 (`promptpotter-self.run__265c4d`, e8d97499f, 2026-11-18, rounds 0–2, $2.06 billed):
  **the inner search delivers no held-out lift, so no optimizer prompt can be ranked on it.** Of 45
  inner runs (inner tree `inner_978bb669adfac9d8`, a fork counted once), 25 adopted; an adoption's
  20-row bench delta is **+0.004** (SD 0.107, SE 0.021; 10 above the origin, 11 below, 4 equal),
  and the SD is the 20-row bench's own sampling noise at ~23% discordant rows. Every arm's per-run
  mean sits in [−0.050, +0.050]; round 1's best, +0.200 ± 0.443 logits, cleared nothing. The inner
  gate adopts at 1.1–2.0 SE (`won on θ lift +0.343 logits, se 0.250`), the best of up to 12 looks
  (3 variants × 4 rounds), so on these seats a winner is a draw. A no-adoption seat scores 0.50 and the
  origin panel reads 0.49: on this measurand the optimizer equals one that never adopts.
- L4 known-sign check (`promptpotter-self.dyck__2bd880`, cycle_4ec5c80c24a4, bfd0d772b, 2026-11-18,
  `arm_gate: author`, $0.768 billed): two hand-written `l1_generate` arms on the `bbh-dyck` seats, a
  positive arm (stack procedures) and a crippled control (L1 may only reword). Bar fixed with only
  s2 read: mean(positive − crippled) raw held-out lift (the inner 20-row bench; a clip at fit 1.00
  counts +50) ≥ +10 pts AND ≥ 4 seats > 0. **Mean leg met, count leg NOT: +17.2, 3 of 4, n=4**
  (s1 +12.5, s2 +23.8, s3 +32.5, s4 0.0; s0, dead on the per-round ruler, apart). Two cells were
  re-asked after infra losses (the gate collision; a 504 that cut the inner run) under a rule fixed
  before the last cell landed, whose ruler had to match the round's: the re-asked positive s5 elected
  its inner rounds 2–4 on ruler v1125, every other round-1 cell on v1087 (the resume re-opened the
  round on the live ruler; cloud `l4-valid`), a warmer ruler that favours it, so it is out by that
  rule. Counted anyway it reads +19.5, 4 of 5 (s5 +28.8). Across rounds, on different rulers, the
  s1–s5 mean lift reads origin 0.30 (round 0, v1052), positive 0.29, crippled 0.09; the election HELD (positive θ −0.078
  ± 0.609 vs the origin). The instrument reads a broken optimizer prompt's sign on a one-key smoke
  seat; the positive arm does not beat the origin. Read again by early rounds (free, the same 20
  banked inner ledgers): a cell's level after inner rounds 0–4 is its last adoption's 20-row bench
  fitness, its area Σ(level − origin). Over s1–s4 (s5 out, by the same ruler rule) the origin's
  area averages 1.03 and 4 of 4 cells reach 0.5 (in rounds 1, 4, 3, 3), the positive arm 1.08 and
  2 of 4, the crippled 0.34 and 0 of 4; positive − crippled +0.74, 3 of 4 above 0 (with s5: +0.82,
  4 of 5). The early-round reading carries the same sign as the held-out lift and, like it, does
  not separate the positive arm from the origin.
- Inner headroom probes (2026-11-18, one hand-written target arm per dataset, written before any row
  was read, inside potter's 800-char `length_budget`, `arm_gate: author`, 100 paired rows):
  `hotpotqa-distractor__3b0221` (shortest-span arm) **40% vs 40%** on search, θ +0.075 ± 0.339; 55 of
  its 130 distinct misses are sentence or cut-off replies, which `answer_format` (never L1's) governs.
  `legalbench-fods__985e9c` (label-definition arm) **40% vs 30%** on search (θ +1.376 ± 0.458,
  selected) but **49% vs 49%** on 100 held-out rows (`held-out`): 10 rows won exactly where aimed
  (Decree/Conclusion 5, Facts/Procedural History 3), 10 lost elsewhere. The draw was blind
  (no crown had moved the line off its origin); the search split read harder
  (origin 39% on 164 rows, 30% on the arm's 100) than the bench (49%). The edit won ~20% of the
  parent's misses on both splits and lost 10% of its hits on search, 20% on the bench: pooled over
  200 paired rows 23 wins / 13 losses, ≈ +5 ± 3 pts. Each probe is one arm (a lower bound on
  headroom); hotpotqa was not graded held-out; justlogic is unprobed. A well-aimed edit's ~5 pts sits
  under the 20-row inner bench's ~10-pt SD: these seats offer too little reachable headroom for
  the bench to read, before any optimizer prompt is compared.
- Seat screens, same method (2026-11-18 evening, `--max-rounds 1`, `sp_budget_round=100`, one arm in
  `<scratch>/screen/<ds>.yaml`): `logic-fld__0aba75` (`gpt-oss-20b@low`; two-direction derivation
  arm) parent **63% vs 57%** on 100 paired search rows, θ +0.010 ± 0.555, $0.026 billed: this arm
  found no lift (one arm, a lower bound). `banking77__1101ce` (`gemma-3-4b`; object-then-state
  arm) parent **52%** on 100; the arm is unread: it was cut `broken` at row 18 (9 of 18 hit) by ONE
  empty answer, which `results_health.py` grades fatal on one sighting (cloud `small-6`). Prose
  replies instead of a label come from both prompts (the parent's too), a 4B format miss; $0.005.
  Re-read on `small-6` (`banking77__6cae77`, 2975f7225, the empty answer graded a miss): arm
  **55% vs parent 50%** on 100 paired search rows (+5.0 pts raw), θ lift −0.407 ± 0.727 logits
  (θ leaves rows out), not elected; $0.008, 17% replayed. A reachable gain of ~5 pts under its own
  noise: not a mid-band seat on this solver. `logic-logicnli__e7b7f5` (`llama-3.1-8b-instruct`;
  2975f7225) origin 22% on 40, parent **15% vs arm 6%** on 100 paired, θ lift −0.865 ± 1.441, both
  under the 30% constant-answer floor (always `contradiction`); most misses are prose, not a label,
  which `answer_format` owns: disqualified on this solver, $0.035. `logic-proverqa__c4ea6f`
  (`llama-3.1-8b-instruct`; forward-chaining both-directions arm) origin 30% on 40, parent **42% vs
  arm 24%** on 100 paired search rows (−18 pts, θ −1.03 ± 0.78, eliminated `p_best` 4.6%), $0.014.
  Split per candidate (`<scratch>/screen/split.py` over each ledger's `sample_scored`), a label-shaped
  reply's accuracy apart from the share that lands a label: proverqa's −18 is the token cap (34% of
  the arm's replies cut at 1,536, parent 0%), equal 43% vs 43% among labels; its headroom is the
  uncertain class (36% of rows, the parent hits 2 of 36). logicnli's 8B is cap-bound on both prompts
  (cut 36% parent, 68% arm; 28% vs 19% among labels). banking77 lands labels alike (88% / 87%) and
  the arm's +6 holds among them (57% → 63%). logic-fld lands every label: its −6 is reasoning.
  proverqa round 2 (a decision-rule arm written after that split, reasoning bounded to five lines):
  **26% vs parent 31%** on a fresh 100 (θ −0.18 ± 0.61), 32% vs 32% among labels; it moved answers
  from false to uncertain (uncertain hits 1 → 4 of 40, false 18 → 5 of 35): the 8B cannot tell the
  two apart, and a prompt shifts the boundary, not the discrimination. The parent read 42% and 31%
  on two 100-row draws. Not a seat on this solver; $0.024. A
  seat where a reasoning edit runs into the cap punishes potter's own variants too, so a screen
  reads the label-shaped share per candidate before the seat is crowned.
  The same seat on a reasoner (`logic-proverqa-oss__4e1652`, `gpt-oss-20b@low`, 8,000 tokens; the
  round-1 arm) lands every label (cut ≤ 1%): origin 40% on 40, arm **54% vs parent 44%** on 100
  paired search rows (+10.0 [+1.3, +18.7], θ +0.964 ± 0.624, selected), but **51% vs 49%** on 100
  held-out rows (`held-out`), $0.050 with the bench pass. The arm gains false and uncertain on both
  splits (search 11 → 14 and 25 → 30, held-out 13 → 15 and 28 → 31) and loses true on held-out
  (8 → 5 of 26); the reasoner's weak class is true (~31% hit), not uncertain. Pooled over 200 rows
  ≈ +6: the same ~5-pt reach as legalbench-fods. `last-letters-8b__7c5213` (`last-letters` on
  `llama-3.1-8b-instruct`, a letter-by-letter spelling arm): origin 42% on 40, the arm cut at row 24
  with 1 hit in two rounds, its answer line copying the hyphenated spelling (`Y-H-E-H` for `yheh`);
  pinning the answer line to joined lowercase left the hyphens and lost letters too (~3 of 10 right
  by content). The 8B carries neither the procedure nor the format: not a seat, $0.01.
  `bbh-multistep-arithmetic-8b__4f77c9` (`multistep_arithmetic_two` on `llama-3.1-8b-instruct`; the
  8B already writes PEMDAS steps unprompted and loses a sign or an operator when it splits the
  expression into sub-results; arm: innermost group first, the whole expression rewritten each step):
  origin 60% on 40, arm **78%** on the same 40 (+17.5), **75% vs parent 59%** on 100 paired search
  rows (+16, selected), **70% vs 61%** on 100 held-out rows (+9.0 [−2.7, +20.7], p 0.13), $0.006 for
  the search. Every split agrees in sign; held-out is under the +10 bar fixed before the arm ran,
  and the 250 BBH rows are all spent (150 search, 100 held out). The bar cannot resolve this call: a
  100-row held-out lift has SE ≈ 6, so a true +10 passes half the time; a bar is a CI lower bound or
  a power figure, never a point. One hand-written arm bounds a seat's reach from below, so "not a
  seat" on these rows reads "not on this arm and solver"; 3 min and cents a round. The delivered
  leg on the same seat (default potter, 3 rounds): on its default 20-row race
  (`__908474`, $0.023) no arm cleared the parent (best θ lift +0.43 ± 0.67; round 3's best two at
  65% vs 55% on 20 rows), every candidate an `instruction` sign patch, two restating one hypothesis;
  on a 100-row race (`__9b0316`, `sp_budget_round=100`, $0.028) round 1 adopted (θ lift +1.11 ±
  0.60; 68% vs parent 54% on 100; the runner-up at 74% wrote the innermost-group procedure into
  `instruction`) and round 3 again (+0.98 ± 0.34; 80% vs 63%), its pick **74% vs 61% held out,
  +13.0 [+1.1, +24.9], p 0.03** — above the authored arm, on the third read of those 100 rows.
  Resampling the authored arm's 200 paired rows (+0.56 logits ± 0.21, independent-binomial SE)
  under the adoption bar: a 20-row race clears z ≥ 1.5 21% of draws, 40 rows 33%, 100 rows 70%. On
  one run per width, the race's width decided whether the search delivered on this +10–15-pt seat;
  L4's inner race is 40 rows (`family.yaml`). At that geometry (L4 round 0, origin prompts, seeds
  1–6; `promptpotter-self/multistep`), potter delivers raw held-out **+1.9 ± 4.4** on the family's
  20-row bench (SD 10.8, 5 of 6 adopting) and **+5.2 ± 1.9** on a 100-row one (`multistep-bench100`,
  SD 4.6, $0.02 a cell): the 20-row bench's noise was most of the spread. Its 40-row inner races
  adopt a candidate about +12 to +23 above the parent and pass over some up to +17 above it. On this seat
  L4 is read on the 100-row bench. Two origin runs on the same thirteen seats
  (`multistep-wide`, seeds 1–6 and 8–14) deliver +7.3 and +4.4 (paired −3.0 ± 2.2): a cell's
  replicate SD is 5.6 against 6.9 across seats and runs, so a seed barely fixes what its inner
  run delivers, and a two-arm contrast on thirteen seats an arm has an SE of about 2.2 pts.
  One authored outer round on those seats (`promptpotter-self.multistep-wide__773fe8`, round 1,
  `l1_generate` arms on the origin, held-out lift per seat, paired against a null arm that adds
  one space; the analysis frozen before the cells): a **crippled** persona ("a careful copy
  editor") delivers **−4.5 [−7.7, −1.2]** vs null (exact sign-flip p 0.016): its inner search
  sits near a floor (lift 0 to +3 on every seat, SD 1.1, against null's 5.8), so the instrument
  resolves a harmful outer edit with its sign. The three generator-drafted edits (the outer
  operator made explicit, compact fixed-shape derivations, re-derivation from the raw expression)
  read −2.3, −2.9 and −0.4, each interval over 0 at Bonferroni-3 and reaching +2.5 to +5.5, and a
  generic positive arm (stack procedures cross-checked, from a dyck seat) −1.8 [−8.0, +4.5]. Null
  vs round 0's origin: +1.2 (SE 2.7 for two such noisy arms, so an 80%-power effect is about 8
  pts, more than the origin's whole delivered lift). A gain from these edits is unresolved at
  thirteen seats, not ruled out ($1.60 billed, $1.83 incurred; the null arm's served
  `held_out_lift` term, +5.5, is this read's).
  The same three arms as a **no-cut proposal matrix** (2026-11-19; each arm's banked inner
  candidates on the thirteen seats, every one on all 150 search rows, none cut, one ruler and one
  bar; `bbh-multistep-arithmetic-8b__8615e5`, `__b8bd9c`, `__b275f3`, 91 candidates, $0.36): the
  crippled arm reads **−4.17 ± 0.92 against mean(origin, null)** (t −4.5; the cells read −3.5,
  t −3.5) and origin vs null +1.9 ± 2.2, so the matrix ranks the known-sign pair as the cells do,
  at about their power (seat SD 8.0, the cells' ≈ 8). It costs about what a cell does ($0.155 an
  arm plus its generation, against $0.23) and runs no faster. Read post hoc, the crippled arm's
  candidates lift MORE on average than origin's or null's (+2.6, t 1.5) with nothing cut: what it
  loses is a candidate the bar crowns, not rows a cut took from it.
  `bbh-word-sorting-8b__423a03`
  (`word_sorting` on the 8B; arm: `bbh-word-sorting-cot`'s group-by-letter procedure with a count
  check): origin 42% on 40, arm **30% vs parent 40%** on 88 paired rows (cut, θ lift −0.49 ± 0.32);
  28% of the arm's replies hit the 1,536-token cap (parent 0%), and inside the procedure the 8B
  still mis-orders (`herpes him correspond seashore`): not a seat on this arm and solver, $0.007.
  None of the evening's seats offers the ≥ +10 held-out points a 20-row inner bench can read; only
  bbh-dyck does.
  At the Window A pin (inner bench 100 sealed rows, crown `sign_test`), `promptpotter-self/sort`
  (`bbh-word-sorting-8b`, seeds 1–6): C0 delivers on every seat, `held_out_lift` .17 to .37 (mean
  .26, $0.12). One authored outer round (`promptpotter-self.sort__f39615`, round 1, `l1_generate`
  arms, frozen analysis): a null arm (one line break) re-runs C0's method at a per-seat SD of
  **0.056** against C0. The known-sign arm edited `instruction` alone ("rephrase only") and read
  −0.016 [−0.063, +0.030]: its generator ignored the edit, so it never cut lift. Three wide arms,
  distinct-mechanism, method-over-form and the brief's own instruction, read +0.016, −0.008 and
  −0.014, every interval over 0 ($0.58, 30 cells, 44 min). On sixteen seats
  (`promptpotter-self/sort-wide`, `…__c89071`, $0.12), the copy-editor *persona* does not bind
  either. Its inner generator still wrote output contracts ("Reply with exactly one line… no
  preamble"), so the round stopped by its rule. The null arm read N − C0 **+0.004 ± 0.026**
  [−0.052, +0.059] at a per-seat SD of **0.104**. Seat lift is bimodal: about +0.25 where the inner
  crown keeps the contract fix every generator finds against an origin that fails on form, and
  exactly 0 where it keeps nothing (`nothing_kept`, one seat per arm). These seats therefore leave
  an optimizer prompt no headroom; a known-sign arm needs seats whose origin is already in form.
  `promptpotter-self/multistep-wide` at the same pin (`…__85f8c6`, C0 alone, $0.30, $0.021 a cell)
  delivers on 4 of 13 seats (+7.0, +5.5, +4.0, +0.5); the other nine read exactly 0, their crowns
  keeping nothing. Pre-pin, with `paired_point`, it delivered about +5 a seat. On both families a
  seat's lift is therefore the strict crown's keep-or-refuse call: an optimizer-prompt edit can
  move only the rate of crowns. The arms were not bought. On the nine zero seats the inner line
  stepped its parent one to three times, its search-row rate up +0.10 to +0.275 over C0 (in-sample,
  so partly the winner's curse; no moved parent is graded held-out). Each crown tests one round's
  leader against that round's parent on 40 rows, never against the adopted prompt, so small steps
  never add up to an adoption: the election is Window B's, which now goes first.
  **At the 600-row seats** (WB1c, 2026-12-10; draws of 120, bench 100 sealed), C0 on `promptpotter-self/trec`
  (`trec-coarse-8b`, 12 search seats) delivers about 3× the held-out lift of `promptpotter-self/multistep-gen`, which sat
  flat on 7 of 12 seats, so trec became the L4 instrument. Two authored rounds on it, with the analysis frozen first
  (`promptpotter-self.trec__783c6e`, cycle_856697b458b4; held-out lift per search seat, paired, exact sign-flip over
  12; $1.86 billed for both rounds, $2.14 incurred):
  - **The instrument resolves a known sign:** the crippled copy-editor arm K3 reads −7.8 pts against the null N
    (3/12 > 0, p 0.016), and −5.3 against the round-2 null (p 0.048).
  - **The replicate noise:** a null against the origin or another null reads −2.5 to +2.5, at a per-seat SD of 7.6
    to 8.6 pts. An effect smaller than about 6 pts is invisible at 12 seats.
  - **Neither wide arm lifts.** B (an edit that changes what the solver writes must keep the answer where the parent
    does) reads −2.3 against N (p 0.50). A2 (the citation is never the edit's own anchor) reads −2.3 against its
    same-round null N2 (p 0.28). A's first form, in `answer_format`, was refused before a cell: the outer cannot
    edit that field.
  - **A2's mechanism moved only partly:** `citation_not_in_panel` lines in the arms' inner rounds read A2 13, N2 22,
    N 19, B 53 and K3 75. They fell but did not reach 0, so the grounding refusals are not one instruction away from
    gone. B raising them was not predicted.
  - The election adopted N, the null, on a composite Δ of +0.016. A round's best read is therefore no evidence on its
    own at this noise.
- **The 8B seats by signal per dollar** (135 inner runs, 2026-12-24): `sql-complexity-8b`, `medmcqa-8b` and
  `banking77-8b`, then `bigbench-multistep-arithmetic-d22x4/8b`; `trec-fine-8b` carried little, `sharc-8b` and
  `wanli-8b` none.
- **Two parts of potter's prompts, each left out** (2026-12-24; 15 datasets × 3 seeds, paired by dataset and seed, the
  final score on unseen rows, ± the error over the datasets; solvers `llama-3.1-8b-instruct` and `gpt-oss-20b @ low`):
  - **What the parent already gets right** (a line per true label, the labels each tried arm won and lost, its replies
    out of form): a run without it ends 0.7 points lower ± 1.3, at the same 1.27 cents. No effect shown, so potter has none.
  - **Each failing row shown whole:** a run without it ends 3.3 points lower ± 1.4, so it stays.
- **L4's solver is `deepseek-v4.1-flash-1214` without thinking** (2026-12-24): of fourteen, in eighteen setups, the
  one that gains most per dollar from being told the rules. 38 small tasks with unwritten rules
  ([`unwritten-rules/`](../../research/datasets/unwritten-rules/README.md)) × 20 held-out rows, each answered under
  the start prompt and under one that tells the rules; one host a solver, temperature 0, no thinking but where
  `@ low`. The gain is what a better prompt can show, its square per dollar what a budget can resolve:

  | Solver | Right, plain → told | ¢ per 1,000 answers | Gain² per $, thousands |
  |---|---|---|---|
  | `deepseek-v4.1-flash-1214` at PrimaLabs (on two more hosts 42 → 87%, 43 → 86%; at Relace 0.60 ¢, 30.3) | 43 → 87% | 0.60 | 33.0 |
  | `hy4-flash` · `hy4.1-flash` | 47 → 92% · 48 → 93% | 0.73 · 0.74 | 27.8 · 27.3 |
  | `gpt-oss-20b @ low` · `gpt-oss-120b @ low` | 44 → 93% · 45 → 97% | 0.87 · 1.66 | 27.2 · 16.4 |
  | `glm-5.3-flash @ low` | 46 → 97% | 1.02 | 24.9 |
  | `qwen4-35b-a3b` · `qwen3.7-flash` | 46 → 88% · 45 → 85% | 0.95 · 1.30 | 19.3 · 12.2 |
  | `inkling-2-mini` · `solar-mini-4-5` | 40 → 74% · 43 → 74% | 0.75 · 0.84 | 16.0 · 11.9 |
  | `gemma-4-26b-a4b-it` | 44 → 91% | 1.47 | 15.0 |
  | `mistral-nemo` · `nemotron-3.5-lightning` | 40 → 57% · 38 → 55% | 0.42 · 0.52 | 6.4 · 5.5 |
  | `llama-3.1-8b-instruct` | 36 → 44% | 0.40 | 1.6 |

  - **Llama 3.1 8B left** because it hardly follows a rule it is told: +8.0 points (SE 3.5 over the sets), a twentieth of
    the first per dollar.
  - **An answer dearer than about 1 ¢ per 1,000 cannot win:** no gap is wide enough to pay for it.
  - **A host serves a cell only if it lists `temperature` among its parameters:** one that listed it nowhere answered a
    fixed seed differently.
  - **A price cap holds the host.** TermNorm reads no `route_order`, so a pin on its node held none: up to 30 hosts
    answered, at up to 8 times the cheapest price. It hands on `max_price`: at `{prompt: 0.021, completion: 0.101}` only
    the two cheapest answered, at $0.0000052 an answer.

## Protocol

**Two reference models, two jobs.** `gpt-oss-20b @ low` is the admission bar and focus-iteration
model; the head-to-head target, identical across every arm, is the bbeh-comparison README's.

**Tuning numbers and headline numbers do not mix.** Tuning runs at 50–100 samples, headlines at
200+; a small-sample tuning number never appears in a main results table.

## PEvol-Bench — the AC-grade bench definition (v1 draft)

PromptPotter is an Algorithm Configuration solver in prompt space (Hutter et al.). A credible AC bench
needs a pre-assembled canonical split, a compound-pipeline description, a population large enough for
a config / test split, and non-saturation for the *reference solver's* target model — procedurally
generated tasks with an unlimited test set are the ideal. **Nothing above is PEvol-Bench-grade.** v1
candidates: **MMLU-Pro** (~12k) for breadth, **MATH** (7,500 test) for depth, both above the 20b bar;
**LiveBench** the contamination-resistant watch item; the chess puzzles renewable.

## What we report

**Absolute accuracy** — `correct / total` on test, per (method, model). Its interval is paired and
clustered (arms differenced per cell, seeds averaged within it: `evidence` serves it as
`HeadToHead.contrasts`, Holm and BH across the matrix), exact or bootstrapped, with SNR per benchmark,
never a binomial SE; the Agentic Benchmark Checklist is filled and published as an appendix
([`external-constraints.md`](external-constraints.md) § The preprint).

Beside it, two round counts folded from the cycle's closes (`run_standing.py::round_clocks`): **`rounds_to_separable`** (first round whose
crown separates from the adopted on that round's draw) — quote this — and **`rounds_to_improved`** (first
round that crowned a winner on `lift > 0.0`, no interval). A claim not naming which it rests on is not
a result.

**No query denominator** — backend scoring is nearly all the wall clock and spend, so "per
optimization query" prices the cheap part. A head-to-head reports calls, tokens, dollars (with the
price table's date) and wall clock, on a holdout never used for tuning
([`external-constraints.md`](external-constraints.md) § Ranked, item 3, and § Cost reporting).

### The winner's own number is biased upward

Selection and estimation must not come from the same rows: the argmax of noisy means is optimistic,
and PoBB's data-dependent stopping compounds it. θ is no exemption — it corrects *which samples* were
scored, not *which candidate was chosen*.

**Published head-to-head figures are clean** (the bbeh-comparison README owns the split). **In-campaign
figures are not:** each round's levels, the round banner, the dashboard headline and `export.json`'s
fitness are read on the selecting rows; the clean number is the held-out bench set no optimizer node
sees ([`../architecture.md`](../architecture.md) § The bench score is not an optimizer's selection).

**The bench set is spent by reuse.** Every campaign kept or dropped off its headline is one adaptive
query against the same rows; each pass stamps the count and the headline serves its selection's. There is deliberately no once-only split — a
head-to-head needs every pick graded on ONE set; a new `run_seed` is the fresh holdout, and the count
says when one is due. [arXiv:2605.05973](https://arxiv.org/abs/2605.05973) corrects the curse
assuming a fixed shortlist and smooth selection, which PoBB's stopping strains — check its estimator
before adopting; the same stopping is why ε carries no anytime-valid guarantee
([`external-constraints.md`](external-constraints.md) § Ranked, item 2).
