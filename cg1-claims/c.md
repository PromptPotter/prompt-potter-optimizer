# Changelog lines 141-161 against v0.9.2 and HEAD 276af8ceb
Paths under `promptpotter/`. "generated" = docs/specs/*.generated.json, diffed in both trees. "ran" = executed offline in scratch homes.

## PART 1
line | title | v0.9.2 | here | verdict
---|---|---|---|---
143 | one `address` | generated OpenAPI: `/campaigns/{campaign_id}/cycles/{cycle_id}/…`, `?descend=`; ten cycle bodies with campaign_id+cycle_id+descend; ActiveSessionResponse.hop | `/cycles/{address}/…`, `address` in those bodies | CORRECT: only what names a CYCLE. Campaign acts and routes still take `campaign_id` (archive, unarchive, delete, edit-campaign, held-out; GET /campaigns/{campaign_id}/config-map, /pipeline, /storage), and answers still carry campaign_id/cycle_id. `hop` was an object {campaign_id, cycle_id}; `address` is one string. The MCP tools' arguments changed the same way.
144 | arms are roots | both routes, StartCheckinPayload.head_to_head, LaunchedJob.arm | roots/into, POST /start-preview, label | KEEP. Omits: mint-campaign takes `roots`/`into` too; the draft start-preview body lost `arms`, `head_to_head`, `head_to_head_id`
145 | codes | shared/errors.py:137,143,152; campaign_store.py:355, preflight.py:178, mint.py:360,367,435 | campaign_store.py:485, preflight.py:185, mint.py:535,541,651, commands/campaign_acts.py:126,132,141 | KEEP
146 | scorer_id | on BenchPass, BenchSet, Evidence, NoiseFloorPass, ReadBench, UnreadBench, VerifyPass, VerifyReading, Measurand; RulerScope.scorer | evaluator_id on the first eight; Measurand.parts; RulerScope.part | CORRECT: not "every answer". On a lift's measurand `scorer_id` is GONE, `parts` (a map) stands there; a ruler's `scorer` is `part`; the guard difference value `scorer_id` is `evaluator_id`
147 | dashboard formula | served_dashboard.py:273-274,628,690-691; dashboard_fold.py:241 | dashboard_fold.py:263 | KEEP
148 | three renames | fitness_terms = map {name: number} | criterion_reads = one string, domain/arm_reading.py:182,253-255 | CORRECT: the last two are renames; `criterion_reads` replaces `fitness_terms` and is one text (empty if none), not a map of numbers. A refused row also changed: {head_to_head_id, arm_key, command_id, refusal, said} -> {campaign, label, command_id, refusal, said}
149 | three gone | pipeline_responses.py:163,440; variance sd fields | absent; evidence/comparison.py:125-136 keeps `*_text` | KEEP
150 | machine-status | machine_status.py:67,134-154; `ceiling` existed | machine_status.py:165,203,209 | KEEP; omits that a refused row's `released_at` is gone (its time is only inside `label`)
151 | event kinds | run_wiring.py:125 | run_wiring.py:130 | CORRECT (incomplete): `send_admitted` is a second new kind (domain/records/money.py:398)
152 | search split code | head_to_head_price.py:319; search_split_below_round mint.py:109 | preflight.py:102; retired at errors.py:183 | KEEP. v0.9.2 gave the old code only when pricing a head-to-head
153 | draft `held` | top-level created_at, sample_preview, field_provenance, origin_prompts, raw_task_description, column_query, column_ground_truth, headers, n_samples, slug | HeldDraft | KEEP; omits: draft `criterion` and `scoring_matchers` gone, `proposals`, `fixed_answers` new
154 | stream since | since+landing | event_stream.py:19, cycle_reads.py:231 | KEEP
155 | run_roots | embedded_run.py:145 run_head_to_head(dataset_name, campaign_config, request: HeadToHeadRequest, *, stores, readout_sink) | embedded_run.py:159 run_roots(start: MintCampaignPayload, *, stores, program=None, rows=None, readout_sink) | CORRECT: not a rename. It takes one MintCampaignPayload holding `roots`; answers (label, Session, CycleResult) triples
156 | measurement-log | argparse walk: --campaign-id --cycle-id --inside | --address | KEEP
157 | matcher plugin | matchers.py:330,384,542-554 | formula/functions.py:160-188; matchers.py:433,613-630 | KEEP; see Part 3 for the rest of the move
158 | judges group | scoring/judges/registry.py:20-47 | group and promptpotter.domain.judges gone (ran) | KEEP
159 | unread group stops start | matchers and judges groups were READ and loaded; another group skipped silently (ran) | landing.py:145, shared/plugin_registry.py:38-46 (ran) | CORRECT: last sentence is false of the two groups it follows. v0.9.2 loaded those plugins; only a group no version read was skipped in silence. `--help` still works
160 | more names | none refused in v0.9.2 | each refused (ran) | KEEP the list, CORRECT the effect: function/binding names are refused as an observation key at a launch, and as a connector's own binding at every start; the nine shipped PART names (cache_hit_rate, degraded_rate, error_rate, mean_cost, mean_latency, mean_retrieval_shortfall, mean_tokens, node_recall, recall_at) are refused only at a launch, when the evaluator compiles
161 | elects_on | optimizer_contract.py:888 property -> DisplayMetric | optimizer_contract.py:~955 method -> str | KEEP; other contract changes in Part 3

## PART 2 (covering line, or UNSAID)
CLI: -head-to-head -price-head-to-head, new --root --into --preview (91); -rename-campaign +edit-campaign (32); -reset (99); +archive-inventory --dataset, compact-archive `inventory` mode gone (73); +read (39); +send-traces --campaign (27); measurement-log --address (156); skip-searchpoint <candidate_id> (46). Nothing else.
Routes: cycle routes (143); comparison routes (144); rename->edit-campaign (32); +GET /auth/trail +GET /workspace/archive/inventory (40); /auth/login/{provider} +back (48); GET /answers/{answer} +graded_at UNSAID.
Command kinds: -head-to-head -rename-campaign +edit-campaign (91, 32).
Bodies: config -scoring -judges +evaluator +graded_parts (77,104); mint +roots +into (91) +dataset_split +run_seed (53); draft edit +fixed_answers (37); skip +candidate_id (46); halt_at_fitness "unbounded" (263); dataset_split.validation (34); CycleStart.came_from UNSAID; ForkPreviewBody -descend (143).
Response fields: see UNSAID list below; covered: 143-154, 75, 110, 114, 115, 117, 131, 192, 241, 260.
Refusal codes: 145, 152; +framing_over_budget (178); coupling_refused -> optimizer_overlay (65); +host_unlisted (56 states behaviour, not the code); UNSAID: +campaign_name_taken, +queue_expired, -provider_not_configured, -provider_unknown.
Event kinds: 151; +send_admitted UNSAID.
MCP: tools follow the command kinds; +start-preview +archive-inventory +trail; hierarchy resource gone (106); page tools show-run, read and resource ui://promptpotter/run (30; 106's "lists no resources" is imprecise for a host declaring io.modelcontextprotocol/ui); tool arguments address UNSAID; answer +graded_at UNSAID.
Python: run_roots (155); DefinitionDocuments +fixed_answers, text origin values (37, 97); CycleDashboardParams(address) UNSAID; PromptPotterOpt default scoring dspy_score -> clamp(dspy_score) UNSAID (176 hints).
Env: +TRACE_VIEWERS +LANGFUSE_PUBLIC_KEY +LANGFUSE_SECRET_KEY +LANGFUSE_HOST +MLFLOW_TRACKING_URI (27); none removed. deploy.config example loses OIDC_CALLBACK_PATH, read by no script in either tree (INTERNAL).
Extras: +observability (langfuse>=5.3.0,<6; mlflow-skinny>=3.19.0,<3.20) (27); none removed.
Files: export artifact version 10 -> 11 (22); export SpendBucket fields UNSAID; judge_reuse/ -> evaluator_reuse/, groups/ and .landing-proof/ gone, .unnamed/ new (16 partly; INTERNAL).

UNSAID response fields
- ArmsHold.drafts: integer -> list of texts (67 loosely)
- BenchReading, HeadToHead: +headline; HeadToHead +answer; HeadToHeadRow -spend +root_name +bench_said
- Cell +ungraded; CellsResponse +graded_at; CampaignFacts +root_cycle_id; CampaignPipelineResponse +leaves; CycleEntryFacts +graded_parts
- Compare -arm +ruler_version; ContrastArm +origin; PairGuard -head_to_head_id +campaign +uncontrolled_on (75 loosely); GuardDifference values changed
- elects_on answers any part name (110/117 loosely); Election crowned_on -> crowned_at (114)
- DefaultsDrift -bench; draft -criterion -scoring_matchers +proposals
- Hierarchy: HierarchyCampaign type is StartedCampaign, cycle +owner, steps +unreadable_inner
- KindSpend +reasoning_tokens +cache_write_tokens; SpendCount parts Budget -> MeterAmount{tokens, usd}; MeteredSpend.replay_line nullable; round remainder is BilledSpend
- LaunchStanding, SubjectCycle, StampedEnvelope +address; NextAct +press; StepFacts +host; TagKind -arm +campaign; SetupStep -head_to_head; RunStanding -lift; ServedRound +regraded; SlotBound -throttle (241 loosely)
- StartPreview +costs, price is RootsPrice
- ArmReading.end +halted (260); WalkEnd +cells_unmeasured; error categories +KEY_REJECTED +REPLY_UNPARSED
- machine-status refused rows: released_at gone
- evidence pairs: subjects with no scored cell are now paired too (evidence/comparison.py:195 vs v0.9.2 :184); and with graded_by the graded subject is subject_a (Part 3)

## PART 3
Groups: v0.9.2 read `promptpotter.connectors`, `.matchers`, `.judges`, `.optimizer_nodes`; here `.connectors`, `.functions`, `.optimizer_nodes`. Selectors, proposers and samplers all register under `.optimizer_nodes`; no selectors, evaluators or optimizers group exists in either. An optimizer's manifest is `<home>/optimizers/<name>/pipeline.yaml` in both.
Unread group (ran): every start but `--help` stops: `RuntimeError: promptpotter.matchers entry point 'my_match' [pm: plug_match:M] is on a group PromptPotter does not read: register a \`Function\` under promptpotter.functions. Uninstall or fix that package.` For judges: `... write the judge's model call in an evaluator part, or a function under promptpotter.functions.` For others: `the groups read are ...`.
A plugin that fails to import or build stops every start in both versions: `... failed to import: <error>. Uninstall or fix that package. PromptPotter does not start with a plugin it cannot load, because a skipped one comes back later as an unexplained 'not registered'.`

CONNECTOR (connectors/protocol.py, v0.9.2 | here)
- `cell_hop: Callable[[InProcessWorkload, Sample, PipelineParams], CycleHop | None] | None` (:249) | removed, no successor: delete it.
- `cell_terms: tuple[CellTerm, ...]` + `reported_keys: tuple[str, ...]` (:279-286) | `cell_bindings: tuple[CellBinding, ...]` (:290). CellTerm(name, direction, description, dial, primary) from promptpotter.domain.cell_terms (module gone) | promptpotter.domain.cell_bindings.CellBinding(name, source="connector", description, kind="number"|"text"|"many", tells, on_error, value_set, suffix, unit, cold).
- `overlay_refusals: Callable[[Stores, Any, dict[str, dict[str, Any]]], Mapping[tuple[str, str], str]]` (:272) | `arm_refusals: Callable[[Stores, Any, PipelineParams, InputAuthor], Mapping[tuple[str, str], str]]` (:282): handed the arm's prompts and config, and who authored it.
- `sent_spend_bound: Callable[[str, NodeCall, PricedPair, Any], NodeSpendBound | None]` | `Callable[[str, NodeCall, PricedPair, Path, Any], NodeSpendBound | None]` (domain/connector.py): the data root is new and 4th, the experiment moves to 5th.
- `Connector.priced_as(cfg)` | `priced_as(cfg, home)`. New and optional: sent_input_bytes, credential_refusals, panel_entry.
- Unchanged plugin using any of the four removed fields: EVERY start stops (ran for each): `failed to import: TypeError("Connector.__init__() got an unexpected keyword argument 'cell_hop'")`; importing cell_terms: `ModuleNotFoundError("No module named 'promptpotter.domain.cell_terms'")`; importing CellHop at run time: ImportError, same frame.
- Old 4-argument sent_spend_bound: starts (ran); a launch or its priced preview then fails with a raw TypeError, no worded refusal (read from the call at backend.py:305-309, NOT run).
- A connector binding with a function's or core binding's name, e.g. `trace`: every start stops (ran): `[pb: plug_cb:C] cell binding(s) declared twice: {'trace': ['cell', 'connector']}; a name has one source.` One with a shipped part's name (`mean_cost`) starts (ran) and is refused at a launch.

MATCHER -> FUNCTION
- v0.9.2 `Matcher(name, score, gold, grades, answer=None, reads, form="", labels=False, admits, ranking=None, two_valued, fields=None, ports, revision)`.
- Here `Function(name, call, revision, series, answers=<range function: two_valued, unit_interval>, many, contract=AnswerContract(gold, ports, grades, answer, reads, form, equates, admits, ranking), pair, least, sends, takes_text, at_admission, on_span)` from promptpotter.application.scoring.formula.functions.
- Move: score -> call; gold/ports/grades/answer/reads/form/admits/ranking -> inside contract; labels=True -> contract.equates; two_valued=True -> answers=two_valued; fields -> gone (write a `fields` part).
- Unchanged: EVERY start stops (group unread; `Matcher` also no longer imports). Old object under the new group: `TypeError: [pf: plug_fn:F] resolved to Old, not a Function.` (ran). A built-in's name: `... declares 'average', which ships with PromptPotter. A plugin may not replace a built-in: ... Rename it.` (ran). A minimal Function(name, revision, call, answers, contract(gold, ports, grades)) starts (ran).

JUDGE: v0.9.2 `Judge(name, version, rubric, grade, labels, to_score, needs_gold, max_stages, description)`; no counterpart here. Write a rubric part and a `score_of(model(...))` part in the campaign's evaluator, or a function. Unchanged: EVERY start stops.

EVALUATOR: no plugin group in either version.

OPTIMIZER / SELECTOR (application/optimizer_contract.py)
- `@property elects_on -> DisplayMetric` (:888; usually a class constant "fitness"/"composite") | `def elects_on(self, selected: SelectedOptimizer, graded: GradedParts) -> str`. Same behaviour as before: `return graded.composite` or `return graded.fitness`.
- Unchanged (ran with v0.9.2's own shipped example and manifest): PromptPotter starts and its registration check passes; calling elects_on raises raw `TypeError: 'str' object is not callable` (initialization/wiring.py:211, bench/cycle.py:126, runner/round.py:484), so only a launch of that optimizer fails, before anything is sent, no worded refusal. The full launch was not run.
- Exception: a plugin importing `DisplayMetric` from promptpotter.domain.arm_reading at run time (not under TYPE_CHECKING) fails to import (ran the import) and so stops EVERY start.
- Also changed: MeasuredRound.folds values ScoreSummary (`.composite_fitness`) -> ArmFold (`.value("composite")`); Selection.crowned_on -> crowned_at: float | None; `cell.scored` -> `cells.scored(cell)` or `cell.scored(part)`; session reads cell_formula/matcher -> composite_text/contract_rows; LlmNode.outer_levers -> NodeMember.lever_schemas; Parent.digest LocusKind -> LeafKind; CheckResult.passed may be None; race protocol gained races_adopted.

GRADED_BY ORDER: TRUE, only with `graded_by`
- v0.9.2 application/evidence/comparison.py:184 `pairs = [(a, b) for i, a in enumerate(rows) for b in rows[i + 1 :]]`, rows sorted by created_at (doc :81: "``a`` older than ``b``").
- here :195 `pairs = [(b, a) if b.key == graded_by else (a, b) for i, a in enumerate(rows) for b in rows[i + 1 :]]` (doc :88: "``a`` the subject the read is graded by, else the older").
- subject_a/subject_b, the lift's sign and gained/lost swap only where graded_by names a compared subject that is the NEWER of the pair. Without graded_by, or where it is the older, the order is unchanged. Unsaid in the changelog.
