# rf1: a closed label set is asked for as labels, never as a span

You are chain **rf1**. This file is your whole brief; read it beside `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`). This file wins over both.

- **ROOT: R32** (what grades a cell says itself, everywhere it is read): the form a prompt asks for is the form its grader reads **of this
  bank**. One link.
- **Model: Opus. BASE: `a382413e1`** (`origin/arc/ln4`: release/next `0ac7a0245` with e2b and l1c). Start with
  `git checkout -B arc/rf1 a382413e1`. Red at base and allowed: `test_a_waiting_send_names_holds_that_were_open`, and `equals-main` as ln4's
  report names it.
- **It lands before the L4 freeze,** because it moves what every label seat is sent.

**The defect, read on a filed campaign.** `trec-coarse-8b` grades six labels by `em_match`. Every one of its prompts ended:
> Commit the final answer on its own last line wrapped in double asterisks, as the exact span the source states — e.g. **Arthur's
> Magazine**.
> Choose exactly one of these labels: ABBR | DESC | ENTY | HUM | LOC | NUM

The two sentences contradict each other: the first asks for a span of the text, the second for a label. L1 may not write that field, so it can only
argue against it in `instruction`. On the pilot's benches 18.0% of the origin's replies were no label, against 1.3% at the last selection. That the
sentence causes them is likely and **not proven**. The cause in code: `functions.py::AnswerContract.form` is one sentence for two kinds of
bank, and `labels: bool` only appends a list to it (`pipeline_schema.py::reply_at`). `label_match` has the milder case: it says "e.g. **TRUE**" to a bank
that may hold no TRUE.

**Decided**
1. A contract that reads a closed set states the sentence for it, in place of the flag: `labels: bool` goes and one text field takes its
   job (non-empty where the contract reads a closed set). No flag beside it.
2. Where the bank's set is closed, that sentence is the whole ask and the labels follow it: where to commit, that the answer is exactly one
   of the labels as spelled, no example and no word of a span. Where the set is open, today's form stands, byte-equal.
3. The choice is made once, in `matchers.py::reply_form`, which already holds both the rows and the labels. `reply_at` keeps no second wording:
   its own "Choose exactly one of these labels" folds into the sentence, for a text reply and for a JSON slot alike.
4. What the optimizer is told of the form (`AnswerContract.note` and its readers) is the form the target prompt was sent. Census the
   readers first; if one cannot know the labels, name it and stop there.
5. No `revision` moves: nothing about grading changes. No dataset file changes, and no word of a `resolved_prompts` text.

**Expected to move:** requests on every leg whose bank holds a closed set, the target's and the optimizer's where it quotes the form; the
scripted replies and decisions on none; potter's estimator digest, if its corpus quotes the form. **Not expected, so a stop:** a decision; a leg of an
open or numeric bank; a built-in's behaviour key; an L4 seat's `cell_key` by anything but the form (print which part moved it).
**The landing key:** `ReplyForm` is laid at resolve and may be filed. If the key moves, one tail step, else none; say which and why.

**File set:** `application/scoring/formula/{functions,matchers}.py`, `domain/pipeline_schema.py` (`ReplyForm`, `reply_at`), the readers the census
names, the doc that quotes the form, generated files. Any judge file is a stop.

**Proof**
- Printed, base beside tip: the ask for a six-label bank, a TRUE/FALSE bank, an open-span bank and a numeric bank, each as text and as a
  JSON slot; and the same four as the optimizer reads them.
- `gate.py --py --web --against a382413e1`, `--digests` at base and tip; each moved leg named with its bank's kind. A throwaway that puts
  the old sentences back at the tip moves no request: that is the proof the wording is the whole change. Never commit it.
- `git grep -c "Arthur's Magazine" -- promptpotter`: one file, the open form alone.

**Lander's lines, in your report:** CHANGELOG, a user's view: "A dataset with a fixed set of labels asks for a label; its prompts no longer show
the example of a text span." One R32 row struck, if one names it.

**Push:** `wip/rf1` after every commit, then `arc/rf1`, `out/rf1-report`. No paid call, no xdist, no WSL gate, never `--no-verify`.
