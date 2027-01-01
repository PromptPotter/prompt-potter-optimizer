---
name: potter-self
description: PromptPotter L4 self-optimization — Claude and the operator read a round's artifacts, diagnose why candidates underperformed, and decide what evidence to buy before another paid round. Use at the round-1 gate or a halted loop; on L4, `promptpotter-self`, L1 stall, mode collapse, flat stratification, near-duplicate candidates, candidates ignoring the critique or task_context, l1_generate parse failures, tuning `l1_generate/1` in potter's pipeline.yaml; on opening a `round_NNNN.json`, "why did L1 do that?", "improve the optimizer prompt"; when weighing the next experiment (panel width, seed count, cells, is a result real). Also AUTHORED MODE ("you are the proposer", "you write the arms", "hand-authored round") and the tuning thread ("continue the tuning", "work the board", "next card", "get the price down"). Fires even when "L4" is not said.
---

# L4: collaborative review of L1-generate

**Read → classify → edit → predict → re-run one round → compare, one edit per pass.** This file is
procedure; what is TRUE of L4 is [`l4.md`](../../../docs/concepts/l4.md). L4 edits
`promptpotter/assets/optimizers/potter/pipeline.yaml → resolved_prompts["l1_generate/1"]`, which the outer
runs too, the inner prompts being its target: never L2/L3's surfaces, `pipeline_params`, `task.md`, a dataset's
config, `task_context` (no layer writes it: a framing diagnosis stops at "→ operator should revise
task_context to X"), or past rounds' scores (swap `{dataset}/dataset.yaml::campaign.evaluator` instead).

**The tuning thread** ("continue"): the board is [`roadmap.md`](../../../docs/specs/roadmap.md) § Optimizer tuning — the
standing board; findings are rows of [`benchmarks.md`](../../../docs/research/benchmarks.md) § Every dataset we measured,
written the turn they land. Name the card you take. Thinking is free and a test is paid: exhaust what is
banked, name the result that would change the next decision, and check the instrument can resolve it
(`evidence --subject`) before buying.

**Never name a panel from memory**: the panels are `dispatch/library.py::PANELS`, a call's own set `panels` in its row.

## A first outer round

1. **Clone, then `python scripts/gate.py --only layering`**, which builds `.venv` with all a round needs.
2. **Rehearse for free**: `python scripts/offline_run.py --l4` runs the `smoke/` panel against a faked provider: an origin, two
   outer rounds, a held-out seat, every inner run whole. It spends nothing and measures nothing.
3. **Pick the seats**: the six and two `run/dataset.yaml` ships, or a file of your own named as
   `PROMPTPOTTER_SELF_SEATS` in `.env` ([the README](../../../research/datasets/promptpotter-self/README.md) § Your own seats).
   A stuck seat's `start:` is the prompt a run of yours ended on, its `came_from:` that run.
4. **Price it**: `OPENROUTER_API_KEY` in `.env`, then the start's own command with `--preview`; it starts nothing. The
   shipped seats: `python -m promptpotter new promptpotter-self/run --preview`. A file asking for 24 searched seats, the
   origin's pass and each round over all of them, under a cap raised to what the preview says:
   `python -m promptpotter new promptpotter-self/run --set config.sp_budget_origin=24 --set config.optimization.nodes.adaptive_queue.config.sp_budget_round=24 --set config.optimization.elimination_n_min=8 --set config.optimization.budget.usd=<cap> --preview`
5. **Start it** without `--preview`. One round alone: `--max-rounds 1`.

A refusal names the seat and the line to change: a seats file short of a role, a `start:` naming a node or field
its dataset has not or no run it came from, a seat with too few rows or too little room above its start.

## Where the evidence is

`{cycle_dir}` is `.promptpotter/projects/{tenant}/campaigns/{campaign_id}/cycles/{cycle_id}/`; an L4 inner
cell lives under the flat `.promptpotter/.inner/{key}/…`. `{cycle_dir}/rounds/round_NNNN.json` holds
candidates, scores and critique; `{cycle_dir}/.runtime/cycle_events.jsonl` is **the only place the rendered
optimizer prompt survives** (`llm_call` records' `template_fields`, as sent; `llm_call_start` carries
`injection_chars`, a panel's size; `race_standing` shows stratification or collapse). Node I/O per round:
`GET …/rounds/{n}/audit`. A replayed round runs no proposer: its walk is `round_proposed`'s `walked`.

## Live-run supervision

**Run `new promptpotter-self/run` ONCE, in the FOREGROUND, to completion**, from a checkout. A kill
orphans the open inner run (`producer_vanished`); a relaunch continues the same inner campaign, so it costs
the interrupted round, not the cell. The outer `cycle_id` hashes optimizer prompts + benchmark: **iterate
with `resume`**, `new` only after a prompt/config change.

Each self-firing wake reads the newest outer round's audit plus the ledger's rendered input (a log tail is
not supervision):

1. **`l1_generate`**: panels populated (one its set names and no render shows is stop-and-diagnose)? Outer:
   each search seat's inner run in `sample_transcripts`, none `UNREADABLE`? Did it think
   (its audit entry's `reasoning`), and is the move it wrote one the shown runs bear out? Its `<change>`
   line new to the run; no hallucinated node/param in `<settings>`.
2. **`l1_critique`**: `priority_fix` / `failure_highlights` quote CONCRETE evidence and name a steer the
   generator may make, never the benchmark's vocabulary or labels.
3. **Scoring**: per-arm `folds`, `election.vs_reference` (each arm over the adopted on shared cells, never the
   cross-subset round-0 origin), PoBB `p_best` off 0.5, `decisions` cutting the right arm.
4. **`l2_context` / `l3_plan` when fired**; **≥1 inner campaign per outer sample batch**, same reads.

**Stop-and-diagnose:** `raw_chars: 0` / no candidates · an outer sample back in ~0.0s (stale cache) ·
an instruction that copies the shown questions · an optimizer call > 5 min (`l1_generate` thinks; any other > 2) · a headline Δ disagreeing with `vs_reference` / `improved`.
A quiet outer round is normal (the ledger heartbeats "inner rX/Y · best Z%"). Hang triage:
[`persistence-and-state.md`](../../../docs/operations/persistence-and-state.md) § Diagnosing a live or stuck run.
**Default the fix to the prompts**; code only on a structural cause the data shows.

**Freeze the inside, iterate the outside.** An edit inside the inner-origin fingerprint voids every banked
outer cell ([`l4.md`](../../../docs/concepts/l4.md) § Invariants): batch such edits, re-measure once. An
outer-family edit trips the resume divergence gate: `new`, never `resume`. Different `inner_origin` values
never replayed each other's cells: count them before trusting a cross-campaign number.

## Reading the outer panel

- **`evidence --subject <campaign_id>` answers variance and power** (`power.cells_for_largest_gap`,
  `said`'s `order_confound`); run it rather than quoting a figure. Short of cells: add paired cells first; cut to
  one seed only when data shows a small arm×seed interaction.
- **Read the SHAPE**: each cell's per-round `improved` over the adopted; a round 1 that lifts too rarely is
  an `l1_generate` problem.
- A cell whose constant-answer floor exceeds its origin is disqualified (`floor_rewards_collapse`).
- Compare arms on cells BOTH met; a win is a few rows. Price every panel in wall clock *and* dollars.

**The cost ladder.** A decision point is one frozen inner round (less round 0) carrying a parsed
`l1_generate` call; grading a prompt on one costs one call plus a scoring pass (`os.walk`: a glob cannot
see the dot-directory). Run the cheapest unexhausted rung: 0 free (walk `.promptpotter/`) · 1 cents
(single-prompt probes over decision points) · 2 one panel (one challenger vs the pinned baseline) · 3 one
outer round · 4 deferred. **We push the first few rounds, not the long campaign** (operator); the one-step
→ trajectory link is unvalidated until the pilot gives a noise floor and a known-sign effect.

## The playbook

1. **Read** the prompt, the rendered input, the text it wrote and the critique, and the PoBB stream.
2. **Classify** — the single closest mode; if two apply, the upstream one.

| Mode | Symptom | Edit |
|---|---|---|
| **★ Semantic restatement** (check first) | A round's text says what an earlier one did, +0.000; no rule catches it, so compare `changes_description` across rounds yourself. | Ask for what the shown answers bear out that no `mutation_memory` row tried. |
| Off-task | The text contradicts `task_context`. | Put the task's own words before the questions. |
| Ignoring critique | Round N+1 repeats round N's named failure. | Say where in the request the critique stands and what to do with it. |
| Copying | The text quotes shown questions, and the held-out rows gain nothing. | Ask for the rule behind them. |
| Critique-score divergence | Critique says A, fitness says B. | Not L1: `campaign.evaluator`. |

Replies out of their tags, no-ops, dropped placeholders and verbatim duplicates: no edit there without `l1_yield` below 1.00.

3. **Propose, predict, re-run one round**: a unified diff against `l1_generate/1`, a one-line prediction,
   `resume` (`--on-divergence fork` keeps prior runs comparable). Held → lock it in; else reclassify —
   **never reword a failed edit**.

**Edit etiquette.** One edit per pass; no hidden defaults. No new reply tag from the prompt side
(`potter/l1.py` reads `<change>`, `<prompt>` and `<settings>` alone). New evidence is a new panel
([`dispatch-hub.md`](../../../docs/concepts/dispatch-hub.md)), never a summary at the prompt site.

## Authored mode — you are the proposer

`--set config.optimization.arm_gate=author`: every round holds for arms you submit (`review`: the generator
drafts, you keep drafts by index, change one (an arm naming its `draft`) and/or add arms); answer with `submit-arms --arms arms.yaml` (bare, it lists the drafts, what each edits and its text to change; an arm that cannot run refuses the whole file, says why, and the round still holds). Under `author`
the seat is the whole proposer side (generate, critique, the L2/L3 ladder: none walks), so a round's optimizer
spend is zero and only the measurement bills; read the round before in their place: `{cycle_dir}/readout.log`,
`rounds/round_NNNN.json` and `GET …/rounds/{n}/audit`. An arm edits
the round's parent, one per hypothesis, a combined arm only beside its parts. Before an arm earns a cell:

1. **The lever is in the node's sight**: its row's `panels` and its rendered prompt in a banked round.
   The field is one a round's changes name. `l1_generate.answer_format` is held from the outer's proposer, not
   from you: your arm on it is measured in the inner runs.
2. **The lever binds**: an axis the inner solver never reaches, or one the inner
   `{dataset}/dataset.yaml::pipeline` does not open, moves nothing; settle headroom with `ab` first.
3. **The edit changes what the node EMITS**: run it on banked decision points against the parent's output.
