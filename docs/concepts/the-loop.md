# The Three-Layer Loop

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/loop-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/loop-light.svg">
    <img src="https://1tw5toebpxy09cvq.public.blob.vercel-storage.com/readme/loop-light.svg" alt="The loop: a task and a labeled dataset enter an optimizer setup, then generate, score and critique repeat until a stopping rule fires. L2 and L3 escalate lazily on a stall; a measurement archive replays instead of re-measuring." width="760">
  </picture>
</p>

[One round](../methods/candidate-elimination.md) is the unit; a campaign is rounds under three layers. This is
potter's loop — another optimizer is its own manifest and inherits none of it.

| Layer | Fires | What it does |
|---|---|---|
| **L1 · generate, evaluate, critique** | every round | Rewrites elements of the prompt, measures each version's fitness on the search split, reads the per-sample misses to steer the next one. |
| **L2 · refine context** | when L1 stalls, or its reply or the round's rows cannot be used | Judges whether the edits L1 wrote are diverse and tailored enough, and acts where they are not: a note L1 reads, which evidence it sees, how hard it explores. |
| **L3 · modify plan** | when L2 stalls | Rewrites the strategic plan L1 works within. |

The loop exits on a **stopping rule** — the goal's share `right` reached, a budget axis spent, the
controller's own exhaustion, or a fault; the set is `domain/phases.py::StopReason` — not on a fixed trial count. Potter's two efficiency mechanisms ride the measurement seam every
optimizer rides: candidate budget allocation ([`../methods/candidate-elimination.md`](../methods/candidate-elimination.md))
and ordering by information ([`../methods/verdict-resolution.md`](../methods/verdict-resolution.md) § The round order).

**`l1_critique → l1_generate` is
performance-driven feedback, not failure-driven healing** (after [PromptWizard](https://arxiv.org/abs/2405.18369)).
**It searches a tree, not a trail**: a spent branch rewinds to the round the L2/L3 layer's `fork_proposal` names (`stand_on`), else the one a UCB rule picks (`application/optimizer_contract.py::Lineage.branch_round`) —
[`../research/landscape.md`](../research/landscape.md) § Comparison to MCTS.

## One round, start to end

1. **Split, once, before round 0.** Up to 200 questions are set aside for the model that writes the prompt
   (`l1_generate.config.questions_shown`). It reads them with their right answers, so no new version is compared
   on them: [`scoring-and-memory.md`](scoring-and-memory.md) § The bench headline. The rest are the **search
   split**, which versions are compared on. Round 0 measures the start prompt on 20 of the set-aside ones
   (`sp_budget_origin`).
2. **What the writer reads.** One request, built alike in every round: the task, the current prompt element by
   element, the settings it may move, every question set aside or already raced with its right answer, and what the
   current prompt answered where it was wrong; then the critique of those misses, what was tried and how it did, L2's note and L3's
   plan. Where a checker grades the rows there is no right answer to show, so the request holds the texts the
   current prompt wrote, each with its score, the checks it missed and its measured length.
3. **What comes back.** The model thinks first, then answers in tags: `<change>`, one line that becomes the
   version's title; one `<element name="…">` block for each element it writes, its whole new text; `<settings>`, only
   where a setting must move. While the start stands unimproved it is asked for every open element; after that for the
   ones the misses speak for, several or all where that is needed. An element it does not name stays the parent's. It may
   add elements under names of its own, which render ahead of `answer_format` in the order they came
   (`domain/pipeline_schema.py::PipelineNode.elements`), and take an added one out with an empty block. Each element is
   a locus with its own author and history. Thinking that runs out of room is finished once, from its own notes. A
   pipeline of several prompts has one of them written a round, in turn. `n_variants` above 1 sends the same request
   that many times: a run starts with one, and L2 may ask for up to 4
   and says how far the next rounds go, from one thing taken out to most elements anew.
4. **What is refused.** A version that changes nothing, empties an element the node declares, adds one under a name
   already in use or to a node that takes its fields one by one, repeats another of its round, drops a placeholder the
   prompt needs, or changes its length by more than `length_budget` (9,000 characters; the request asks for 6,000)
   is refused before your model is called, with the reason in the writer's next request.
5. **What races.** The new version and the best so far answer the same 40 questions
   (`adaptive_queue.config.sp_budget_round`), none of them asked before in this run. A version whose chance of being
   the best falls too low stops early: [`../methods/candidate-elimination.md`](../methods/candidate-elimination.md).
6. **Who wins.** Right answers are weighed against the price (or the time, where the goal names it): twice the price
   must buy more than 3 more right in 100, and half the price may cost up to 3 (`config.goal.more_right`). The new
   version wins (it is *crowned*) where it is worth more than the best so far, or as much and cheaper. The next round
   starts from the winner. Without one it starts from the round's best new version, unless the best so far is worth
   more. Three rounds in a row without a clear gain (`l1_patience`) call L2.
7. **What the round leaves.** The critique groups the rows the next parent misses.

The run ends on a stopping rule, or when fewer questions are left than one race takes
(`runner/round.py::rounds_end`). Every setting named here stands with its shipped value in
[`pipeline.yaml`](../../promptpotter/assets/optimizers/potter/pipeline.yaml); change one for a run with
`new … --set config.optimization.nodes.l1_generate.config.questions_shown=100`.

## Escalation

Potter's controller chooses between its manifest's `pipelines:` entries round by round; the bench decides
nothing on it. Lazy; higher layers constrain lower ones; no layer rewrites `task_context` — no L1/L2/L3 wire
schema has a field for it. **Rules route, never diagnose or stop**: pure predicates over a frozen snapshot,
first match wins, once per round. Which preemptors fire L2 before patience runs out:
[`dispatch-hub.md`](dispatch-hub.md) § Trigger — when L2 fires.

L1 patience and L2/L3 patience read one stall stream, each round's `Election.stall`
(`escalation.py::bank_round`, `escalation.py::_read_layer`): a layer's patience resets on a later `RESETS`
round and stalls on any other ask, so a held round never resets a layer while it counts against L1.

A *healthy* round is L1-critique's job; a *systemic fault* (evidence starvation) routes to L2, which self-heals
or — on a fault no prompt move can fix — emits `terminate_proposal`, the one stop a layer authors: the run halts
on `optimizer_abort`, its stop carrying the layer's reason to every door (the served `stop`, the chat, the
readout), and the operator fixes the backend and `resume`s.

## Origin and check-in

**Origin = C0**, resolved to an `OptSearchPoint` — the same type every candidate is; for a fork, the point
it branches from. Round 0 *is* C0, measured. Each arm's lift is read against its **reference** (the
adopted, the last crowned candidate, which need not be its parent): [`../methods/verdict-resolution.md`](../methods/verdict-resolution.md) § What an arm's lift is read against.

**Check-in completes the origin and gates it**, and it is the bench's, so every optimizer starts from the same
resolved origin. An upload is not an origin until the pipeline's required inputs resolve, so origin is
per-pipeline. One LLM resolver *proposes* the column map, the decomposed prompt fields and the `task_context`,
once per dataset framing.

**Two gates, because completeness ≠ scoreability.**

- **Readiness** — static, no LLM: mint is blocked until query, ground truth and framing are confirmed and every
  active LLM node owns a model. No single prompt field is gated.
- **The round-0 origin gate** — empirical: an origin graded `critical` halts before round 1, and under the
  default `strict` mode `degraded` halts too. Coverage is asked before any rate, and an under-measured origin is graded `critical`
  (cause `origin_unmeasured`, beside it why its cells hold no grade, `domain/results_health.py`) and halts.

## What one round carries forward

The individuals (the configuration and nothing else) and the round's `optimizer_state`. Every round closes onto
the cycle's ledger, and resume reads the rounds that stand there; state on neither does not survive
interruption. `<cycle_dir>/rounds/round_NNNN.json` is a checkout — steering it is a fork with a seed, never an
edit to the file. The campaign config never mutates.
