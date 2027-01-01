# application/optimizers/potter/ — potter's L1 / L2 / L3 agent contracts

<dispatch-first>
**Fix a bad prompt in the dispatch hub** (`dispatch/`, `DispatchHub.fill`, routed per [`dispatch-hub.md`](../../../../docs/concepts/dispatch-hub.md)), the one place shaping may be creative; a bad block is reshaped at source, never patched downstream.
</dispatch-first>

## Origin = conservative floor

**Every tunable in `dataset.yaml` `pipeline.nodes.{name}.config` starts at its FLOOR**; L1 expands upward on evidence. `reasoning_effort`'s floor is the model's, so the overlay never spells one.

## Stops and the ladder

- **Boundary stops are the bench's** (`application/run_stop.py::standing_tripped`); potter's `escalation` node stops on its own exhaustion, a layer through `terminate_proposal`. No round-number threshold inside the loops.
- **`escalation_ladder` (`full` / `l1_l2` / `l1`) is the ablation arm**: a patience paces the ladder, never shortens it, and L1's prompt is identical across arms.

## The election is the fair test

An arm is crowned only on the samples it shares with the adopted pick (`election.py::RoundWinner`), never on rates read on different samples ([`architecture.md`](../../../../docs/architecture.md) § A winner is elected on the same samples).

## L1 — what `l1_generate` may propose

- **Mutate only with cause** (stall, critique / axis-memory evidence, the frozen `task_context`); a panel speaking against a mutation vetoes it.
- **L1 never writes `answer_format`** (an operator's authored arm may: an L4 outer's, on the inner node): every node reads the target through `dispatch/bundle.py::l1_target_schema`, rejected at parse (`forbidden_axis`); there a node the run's cells observed never running (`Target.nodes_ran`, an L4 cell's `InnerCellFacts.nodes_called`) is held whole, and an unobserved roster (`None`) keeps the menu. <!-- probe: git grep -cE "[^(]target\.schema|Target\)\.schema" -- promptpotter/application/optimizers/potter/*.py == 0 -->
- **A round makes ONE request, the same whatever happened before** ([`the-loop.md`](../../../../docs/concepts/the-loop.md) § One round, start to end), its words differing by whether the prompt in hand is a start (`dispatch/bundle.py::elements_ask`): `n_variants` sends it again under other seeds, never a second kind of ask.
- **It writes elements of one node, each whole, never a part of one** (`facade.py::PotterView.written_node`, in turn over the prompt nodes; none where the run moves settings alone, as an L4 outer's does): every open one of a start, later those the misses speak for. One it does not name stays the parent's.
- **A declared element holding text is never emptied; an added one is a locus like any other**, in the one order `domain/pipeline_schema.py::PipelineNode.elements` decides. A setting or a shot moves only through `<settings>`. The `<change>` line becomes the child's `changes_description`.
- **Its call sends no reply schema**, which would switch its thinking off at the host ([`structured-output.md`](../../../../docs/research/structured-output.md) § A place to think is part of the ask).
- **What the writer reads with its right answer is never raced** (`questions_shown`): a prompt is not scored on what its writer saw.
- **What an arm moved is read off its text, never its words**: `mutation_memory` prints it (`panels.py::_Edit.moved`); a value its node already runs is no write (`domain/pipeline_overlay.py::moved_writes`).
- **A critique's cluster spans two marked rows at least**, whatever the detectable move.
- **An arm is refused as a no-op or a twin of its own round alone** (`validators.py::detect_invariants`): L1 reads what lost in `mutation_memory`, and nothing refuses an arm for its words.

## L2 — what `l2_context` (and L3's `l3_plan`) may write

**L2 fires on L1 stall, an unusable L1 reply or evidence starvation; `escalation.py` routes, never diagnoses; its own stop is `NextAction.STOP_L3_PATIENCE` → `OPTIMIZER_EXHAUSTED`** (`NOTHING_KEPT` where no round kept a child, `run_stop.py::kept_end`). L2 judges recoverability; `terminate_proposal` is its exit for a backend fault.

- **L2 judges whether L1's edits are diverse and tailored enough, and acts where they are not** ([`architecture.md`](../../../../docs/architecture.md) § Escalation — potter's controller). Its `note` reaches L1 in `escalation_panel` until the line advances (`L2Memory.standing_note`).
- **Beside the note L2 writes exactly `l1_overrides`, one node overlay on `l1_generate`** (`optimizer_contract.py::Steer`, laid on the round's selection alone): its panels, temperature and count, never `pipeline_params`; where the pool renders, `recombinations` (ids and loci only); plus the layer-control channel. The note cites the edits by label or the rows by id.
- **No layer writes `task_context`**: no wire schema has its field; target text is L1's alone. <!-- probe: git grep -cE "task_context:" -- promptpotter/application/optimizers/potter/dispatch/schemas.py == 0 -->
- **What a call reads is its row's `panels`, a set out of `dispatch/library.py::PANELS`**, one line a campaign, L4 and L2's steer all write whole; one rule refuses a set (`library.py::panel_set`), and no condition or per-panel option enters the row.
- **L3 fires on L2 stall** (`members.py::Escalation.act`), and writes a strategic replan (`L3Memory.plan`), the `plan` panel.

## The layer-control channel — `fork_proposal` + `terminate_proposal`

**Each sits behind its panel; terminate outranks fork.** Where one is offered the wire is one `reply`, the layer's steer or one proposal alone (`dispatch/schemas.py::OneMove`), never a key beside the steer's required ones; a proposal alone lands no steer and leaves L3's plan standing. A blank terminate reason is ignored; an honored one stops the cycle `optimizer_abort`. `fork_proposal` names no round (UCB picks the node, `mask/backprop.py::select_branch_round`), but it may name `stand_on`, an arm label from the STAND ON panel, each read against the arm the line stands on (`escalation.py::stand_decline` declines a re-election onto a cut arm, or one the election's rule would not stand on). A proposal no node takes is declined on the layer's step record, its `domain/fork.py::ForkDecline` worded, never dropped. A layer never moves its own spend ceiling.

## The optimizer never searches the GATEWAY or the ROUTE

**`PARAM_FORBIDDEN_KEYS` (`domain/pipeline_params.py`) is an invariant**: the operator sets a node's route in the dataset overlay ([`promptpotter/assets/datasets/CLAUDE.md`](../../../assets/datasets/CLAUDE.md) § Sole route), the optimizer's in `OptimizationConfig.determinism`, applied last. `model` is an axis opened per node by `optimizer.param_keys` within `param_allowed_values["model"]` ([decisions](../../../../docs/decisions.md) § 0005).

## Editing a renderer's PROSE is a measurement change

`optimizer_manifest.py::behaviour_key` hashes potter's fingerprint on the offline world, so a rewording that moves a request or a decision re-keys potter and voids banked origins, as does any edit to a line its straight run never ran, a rename among them (an unrun line keys by its AST, the names it calls included: `offline_run.py::_unvouched`), while a rename only run lines spell, or of a module an import names, re-keys nothing; the offline run regenerates the fingerprint, and the gate is red until it is committed. A prompt-shaping constant lives in `bundle.py`. A validator either REJECTS (`validators.py`: a `ValidationFailure` the layer heals) or SCORES (`behavior_checks.py`, onto the round's facts at its close: `l1.py::review_facts`), never both.

## Text is typed by who wrote it

**A renderer quoting a dataset, a backend or a solver hands that text back as `UntrustedText`, its own header bare; a reply field of free text carries `dispatch/schemas.py::_PROSE`** ([`dispatch-hub.md`](../../../../docs/concepts/dispatch-hub.md) § Reference). A layer's steer is checked at its parse and rendered unfenced; evidence fenced today is never un-fenced.

## Add no 4th layer — L4 is a recursion

**There is no `l4_*.py` in potter**: L4 is PromptPotter applied to itself through the `promptpotter` connector ([`application/CLAUDE.md`](../../CLAUDE.md) § L4's machinery; [`l4.md`](../../../../docs/concepts/l4.md)).
