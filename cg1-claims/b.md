# CHANGELOG lines 76-139, checked against v0.9.2 (old) and HEAD 276af8ceb (new)

Paths are under promptpotter/ unless they start with webapp/ or docs/. `AO` = application/optimizers, `AS` = assets/optimizers. A path with no line number was read, its line not recorded.

| line | title | v0.9.2 says | here says | verdict |
|---|---|---|---|---|
| 76 | read verb --help | own `help=` texts, presentation/cli/main.py:86-110 | help = the input model's docstring, main.py:696-705 | KEEP, marginal (INTERNAL-ish: no behaviour changes) |
| 77 | evaluator map, graded_parts | `scoring:` (assets/datasets/defaults.yaml; application/scoring/formula/compiler.py ~440) | defaults.yaml:12-23, domain/evaluator.py | KEEP |
| 78 | matcher picker, weight dials gone; lens spelling | webapp/components/criterion/Criterion.tsx:49-168, IngestConversation.tsx:317-323; lens `score:<formula>` | Criterion.tsx:21; application/read_params.py:700; domain/cycle_paths.py:108 | KEEP |
| 79 | fixed labels: committed label | last bold span; unbolded reply out of form (matchers.py `_label_match`/`_em_match`) | shared/answer_text.py:88, matchers.py `_CLOSED_READS` | KEEP; UNSURE on the last sentence (banked answers regraded): not checked, and for v0.9.2 data moot after the reset |
| 80 | no example answer | matchers.py:398 "e.g. **TRUE**.", :462 "'#### 42'." | matchers.py:507 | CORRECT: drop "so its cells are measured again" (reset drops v0.9.2 answers) |
| 81 | part unit follows values | matchers.py `fitness_scale_of` | same fact as 118 | CUT (duplicate of 118) |
| 82 | mean_latency/cost/tokens | keys `latency`,`cost`,`tokens`, scoreable rows only, domain/fitness_fold.py:259 | defaults.yaml:14-16 | KEEP |
| 83 | node_recall[..], cache_hit_rate[..] | `source_recall`/`candidate_recall`/`cache_hit_rate`, fitness_fold.py:226-240 | defaults.yaml:21-22 | KEEP |
| 84 | judges never share a ruler | already: domain/judges.py:74-83, pipeline_resolve.py:446, bench/difficulty.py:114 | same | CUT (v0.9.2 had it) |
| 85 | self-opt cells measured again | - | reset drops all | CUT (moot) |
| 86 | no `kind:` line | `kind: seat`, domain/l4/cells.py:24; a moved panel was only reported (`panel_moved`, records/run_wiring.py:169, readout.py:251-256) | initialization/mint.py:304-330 refuses `rows_moved` | CORRECT: keep sentences 1 and 3, drop sentence 2 (reset drops campaigns) |
| 87 | behaviour key | assets/behaviour_keys.json existed | - | CUT (INTERNAL; "no stored result voided" is moot with the reset) |
| 88 | arms-gate candidate refused later | arm refusal banked on the cell: application/inner/spawn.py:265-269 -> CellFaultError | spawn.py:173-175 REFUSED_BY[arm.author]; operator's = OperatorInputError, stops | KEEP |
| 89 | `f(**x)` refused | AST admitted it | compiler.py:219-220 | CUT (INTERNAL) |
| 90 | fitness leaving 0-1 refused | silently clamped, compiler.py:330 | compiler.py:1248-1251 | KEEP |
| 91 | several roots | cli/main.py:97,461 head-to-head, price-head-to-head | domain/command_payloads.py:591, main.py:432-447 | KEEP |
| 92 | page shows change as written | pages already moved by `GET /feed`, no page polled (webapp/lib/CLAUDE.md:36); the server looked every 2 s (application/cycle_reads.py:52,371) and every 0.5 s for the event tail (:51,213) | woken by the write (inotify, infrastructure/store/io.py:1091), feed sends at least 2 s apart (cycle_reads.py:53,390-400) | CORRECT |
| 93 | Leader: change under any metric | only scored rows were paired, evidence/comparison.py:168-169 | `_pairwise(rows, ...)` in comparison.py | KEEP |
| 94 | upgrade refuses under a live run | already for update.sh:97,115 and land-data; landing.py:640,798 | landing.py:521 every start | CORRECT |
| 95 | campaign keeps its defaults | resume folded current defaults, domain/campaign.py:152-164, config_map.py:81 | pin gone (c6ee763c7) | KEEP |
| 96 | temperature above 2 | domain/campaign.py:69 le=2.0 | domain/campaign.py:82 le=2.0; DeterminismClamp(temperature=2.5) raises | CUT (FALSE at HEAD) |
| 97 | origin.yaml text on every node | origin_layer took any dict, dataset_access.py ~262 | `dict[str, dict[str, str]]` | KEEP |
| 98 | dataset.yaml sections closed | card title+summary already required, dataset_access.py ~160 | DefinitionLayer StrictModel | CORRECT |
| 99 | no migration | `reset` verb main.py:578; maintenance/steps.py; `land-data --reset` already there | gone | KEEP |
| 100 | narrowing an absent node | ignored, domain/pipeline_schema.py:1335 | pipeline_resolve.py:595-600 | KEEP |
| 101 | self-opt candidate drawing too many rows | panel already refused (spawn.py:240, tasks.py:252); outer arms had no row lever | spawn.py:173, no shipped lever changes rows | CUT (INTERNAL) |
| 102 | self-opt reads inner optimizers | already rounds, arms, lifts, elections: application/inner/transcript.py:67-105 | transcript.py:151,209 | CORRECT |
| 103 | connector one key table | a judge-name clash was already refused, scoring/evaluators.py | one table | CUT (INTERNAL) |
| 104 | judge is a call in a part | `judges:` campaign_config.py:344; judge in answer key, wiring.py:237-258 | part | KEEP |
| 105 | evidence/verify addresses | `candidate:...;in=`, domain/cycle_paths.py:148,220 | address only | CORRECT: drop the clause from "and run data whose command log" (moot) |
| 106 | host door lists no resources | mcp/server.py:223-250 | server.py:292-314 still lists the page `run` | CORRECT |
| 107 | elects_on CAPO/GEPA/LEVI | hard-coded ClassVars fitness/composite/composite | capo/members.py:281, gepa/members.py:228; manifests | KEEP |
| 108 | beaten_on, stages | length_penalty 0.05; bar parent, thresholds [] | AS capo, gepa | KEEP |
| 109 | crown is a text | Literal, domain/crowning_bar.py | AS/potter:140 | KEEP |
| 110 | potter elects_on | none | AS/potter:139 | KEEP; UNSURE on "refused with the lines to change" |
| 111 | pool_parent needs e_process | refused only beside sign_test, inert under paired_point, AO/potter/knobs.py:167-181 | knobs.py:191 | KEEP |
| 112 | cuts_on, bound_on | no such knobs | AS/potter:117-119 | KEEP |
| 113 | all-right prompt marked no theta | on verdicts, domain/cell_fold.py:71, ruler.py:195 | on the composite's part, ruler.py:18,207 | KEEP |
| 114 | crowned_at | crowned_on domain/round.py:78 | round.py:62 | CUT (INTERNAL record field; an API note at most) |
| 115 | unfound quote | dropped, CITATION_NOT_IN_PANEL, potter validators.py:61-107 | scored | KEEP |
| 116 | LEVI descriptors | [target_prompt_chars, cell_objectives] | AS/levi | KEEP |
| 117 | column marked by elected part | elects_on already served, webapp lineage-tree.ts:253-390 | headline-stats.ts:4-10 | KEEP, marginal; fold into 107/110 |
| 118 | grade's unit | rate only where the formula is one matcher call, rr/list_rr included | by values | KEEP |
| 119 | token column `?` | HeadToHeadVerdict.tsx:113 | :192 | KEEP; say "the comparison's" (no head-to-head any more) |
| 120 | dollar cap with unknown figure | read | read | KEEP |
| 121 | field misses | `_miss_outcome` shows none | panels.py:531 | KEEP |
| 122 | transcript_rounds | earlier_runs false, AS/potter:81,141 | AS/potter:82,159 | KEEP |
| 123 | fixed labels ask for a label | em_match form with the example | `_CLOSED_FORM` | KEEP |
| 124 | seat graded as its dataset | `scoring` required in inner_campaign, inner/tasks.py ~108 | tasks.py:107-112 | KEEP |
| 125 | race in step | AS/potter:115-116 per_round, rolling; epsilon 0.05 | :122-123 per_candidate, batch; epsilon 0.05; docs/methods/candidate-elimination.md:131-138 | CORRECT (last sentence) |
| 126 | earlier results measured again | - | - | CUT (moot after reset) |
| 127 | less bookkeeping | - | docs/specs/code-debt-cleanup.md R37, commits ff49adea7, 2cc015741 | CUT (INTERNAL, no figure); UNSURE, speed not measured |
| 128 | no longer pauses at each inner run | bench/line.py:733 `_pair_origins` on every pass | line.py:761-762 not on an inner run | KEEP |
| 129 | per-label rights | answer tallies only | `_class_lines` (12 labels), `_classes_moved` (5) | KEEP |
| 130 | how a candidate lost | "eliminated short of its set" | panels.py:902 | KEEP |
| 131 | shared words | REPEAT_VARIANT, potter validators.py:211-275 | only no-op/duplicate | KEEP; UNSURE on "3 of 1,224" (in no doc or code) |
| 132 | failing samples whole | bundle.py:85,91 MISS_QUERY_CAP 100, MISS_ROWS_CAP 20 | bundle.py:73,87: 1,200 chars, 8,000 in all | CORRECT |
| 133 | terminal names score by its part | columns "Fitness"/"Composite", views/render/primitives.py:214-215, phase.py:121 | tables, composite line and evidence named by part; a candidate's box still `fitness` (candidate.py:87), INIT `origin fitness=` (ansi.py:69), `mean fitness` (answers.py:160) | CORRECT |
| 134 | gate cut prints what it read | no cells; reason cut at the 66-wide box, primitives.py:114-121 | readout.py:445-450, only a gate read over ONE arm = GEPA's (AO/race.py:483-534); CAPO's race never | CORRECT |
| 135 | uncontrolled comparison | had its OWN family, corrected p and q; never weakened the controlled, evidence/head_to_head.py:548-560 | head_to_head.py:770-778, no family | CORRECT |
| 137 | draft edit widens a list | narrowing stated over the declared layer, draft_patch.py:101-104; ticks equal to it stated nothing | over the layers below, draft_patch.py | KEEP |
| 138 | closed setting on a fork | NodeConfigEditor.tsx:476,478 "Reopen it on a fork." | "A fork cannot reopen it; a new campaign can search it." | KEEP |
| 139 | asked to think, did not | no such text | domain/narration.py:559-563 "asked to think at {effort}, did not", "reasoning not reported" | KEEP |

## Knob and default differences, v0.9.2 -> here

| where | v0.9.2 | here |
|---|---|---|
| defaults.yaml grading | `scoring: label_match(predicted, ground_truth)` | `evaluator:` map: fitness = clamp(label_match(predicted, ground_truth)), mean_latency, mean_cost, mean_tokens, error_rate, degraded_rate, mean_retrieval_shortfall, recall_at (k in [1, 5]), node_recall, cache_hit_rate |
| defaults.yaml graded_parts | none | fitness: fitness, composite: objective, hit: hit (`objective`, where unwritten, is the fitness text, compiler.py:931) |
| defaults.yaml dataset_split.validation | none | 0 |
| potter pobb.shape | per_round | per_candidate |
| potter pobb.dispatch | rolling | batch |
| potter pobb.cuts_on | none | p_best(objective, over=entrants) |
| potter pobb.bound_on | none | e_process(fitness, over=racing) |
| potter pobb unchanged | epsilon 0.05, epsilon_floor 0.05, stops_on p_best, row_choice informative, refit per_decision, read_order launch | same |
| potter paired_election.crown | paired_point | lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted) |
| potter paired_election.elects_on | none | fitness |
| potter paired_election unchanged | admission 0.85, next_parent not_lost, pool_parent false | same |
| potter l1_generate, l1_critique | earlier_runs: false | transcript_rounds: 0 (transcripts 3, transcript_chars 2200 unchanged) |
| potter param_keys (levers of an outer run) | none | l1_generate [output_schema_field_names, transcript_rounds, transcript_chars]; pobb [epsilon, stops_on]; paired_election [crown, next_parent]; l1_critique, l2_context, l3_plan [layout] |
| capo capo_init.length_penalty | 0.05 | gone |
| capo paired_t.beaten_on | none | outscored_p(fitness - 0.05 * target_prompt_chars / max(target_prompt_chars, rows=initial), over=rival); alpha 0.2 unchanged |
| capo population.elects_on | hard-coded fitness | fitness |
| capo-pobb | inherits epsilon 0.05, epsilon_floor 0.05; shape per_candidate, dispatch batch, row_choice random | states both epsilons, same values; the rest same; length_penalty out of `main` |
| gepa minibatch_gate | bar: parent, thresholds: [] | stages: ["lift(objective, over=parent) > 0"] |
| gepa pareto.elects_on | hard-coded composite | objective |
| levi map_elites.elects_on | hard-coded composite | objective |
| levi map_elites.descriptors | [target_prompt_chars, cell_objectives] | ["average(target_prompt_chars)", objective] |

Prompt texts of l1_generate and l1_critique (potter) and GEPA's reflection prompt (`{{reply_form}}`) changed too.
Research panel research/datasets/promptpotter-self/family.yaml (not packaged): outer budget usd 5.0 -> 2.5, rounds 4 -> 2; inner rounds 4 -> 3; inner bench 100 -> 150, tolerance 10 -> 15; sp_budget_round 6 -> strata: dataset; inner `scoring` gone; pobb epsilon_floor 0.05 stated.
