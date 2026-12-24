# jf1: the evaluator a start takes is the one its run can grade and pay by

You are chain **jf1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `76013c8b84384d296d099cf976ac823c452c900c`** (the join of the last wave on checkpoint 13): `git checkout -B arc/jf1 76013c8b84384d296d099cf976ac823c452c900c`.
- A last review of the start path found these. Each was shown by a script on the real functions; rebuild the smallest one, see it red, close it at its root, see it green. One finding one commit. `jd1` (the terminal's start door) and `jh1` (a
  campaign's answer) run beside you: name every def you touch outside the ones named here.

1. **A fork or a lens that replaces an evaluator part keeps the value bound under the old part.** `spend: tokens`, `objective: keep(spend, w, median(spend, rows=origin))`; a fork sends `spend: latency`. Bound values are keyed by the
   aggregate's text (`EvaluatorBoundRecord`, `campaign_config.py::CycleConfig.bound`), the text did not change, so nothing is pending (`compiler.py`), the fork's own re-read is skipped (`initialization/wiring.py`), and `mask/load.py` does the same for a
   lens: latencies are weighed against a median of token counts, and the fork elects on it with nothing said. Root: a bound value is named by what it reads, the parts it names written out, never by its text alone.
2. **A closed label list is sent in every cell and priced in none.** The reply form (`matchers.py::reply_form`) is part of the scored prompt, and it is absent from the params the price and the hold are sized on (`initialization/mint.py`,
   `initialization/open_cycle.py`, `head_to_head_price.py`): 300 labels of 90 characters are planned at 2,415 input tokens a cell and held at 86,205. Root: the size is taken off the prompt as it is sent, by one function. Then a list the backend cannot take
   (its stated input cap; today every cell comes back refused after a Start that was priced) is refused at Start, with both sizes. And the check-in proposes a fixed set of answers (`bank.py::repeats_answers`) for at most 40 distinct ones, as v0.9.2
   read them; a person or a definition may state a longer one.
3. **An upload whose prompts and task a person typed starts blank under levi or capo.** No turn runs, `launching.py::framing_paid` returns at once, the campaign files no framing though the person typed a task description, and where the evaluator states
   no reply form `optimizers/rewrite.py::task_description` raises at the first optimizer call, after the origin is paid, and again on every resume. Root: the typed description is the framing; where there is none, the Start refuses by asking what the
   optimizer will ask.
4. **The determinism clamp takes any temperature** (`domain/campaign.py`): v0.9.2 refused above 2.0. Put the bound back.
5. **An evaluator text that reads a number off the reply ends the run on the first reply holding words** (`1.0 if abs(float(predicted) - float(ground_truth)) < 0.5 else 0.0`): it compiles at every door, and the raise comes at a cell, perhaps rounds
   later. Root: the door that proves an evaluator also reads it on a reply of words, on a bold one and on an empty one; a text that raises there is refused, naming the function that reads a number out of a reply.
6. **The landing's refund has no case.** A mint makes no send before its manifest, so a mint torn before it has no bill to give back: `maintenance/landing.py::Refunded`, `_refunds`, `_refunded_by_account`, `ChargeBook.refund`, `billed_under`, the `Refund`
   record and what the money fold keeps for it go, with their tests' halves. The landing goes on deleting the torn mint. Show the premise first (`initialization/mint.py::_minted`: no send between the cycle's first write and the manifest).
7. `shared/answer_text.py::NUMBER_RE` takes a currency sign after a number and refuses one before it, so `#### €12` is read by the fallback and counted as out of form. One edit, if no graded row of the offline legs moves; else a row.
8. **Two answer sentences lose their example, by the owner's word, as the last commit of its own.** `matchers.py`: `label_match`'s `form` becomes `_CLOSED_FORM` (moved above its first reader), `gsm8k_match`'s becomes "End with the final number alone on its own last line, after '#### '."
   Models answered with the example itself (`TRUE`, `42`); without it the same prompts score higher on the same rows (seven comparisons for the number, four for the label, none lower). `em_match` and `aime_match` keep theirs: nothing was gained there. The requests of the legs graded by these two
   matchers move by that sentence alone, and the behaviour keys with them; every document that quotes a sentence follows; one line in the CHANGELOG § Unreleased.

- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 76013c8b84384d296d099cf976ac823c452c900c` once. A decision moves only by point 1, on a fork or a lens that replaces a part; a hold moves only by point 2, on a closed set; a request only by point 8. Say so with the legs.
  **Push** `wip/jf1` after every commit, `arc/jf1`, `out/jf1-report` (under 45 lines: a line a finding with red and green; rows to file). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
