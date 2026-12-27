# A setting is changed one way, from the page to the model call (R41, R42, R21, one row each of R23 and R35)

Read on `pp-root` at c1b3cc6ec1, 2026-12-27. Reading and counting only: no test, gate, offline run or paid call. "Measured" is an `ast` span
or a `git grep` count. "≈" is my estimate. Line counts are Python in `promptpotter/` unless said.
Decided by the operator tonight and built in: a fork files only what was changed; the run data is reset once, with all of tonight's refactors.

## 1. The root in one sentence

A configuration is one document of one type; every change is a patch of that type, kept with its "emptied" marks, laid by the one fold; and
the fold ends in the call each seat sends, picked from one menu.

## 2. Census

**A change of the configuration: seven types, and three loose fields on a fork's start.** All are parts of `CampaignConfig`.
- `domain/draft_edit.py::CampaignLayer` · the whole partial: a definition file, `--config`. **This is the one that stays.**
- `domain/draft_edit.py::ConfigEdit` · a check-in's edit. The same, with four optimizer settings instead of all.
- `domain/draft_edit.py::OptimizationOverrides` · those four; `OptimizationLayer` · all of them.
- `domain/fork.py::ConfigOverrides` · a fork's and a rebase's: budget, optimizer nodes, evaluator.
- `domain/command_payloads.py::RootPatch` · a root's: prompts and four optimizer settings, one of them refused again by a validator.
- `domain/command_payloads.py::SplitLayer` · the split alone. The ledger's probe says 6 and misses this one and `RootPatch`.
- `domain/records/lineage.py::CycleStart` · `pipeline_overlay`, `config_overrides`, `node_narrowing`: one patch in three fields.
- `MintCampaignPayload` · one patch in four fields (`campaign_config`, `optimization`, `dataset_split`, `run_seed`). The reader says six. `budget`
  is not one: every launch has it, also a resume, which holds no patch. `task_text` is no setting.
- `domain/campaign.py::RunSpec` · the filed patch cut in three (`loop`, `environment.target`, `run_seed`), sewn together in `effective_config`,
  again in `mint.py::root_lay`.

**Translators between them:** `campaign_config.py::start_layer`, `_started`, `LaidSpan` (136 lines, 10 functions); `mint.py::laid_over`, `_edit`,
`typed_shares`, `root_lay`; `launching.py::fork_press`, `_moved`, `_narrows`, `_typed_layers`, `_start_of`; `authored.py::ConfigLayers.of`, `stating`,
`over`; `launch.py::_named_mint`, `_checkin`; `fork.py::lens_overrides`, `ForkRemainder.under`.

**The lock: three spellings.** `NodeSearchNarrowing` (a list of what stays open, a list of held prompt fields, a map of values), `ParamIntent` (what
the page sends for every row of a node), `narrowing_of` (guesses the first from the second and from the rows once shown, which a fork must
therefore file: `CutRead.rows`). `Lay.UNION` in the fold exists for `prompt_fields_held` alone (`git grep "Lay\.UNION"`).

**A dataset's value: two homes.** `PipelineRead.declaration` holds it laid into the served pipeline; `PipelineRead.dataset_overlay` holds it again.
On an upload a person's pick is a third case: `UPLOAD_DEFINITION_KEYS` files it as the dataset's.

**A model call is finished in four places.** The answering node in the fold (`ParamLayers`, `pin_default_routes`). The optimizer as it is sent
(`llm_call.py::_merged_config`, `routed`), its clamp spelled again in `Resolution.routes` and `_refuse_stated_range_breaches`, its thinking level by
a second whole selection (`_chosen`). The judge in a type of its own (`GraderCall`). The check-in at its send (`task_context.py:188`).
What a call may not be is asked by three functions in five places: `stated_range_breaches`, `refuse_below_reasoning_floor`, `refuse_unrunnable`.

**Menus of models: six files** (the ledger's probe, confirmed), and they disagree: CAPO, GEPA and LEVI do not list the default optimizer model.

**A tunable.** In the file five maps (`NodeOptimizerBlock`). In code already one row a key (`ParamFacts`), but six properties turn it back into maps and
`NodeParam` is a second row of the same facts. `NodeConfigParam` is the served row and stays. The reader's "9 types to 2" is too high: I count
`ParamFacts`, `NodeParam`, `NodeConfigParam`, `ParamIntent`, `NodeSearchNarrowing`: 5 to 3.

Files that name these types: 29 in the package, 1 script, 6 tests, 8 in the web app, 9 docs. (The reader's 65 counts more words; I did not redo it.)

## 3. The one shape

**The type.** `ConfigPatch`: today's `CampaignLayer` under a name that says what it is, derived from `CampaignConfig`, so a new setting is in it with
no second line. Its node values are a patch of a call, not a `NodeCall`: a finished call drops an emptied key before the fold can read it, which is
why an emptied setting comes back today.

**The one word is `config`**, at every door and in every record: a check-in's edit and its draft (as now), a named start, a root, a fork, a rebase, and
the declaration a mint files. So a path is spelled once: `config.optimization.nodes.pobb.epsilon` is the same in `--set`, in `--root A:…`, in a REST
body and on the page.

**One rule for "emptied".** An emptied key takes back what this campaign changed, and the dataset's value shows. "No value at all" is never an
empty box; it is the key's own word (`unbounded`, `default`, `[]`), as today. A bare `null` typed at the terminal is that same mark.

**Who may set what.** A table of paths per kind of change, and one refusal that names the path and the place it belongs. A draft and a named
start: all but the budget. A root: optimizer, its nodes, the arm gate. A fork: node values, locks, evaluator, the optimizer's nodes. An L4 arm:
the optimizer's nodes. Today these limits are seven types, a validator and an allow-list in the terminal.

**The lock.** `optimizer_narrowing.<node>.<key>` holds `open: true|false` and, if wanted, `allowed: [...]`. Model and thinking level are closed where
nothing is said (`LOCKED_AT_START`, which exists). The plain switch is then one path of the same document:
`--set config.optimizer_narrowing.llm_only.model.open=true`, and the page's padlock sends exactly that. Nothing is guessed from rows, so
a fork files no rows. Three rules move into the one reader, `PipelineSchema.narrow`: closed by default; one allowed value is closed; the value that
runs is always allowed.

**Who folds, in what order.** All by `fold_layers`.
1. The definition: defaults, then the dataset's files. As now.
2. The start: the act's patch, then the root's own. The mint files the result as one patch over the defaults.
3. A cycle: each fork of the line lays the document of the candidate it starts from, then its patch. Both are layers of the same
   document at `pipeline_overlay`, so the separate fold for forks (`LaidSpan.over`, `runs`, `start_overlay`) goes.
4. A node's call: the dataset's values, the campaign's, the free tier's, the start's, the candidate's, floor, prompt, answer format. As now
   (`PARAM_LAYERS`), but the dataset's values are only here and no longer in the filed pipeline.
5. The optimizer's calls: manifest, call target, the campaign's edit, then floor, host and clamp in one last step of the selection. The send adds the
   draw's seed and nothing else.
6. The judge's call is a `NodeCall` in the same list (`ManifestSelection.model_calls`), and the check-in's is finished by the same step.

**One question of every finished call**, `call_refusals`: a number out of the model's range, a level the model does not offer, an answer limit below the
model's floor. Asked of all four seats, by the draft and by the mint alike.

**One menu.** A `menu:` section in `model_catalogue.yaml`: a model, the seats it is offered to, and at which levels a free account may use it. The page,
the search, Start and the free tier read it. A dataset's own `available_models` stays: it is what that backend serves, or that search's space.

**Where it is recorded.** The account's command log holds the patch as pressed. `campaign.json` holds the mint's patch. A fork's mint holds its patch, the
candidate it starts from and the rounds that were left. Nothing else.

**The five doors.** Terminal: `--set config.…`, `--root A:config.…`, `--config FILE`. Run skill: the same words. Embedded run and teleprompter: a
`ConfigPatch`. REST: the `config` field of the four launch payloads. Web app: the same field, built where it is built now (`node-config.ts`).

**The laws.** 1: the patch is the event, the configuration its fold. 2: one type, whole when read, and a change is a patch of it. 3: every old
spelling goes in the commit that brings the new one; none is kept for old files, since the run data is reset.

## 4. Deleted and added

Symbols that go whole, measured with a script (`ast`, spans with decorators):

| Slice | Symbols gone whole | Lines | Functions | Types |
|---|---|---|---|---|
| 1 the lock | `ParamIntent`, `narrowing_of`, `searched`, `LaidSpan.narrowing`, `_narrowed`, `_permitted`, `_gained`, `_narrows`, `_description_keys`, `_narrowing_follows_schema` | 118 | 9 | 1 |
| 2 the dataset's one home | none whole | 0 | 0 | 0 |
| 3 the one patch | `ConfigOverrides`, `ConfigEdit`, `OptimizationOverrides`, `OptimizationLayer`, `RootPatch`, `SplitLayer`, `Environment`, `lens_overrides`, `under`, `CycleStart.cleared`, `laid`, `start_layer`, `_started`, `LaidSpan.at_cut`, `typed`, `runs`, `over`, `ConfigLayers.of`, `stating`, `over`, `laid_over`, `_edit`, `typed_shares`, `_moved`, `_typed_layers` | 198 | 20 | 7 |
| 4 the finished call | `GraderCall`, `_merged_config`, `routed`, `_refuse_stated_range_breaches`, `refuse_below_reasoning_floor`, `stated_range_breaches` | 93 | 6 | 1 |
| 6 the tunable's row | `NodeParam`, `param_row`, the six map properties | 63 | 7 | 1 |
| Sum | | **472** | **42** | **10** |

Cut from inside others, and added (all ≈):

| Slice | Also cut | Added | Net lines |
|---|---|---|---|
| 1 | 75: `Lay.UNION` in the fold, padlock code in `draft_patch.py`, `CutRead.rows` | 30: the three rules in `narrow`, a refusal of an unknown key, closing a list of keys | −160 |
| 2 | 12: the upload's split halves, the condition on the pinned host | 20: the parse is told served and dataset apart; Start writes the model | +8 |
| 3 | 100: `fork_press`, `root_lay`, the mint's fields, the terminal's two splitters, `declare_run` | 95: `ConfigPatch`, the table of who may set what, a typed value read by its key once, stamps for a fork's values, `domain/cycle_config.py`'s header | −200 |
| 4 | 28: the second selection, the clamp in `routes` | 50: the last step of the selection, `call_refusals` | −70 |
| 5 | yaml 46 lines of lists; `_laid` 9 | yaml 18; `MenuRow` and its reader 18 | −35 |
| 6 | 35: five maps of `ManifestSelection`, its JSON round trip | 45: kind and knob on the row, one row a node | −50 |

**Together ≈ −500 lines, −30 functions (42 go, ≈12 come), −9 types (10 go, `MenuRow` comes).** `CampaignLayer` and `NodeSearchNarrowing` are renamed or
reshaped, not counted. Web app ≈ −10, not measured. Slice 2 alone grows; it is there for two wrong answers, not for its size.

**One file is split:** `LaidSpan` and `CycleConfig` move to `domain/cycle_config.py`, because a record that holds a `ConfigPatch` and a
config that reads that record would import each other. A move, no new shape.

## 5. What moves

- **Landing key: yes, once.** The payloads of mint, check-in start, fork and draft edit; the declaration; a cycle's mint; the draft; the
  catalogue, free-tier and optimizer-manifest files.
- **Treatment key: yes, every optimizer that runs on a model with a default host, or under a clamp** (slice 4): it now states the call as sent.
- **Behaviour keys: slice 2 moves all five and the L4 estimator, and nothing else may.** Cause: TermNorm's answers are no longer filed under a host
  TermNorm never sends. `JUDGEMENT-ln33.md` measured it on 107 legs: recorded settings only, 0 of 8053 optimizer requests. In every other slice a moved
  behaviour key is a stop.
- **A user's own optimizer folder** is keyed by its files. Its `available_models` line is refused and must go, so its key moves by that edit.
- **Campaign and cycle ids: yes**, they hash the declaration. No matter after the reset.
- **Model requests of the offline legs: none, but the judge's**, if item 6 of section 6 is a yes (its 1,024 becomes the model's floor).
- **Wire:** the fields named in section 3; `node_narrowing` and `config_overrides` leave it. A backend's served pipeline does not change.

**What is paid again, once:** TermNorm answers of the five catalogue models with a default host; the inner runs of self-optimization (their
key reads the treatment); judge replies, if item 6 is a yes. **Not paid again:** answers of models without a default host, and optimizer replies, which
are kept by the request, and the request is the same.

**One single move?** Yes. Six commits on one branch, one landing, one reset, the generated keys written once at the end. Each commit is still compared
with the one before it, so slice 2's move cannot hide another.

## 6. What the operator would see: yes or no

1. **A dataset that fixes a host on a backend that sends none is refused at Start**, with the sentence why; the page shows no host box there. Yes.
2. **`--config FILE` on a named dataset lies over the dataset's own settings.** Today it replaces them all, while on a check-in it lies over. Yes.
3. **Emptying a setting on a fork shows the dataset's value.** Today it shows what the campaign had typed. Yes: one rule everywhere.
4. **A node setting typed for a start whose optimizer no root runs is refused.** Today it is dropped, or shared out by who declares it. Yes.
5. **The setup page shows the optimizer's temperature and host as they are sent**, the clamp included. Yes.
6. **The judge gets its model's answer floor** (8,000 instead of 1,024 tokens). Paid only where a judge was cut off before. Yes.
7. **Every optimizer offers the same models**, and a free account is shown only what Start takes. Yes.
8. **On a dataset's name every setting can be typed**, not three groups. Root settings are spelled `config.optimization.…`. Yes.
9. **A second campaign on an uploaded dataset starts on the model its file states**, not on the last pick made in a check-in. Yes.

**The fork, decided as a patch. What the operator loses, in two lines:** the record no longer shows that someone pressed a value that was already so.
And a fork opened in a year is read as "this candidate, with these changes": the full form is computed, never stored.

The page's look does not change otherwise.

## 7. Slices

Each leaves the tree whole, with no two ways standing. First, tonight's stream work lands: it edits `domain/campaign_config.py` and the landing key.

1. **The lock is a switch. Buildable first and alone.** It needs none of the others, moves no request, and is the switch the operator asked for.
   `domain/pipeline_schema.py`, `campaign_config.py`, `layer_fold.py`, `draft_edit.py`, `records/lineage.py`, `pipeline_overlay.py`;
   `application/datasets/draft_patch.py`, `commands/launching.py`, `free_tier.py`, `pipeline_resolve.py`, `initialization/mint.py`, `optimizer_contract.py`,
   `bench/children.py`, potter's `dispatch/bundle.py`; `webapp/lib/derivations/node-config.ts`, `NodeConfigEditor.tsx`, `NodeSurface.tsx`,
   `SteerForkPanel.tsx`; three files of `research/datasets/promptpotter-self`. Until slice 3 a fork's start holds the locks in their new shape.
   *Check:* every leg's decisions and requests equal; a fork that narrows and one that steers a model file no rows.
2. **A dataset's value has one home, and a backend's list of keys is honoured.** `pipeline_parsing.py`, `pipeline_schema.py::runs_at`, `pipeline_resolve.py`,
   `records/run_wiring.py`, `draft_campaign.py`, `free_tier.py`, `pipeline_overlay.py`, `connectors/termnorm.py`, `mint.py::upload_documents`.
   *Check:* the 107 legs differ by the host alone; an emptied temperature reads as unset; a family file's host goes with its model.
3. **One patch at every door.** `draft_edit.py`, `fork.py`, `campaign.py`, `campaign_config.py`, new `cycle_config.py`, `lineage.py`, `command_payloads.py`,
   `authored.py`, `mint.py`, `launching.py`, `bench/fork.py`, `escalation.py`, `runner/entry.py`, `mask/load.py`, `hierarchy.py`, `path_patch.py`, `launch.py`,
   `embedded_run.py`, `teleprompter.py`, `spawn.py`, `config_map.py`, `head_to_head.py` (one line), `scripts/offline_run.py`, the web app's launch builders,
   the run skill's words. *Check:* for every fork leg `params.dump()` and the address of its origin equal before and after.
4. **A call is finished once, for four seats.** `optimizer_manifest.py`, `llm_call.py`, `node_context.py`, `task_context.py`, `pipeline_resolve.py`,
   `preflight.py`, `children.py`, `evaluator.py`, `formula/compiler.py`, `free_tier.py`, `model_catalogue.py`, `assets/checkin/graders.yaml`.
   *Check:* stored optimizer requests equal; treatment keys move, behaviour keys stand.
5. **One menu.** `model_catalogue.yaml` and `.py`, `free_tier.yaml` and its two readers, five manifests, `pipeline_manifest.py`.
6. **A tunable is one row.** `pipeline_schema.py`, `pipeline_parsing.py`, `optimizer_manifest.py`, their ≈20 readers. *Check:* nothing moves.

**Closes:** R41 7 of 7. R42 5 of 6: "a badly answering host is kept out by its price" stays, it needs a new fact. R21 both rows. The rows of R23 and
R35. 16 rows, as the reader says.

## 8. What already exists and is used

- `fold_layers`, `patch_between` (what moved between two documents: it replaces `fork_press`'s three hand-made comparisons), `path_patch`, `laid_by`.
- `ScopedBy("optimizer")`: a root that names another optimizer already drops the settings of the first. So `typed_shares` is not needed; the act's nodes name
  their optimizer (`ConfigLayers.addressed` does it for drafts), and one check refuses nodes nobody runs.
- **A backend's list of what it reads exists: `accepts` on a node, read by `PipelineNode.reads` and refused by `refuse_off_contract`.** TermNorm serves none
  (`git grep accepts` in its backend: 0), so its template in our connector states it. The branch's commit dc3e0d60a builds a second list beside it
  (`sent_keys`, `sends`, `_refuse_unsent_keys`): 106 lines added, 24 deleted in the engine without the DSPy and Harbor parts. **Take its facts, not its code.**
  It works only once the dataset's values are out of the filed pipeline: today they count as "keys the backend reads", so the host passes.
- 1a809c982's emptied value adds a flag to the fold. Not needed: the patch type keeps the mark.
- `LOCKED_AT_START`, `CAMPAIGN_RULE`, `ManifestSelection.model_calls`, the catalogue's per-host file.

**Self-optimization.** An arm is already one layer of this document, so it gains no mechanism and needs none. It gets simpler in three ways. What L4 may
search is one row a key (open, allowed) instead of three lists that lay differently. An arm meets the same table and the same refusal as a person. And the
optimizer it studies shows the call it really sends, where today it shows a temperature the clamp overrides. L4's answers are bought again once.
I leave `optimization.nodes.<node>.config` as it is: dropping the word `config` saves ≈15 lines and breaks every dataset file users keep.

## 9. The strongest objection

**"The words are not idle."** The earlier reading (`cut-list-2026-12-25/setting.md`) warns: a dataset may open a setting, a campaign may only close it, and it may
replace a list. In one vocabulary the same key means different things by who writes it. My answer: the difference stays in one place, `narrow`: a campaign's
`open: true` on a key the dataset does not offer is refused by name. But one thing does change. Today a lock is a list of what stays open, so a key
that appears later is closed. With a switch a key it does not name is open, but for the two locked by default. A campaign reads the pipeline its
mint filed, so nothing appears later there. A draft reads its backend live: a new key there would be open.

**It also said nobody should start here to shrink the package.** It counted 100 lines out and 70 to 80 in, for the words alone. The gain here comes from the
translators, the padlock's guesswork and the calls finished twice. If slice 1 does not end at least 100 lines below zero, that reading was right: stop.

**Facts that would prove the design wrong:**
- Slice 3 on the fork legs: a fork whose origin gets another address. Then a candidate's document is no plain layer, and the forks' own fold must stay. The
  risky case is a campaign that typed a value which the candidate had cleared.
- Slice 4: one optimizer request that differs. Then the send did something the selection cannot know.
- An embedded or offline run that needs `--config` to replace the dataset's block. The offline legs pass a full configuration, so I expect none.

**Not checked:** whether any graded run ever met the 1,024 limit; the exact list of keys TermNorm hands on at each node (dc3e0d60a read it, I did not); whether a
served pipeline is read anywhere outside the package; the web app's net lines; what a thinking level sent to Anthropic through TermNorm does
(the branch says it is dropped; `accepts` has no list per provider, so that case stays unsaid).
