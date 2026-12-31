# nx-judge: done, one commit on `arc/nx-judge`

**Faults found in `promptpotter/`: none.** Every new rule held on the base's engine as it stands. No finding held back.
Base f8988914; `origin/main` last commit Mon Dec 28 15:51:58 2026 +0100.

**The five, and how each is reached** (rules are `served_leg.py::INVARIANTS`, over every leg)
1. Cut writer: potter's `unbroken` and `broken` (knob `cutting`). `a_cut_reply_is_finished_from_its_notes`.
2. Price: the same pair (knob `priced`: price by marker, twins that answer alike, goal limit $0.001). `the_winner_is_right_then_cheap` meets all three cases: as right and cheaper wins (r2), as right and dearer loses (r3), more right past the limit loses (r4).
3. `read_within_draw` now reads `adopted` and `proposer` for the dead `parent`. `no_shown_row_is_scored` became `no_row_a_writer_read_is_asked`: shown rows, rows earlier rounds or a fork's parents asked, and tests. gepa and levi re-race rows by design (their cut names no shown row), so there only the tests are judged.
4. Second host: `upgraded`'s own campaign (knob `refusing`), writer and cells. `a_refused_host_is_passed_and_books_nothing`.
5. Limits: new legs `capped-at-start` (nothing of a round is sent) and `capped-as-written` (writer billed, no cell raced). `a_bill_never_passes_its_limit`.

**Sabotage, each red, made in scratch worktrees; the arc touches nothing under `promptpotter/`**
- `openai_compat.py:359` never continues, or `:369` keeps thinking on: `unbroken`.
- `round_ending.py:257` without price, or `:115` without the limit: `unbroken`.
- `measure.py:188`, the prompt in hand on other rows: `unbroken` and potter's straight run.
- `round.py:506` with `potter/members.py:163`: `rebased`. Either guards alone: breaking only `round.py:506` stays green.
- `openai_compat.py:659` never reroutes: the `upgraded` leg itself fails to build.
- `spend_book.py:475`, the send door: `capped-at-start`. With `:464` too: both new legs bill past their cap.
- `capped-as-written` is held by either guard, so no single break I tried reddens it.

**Times** (whole offline run, back to back, idle, 4 cores): base 38 s, tip 40 s (+5 %). Earlier runs: base 41 s, tip 39 and 41 s.
**Moves**: behaviour keys unchanged, `--digests` equal. 27 of 30 traces byte-identical; moved: potter `unbroken`, `broken` (the script) and `upgraded` (its cells' route names two hosts).
**Proof**: full gate 28 of 28 green; journeys 9 passed on the tip's legs.
**Size**: `tests` +180 -15, no test function added; tests_lines 9771 -> 9936, tests_functions 487 -> 493 (four rules, two helpers); scripts_lines 8089 -> 8193, scripts_functions 435 -> 439. `promptpotter` and `webapp` 0.
**Rows closed / to file**: none. L2 still fires in potter's pair, whose round 2 now crowns instead of stalling.
