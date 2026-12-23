# sg1: a seat is graded by its own dataset's grader

You are chain **sg1**. This file is your whole brief; read it beside `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This
file wins over all.

- **ROOT: R32** (what grades a cell says itself, everywhere it is read): a dataset states its grader once, and an L4 seat measuring that dataset reads it. One link.
- **Model: Opus. BASE: `cc3418ad0`** (`origin/wip/ln6`: all seven of ln6's merges, its full gate still running). Start with `git checkout -B arc/sg1 cc3418ad0`. Red
  allowed at base: `equals-main`, and what ln6's report names once it is up. Never rebase.
- **It lands before the L4 freeze:** the grader is inside every seat's key and every seat's prompt. rf2 (`matchers.py::reply_form`, `tabular_ingest.py`) and lv1c (the
  leg `potter/l4-authored`, potter's `pipeline.yaml`) run beside you; edit none of those defs. A lander joins the three.

**The defect, seen in paid runs.** `research/datasets/promptpotter-self/family.yaml::panel.inner_campaign.evaluator` lays `em_match` over every seat, and
`application/inner/tasks.py::InnerTasks._laid` first clears the seat's own evaluator. So a multistep arithmetic seat, whose dataset grades by `gsm8k_match` ("End with the final number
on its own line as '#### 42'"), is told "Commit the final answer ... as the exact span the source states, e.g. **Arthur's Magazine**". In the arithmetic pilot the solver
worked out the number, then answered `**Arthur's Magazine**`. Part of what such a seat's optimizer gains is the repair of a sentence the panel itself put in.

The family's comment gives the reason: "a lift on one benchmark and on another are read on one scale". The scale is the held-out lift of a fitness in 0 to 1, which each
dataset's own grader gives; one matcher over all of them makes the reading worse, not equal.

**Census first, printed before any edit**
1. Every dataset a panel in the tree seats (`run`, `dev`, `pin`, `smoke`, `wide`, `trec`, `multistep*`, `sort*`), with the evaluator it resolves to by itself today (its own, or the
   defaults'), that formula's range, and the reply form it sends; beside it, what it is sent today.
2. Any of them whose own fitness is not a grade of correctness in 0 to 1 (a cost term, a judge that bills, a graded part): name it. A judge that bills inside a seat, or a
   fitness outside 0 to 1, is a **stop** for that dataset: report it, the lead rules.
3. Every reader of the panel's evaluator: `tasks.py` (the "declare `evaluator`" refusal, `_laid`), `spawn.py`, `scoring_scope.py`, the panel's served outline (`InnerCampaignOutline`), the
   offline world's own panels, `function-verdicts.generated.json`, the docs.

**Decided**
1. A seat's evaluator is its dataset's. The panel names none: the family's line goes, and so do the clearing in `_laid` and the "declare `evaluator`" refusal.
2. A panel that still names one is refused at resolve, by name, in one sentence saying where the grader lives. No override, no flag, no fallback.
3. The stall ladder stays the panel's: `_laid` keeps clearing the seat's controllers.
4. A panel over several datasets holds several graders. If any def assumes one for the panel (the outer's evidence, its critique's words, the ruler scope), it reads the seat's. Print
   each such def before you edit it. If one needs more than a changed read, stop and report.
5. `docs/concepts/l4.md` ("One inner grade and one stall ladder across seats") and the family's comment say the new rule, shorter than the old.

**Moves:** every L4 leg and every seat key whose dataset does not grade by `em_match` itself, by the formula and the form alone; the estimator, whose corpus those requests are. **Not
expected, so a stop:** an ordinary leg's request; a seat of `hotpotqa-distractor` or `trec-coarse-8b` (theirs is `em_match` already) moving by anything; a built-in's treatment. Seats
are bought again: a step only if the landing key moves, and then it drops nothing silently: banked seats stay as history under their old key.

**Proof, printed**
- One arithmetic seat, one trec seat, one justlogic seat, base beside tip: the evaluator, the reply form, the last lines of the solver's request, the `cell_key` parts that differ.
- A panel naming an evaluator: its refusal.
- A panel of two datasets with two graders walks to its end offline, and its outer round reads both lifts. A throwaway if no leg does it; say so.
- `gate.py --py --web --against cc3418ad0`, `--digests` at base and tip, each moved leg named with its dataset.

**Lander's lines, in your report:** CHANGELOG, a user's view: "In a self-optimization run, each seat is now graded as its own dataset is." Rows struck, if one names it. LEAN: this chain deletes
more than it adds.

**Push:** `wip/sg1` after every commit, then `arc/sg1`, `out/sg1-report`. No paid call, no xdist, no WSL gate, never `--no-verify`.
