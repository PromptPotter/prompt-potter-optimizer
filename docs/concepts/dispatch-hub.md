# Dispatch hub + L1 layout + L2 internals

Potter's `dispatch/` fills the `{{placeholders}}` of its optimizer prompts; `L1Layout` is the structural surface L2 edits, and L2 is one entry in the same hub (`potter/members.py::L2Context`). Concept role: [`the-loop.md`](the-loop.md).

Every optimizer LLM node renders an `OptimizerPromptTemplate`, whose `RENDER_ORDER` is cut for the provider prefix cache; the target prompt has no class — each prompt node declares its fields in render order (`NodePromptInfo.fields`), and that order sits inside the archive key. **No prompt site summarizes its own data**: a name not in `injection_table()` does not enter a prompt. The hub is stateless: `injection_table()` (`dispatch/facade.py`) is built from the `@signal("<name>", …)` decorator at each renderer's definition site, and selection refuses a `{{token}}` not in it by the config address holding it (`LayoutNode.unknown_slots`), so a typo fails at `new`. A new injection is one pure `_r_<name>(view) -> list[Item]` renderer (`facade.py::PotterView`, the node's own reads) in `dispatch/injections/` (`[]` when its source is empty), reached through a node's member's `layout_spec.floor` or `.extras` (`dispatch/layout.py`, bound on its class in `members.py`).

`citable`: may an `l1_generate` variant's `evidence_grounding` quote this panel? True for panels that REPORT; False for the value-space menus and the prompt under edit — citing those grounds a mutation in its own subject. `citable_fields(layout, exploration_budget, rendered)` intersects the flag with the live layout and what rendered; `potter/validators.py::l1_evidence_grounding` searches those panels for the citation, then every other rendered one, and the first holding it is the child's `EvidenceGrounding.field`; a quote no citable panel holds is scored at the round's close (`behavior_checks.py`), never refused.

## Injection map

Every registered signal (left) and the optimizer nodes it fills (right). A plain edge into a node is that node's floor, its member's `layout_spec` (`dispatch/layout.py::L1_GENERATE_LAYOUT` and its three siblings); `critique_axes`, `critique_notes` and `critique_notes_key` alone are filled into prose, `l1_critique`'s own.

- **Amber pill** — an optimizer node: the four LLM prompts, plus L1_SCORE, the deterministic measured round.
- **Orange** — a deterministic input; **white** — one an LLM node wrote.
- **Dashed box** — an edge leaving it reaches every panel inside.
- **Red edge** — an LLM node's output: the loops that close the optimizer.
- **Dotted edge** — an extra: a layout edit may place it there, the floor does not.
- **Thick edge** — L2's steer, a node overlay on `l1_generate`, not a panel (§ How L2 steers L1).

```mermaid
flowchart LR
  classDef det fill:#FFA500,stroke:#cc7a00,color:#000
  classDef proc fill:#fff3d6,stroke:#f59e0b,stroke-width:4px,color:#000

  L1G([L1_GENERATE]):::proc
  L1S([L1_SCORE]):::proc
  L1C([L1_CRITIQUE]):::proc
  L2P([L2_CONTEXT]):::proc
  L3P([L3_PLAN]):::proc

  subgraph FRAME[" "]
    CONF[confounds]:::det
    BUD[budget_state]:::det
  end
  subgraph STRAT[" "]
    MEAS[measurand]:::det
    PLAN[plan]
    CRIT[critique]
  end
  subgraph ROWS[" "]
    DM[detectable_move]:::det
    FS[failing_samples]:::det
    ST[sample_transcripts]:::det
    MM[mutation_memory]:::det
  end
  PR[parent_rows]:::det
  subgraph MENUS[" "]
    TC["task_context<br/>operator-authored, frozen"]:::det
    PPC[pipeline_param_catalogue]:::det
    BP[block_pool]:::det
    DP[demo_pool]:::det
    RCP[recombination_pool]:::det
    AD[answer_distribution]:::det
    EP[escalation_panel]:::det
  end
  RP["rendered_prompt<br/>the parent under edit"]
  L1W[l1_failures]:::det
  subgraph HEALTH[" "]
    DIAG[diagnostics]:::det
    EH[evidence_health]:::det
  end
  subgraph UPPER[" "]
    GB[guard_breaches]
    SK[skill_tiers]:::det
    REB[rebase_capability]:::det
    TER[terminate_capability]:::det
  end
  subgraph L2IN[" "]
    LAY[l1_layout]
    OVR["l1_overrides<br/>n_variants · temperature"]
    NOTE[l3_to_l2_note]
    CAT[l1_signal_catalogue]:::det
    L2R[l2_recombination_pool]:::det
  end
  CAX["critique_axes · critique_notes · critique_notes_key<br/>in the node's prose"]:::det
  style FRAME fill:none,stroke:#888,stroke-dasharray: 5 5
  style STRAT fill:none,stroke:#888,stroke-dasharray: 5 5
  style ROWS fill:none,stroke:#888,stroke-dasharray: 5 5
  style MENUS fill:none,stroke:#888,stroke-dasharray: 5 5
  style HEALTH fill:none,stroke:#888,stroke-dasharray: 5 5
  style UPPER fill:none,stroke:#888,stroke-dasharray: 5 5
  style L2IN fill:none,stroke:#888,stroke-dasharray: 5 5

  %% LLM-produced (red, links 0-8)
  L1G -->|candidates| L1S
  L1C --> CRIT
  L3P --> PLAN
  L3P --> NOTE
  L2P --> LAY
  L2P --> OVR
  L2P -->|note| EP
  L2P --> GB
  L3P --> GB

  %% the measured round
  L1S --> ROWS
  L1S --> PR
  L1S --> HEALTH
  L1S --> L1W
  L1S -->|paired_election| RP

  %% floors
  FRAME --> L1G
  FRAME --> L1C
  FRAME --> L2P
  FRAME --> L3P
  STRAT --> L1G
  STRAT --> L2P
  STRAT --> L3P
  ROWS --> L1G
  PR --> L1C
  DM --> L1C
  MM --> L1C
  MM --> L2P
  MENUS --> L1G
  RP --> L1G
  RP --> L1C
  RP --> L2P
  TC --> L1C
  L1W --> L1G
  L1W --> L1C
  L1W --> L3P
  HEALTH --> L1C
  HEALTH --> L2P
  HEALTH --> L3P
  UPPER --> L2P
  UPPER --> L3P
  L2IN --> L2P
  CAX --> L1C

  %% extras
  DIAG -.-> L1G
  MEAS -.-> L1C
  TC -.-> L2P
  TC -.-> L3P

  %% L2's steer
  LAY ==> L1G
  OVR ==> L1G

  linkStyle 0,1,2,3,4,5,6,7,8 stroke:#B22222,stroke-width:2px
```

## Reference

The registered signals are every `@signal(…)` under `dispatch/injections/` — each renderer is its signal's SoT — plus the caller extra `n_variants` (capped in `l1.py`). Tokens fill in the template's own text in one pass and panels join after (`optimizer_template.py::FilledPrompt.compose`), so a `{{…}}` inside injected text is data. `[fenced]` = wrapped in `<UNTRUSTED_DATASET_CONTENT>`.

### Every item that reaches an LLM carries an upper limit — bounded where it is PRODUCED

**No injectable is unbounded, and a `char_cap` alone does not bound one.** The limit lives where the text is authored — the only place an overlong item can be judged faulty rather than silently shortened:

| where it is produced | the bound that judges it |
|---|---|
| an LLM optimizer output (`plan`, `critique`, an L2/L3 field) | a `_truncate*` validator on the response model (`dispatch/schemas.py`) — the parse boundary, never a wire `maxLength` ([`structured-output.md`](../research/structured-output.md) § Enforcement is provider-dependent) but on the critique's `notes`, which no prompt reads |
| operator-authored framing (`task_context`) | `TaskDecomposition.check_budget` at mint — per field and in total; a shipped one at `landing.py::entry_root` (`dataset_access.py::check_shipped_framings`) |
| a derived/measurement view | its own `*_RENDER_CAP` top-K, bounding rows rather than characters |

`char_cap` catches only what those missed, on the indivisible panels alone: `facade.py::_cap_runaway` is the runaway backstop and emits `injection_budget_overrun`. No other panel carries one — a set of production caps chosen one at a time has a sum nobody owns.

**The composition owns the budget, the fence and the count.** Renderers hand back `list[Item]` of `(text, trusted)`; `compose.select` takes each panel's next item in layout order, round after round, until the node's `discretionary_chars` (`knobs.py::PanelShareKnobs`, a knob every layout node declares and a family overlays) is spent by the DISCRETIONARY panels alone — a smaller COMPLETE package, never half of one. A member's `layout_spec` holds what is fixed (the mandatory and possible panels), the knob what is sized. **`L1_MANDATORY` is admitted whatever it costs**, served first and charged separately; one the composition cannot place raises `MandatoryPanelStarvedError`, and a renderer that raised halts the run as `RENDER_ERROR`. **Selection drops whole items and never slices one.** **A renderer never bakes its own fence** and writes no `(+N not shown)` line: an unterminated fence lets sample text run loose — a prompt-injection surface. **Row granularity is what stops starvation**: one large fenced block can only be starved whole. Which panels may be thinned is `InjectionKind.divisible` (MEASUREMENT and DERIVED thin; TRACE and DIRECTIVE are placed whole or not at all). The response JSON Schema is prompt text too, bounded on the same rule.

**Text is typed by who wrote it, per `Item`.** What a dataset, a backend or a solver wrote (the framing, a prompt field, a block, a param's menu and description, a pool entry's locus text, a row, an answer tally) is `UntrustedText` and reaches a node only inside the fence; a renderer's own header and labels stay bare, and adjacent quoted items share one fence run (`compose.py::_emit`). A field's `[node.field]` label rides its text's item, so no selection parts them. **A layer's own reply is checked once, at its parse, and trusted after**: a role or fence tag in any free-text reply field fails the parse `injected_markup` (`dispatch/schemas.py::_free_of_markup`, on the one pattern `dispatch/bundle.py::MARKUP`, in potter's package because `optimizers/fence.py` keys every optimizer that fences), so the steers the next layer acts on (`plan`, `l3_to_l2_note`, `critique`) render unfenced: the fence says "never instructions", and a plan is one. An L1 edit's text is judged against its parent's instead (`potter/validators.py::l1_text_free_of_markup`), since a tag the field already held is the dataset's own. The fence is a constant string, so `task_context` stays prefix-stable inside it.

### What each signal is FOR

Ordering and caps live at each `@signal`; here only the role and the rule a reader cannot get from the renderer.

**Round-end measurement** (L1_SCORE + L1_CRITIQUE):

- **`diagnostics`** ← a STATUS prefix, the `RoundDiagnostics` body (`compute_round_diagnostics`, least-actionable last), and EVOLUTION — what each election decided (`domain/run_standing.py::rounds_without_advance`, each round's `Election.advance`), then the newest crown over the adopted on its round's draw (`Election.crown`), rows no line member had read. No fitness column and no origin-panel line: a round's fitness sits on cells the next round re-picks, and the panel decides nothing.
- **`l1_failures`** [fenced] ← the last measured round's arms + `Cycle.runtime_failures`; its runtime config shows only the keys L1 may set.
- **`guard_breaches`** ← `L2Memory.guard_breaches`, `L3Memory.guard_breaches`. Evidence values render only where they name a closed vocabulary; an LLM-authored placeholder reports its size, so no untrusted content reaches the unfenced block.
- **`critique`** ← `PotterView.critique`. The node names the rule behind the misses: its `notes` write each condition with its answer and test it on every row of `parent_rows`, before any cluster, and are asked only where the rows hold true answers to group by (`critique_notes`); `l1.py::distil_critique` files them in the round's log alone. **A cluster spans at least two rows the panels marked, or it is not one**: `dispatch/schemas.py::critique_response_model` drops it at parse, keeping the reply's others, against `panels.py::clustered_sample_ids`. The detectable move is no floor on it: it says what a round can separate, never what a mechanism is. The generator answers `targets_rows` as `[#id]` marks, scored by `behavior_checks.py` — an id is checkable, a label is coined freely.

**Strategic, persistent:**

- **`task_context`** ← `Session.framing` (`TaskDecomposition`), authored at check-in, filed at the mint (`MintLaid.framing`) and FROZEN: no L1/L2/L3 wire schema has a field of it — the one `PREFIX_STABLE_PANELS` member. It renders the decomposed fields, then the description they came from (`task.md`'s body, `raw_description`). `upstream_context` / `downstream_context` render here and splice around `problem_description` into the TARGET prompt (`OptSearchPoint.scored_prompts`).

**Cross-round derived:**

- **Panels** (`injections/panels.py`): `escalation_panel` (stall depth + `exploration_budget`, which gates the empty citation, `stall_exploration`; under them L2's note on the edits tried, until the line advances, `records.py::L2Memory.standing_note`) · `evidence_health` (per-node failure rates — an upstream fault no param mutation fixes) · `answer_distribution` (the collapse detector, on L1's floor; silent where the scored reply's form names no closed set, `ReplyForm.one_of`; `domain/scoring.py::constant_answer` is the floor, which the origin round's health serves paired) · `failing_samples` (one row per miss of the parent's own cells, the parent by its label, `domain/round.py::walked_labels`, `node_context.py::BenchLineage.own_rows`, easiest-first on the locked δ ruler; `bundle.py::MISS_PANEL_CHARS` sets how many rows show; once clustered, only rows the clusters span, one of each in turn, or any where they span none of the parent's misses; never a tally by label) · `sample_transcripts` (the parent's lowest-scoring misses first, in turn with the runs of the line's newest `transcript_rounds` rounds and the cells edits keep losing, as many and as long as the node's `knobs.py::TranscriptKnobs` declare; `transcript_chars: unbounded` shows a row whole; a looping run, `dispatch/bundle.py::LOOP_NOVELTY`, head and tail; what a row's run said is `node_context.py::BenchTarget.transcript`, an L4 cell's inner campaign read where it ran, else the reasoning trace, else the reply whole) · `parent_rows` (on the critique's mandatory set: every row of the parent's own in one line, the misses first, then the rows it gets right, each question cut to what their number leaves it of `bundle.py::PARENT_ROWS_CHARS`; where a verifier graded them all, which leaves no true answer to read, `sample_transcripts` and `failing_samples` in its place) · `mutation_memory` (the cells edits keep missing, then every measured edit of the newest `bundle.py::MEMORY_ROUND_CAP` rounds, an older round's mechanism shortened and none dropped, by its election's own verdict, `panels.py::_Edit.verdict`, and its pair as its round filed it, the arm that led with the cells it gained and lost, `application/scoring/paired.py::flipped_keys`; an idea tried before carries no mark, no test telling one on its stated mechanism) · the **decision frame**: `measurand` (what ELECTS, θ ± se), `detectable_move` (in rows), `confounds` (silent when none), `budget_state` (the one non-citable member). **`parent_rows`, `failing_samples` and `sample_transcripts` say what decides a row in one form, `panels.py::_outcome`**, after its question by `panels.py::_query_excerpt`, the one cut a query takes: whole, or its own part's head and tail with the cut marked, the opening every query shares said once.
- **Capability directives** (`injections/layer_state.py`: `rebase_capability`, `terminate_capability`) ride the layout channel — on the `l2_context`/`l3_plan` floors AND mandatory sets, so no prose rewrite can drop them; the config bit is the one way to silence one. `reelect_capability` rides `rebase_capability`'s directive: it adds `fork_proposal.stand_on` and the ELECTIONS table (each round's pick and how it won, its later reads as parent, the arms it beat), the one carrier of the labels `stand_on` names, so it renders only beside the field. Under L4, `l1_generate`'s prose token `{{n_variants}}` is a declared `template_variables` token of its outer node, guarded as any target's (`bench/children.py::placeholder_failures`).
- **Directives a layer cannot cite**: `critique_axes` (the axes a critique may name, the running nodes' param keys the wire offers, `dispatch/l1_wire_schema.py::offers_param`, `layer_state.py::critique_axes`; the same list `critique` filters `suggested_axes` by) · `critique_notes` and `critique_notes_key` (the ask for `notes` and its line of the reply form, silent on a verifier's rows, whose reply schema then holds no such field) · `skill_tiers` (the SKILL.md tier ladder, rendered only where the target is delivered on demand, on the `l2_context` and `l3_plan` floors) · `l3_to_l2_note` (L3's note to L2, `L3Memory.note`, on `l2_context`'s floor).

**Current state:**

- **`rendered_prompt`** ← `parent.prompts` — the artifact under edit. One LABELLED section per locus, `[node.field]`, in declared order (an edit's `at` names it, its `anchor` copies from it), each carrying the field's OWN value, never a spliced one, an open field the parent leaves empty included (its label says so, since `at` offers it), a held one included as the solver is sent it (the reply form its evaluator lays, `OptSearchPoint.reply_asked`), and never cut: `optimizer_contract.py::LengthKnobs.length_budget` bounds how far one generation moves it, grown or trimmed, stated on the `edits` field and refused past it as `OVER_CEILING` where any child is minted (`bench/children.py::length_failures`), a crossover's included. Under L4 the inner optimizer prompts ARE the outer target's prompt fields, served as each inner node's start (`domain/l4/cells.py::InnerCells.pipeline`).
- **`pipeline_param_catalogue`** ← the axes L1 may move and each value space, a one-value axis dropped; seated under `rendered_prompt` with the matcher's extraction contract. A write there that moves what the parent runs is named in the variant's `mechanism`, or the reply is asked again (`dispatch/schemas.py::_stated_moves`).
- **`block_pool`** ← the `BlockPool` slice through `PotterView.block_window()`, what the `active` paths of the node `block_pool` keep of the phrasings other campaigns earned on this answer space (`earned_blocks.py::pool_entries`, filed on the mint), as material L1 may reuse, adapt or ignore. None is named by default, and an empty pool renders nothing.
- **`demo_pool`** ← the node's `DemoPool` draw + its `k_max`: the value space of the `shots` field — the parent's shots first (the one place L1 sees them), then a `pool_window` rotating by round. `L1_MANDATORY`; silent with no pool or `k_max: 0`. `potter/validators.py::l1_shots_in_demo_pool` rejects an id outside the pool, a repeat, or a list past `k_max`.
- **`recombination_pool`** ← `Lineage.measured` ranked on `Lineage.lift_levels`, the paired-lift ladder (`run_standing.py::lift_levels`): the top `pool_window` marked main, then the rest, and the loci a main may take — the value space of the `recombinations` field. `L1_MANDATORY` as its one carrier; silent at `recombine: 0`, under another `recombination_host`, or with no two tradable entries, which withdraws the field. `l2_recombination_pool` is the same pool on `l2_context`'s floor under `recombination_host: l2_context`.
- **`plan`** ← `L3Memory.plan`, L3's strategic replan, which every layer's prompt reads until L3 writes the next one; silent before L3 first fires.
- **`l1_overrides`** ← `dispatch/facade.py::l1_overrides`, the numeric steer L2 laid over `l1_generate` key by key; silent while L2 has laid none.
- **`l1_layout`** — a structural input and a signal, resolved ONE way for every node (`dispatch/layout.py::resolve_node_layout` over the round's levers: a layer's steer, else an outer's declared edit, else the floor). On `l2_context`'s floor too, since an edit names a panel and its target region.
- **`l1_signal_catalogue`** (L2/L3 only) ← `L1_GENERATE_LAYOUT.mandatory` — the one layout rule no JSON Schema states: after an edit, each mandatory signal still sits under SOME region, binding the MERGED layout. Absent from `l1_generate`'s `possible`.

### The fields each signal renders

🧩 follows every sub-member name — companion to the inline expansion the diagram does for `l1_overrides` (`n_variants`🧩, `temperature`🧩); lets you scan for atomic field names regardless of which placeholder owns them.

| Signal | Fields |
|---|---|
| `diagnostics` | STATUS `fires`🧩 `stall_count`🧩 · body `rank_buckets`🧩 `top_k_accuracy`🧩 `error_rate`🧩 `warning_rate`🧩 `l1_yield`🧩 · EVOLUTION `l1_stall_depth`🧩 `advance`🧩 `crown`🧩 `headline`🧩 |
| `l1_failures` | validation `axis`🧩 `value`🧩 `reason`🧩 `allowed`🧩 `l1_parse_failure`🧩 · runtime `owner`🧩 `dominant_warning`🧩 `degraded_rate`🧩 `total_scored`🧩 `observed`🧩 |
| `guard_breaches` | `validator_id`🧩 `evidence`🧩, per layer |
| `critique` | `fix_axis`🧩 `priority_fix`🧩 `suggested_axes`🧩 `failure_highlights`🧩 (`mechanism`🧩 `sample_ids`🧩 `claim`🧩) |
| `task_context` | `domain`🧩 `pipeline_purpose`🧩 `data_characteristics`🧩 `optimization_goals`🧩 `key_challenges`🧩 `upstream_context`🧩 `downstream_context`🧩; never `raw_description`🧩 |
| `escalation_panel` | `exploration_budget`🧩 `l1_stall_depth`🧩 `L2Memory.note`🧩 |
| `evidence_health` | `node_failure_rates`🧩 `evidence_starved_node`🧩 |
| `answer_distribution` | the `graded_answer`🧩 tally · the truths' tally · `constant_answer`🧩 against the parent's fitness, all on the parent's own rows |
| `failing_samples` | a `parent_rows` line · `delta`🧩 the transcript's last step |
| `sample_transcripts` | what a `parent_rows` line holds · the transcript (`reasoning_trace`🧩, the reply where there is none, or an L4 cell's inner run: per round its ending and calls, the field its critique's fix names, each arm's edit, outcome, `fitness`🧩 and lift; each rebase; last, the run's account) · a lost cell's `lost`🧩 `tried`🧩 `by`🧩 `hit`🧩 |
| `parent_rows` | `sample_tag`🧩 `query`🧩 a miss's `span`🧩, else the end of `predicted`🧩 · `ground_truth`🧩, of an object answer both by the fields the misses lost · each keyed `parts`🧩 key below its top · a miss's place of the truth in each node's candidates (`row_diagnostics.py::truth_ranks`), grader verdict (`row_diagnostics.py::grader_readings`) and output ceiling · verifier-graded `fitness`🧩 `outcome_note`🧩 `turns`🧩 `step_tokens`🧩 |
| `mutation_memory` | per edit `label`🧩 and its makers' (`panels.py::_made_from`), `fitness`🧩 against that of the arm its round read it against, `composite`🧩, its `mechanism`🧩 (L1's, the child's `changes_description`), `gained`🧩 `lost`🧩, and of its targets the ones it got right and the ones still wrong (`Round.on_targets`); none for an arm refused before a cell, which tested no idea (`l1_failures` says why); an arm of a round a fork left (`PotterView.dropped`) marked off the line · the cells edits keep missing that the parent does not, the arm that `hit`🧩 each, `lost`🧩 of `tried`🧩 |
| `measurand` | the `composite` role's part by its name🧩 · `parent_ability`🧩's `theta`🧩 `se`🧩 where it is a reading · the arm's `levels`🧩 under a charged formula |
| `detectable_move` | `detectable_rows`🧩: the expected information of `latest_sample_keys`🧩 at `parent_ability`🧩 where it is a reading, both arms, at `admission`🧩 |
| `confounds` | `parent_ability`🧩's `caveat`🧩, a reading's or the absence's, in `THETA_CAVEAT_INFO`'s `label`🧩 `detail`🧩, with its number (`round_span`🧩 `ruler_span`🧩, `unlinked`🧩, `pinned_share`🧩, the absence's `cells`🧩) · a subset moved whole (`latest_sample_keys`🧩, `prev_sample_keys`🧩) |
| `budget_state` | `round_num`🧩 `budget_rounds`🧩 `spend_used_usd`🧩 `spend_cap_usd`🧩 |
| `rebase_capability` | `fork_proposal`🧩 (`reason`🧩 `unlock_schema_field_rename`🧩 `stand_on`🧩) · ELECTIONS `picked`🧩 `locked_in`🧩 `unelected`🧩 · STAND ON `reading`🧩 |
| `terminate_capability` | `terminate_proposal`🧩 (`reason`🧩) · `terminate_offer`🧩 |
| `critique_axes` | each `open_prompt_fields`🧩 locus, its `shots`🧩, each running node's `param_keys`🧩 `offers_param`🧩 offers |
| `skill_tiers` | `VALID`🧩 `NO REPEATS`🧩 `LIFT`🧩 |
| `l3_to_l2_note` | `note`🧩 |
| `plan` | `plan`🧩 |
| `rendered_prompt` | `[node.field]`🧩 per `prompt_fields`🧩, a closed one marked held, an open empty one marked empty · the inner nodes' `[node.field]`🧩 per `RENDER_ORDER`🧩 |
| `pipeline_param_catalogue` | `param_offers`🧩 (each offered key's `param_row`🧩 description and `param_options`🧩 menu, as the wire reads it) `param_indistinct`🧩 · `output_schema_descriptions.<path>`🧩 · `response_format`🧩 + the matcher's `note`🧩 |
| `block_pool` | per field `text`🧩 |
| `demo_pool` | the parent's `shots`🧩 per node, `k_max`🧩 · each row's `sample_tag`🧩 `query`🧩 `ground_truth`🧩 |
| `recombination_pool`, `l2_recombination_pool` | each entry's `label`🧩 `level`🧩 `main`🧩 and `loci`🧩 values · answered as `main`🧩 `donor`🧩 `from_donor`🧩 `changes_description`🧩 |
| `l1_layout` | `persona`🧩 `task_intent`🧩 `thinking_style`🧩 `problem_description`🧩 · the `possible`🧩 panels in no region |
| `l1_overrides` | `n_variants`🧩 `temperature`🧩 |
| `l1_signal_catalogue` | `mandatory`🧩 less `silent_l1_panels`🧩 |

## Mechanics

- `facade.py::PotterView` reads the node's own context, whose LAST round the bench folds in (`Cycle.absorb_round`) before its adapters run, so `l1_critique` reads the round it distils. A view renders each panel once (`facade.py::PotterView.rendered`), which `fill` and the L1 layout menu both read, and derives a row fact several panels read once (`facade.py::view_fact`); `fill` is the one door a prompt is composed through. Every panel window turns by one rule, `bundle.py::rotated_by_round`: round 1 reads the head.
- Prose tokens fill a value: `{{n_variants}}` in `l1_generate` (a caller extra) and `{{critique_axes}}`, `{{critique_notes}}` and `{{critique_notes_key}}` in `l1_critique` (signals, filled after the layout panels). Every `problem_description` body is empty: its panels come from the layout.
- **`L1_MANDATORY` is two kinds**: a field L1 cannot OPERATE without (parent prompt, plan, framing, mutation surface, failure digest), and the sole carrier of a state L1 must not enter BLIND (`answer_distribution`, `measurand` + `confounds`, `failing_samples`, `mutation_memory`, `escalation_panel`). Missing after a merged edit fires `l1_layout_missing_mandatory`, a guard breach routing to L3.

## L1 layout — L2's structural edit surface

L1_GENERATE's prompt is composed by walking a per-region list of injection names (`records.py::L1Layout`, declared IN RENDER ORDER) through the registry. L2 owns the layout; the registry is closed and code-derived. Static text in each region stays; `answer_format` is not a region (L1's output schema, a code contract). An injection needing to differ per layer is two injections.

**`VOLATILE_REGION` is the provider prefix-cache boundary**: a changing panel ahead of it re-bills the static template at full rate every round. An import-time assert holds every floor behind the line; `validate_l1_layout` reports an EDIT that crosses it (`l1_layout_voids_prefix`, soft — placement is a real axis). `PREFIX_STABLE_PANELS` is the exemption, and **membership is a claim about a WRITER, not a renderer**: `task_context` is its one member because no layer writes the operator's framing.

**Default floor** — `L1_GENERATE_LAYOUT.floor`. Order is priority: `dispatch/compose.py` selects in layout order, so the decision frame is placed before a large panel can crowd it.

**Validation — HARD / SOFT.** `validate_l1_layout(layout, *, spec, prior_layout)` against the node's `NodeLayoutSpec`:

- HARD — missing mandatory placeholder, name outside the node's `possible`. L2's edit keeps the prior layout and appends to the guard-breach stream; it is judged as the round's selection will lay it (`dispatch/layout.py::steered_layout`), so a steer the selection refuses is never written and a laid layout that breaks raises at render, never a silent floor. An L4 override is REJECTED at proposal, by the inner member's own `LayoutNode.lever_refusals` asked through the connector (`Connector.arm_refusals`) at the bench's admission, and rides `validation_failures` as `type_mismatch` — substituting the floor would spend an inner campaign on the parent's information flow. `resolve_layout_override` is the one derivation both boundaries ask.
- SOFT — `l1_layout_voids_prefix`, `l1_layout_unchanged_from_prior`: applied, reported on the same stream; a `ValidatorOutcome` carries no score and no severity, so no consumer escalates on the stream alone (§ Trigger — when L2 fires: a refusal, not the stream, fires L3).

**A signal sits in at most ONE region** — `fill` appends one render per occurrence. An edit names the region a panel moves to, so only the floor could name one twice, and `dispatch/layout.py`'s import-time block asserts it does not.

## Trigger — when L2 fires

The `ladder` slice (`records.py::Ladder`) is a frozen value replaced whole and banked on the round it stands on. After every L1 round `escalation.py::bank_round` applies the `StallEffect` `domain/round_ending.py::RoundAdvance` declares (`stall`) for the round's `Election.advance`; at `l1_patience` L2 fires. Preemptors fire L2 before patience (`escalation.py`); `l1_edits_alike` calls it the round the edits are alike, read off what each names, never off its words: every edit's `targets_rows` lie inside one cluster of the critique L1 read, which named another; `l1_evidence_starved` routes a starved round to L2 so it can read `evidence_health` and refine or **terminate**. Deterministic rules only route: termination belongs to the most-general reader, and a backend-coupled deterministic check only WARNS. The decision is `escalation.py::L2EscalationTrigger` (`inputs.reading.rule` names the rule), ARCHIVAL (no `Replayed`): a fold over the cycle's escalation history, not a function of one round. On resume the ladder is taken from the last standing round's `optimizer_state` (`SliceMap.seat`), not re-derived.

**A REFUSED L2 layout edit fires L3 at once**, bypassing both patiences, and not on an `escalation_ladder` that stops short of L3; it is deterministic from L2's output on the round file, so a resume reproduces it without a decision record. The trigger reads the refusal (`TransitionResult.l1_layout_refused`: a HARD breach, or an edit naming a region the node does not open, `dispatch/layout.py::unplaceable_edit`), never the guard-breach stream, which also carries the inert SOFT outcomes. A heal answers a refusal, not a stall, so it leaves the reading `l3_patience` compares untouched (`escalation.py::l3_fired`); every L3 fire banks an `L3EscalationTrigger` whose `inputs.heal` says which kind it was.

## Inputs and outputs

**L2 judges the edits, not the failures** ([`../architecture.md`](../architecture.md) § Escalation — potter's controller): are they diverse, are they tailored. So `mutation_memory`, the edits tried side by side, is in its mandatory set beside the critique's clusters they should act on. L2's injection set is `L2_CONTEXT_LAYOUT.floor`; no L2-only surface object exists. A refused edit fires L3 at once, so by L2's next fire it reads the new `plan`. The wire model is `dispatch/schemas.py::L2ContextOutput`; every field is optional at the PARSE boundary — a missing one leaves its state untouched. The LEVERS: `l1_layout`, `l1_overrides` and, under `recombination_host: l2_context` (`L2RecombiningOutput`, closed on the `l2_recombination_pool` ids), `recombinations`; a fire may pull none. The `note` rides every fire and is what the next L1 reads, in `escalation_panel`: the edits by label, the rows by id, what to do differently (`l2_note_substantive`, `l2_evidence_anchored`); an absent one is REPORTED, never replaced by a stand-in. `terminate_proposal` is the HITL exit: the cycle halts (`StopReason.OPTIMIZER_ABORT`). Both control outputs are gated by their capability bit, and each is a whole reply (`dispatch/schemas.py::OneMove`), so a proposal alone is scored as no steer — [`potter/CLAUDE.md`](../../promptpotter/application/optimizers/potter/CLAUDE.md) § The layer-control channel. Two fields the schema deliberately lacks: `task_context` (frozen) and `action` (probe rounds are not wired — [`../specs/roadmap.md`](../specs/roadmap.md) § Probe rounds).

`l1_layout` is **a per-region EDIT, not a replacement** — it moves the listed panels and keeps the rest (`dispatch/layout.py::edit_layout`, the one door L4's `layout` param takes too), addressing only the regions `NodeLayoutSpec.regions` opens (for `l1_generate` the volatile region alone); `l1_overrides` are numeric, laid key by key over the standing steer.

### How L2 steers L1

The note, in words, and two channels on ONE carrier — a node overlay on `l1_generate` (`optimizer_contract.py::Steer`), keyed as that node's config is and laid last on the round's selection (`bench/cycle.py::RoundContext.optimizer`), so `NodeContext.knobs`, `Calls.levers` and the call settings read it:

| Channel | Overlay key | L1 effect |
|---|---|---|
| Attention | `layout` (whole, validated) | `DispatchHub.fill` walks it and appends each named injection to its region |
| Exploration | `n_variants`, `temperature` | the next call — `n_variants` (capped at `n_variants_steer_cap` times the knob's, `L1Generate.bounded_steer`) via the `{{n_variants}}` caller extra, `temperature` out-of-prompt |

Anything L2 wants L1 to see is a registered injection in `l1_generate`'s `possible`; L1's static template text and `answer_format` are out of its reach.

### Side effects — `L2Context.land`

Memory and ladder (`records.py::L2Memory`, `L3Memory`, `Ladder`) are potter's state slices, each written by one layer and never a field of the individual, so they carry across every adoption and every round banks them as `optimizer_state`. What the models cannot say: **`L3Memory.note` is sticky free-text**, cleared only when L3 fires again; **the L1 critique is on neither memory** (`OptimizerState.feedback`); `task_context` rides `Session.framing`. **A fire lands in the next round's opening, so that round banks it** (its walk, then its close): a re-entry before the walk is banked fires again off the rule the closed round carries (`Round.controller_rule`), and a fork takes the state the line learned up to the fire.
