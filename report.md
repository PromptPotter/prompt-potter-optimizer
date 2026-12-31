# nx-outer: L4 on the one-request engine

`arc/nx-outer` = cc27c5f3, two commits on f8988914. No paid call. **Built and rehearsed on the offline world; nothing here shows that L4 finds a better prompt.** The shipped panel was not planned end to end: the dataset and model hosts are blocked here.

**The score.** `(end − start) / (1 − start)` on held-out rows, a loss bounded at −1, laid on 0 to 1, in `family.yaml` alone. Example: 0.60 to 0.70 closes 0.10 of 0.40 = 25 %, one quarter, so 0.5 + 1/8 = **0.625**. 0.90 to 0.925 scores the same. No change is 0.5, a floored run 0.
**"Cannot tell apart"**: each seat's share is rounded to a quarter of the gap, and two arms whose quarters sum alike lead by exactly 0; `round_ending.py::chosen` then takes the cheaper. Why quarters: over 100 rows I put one share's error near 1/8 of the gap (calculated, not measured; larger where the gap is small). The rounding is per seat, not a test on the panel, so a lead of one quarter on one seat still wins.
**Full marks** refuse at resolve only where the archive already holds the start. Else the seat's first run finds it and stops the outer, so that run is paid for.

**The panel's file.** `PROMPTPOTTER_SELF_SEATS` in `.env` names a YAML file outside the repo: `draw:` and `seats:`, each a dataset, a model, a `start:` or none, `held_out` or not. The panel draws as many of each role as it ships (6 + 2), half stuck. Unset, the shipped seats run, and those are all fresh. The example is in the dataset's README.

**What the outer writer reads.** Every search seat's inner run whole: starting prompt, ending prompt, both held-out scores, each round. No questions: these rows have no right answer, so `questions_shown` takes no seat. Round 1 writes `l1_generate`'s instruction, round 2 `l1_critique`'s. In the rehearsal's ledger, a marker in a held-out seat's prompt is in no outer request; one in a stuck search seat's prompt is in every writer and critique request.

**Removed settings.** `n_variants: 3`: three texts a round, now potter's 1. `length_budget: 2000`: capped a line edit, too short for a whole instruction; now 9,000. The ε pair: its own cut-off for a race of three; now potter's 0.2 / 0.1. The price factor: took up to a fifth of the score.

**Price of one outer round: about $0.28, an estimate.** The repo ships no list price for these models, so it rests on two figures. (a) A thinking round costs about 0.8 ¢ (cc31f915: 2.5 ¢ lasted about three). (b) A held-out row at 300 tokens in and 300 out, at the only Llama 8B rate at hand ($0.05 / $0.08 per million, Groq's; the seats run on OpenRouter), is 0.004 ¢, so two passes of 100 are 0.8 ¢.
One seat: 3 × 0.8 + 0.8 = 3.2 ¢. One round: 6 seats 19 ¢, the 2 held-out seats if adopted 6 ¢, outer calls about 2 ¢ = **27 to 28 ¢**. The origin's 8 seats: 26 ¢. Origin and two rounds: about 80 ¢ under the $2.50 cap. `--preview` prices it properly.

**First paid pilot (≤ $1): can the score see a known difference?** One round, `arm_gate=author`, two hand-written arms: `l1_generate` told only to reword, and a harmless rewording of the shipped text. Origin on 6 seats 19 ¢ + 12 seat runs 38 ¢ = 57 ¢, about 76 ¢ with held-out seats. If the crippled arm does not end below the harmless one, stop. The harmless arm also measures the real error of a share, so whether quarters are right.

| link | hand-written lines | functions and types |
|---|---|---|
| 7a0cfaa8 critique's slots out of `instruction` | +4 −4 | none |
| cc27c5f3 score, seats, writer, docs, skill | +306 −364 (package +135 −151) | come: `SelfEnv`, `SeatPool` (`named`, `drawn`), `refuse_full_marks`, `_banked_start`, `_prompt`, `_mean_delta`, `spoiled`. Gone: `AbortOwner`, `abort_owner`, `floor_reason`, `_spoiled`, `parent_levels`, `_held_forward`, `_account`, `_tally`, `_expand_axes`, `_level_slug` |

Package lines 104023 → 104007, functions 6524 → 6522, **types 1761 → 1762** (named in the commit). `test_lines` 9771 and `test_facts` 487 unchanged. `l4.md` 161 → 159 lines, the skill 129 → 128.
**A user notices** nothing outside L4. In L4: a panel's `axes:` and the cell term `search_usd_at_most` are gone, and every banked outer cell is bought again.

**Checks.** Full `gate.py` at the tip: 28 green, 11 unchanged since green. Rehearsal (`offline_run.py --l4`'s world, 2 fresh + 2 stuck search seats, 1 + 1 held out): origin, two rounds, held-out seats graded, ended `nothing_kept`; started again, same seats and keys. Refusals tried: short list, wrong node, wrong field, misspelt key, missing file, full marks, resume under other seats.
**Tip against base**, 31 legs: capo, capo-pobb, gepa, levi: decisions, requests and digests unmoved. potter: decisions and requests unmoved outside its L4 legs, digest bc206585… → 05688b7d…; the estimator digest moved bc763fd3… → 2468e17f….

**Owed.** For nx-sweep, `potter/dispatch/bundle.py::writer_words`: a stuck seat's inner writer is still told "a first draft that nobody has improved yet". Not edited.

**Rows closed**: none. **Rows to file**: the `writer_words` line above.
**Symptoms**: a stuck seat's `start:` may come from a run that read rows this seat holds out, and nothing checks it. The offline run reads `.env`, so a named seats file must be unset to rehearse (`.env.example` says so).
