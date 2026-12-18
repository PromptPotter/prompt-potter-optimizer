# b1b report: STOPPED at link 3 (stop-if: a leg's decisions move)

**Base** `cd194af15` (= `origin/release/next` at fetch); `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100.
WAITS-ON: every guard held (table ok · assembler 1 · deletions 0 · JudgeSend 1 · stated fold 1 · `lock_criterion` gone ·
`value_set` 2 · b1a's step is the tail, to-key `b8f6f8fa3949f47b` = `landing_key.json` · steps imports 4).
NOT LANDED held. BASE green: `gate.py --only offline-run` ok; `pytest tests/journeys` green.
Digests at base: estimator `98d8284da9375dce`, potter `12150916f6b1ef5f`, capo `4942b610f37e8ccd`,
capo-pobb `3c9102a4a649c325`, gepa `d875000c26ff05d7`, levi `a0b1bc65aeacaadd`. Holdout patch: `git apply --check` ok.

**Census:** only link 3's (probes, throwaway below). Census 2 to 5 belong to link 4 and were not taken.

## Link 3: built, then STOPPED
Commit `09fcc9f16` on `wip/b1b` (after `wip:` `045ad05c3`). It is **not** pushed to `arc/b1b`: the link failed its
proof, so there is no green prefix to push.
- `promptpotter/`: +401 / -306. Tests: +206 / -154 (one fact deleted). `test_lines` 17890 → 17745, `test_facts` 245 → 244
  (BASELINE ceilings not lowered). `package_lines` 111570 → 111665, raised in BASELINE with its reason (the range walk).
- Probes: the matcher regex 15 files → 0; `two_valued: bool` 1 → 0; the function table's names are unchanged (25);
  `scripts/function_verdicts.py` replaces `matcher_verdicts.py`. B5's corpus check passes: the spelled
  `average(same(field…))` equals `fields_match` on every row.
- Throwaway (walk against `fitness_scale_of`). Moved:
  - `graded` score→rate (expected);
  - `fields_match`, `rr` and `list_rr` rate→score (expected);
  - `1 - label_match(…)`: score/graded → rate/two-valued. The walk carries the set through `-`;
  - `max(0.0, min(1.0, env_reward))` over a declared 0/1 reward: score → rate (B3 rule 2).
  Every other shipped criterion agrees.
- `gate.py --changed` green (23 checks). Behaviour keys: only potter moved, `876ac2af373c5a80` → `7e540b97bc661873`
  (catalogues.py). Digests: only `treatment:potter` moved, to `a3f641b6dc0e4a83`; the estimator is unmoved.
- `--against cd194af15`:
  - every leg UNMOVED except two;
  - `potter/graded-fitness-resumed`: requests 4 of 217 (lift printed as points) and decisions (only
    `measurands[0].unit` score→rate). This is the brief's accepted unit move.
  - **`potter/criteria`: decisions moved.** `rounds[0].folds.C0.band` went [0.4286, 0.8929] → [0.4190, 0.9161], and
    `run.bench.origin` moved the same way. Cause: `1 - label_match` now derives two-valued, so its band is the
    binary one.

**Stop-if hit:** "a leg's decisions move" (link 3). A rebuild cannot clear it without breaking B3: carrying a finite
set through `-` is the rule itself. Link 4 moves it the same way anyway, because the patch's `clamp(1 - label_match…)`
is two-valued under B3. **Asked of the orchestrator:** accept this move as B3's named `+`/`-` carry. A successor then
continues at link 4 from `wip/b1b`.

Decided in-run:
- A reader takes the contracts of **every** contract row the formula calls, not only those applied to `predicted`
  (`matchers.py::contract_rows`). This keeps `rr(ground_truth_rank)` on its own ranking.
- Two contracts stating different forms, spans, rankings or field gradings are refused (`one_reading`).
- `TWO_VALUES` lives in `shared/statistics.py`.
- Scope (B4) is not derived yet: no link-3 reader needs it, so it rides link 4.

Wipes: none. Landing key, `SERVED_CONTRACT`: unmoved.

## Rows closed
None whole. R28's probe was re-pointed to `scripts/function_verdicts.py::function_verdicts`.

## Rows to file
None.

## Symptoms
- `tests/edges/factories.py:414` `revise_matcher` keeps the old word "matcher" (outside the L3 set).
- `datasets/draft_campaign.py:84`: `DraftCriterion.matcher` still serves "the one row". Link 4 deletes it (B18).

## CHANGELOG lines
Deferred to the chain's end.
