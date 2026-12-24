# jk1: whose fault is a cell that gave no grade

`arc/jk1` = 6 findings, one commit each, plus one generated file. **Finding 4 is not in it: it breaks the judge.** Base `76013c8b`.
Each red and green below is one scratch script on the real connector, run at base and tip.

1. DSPy (`d6f3ef3`). Program raises on a reply: `UNKNOWN` hole, no tokens → `REPLY_UNPARSED`, charged, "its program raised ValueError … 'about 40'", 14 tokens. Metric raises: `UNKNOWN` → `UNSCOREABLE` hole "its metric raised …". Judge's unparsed reply: charged → hole. Program's own tool down, or a raise before any reply: a hole, now named.
2. n8n (`be2d0a0`). `''`: `UNKNOWN` → `NO_RESULT`, a miss. `4`, `["a", 1]`, `true`: `UNKNOWN` → graded as that JSON text. `null` stays a hole.
3. Rejected key, refused setting (`41eee04`). Harbor 400: "produced no reward" → `PARAMETER_REFUSED`, temperature. 401 at Harbor (`UNSCOREABLE`), DSPy and TermNorm (`CLIENT`, charged) → `KEY_REJECTED`, a hole that stops the run `key_rejected`.
4. **Stopped, not landed.** See below.
5. Harbor's context limit (`a288f5b`). Limit 6000: cut at turn 6 with 1128 tokens counted → turn 25, 4751 counted. The hold still reads bytes.
6. `dspy.Parallel` (`47f5779`). Program answered `None/None` → `about 40/about 40`, 28 tokens.
7. A row's cost (`faa3e91`). TermNorm 422, two nodes: 55 tokens, $0.002, no seconds → 165, $0.003, seconds. TermNorm 400: none → 165, $0.003, seconds. DSPy's second call refused: none → 14 tokens, cost, seconds.

**Finding 4: what stops it.** Without the check, `a_round_part_folds_its_arms_cells` reads "held vacuously: no close holds a cell that erred": `scripts/offline_world.py` makes the `--charged` legs' errors by answering the word `ERROR`. The holdout must make them by a real refusal first. Then, in `measure_sample`, delete the whole `if predicted == "ERROR": return _error_result(…)` block (built and shown green on n8n: `ERROR` graded as that text). Until then that one row also files no bill: with it, the same invariant fails, since it takes an errored row to have no tokens.

**Defs outside my files:** `infrastructure/backend.py` `run_query`, `_in_process_cell`; `llm/send_failure.py` `NOT_THE_PROMPT`, `FailedSendError` (`spent`, `paid`); `llm/spend_book.py::_status_failure`; `shared/errors.py` `ErrorCategory.KEY_REJECTED`, `CellUnscoreableError.paid`. In `sample_measurement.py` also `cell_billing`, `_send_cell`, `_answered_nothing`, `_failed_row`, `_error_result`; `_reply_spend` is gone.

**Proof.** `--py --web --against` the base at the tip: 31 of 32 green; `equals-main` names one move, no decision on any leg: `potter/l4-forked-in-walk`, `dashboard.json`, an errored cell's `cost_s` null → 1.0 (finding 7).
Digests: `treatment:potter` alone moves, by its behaviour key; with the base's key it reads as at base. That key moves at `41eee04`, the new error category; `9799854` files it, so the three commits between hold the old one.
`--changed` ran whole on the first two commits only (all green but `surface-ledger`). The next three ran pytest, mypy, ruff, specs, ts-types, layering, doc-claims and served-values: green. Their `surface-ledger` is red: the one raise sits in finding 7's commit.
**Moved:** landing key, served contract, specs, `types.generated.ts` (the new stop). `package_lines` +80 (112192): fault typing for DSPy and Harbor, the new stop, the bill. `test_lines` 16841 and `test_facts` 230, not raised. One row of `test_n8n_cell.py` now replies with no `answer`; it held the blank reply point 2 makes a miss.
`promptpotter tests webapp`: 15 files, +178 −97.
**Not run:** no real Harbor episode, Docker or paid model. Harbor was driven at its model seam with a faked trial, DSPy with its real library on a scripted engine. Nothing on Windows.

**Rows to file**
- The offline world's charged error is the word `ERROR` (finding 4's holdout change).
- n8n answers a wrong webhook secret with 403, still charged to the arm as `CLIENT`.
- `harbor.py`'s layout fault (`PIPELINE`) charges the arm when Harbor's own version moves.
- The optimizer's own call answered 401 ends the run `crashed`, not `key_rejected`.
- An installed Harbor agent (no model seam) answered 401 stays `UNSCOREABLE`, its key unnamed.
- A cell resent after a billed 5xx files only its last answer's tokens; the book has both.
- A judge LM the metric sets by its own `dspy.context` is unmetered.
- A student with `aforward` that calls `dspy.Parallel` on the event loop deadlocks, at base too.
- A terminal output of up to 10000 bytes just before Harbor's own summary step can still end an episode early.
- After a 422, an LLM node that never ran is still filed at an estimate with no price, so that cell's cost is unknown.
