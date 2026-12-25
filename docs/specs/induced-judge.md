# Induced judge: a dataset as the evaluator

A feature the operator filed on 2026-12-08 ([#101](https://github.com/PromptPotter/prompt-potter-optimizer/issues/101)).
It is an idea, not yet decided. Once it ships or is dropped, this file is deleted.

## The need

Some datasets hold examples and no task that a per-row truth can grade. The wanted prompt *generates* new items of the
kind the examples show, and a reply that repeats a labelled example is worth nothing. An example: listings a person
rated. The wanted prompt proposes new listings, or the features to look for, that the person would rate high. A
skill, or a prompt with variables, is the same need.

Every matcher in `promptpotter/application/scoring/formula/matchers.py` compares a reply with its own row's truth, so
none grades this. The evaluator has to be derived from the dataset itself: a semantic one, standing where a matcher
stands. That derivation is the feature engineering the operator would otherwise do by hand.

## The picture: two campaigns, one handing its winner to the other

1. **Induce the judge.** The rated examples are an ordinary labelled dataset. "Would this person rate this item high?"
   is a classification campaign PromptPotter already runs: `label_match`, or the share of right fields (`matchers.py::FIELD_SHARE`) for several criteria. Its
   winning prompt is the judge. Its agreement on held-out rows is the judge's own measured accuracy, stated beside every
   grade it gives.
2. **Optimize the generator against it.** A generation campaign whose bank carries no truth
   (`promptpotter/domain/bank.py::Bank.verifier_graded`) is graded by the induced judge, frozen at its crown, as a grader's two
   parts ([`../operations/datasets.md`](../operations/datasets.md) § A grader is two parts).

The check-in offers step 1 as a tool when a dataset holds examples and the task asks for new ones.

## Same picture as the matcher presets

The task differs from optimizing against a truth: it is open generation, and a reply must be new. The machinery is
the same. The induced judge is one more function an evaluator part calls, under the contract that `code-debt-cleanup.md` § R28 ("A matcher
declares its contract and refuses a gold outside it") gives every matcher:
- the gold it grades: exemplars, no per-row truth;
- the reply form it asks;
- the grader it ports: here, the campaign that induced it, with its held-out accuracy.

Under that contract the check-in picks it as it picks `matchers.py::FIELD_SHARE` for an object gold.

## Risks the design owes an answer to

- **The generator games the judge.** The judge is frozen and read on held-out rows. A generator's lift counts only
  where the judge's accuracy holds, and a sample of generated items goes to the person before a lift is claimed.
- **Novelty.** A reply that restates a labelled example scores 0. The judge reads a reply beside the examples, and a
  near-duplicate is no answer.
- **Grounding.** An item that must exist (a listing someone can rent) needs a tool that finds it, a connector, and
  free generation alone cannot supply it.
- **Few or one-sided examples.** A person rates only what they were shown. The judge's held-out accuracy is reported
  per class, and a class with too few rows is unknown, never a default.

## Done when

A campaign whose bank holds no truth is graded by a judge another campaign induced, each grade carries that judge's
held-out accuracy, and a reply restating an example scores 0. This holds offline first, then on one real pair of runs.

## Open

- The name: "induced judge" for now.
- Whether step 1 is a check-in tool or a campaign kind of its own.
- Whether the judge is induced again as new ratings arrive, a loop with the person.
