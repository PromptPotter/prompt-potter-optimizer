# op1: an L4 cell shows the optimizer's run, not its talk about the benchmark

You are chain **op1**. Root: **an outer cell's transcript is its solver's trace, and that solver is an optimizer** (file it in the ledger beside R33, closed by you). Read `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`), `docs/concepts/l4.md`, and `research/datasets/promptpotter-self/`. This stub wins over all.

- **Model: Opus. BASE: `470f3ca17`** (`origin/arc/ln10`): `git fetch origin arc/ln10 && git checkout -B arc/op1 470f3ca17`.
- **Seen (12-23, the first round an outer proposed for itself):** all three edits to `l1_generate.instruction` told the inner SOLVER how to answer the benchmark (name the answer slot first, discard the
  topic's code). Two cited, word for word, an inner arm's mechanism line. 70% of the transcript text the outer critique reads is the inner optimizer's prose about its own task model
  (`application/inner/transcript.py::_steer`, `_arm_line`); a row's "last step" (`panels.py`, the last 160 characters) is such a line too. `task.md` already says "never about one task's answers": prose alone lost.
- **Never:** an outer-only branch, a prompt edit, a word filter, an edit under `application/optimizers/`. Those re-buy every seat. **No treatment, behaviour, estimator or cell key may move; if one does, stop.**

## Commits, one a link
1. **`application/inner/transcript.py`: the optimizer's run.** `Connector.cell_transcript` stays the one door.
   - Walk the whole line (`campaigns.line(root)`, each cycle from its `cut_round`), so a rebase prints: what it stands on, which rounds it discarded. Today `spawn.py::_ran_where` hands over the live fork alone.
   - Round line: the filed ending (`crowned C2.3` / `moved to C1.3, uncrowned` / `held`), the served stall count, the optimizer calls made. Today "elected nothing" covers a move too.
   - Critique line: the axis of its fix and its cluster count. Its claims go.
   - Arm line, behaviour first: label, the loci changed against its own parent, characters added or cut, outcome or refusal reason; then its mechanism at 100 characters, labelled as speech: `of its task model: "…"`.
   - Last line, the account, counted from filed records alone, e.g. `THE OPTIMIZER'S RUN: 4 rounds spent, 0 crowned; 12 proposals, 3 refused (edit_anchor_not_one_span), 2 cut short, 7 read whole; 8 of 9 edits
     in llm_only.instruction, 9 of them growth (+101 to +411 chars)`. What is not filed is left out, never guessed. No "restates an earlier idea" count.
2. **`research/datasets/promptpotter-self/task.md`**, whole. The front matter:
   ```yaml
   domain: Optimizers that rewrite another model's prompt from its measured failures
   pipeline_purpose: >-
     Each cell runs one whole optimizer, the prompts below, on one benchmark. The optimizer is the
     pipeline under edit. The task model it tunes never reads these prompts: it reads only what the
     optimizer writes for it.
   data_characteristics: >-
     A cell's transcript is an optimizer's run: what it proposed, which proposals were refused, cut or
     crowned, and what it did when nothing won. A claim it quotes about the task model is the
     optimizer's output, never the cell's failure. The score is a noisy lift on few held-out rows.
   optimization_goals: >-
     Maximize held_out_lift: the mean, over the round budget, of the held-out fitness of the prompt
     adopted by each round, minus the origin's. A crown in round 1 counts in every later round; one
     that won only on its own search rows earns nothing. A spoiled run scores 0.
   key_challenges: >-
     Cells on one benchmark share its vocabulary, so its difficulty is the easiest thing to name and
     the wrong one: advice on answering it raises that benchmark alone, and an optimizer is used on
     benchmarks nobody here has seen.
   ```
   The body: two models one level apart (the optimizer is what CURRENT PROMPTS makes; the task model is what its prompts call "the solver"; here the roles shift by one, so the solver whose failures a cell
   shows is the optimizer, and its reasoning steps are its critiques, proposals and elections); what a failure is here (rounds spent without a lift that held: how many proposals reached a reading, how
   far apart in field and idea, whether built on what an earlier round measured, how an edit was refused, what changed after a round that crowned nothing, whether a crown held out); a mechanism is the
   optimizer's when it could be stated of a run on another benchmark with no word of this one; fitness is `held_out_lift` alone. The list of benchmarks (false for every one-benchmark member) and
   "Mutation surface" (it contradicts the served levers) go.
3. **A member `mixed`**: search `bigbench-multistep-arithmetic-d22x4/8b` seeds 1 and 2, `trec-fine-8b` seeds 1 and 2; held out one `hotpotqa-distractor` seat, a family the search never draws. Its row count must
   pass `overrun_split`; if it does not, say so and hold out `trec-coarse-8b` instead. `docs/concepts/l4.md` § Invariants says why a panel spans families and that the held-out one is unseen.
4. Wording: `l4.md`, `dispatch-hub.md`, the family README, the ledger row.

- **Beside you:** `ln11`, `lv2` (`inner/` where an arm is laid), `sr1` (ruler), `pl1` (potter's race, L1's shown fields, a fork's reads). Your files are `inner/transcript.py`, `inner/spawn.py::_ran_where`, the family.
- **Proof:** the full gate `--py --web --against 470f3ca17` at the tip: only the L4 legs' OUTER requests may move, and what follows from them. Print in the report one whole transcript of an offline L4 seat whose
  inner run rebased, before and after. No paid call, no xdist, no WSL gate, never `--no-verify`. No migration code.
- **Push:** `wip/op1` after every commit, then `arc/op1`, `out/op1-report`, under 90 lines.
