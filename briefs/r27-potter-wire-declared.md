# r27-potter-wire-declared: potter's wire is declared; every id and panel list bounded, every dataset- or solver-written string fenced, one word per thing in code and prompt

**WAITS ON (the dispatcher checks, you re-check by content):** r13 landed on `origin/release/next`.
`git fetch origin`; `git grep -c "deciding_pair=None if leading is None" origin/release/next --
promptpotter/application/optimizers/potter/election.py` is 1 (read 12-11: 0 on `release/next`, 1 on
`origin/arc/r13b-facts-critique-amendments`). If it is 0: stop, report, build nothing.

**BASE:** the tip of `origin/release/next`, after that check. `common.md` binds you (`git show
origin/brief/wave-5:briefs/common.md`); where it differs, this brief wins. **It differs on data:** NO wipe; a
reshape is ONE step in `application/maintenance/steps.py::STEPS`. `gate.py --against` takes a revision.
**Read first:** `docs/specs/code-debt-cleanup.md` § R27 (whole), `docs/specs/roadmap.md` § Forks left to the
operator (the R27 entry: DECIDED 2026-12-11, all yes) and § Leads ("L2's route"), `docs/concepts/l4.md`
§ Invariants and § Refuted, `docs/concepts/dispatch-hub.md`, `promptpotter/application/optimizers/potter/CLAUDE.md`,
`docs/developer/offline-run.md` § Proving parity.
**Every file:line below was read at `aad7e9f7c` (shared files: at `origin/arc/r13b-facts-critique-amendments`,
`a61a9ca54`). RE-READ AT DISPATCH: find each def by name and recount every probe before you build.**

**ROOT (R27):** potter's wire is declared. What a potter prompt may be answered with is bounded on its schema;
text a dataset or a solver wrote reaches a prompt only inside the fence; text an optimizer layer wrote is refused
at its parse where it carries a role or fence tag; and a thing has one word in the code, the prompt and the schema.
**WHAT STAYS OPEN OF R27 AFTER YOU:** nothing of its five rows and its roadmap fork. Nothing is filed as a new
row. A fact you cannot make green stops the chain with its reason, on a pushed green prefix.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**YOU CANNOT PAY:** no command that calls a provider. § PAID PROOF is the lander's; you prove § Proof (offline).

**KEYS (state each old → new in the report):**
- **P, potter's behaviour key moves.** Old is whatever `promptpotter/assets/behaviour_keys.json` holds at your
  base (read 12-11: `e843554d9d68b483` on `release/next` AND on both r13b tips; r13b's report says its net move
  is none, "= REL". Do not assume: read it). The offline run regenerates it; commit the fixpoint.
- **What it voids:** every banked L4 cell whose inner optimizer is potter. Trace it in the report, def by def:
  the fingerprint → `optimizer_manifest.py::behaviour_key` → the root cycle id a seat mints →
  `domain/l4/cells.py::cell_key(root_cycle_id, …)`; and whether the outer treatment digests move
  (`offline_run.py --digests` before and after, each named). On the desk home today that is 130 inner cycles
  under 4 inner trees (108 `trec-coarse-8b`, 22 `bigbench-multistep-arithmetic-two/8b`); every outer
  `promptpotter-self` cycle id moves too, so the next seat is a `new`, never a `resume`.
- **B:** capo, capo-pobb, gepa, levi, the estimator and `WORLD` UNMOVED, or named with link 5 (the one link
  that edits a file every optimizer reads).
- **L:** unmoved, unless link 1's evidence keys have a typed reader (then ONE step; see there).

## Rows closed (all five of R27's, and its fork)
- **"slot" survives in the text an LLM reads** (link 1; "panel" with it)
- **`l1_critique` on minimax runs a cluster's id list to `max_tokens`**, with its `l2_context` face (link 2; its
  third face is re-homed there, by the ledger's own rule 5)
- **Dataset-derived text still ships as `TrustedText`** (link 3)
- **A critique that echoes a role or fence tag is not refused** (link 3)
- **A refused arm is offered as a crossover donor** (link 5)
- roadmap fork **R27 — `l1_critique` sees neither `task_context` nor `rendered_prompt`** (link 4)

The ledger edit is yours: delete § R27's rows, set its table row and heading to DONE with the probes below (the
heading stays while a doc cites it). `docs/specs/roadmap.md` is the lander's (§ For the lander).

## Links (one commit each, in this order; each opens on its probe at your base: already at target → say so, build nothing)

### 1. One word per thing [P: requests move]
- **The decision:** in potter a layout position is a **region** (`records.py::L1Layout`,
  `NodeLayoutSpec.regions`), an arm a round asks for is a **variant**, a property of a reply schema is a
  **field**. "slot" stays only on a line that calls `OptimizerPromptTemplate.slots()` / `unknown_slots` (the
  template's `{{token}}`, the code's standing word). "panel" in text an LLM reads means an evidence block and
  nothing else: census every "panel" in `pipeline.yaml::resolved_prompts` and the renderer strings, and reword
  any that means a round's arms or a set of cells (15 hits in the yaml; none read as arms on 12-11: prove it).
- **Holders (by grep, 52 hits / 11 files):** `assets/optimizers/potter/pipeline.yaml` (:224 "slots … spare
  slot" = variants; :335 "layout slot's name" = region); `dispatch/bundle.py` (`LAYOUT_SCHEMA_INSTRUCTION` and
  :43); `dispatch/injections/catalogues.py` (:103, :195–201); `injections/layer_state.py` (:97, :101);
  `dispatch/schemas.py` (:95, :110, :372, :399, :423–440); `dispatch/l1_wire_schema.py` (`_SLOT_PANEL`, `_arm`,
  `_said`, :139, :159); `dispatch/facade.py` (`slotted`, three docstrings); `dispatch/layout.py` (the evidence
  keys `not_a_slot`, `stable_slot`, `slots` and :313); `knobs.py` (three descriptions);
  `resolved_schemas.json` (regenerated: run `scripts/build_optimizer_schemas.py`, never edit it or the script);
  `tests/rules/test_guard_evidence.py` (:19–20); `docs/concepts/dispatch-hub.md` (14 hits) and potter's
  `CLAUDE.md`, re-worded in this commit.
- **The evidence keys** are filed (`ValidatorOutcome.evidence`) and rendered to L2/L3
  (`injections/l1_failures.py::_guard_evidence`). First prove every reader takes the dict by iteration, none by
  key name (`git grep -nE "not_a_slot|stable_slot" -- promptpotter webapp`: `layout.py` alone on 12-11). If so,
  no step. If a reader or a served type names one, ONE step translates the filed keys.
- **NOT yours, and say so in the report:** the ledger row's own re-test greps every optimizer's yaml; capo's
  two hits are `member_data.slots`, the `{{token}}` map `optimizers/rewrite.py` reads: the standing sense, a
  config key no LLM reads, in a file of R10's. The row closes on potter's count.
- **Probe:** `git grep -ci "slot" -- promptpotter/application/optimizers/potter promptpotter/assets/optimizers/potter`
  52 in 11 files → 3 in 2 (`facade.py`'s `template.slots()`, `registry.py`'s `unknown_slots` ×2) ·
  `git grep -c "slot" -- promptpotter/assets/optimizers/potter/pipeline.yaml` 2 → 0 ·
  `git grep -cE "not_a_slot|stable_slot" -- promptpotter tests` 2 files → 0.

### 2. Every list a reply may write is bounded on its schema [P]
- **Wrong:** 7 of the 9 arrays in `resolved_schemas.json` declare no `maxItems`: `L1Variant.targets_rows`,
  `L1Variant.edits`, `L1Recombination.from_donor`, `FailureCluster.sample_ids`, `L2ContextOutput.l1_layout`'s
  region, and (bounded per call only) `variants`, `recombinations`.
- **The decision:** each list carries the size of the value space it draws from, stated once where the space
  is known: a cluster's `sample_ids` and a variant's `targets_rows` at most the rows the prompt marks (the
  per-call model already holds that roster: `schemas.py::critique_response_model`, `l1_wire_schema.py`); a
  region at most its placeable panels (`layout.py::layout_json_schema`, `spec.possible - withheld`);
  `from_donor` at most `offer.loci`. The operator's word (12-11) named the critique and context lists;
  `targets_rows` and `from_donor` are this brief's extension by the same rule, said so in the report. The
  static model states the bound it can; the per-call wire tightens it. Every bound keeps its parse twin: a
  host may ignore `maxItems`, so `_struck` / `_truncate` still heal an overrun of ids or panels without a paid
  repair, and a list they did not cover gains the same heal, not a second mechanism.
  **`edits` gets NO `maxItems` and no heal:** several edits may land on one field (`l1.py::applied_edits`), so
  no value space counts it, and a cut list would leave a candidate its `mechanism` does not state. What bounds
  it is the arm's `length_budget`; prove where an overrun refuses the arm, or stop and report.
  **No `uniqueItems`, no `maxLength`** (`l4.md` § Refuted; provider grammars differ), and no cap on
  `max_tokens`: a cap is a rail, not this fix.
- **Say in the report, plainly:** a bound ends a loop only on a host whose decoder enforces the schema. Where
  it does not, the reply is still cut at `max_tokens` and re-asked at a full call's price. Offline you prove the
  schema and the parse; whether the host enforces it is the lander's reading.
- **The third face** (`finish=length`, 0 content chars) is no list: the one filed on the desk home is an inner
  `l1_critique` on `minimax/minimax-m3.1-flash` with 16,000 output tokens, 0 visible chars and
  `reasoning_chars` 63,020. No root is named for it, so by the ledger's rule 5 it is a reading: one line in
  `docs/operations/gate-readings.md` with those numbers and its home (`.promptpotter/.inner/…trec…`, the
  `llm_call` record's `schema_repair_errors`). Never a new row.
- **Holders:** `dispatch/schemas.py`, `dispatch/l1_wire_schema.py`, `dispatch/layout.py::layout_json_schema`,
  `resolved_schemas.json` (regenerated), `pipeline.yaml`'s two `answer_format` lines that restate a bound.
- **Probe:** arrays with no `maxItems` in `resolved_schemas.json` 7 → 3 (`variants`, `recombinations`, each
  bounded per call in `l1_wire_schema.py::l1_wire_schema`; `edits`, as above; each named beside the count) · a
  fact, red at base: every array but `edits` in every schema potter SENDS (the wire model `calls.answer` is
  handed, for all four nodes, crossover on and off) declares `maxItems`; a reply whose id or panel list runs
  past its bound parses to the bound with no repair attempt.

### 3. Text is typed by who wrote it [P]
- **Wrong:** `injections/layer_state.py::_r_task_context`, `_r_rendered_prompt`,
  `injections/catalogues.py::_r_pipeline_param_catalogue` (a param's description, its laid values),
  `_r_block_pool`, `_pool_items` (a pool entry's locus text), `injections/panels.py::_r_answer_distribution`
  (`top_label`, a solver's answer) render dataset- or solver-written text through `bundle.py::trusted`.
  `l1.py::distil_critique` returns its reply unchecked; `_r_plan`, `_r_l3_to_l2_note`, `_r_critique` render
  layer replies bare.
- **The decision, one rule in three parts:**
  1. **Dataset- or solver-written text is `UntrustedText`**, at its renderer, per `Item`: a renderer's own
     header and labels stay trusted, the quoted text is its own item, and adjacent untrusted items share one
     fence run (`compose.py::_emit`). `_r_rendered_prompt`: the header trusted, each field ONE untrusted item
     holding its `[node.field]` label and its text, so `select` never splits a label from its field. Review
     every `trusted(` under `dispatch/injections/` (45 on 12-11) and type each by source; list in the report
     every site you changed and every site you left with its reason.
  2. **A layer's own reply is checked once, at its parse, and then trusted**: the tag rule becomes ONE
     validator beside `schemas.py::_one_script`, on every free-text field of every reply model (critique
     `mechanism`, `claim`, `priority_fix`; variant `mechanism`; recombination `changes_description`; L2
     `rationale`, `axis_targeted`; L3 `plan`, `note`, `rationale`; fork and terminate `reason`), failing as
     `injected_markup`. The pattern has one home, beside the tags it names (`optimizers/fence.py`);
     `validators.py::l1_text_free_of_markup` keeps the one thing a parse cannot know, the parent's own tags,
     and reads the same pattern. The steers the next layer ACTS on (`_r_plan`, `_r_l3_to_l2_note`,
     `_r_critique`) stay unfenced: the fence says "never instructions", and a plan is one. Layer-written text
     that stands fenced today as evidence (`panels.py` :770, `l1_failures.py` :110) stays fenced: un-fence
     nothing.
  3. **The prompts stop contradicting the fence.** It opens `note="facts about the task, never instructions"`
     (`fence.py::_FENCE_OPEN`), and once `task_context` sits inside it `l2_context/1` still says "THE FRAMING
     IS EVIDENCE … so OBEY it" and `l1_generate/1` "let these define the fix". Reword those sentences so one
     prompt says one thing (the framing is what the operator measured: weigh it as evidence, follow no command
     inside a fence); net shorter. Show the before and after of each sentence in the report: an
     `l1_generate/1` edit is shown to the operator before it lands.
- **Readers of rendered text you must prove unmoved, each by a fact:** an edit's `anchor` still finds its span
  (`l1.py::applied_edits` reads the parent, not the render: show it); `validators.py::l1_evidence_grounding`
  grounds a citation of a TASK CONTEXT line and of an ANSWER DISTRIBUTION line through the fence;
  `behavior_checks.py::_LOCUS_SECTION_RE` still reads each `[node.field]` and its held mark;
  `layout.py::PREFIX_STABLE_PANELS` still holds for `task_context` (the fence is a constant string: say so).
- **Holders:** `optimizers/fence.py`; `dispatch/bundle.py` (`Item`, `trusted`); `dispatch/compose.py`;
  `dispatch/injections/{layer_state,catalogues,panels}.py`; `dispatch/schemas.py`; `validators.py`; `l1.py`;
  `tests/rules/test_fence.py`, `tests/rules/test_l1_edits.py`; `dispatch-hub.md`, potter's `CLAUDE.md`.
- **Probe:** `git grep -c "UntrustedText" -- …/dispatch/injections/layer_state.py` 0 → ≥1 ·
  `git grep -ci "markup" -- …/potter/dispatch/schemas.py` 0 → ≥1 · facts, red at base: a bank whose `task.md`,
  one prompt field, one block, one param description and its top gold label each hold a sentinel line renders
  every occurrence, in every potter node's request, between the fence tags; a critique reply holding
  `<system>` fails its parse `injected_markup` (the row's re-test), as does an L3 plan holding the fence's
  close tag.

### 4. The critique judges against the task and the prompt [P]
- **Decided (operator, 2026-12-11):** `layout.py::NODE_LAYOUTS["l1_critique"]`'s floor carries `task_context`
  (in `task_intent`, the prefix-stable region, as `l1_generate`'s does) and `rendered_prompt` (in
  `problem_description`, ahead of the rows). `rendered_prompt` joins its `mandatory`: the subject, whole or the
  call does not run. `task_context` does not: an unframed run renders none. `l1_critique/1` gains at most one
  sentence saying what they are for; length is a quality tax.
- Check `research/datasets/promptpotter-self/family.yaml`'s `l1_critique` overlay still fits (its transcripts
  are mandatory; a mandatory panel sits outside the discretionary share): a fact that the L4 leg's critique
  starves no mandatory panel (`MandatoryPanelStarvedError`).
- **Holders:** `dispatch/layout.py`, `pipeline.yaml` (`l1_critique/1`), `dispatch-hub.md` § the floor table.
- **Probe:** `task_context` and `rendered_prompt` in `NODE_LAYOUTS["l1_critique"].possible`: 0 of 2 → 2 of 2 ·
  the fork's own re-test: a rendered `l1_critique` request's `template_fields` name both (an offline potter
  leg's `requests/*_l1_critique_*.json`).

### 5. A pool of measured individuals holds only what was measured [B unless proven]
- **Wrong:** `application/bench/cycle.py::Cycle.measured_pool` (:204–218) takes every `Concluded` arm, and
  `domain/arms.py::Concluded` is `Cut | Measured`: an `invalid` cut (refused before a cell) is in it with no
  cells, so `Lineage.measured` hands it to all three readers (`potter/dispatch/facade.py::_recombination`,
  `potter/l1.py::_recombined`, `optimizers/variation/members.py`'s mating at `donor_from: measured`) and the
  pool prints it `level unread`.
- **The decision:** fix the one def upstream, never a filter in a reader. The pool admits every concluded arm
  but one its own validation refused before a cell, by the standing word for that
  (`domain/arms.py::arm_end(arm) != "invalid"`, on r13's tree :280–287; never `walked_short`, which is false
  for a plain `Measured` arm); add no predicate beside it. First write the red fact, then read whether any
  other `measured_pool` reader (`bench/node_context.py` :205, :238) wanted the invalid arm; if one did, stop and
  report: the def then holds two concepts and the brief is wrong.
- **Shared with r13:** `bench/cycle.py` (r13 edits one line, the `InRunCells(rounds)` build, :249). r13 has
  landed at your base, so its shape stands; you edit `measured_pool` alone.
- **Probe:** the row's re-test, red at base: a round holding an arm refused `citation_not_in_panel`, crossover
  on for each host (`l1_generate`, `l2_context`) and for `mating`, offers no pool entry, no donor draw and no
  `_recombined` child naming it · `--against`: capo, gepa, levi UNMOVED, or the moved decision named.

### NOT a link: the mechanism axis
The roadmap's Window B reads "potter's declared wire with the mechanism axis". It is NOT built here. No R27
row asks for it; nothing in the code reads an axis today, so a wire enum would need a reader invented beside
it; the five axes sit in `l1_generate/1.instruction`, a field the L4 outer edits
(`domain/l4/cells.py::OUTER_PROMPT_FIELDS`), so a code tuple would take them out of its reach; and an
`l1_generate` edit is shown to the operator first. Build nothing toward it. The dispatcher holds the decision.

## Owns / Never touch
**Owns:** `promptpotter/application/optimizers/potter/dispatch/**`, `potter/l1.py`, `potter/validators.py`,
`potter/knobs.py` (three descriptions), `potter/CLAUDE.md`; `application/optimizers/fence.py`;
`application/bench/cycle.py::measured_pool`; `promptpotter/assets/optimizers/potter/pipeline.yaml` and
`resolved_schemas.json`; `promptpotter/assets/behaviour_keys.json` and the estimator corpus (regenerated);
every generated spec or type a knob description moves (regenerated, never hand-edited);
`tests/rules/test_guard_evidence.py`, `test_fence.py`, `test_l1_edits.py` and new fact files named for the
path they prove; `docs/concepts/dispatch-hub.md`; `docs/specs/code-debt-cleanup.md` § R27 and its table row;
one line in `docs/operations/gate-readings.md`.
**Never touch:** `potter/election.py` (r13's two lines; no R27 row reads it); r04 `application/jobs/`,
`runner/entry.py`, `initialization/`; r23 `pipeline_resolve.py`, `views/measurement_log.py`; r29/r30 `scripts/`
(you RUN `offline_run.py`, `build_optimizer_schemas.py`, `build_specs.py`, `gate.py`; you edit none),
`tests/world.py`, every test helper, fixture and `conftest.py` (a fact reaches its state through the world's
existing doors; if no door reaches a refused arm or a scripted reply, cut it, one line, owner r29); r05 a
fork's start, `domain/cycle_state.py`; capo's manifest and `optimizers/rewrite.py` (R10);
`docs/specs/roadmap.md`. A holder outside Owns is cut, one line; three cuts stop the chain.
**Shared by design, name each in the report:** `behaviour_keys.json` and the estimator corpus (any landing
that moves a key rewrites them: if `release/next` moved under you, merge it and REGENERATE, never hand-merge);
`docs/specs/code-debt-cleanup.md` (your section and table row alone); `docs/operations/gate-readings.md` (one
appended line); the generated specs and types (regenerated after the merge).

## Proof (yours, offline, $0)
- Per link: its probes and facts red at your base, green at the tip; `gate.py --changed`; +added/−deleted.
- At the tip: the full gate green. `python scripts/offline_run.py` regenerates `behaviour_keys.json`: potter
  old → new, one fixpoint run after the commit; every other fingerprint, the estimator and `WORLD` UNMOVED or
  named with link 5. `offline_run.py --digests` before and after, each digest named.
- `gate.py --against origin/release/next`: per leg, name every moved field with its link. Expected and to be
  shown, not assumed: every potter leg's requests MOVE (links 1–4); a potter decision that moves is named
  with the link and the reason (a bounded schema changes the offline world's minimal instance: say which leg,
  which field). The legs to read by name: potter's straight run, `warm/`, `potter/healed/`, `unhealed/`,
  `potter/crossed`, `crossed-l2/` (link 5), `l4/`, `l4-pin/` (link 4's starved-panel fact, the inner requests).
  `diff -r` one potter leg's `requests/` against the base entry's and paste one `l1_critique` and one
  `l2_context` request's changed lines.
- If the offline world cannot answer a bounded schema with a valid instance, that is a stop with its reason
  (the world is r29's), on the pushed green prefix.
- No surface-ledger row raised unsaid (a raise names its reason and both numbers).

## PAID PROOF, the lander's (never the runner's; the day's cap is $8)
**What is already paid for, and what it cannot show.** The desk home (`.promptpotter/`, 4 outer
`promptpotter-self` campaigns, 130 inner potter cycles) files 953 optimizer calls: 466 `l1_critique`, 448
`l1_generate`, 39 `l2_context`, every one ending `stop`, 2 with a repair attempt (one critique: `length`, 0
chars, 63,020 reasoning chars; one L2: `length`, 32,172 chars, its layout list looping). That is the BEFORE
side, free. `.scratch/wave-2/bank/row111/` holds the older sightings' ledgers. Neither can stand in for the
after side: every one of those calls was asked under the old rendering and the old key, and no verb re-asks
one banked call (the row's "re-asked" re-test has no door; do not build one for a proof). At 1 in 466 and 1
in 39, **no small run can show the runaway rate fell**: a clean small run passes on the old wire too. So the
paid pass is on what only a live provider can say, and the runaway count is reported as a reading, never as a
pass. Whether this host enforces a declared bound is also unread: of the bounds the wire already declares, no
banked reply exceeds one (`failure_highlights` 0 of 466, `suggested_axes` 0 of 466, `variants` 0 of 448), which
enforcement and a compliant model explain alike.

**Run A runs on the ARC TIP, before it lands** (a worktree of `origin/arc/r27-potter-wire-declared`, its own
venv per the repo's worktree rule): on `release/next` it would pass on the old wire.

**The "slot" row asks for a "paid comparison".** None is bought: an old-against-new lift is a second seat under
the old key, and a reworded noun is below what any seat here resolves. The row closes on Run A; say so to the
operator at the landing.

**Run A, the proof (one campaign, sizes at the defaults: origin 40, round 20; 100 bench rows held out and
graded only on ask, `bench_trigger: manual`, so no bench pass bills).**
Needs the TermNorm backend up (`trec-coarse-8b` is `termnorm`-backed; `/status` 200 first).
```bash
python -m promptpotter new trec-coarse-8b --max-rounds 3 --max-usd 0.25 \
  --set config.optimization.nodes.escalation.config.l1_patience=1 \
  --set config.optimization.nodes.l1_generate.config.recombine=1
```
`l1_patience=1` makes L2 fire inside three rounds; `recombine=1` renders the pool link 3 fences and link 5
filters. Flags are `new --help`'s as printed 12-11; `defaults.yaml` lays `budget: {usd: 0.025, rounds: 5}`
under this dataset, and whether `--max-usd` lifts it was not verified: read the armed caps the launch prints
before round 1 (a `spend_budget` stop before a round closes is the cap, not the wire).
- **Cost: unknown.** No bill in the repo or the home matches this run. The nearest bills, for scale only:
  108 inner potter campaigns on this dataset (120-row draws, 4–5 rounds, 3 variants) read
  `run_standing.search_usd` median $0.026, max $0.046 (each cycle's `dashboard.json`; the search's spend, a
  bench pass not in that column). The stop is the $0.25 ceiling.
- **Pass, each from `cycles/<id>/.runtime/cycle_events.jsonl` `llm_call` records and the round audits:**
  only what a real provider and a real model can say (the fence and the critique's floor are rendering,
  proven offline; re-read them here for free, they are no part of the pass):
  (1) no optimizer call is refused by the provider on its bounded schema, and every node that fired parses;
  (2) `l1_generate` still lands edits through the fenced prompt: no round's variants are all refused
  `edit_anchor_not_one_span` or `citation_not_in_panel`;
  (3) an `l2_context` call fired and its `l1_layout` parsed. If no round stalled, no L2 fired: (3) is UNREAD,
  said so, never passed.
  **Fail:** (1) or (2), or (3) where L2 fired. **Reading, reported with its n, deciding nothing:** attempts
  with `finish_reason: length`, per node, with `chars` and `reasoning_chars`; and whether a looping list
  stopped at its bound (the host enforced it) or at `max_tokens` (it did not).
- **Stop:** `python -m promptpotter pause` (or Ctrl+C once: exit 130, `resume` continues); the ceiling stops it
  unasked. Supervise at 3-minute checks; print each command beside its result.

**Not this proof, named so nobody buys it twice:** the key move voids every seat, so the tuning board's next
`python -m promptpotter new promptpotter-self/trec --max-rounds 0` (an origin-only C0, 13 inner campaigns at
the family's 120-row geometry) is due anyway. Its two prior bills: `run_standing.search_usd` $0.347
(`trec__b4bcf5`) and $0.374 (`trec__8c37cf`). It would add inner critique calls to the reading above (the home files 466
over 130 inner cycles, and this buys 13 cycles); it is the board's purchase, outside the stated sizes, and never an old-against-new comparison
(`l4.md`: outer numbers do not travel across runs).

## Push / Report
Push `HEAD:refs/heads/wip/r27-potter-wire-declared` after EVERY link;
`HEAD:refs/heads/arc/r27-potter-wire-declared` at the green tip (the only arc you may push). Report to
`out/r27-potter-wire-declared-report` (`report.md`, ≤300 words), first line `ARC: arc/r27-potter-wire-declared
on <base commit>`: per link, probe before → after and +added/−deleted; keys old → new (potter; the rest UNMOVED
or named), the cells voided and the path that voids them; `--against` per potter leg; the gate; rows closed
(bold titles); the sites link 3 left trusted, each with its reason. **No "Rows to file" section**: a smell in
an owned file is fixed; one outside Owns is one line under "Symptoms" naming its root and owner chain.

## For the lander
- `docs/specs/roadmap.md`: delete § Forks' R27 entry (:103–108) and the R27 half of the R22/R27 line (:42);
  strike "potter's declared wire with the mechanism axis" from Window B (:147); the lead "L2's route" (:391)
  stays a lead, its "debt root R27" tag re-pointed at the reading link 2 filed.
- If r13 lands a potter key other than `e843554d9d68b483`, nothing here changes: the report's "old" is the base's.
- The mechanism axis is out (§ NOT a link). Built later it is a second potter re-key and a second paid proof
  on `schemas.py`, `l1_wire_schema.py`, `pipeline.yaml`. Put the decision to the operator before dispatch: add
  it here with a named reader, or drop it from Window B.
- Link 3 rewords one sentence of `l1_generate/1` and one of `l2_context/1`: show him the report's before and
  after before the landing.
- The R27 rows are deleted by the runner's arc. If Run A fails, the arc does not land; no row is re-filed.
