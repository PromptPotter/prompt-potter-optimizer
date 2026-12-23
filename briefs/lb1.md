# lb1: over a closed label set, a reply is read against the labels

You are chain **lb1**. Root: **where a bank's truths are a closed label set, the answer is the one label the reply commits, and its form is judged by that** (file it in the ledger under the scoring root, closed by you).
Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `docs/architecture.md` § 0.5, `application/scoring/formula/matchers.py`, `shared/answer_text.py`. This stub wins over all.

- **Model: Opus. BASE: `470f3ca17`** (`origin/arc/ln10`): `git fetch origin arc/ln10 && git checkout -B arc/lb1 470f3ca17`.
- **Seen (12-23, origin reads of 40 rows, llama-3.1-8b through TermNorm):**
  1. Four-option questions, truths `a`..`d`, `label_match`: the solver answers `d) <the option's text>` and is graded wrong, while `(d)` and `d` are graded right. The origin read 10%, under the constant-answer
     floor of 35%. By hand, 28 of 40 replies open with an option letter and 19 of those are the truth's. Any user's multiple-choice file meets this, and the first candidate that says "letter only" reads as a huge gain.
  2. Four worded labels, `em_match`: the solver answers with exactly one of the labels on its own line, unbolded. The grade is right, but the reply counts as `fell_back`, so 11 of 16 misses against 12 of 24 hits
     tripped `origin_out_of_form` and the origin gate halted a healthy origin.

## Links, one commit each
1. **The read.** The served closed label set (find its one owner: `Bank`, `AnswerContract`, `ReplyForm`) reaches the matcher's read of the reply. Over such a set the span stays what it is today (last bold, else last
   non-empty line); then the label committed is: the span equal to one label under the matcher's own normalization; else, a label standing first in the span and closed by `)`, `.`, `:` or the end of a bracket
   pair, followed by text (`d) Odorants`, `(d) Odorants`, `d. Odorants`), a list mark before it ignored. Exactly one label, or none: **never a search through prose, never a guess between two**. A label that is a
   bare word followed by a space is not enough (`a patient …` commits nothing). One reader for `label_match` and `em_match`, not a second matcher and no knob.
   Outside a closed set nothing changes, byte for byte.
2. **The form.** A reply whose span commits a label that way is in form, bold or not. One that commits none is out of form. `origin_out_of_form` and the halt keep their rule and read this.
3. **What the optimizer is told**: where a panel says how a reply missed ("no label", "out of form"), it says it off this one reading. Delete whatever this makes unread.

- **Watch:** a label that is a prefix of another (`single join`, `joins`), numeric labels (`1` against `1.5` or `1) the big circle`), labels with punctuation of their own, labels that differ by case only. State each case's outcome in the
  report. BBEH's own fuzzy match is the cited standard for the tolerances: keep it, and say in the docstring what is ours.
- **Keys:** the estimator moves (accepted by the operator); a grade is re-read off banked answers, so no answer is re-bought: show that a re-grade replays. Name every other key that moves and why.
- **Beside you:** `cv1` (`node_context.py`, potter's panels), `ln11`, `of1`, `lv2`, `pl1`, `op1`. Your files are the matchers, `answer_text.py`, the contract, the form reading.
- **Proof:** a table of replies in the report (made up by you, no dataset's rows): reply, set, label read, form, before and after. Tests only where the repo's own rule asks for one (`tests/CLAUDE.md`). Full gate
  `--py --web --against 470f3ca17` at the tip. No paid call, no migration code, no xdist, no WSL gate, never `--no-verify`.
- **Push:** `wip/lb1` after every commit, then `arc/lb1`, `out/lb1-report`, under 80 lines.
