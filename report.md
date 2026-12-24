# mc1 · one id for a call and its bill; the bench's reserve

Base `81e7d346c`; `origin/main` last: Fri Dec 18 12:00:05 2026 +0100. Tip `arc/mc1` = `2998cd5f6`.

| link | commit | promptpotter | tests | package_lines | test_lines / test_facts |
|---|---|---|---|---|---|
| 1 (R13) | `171ee466c` | +82/-88 | +2/-2 | 110908 → 110902 | 16912 / 231, unmoved |
| 2 (R16) | `2998cd5f6` | +175/-169 | 0 | → 110908 | unmoved |

LEAN: net 0 lines; link 2 gave back link 1's 6 (a grader ask's recorded price is new). No fact added.

**Link 1.** `TokenUsageRecord.call_id` is the optimizer call's id or the cell's address, bound at the send. The trace
export's pairing by tokens and seconds is deleted. Re-test (`trace_of`, sends whose cell is unknown): straight potter 20
of 303 → 0 (first build); `potter/capped-graded` 235 of 241 → 0 (tip), where 16 sends no answer line took name their cell.

**Link 2.** The reserve sums what the origin pass's rows and grader replies recorded, bought or replayed. Re-test (one
definition twice on one home, capo, `reserve_tokens` fresh / used): base 10880 / 0, graded 22880 / 0; tip 10880 / 10880,
graded 22880 / 22880. `reserve_usd` alike in every case.

**Gate** `--py --web --against 81e7d346c`: 31 of 32 ok; `equals-main` red, every move read down to its field:
- 14 legs (controlled, root-refused-alike, the L4 inner runs) move `reserve_tokens` 0 → the pass's count, nothing else.
- `crossed`, `crossed-resumed`: an errored bench cell that recorded nothing counts at its point's bound ($0 → $0.0193),
  so the proposer prompts' spend line moves. The resume now files the reserve its first launch filed.
- `capped-unmeasured`: $0.1575 → $0.0792. A cell with one unread part counted at its whole hold; now each unread node
  counts at its own bound. The cap leaves the search more, and the selected pass scores 0 cells where it scored 1.

**Digests**: `estimator` c5863d6fef03a7c8 → 62b2e7a861cce7bc (its corpus holds inner `reserve_tokens`, 0 → 2176); the five
treatments unmoved. **Landing key** moves (one new ledger field): run data resets, the charge book's lines survive.

**Decided in-run**: no new random id, a cell's id is its address; one `spend_book.py::meter_replay` serves both replay
doors; an L4 bench cell that errored recording nothing has no figure, so that reserve reads unknown.

**Other chains' files**: er1 `scoring/{walk,replies,sample_measurement}.py`; gt1 `tests/factories.py`,
`tests/edges/factories.py` (one default each).

## Rows closed
- R13: **A model call is filed as two records that share no id**
- R16: **A bench set-aside leaves out what its pass replayed**

## Rows to file
- R16: **A reserve sized off a stopped origin pass covers only the rows it sent** (mc1, 12-24): `bench/line.py::_to_send_again`
  prices the walk's rows, so an origin bench its errors cut reserves less than the selection's full pass; the base did
  too. Root: price the drawn bench, an unsent row at its point's figure. **Re-test:** `potter/crossed`'s `reserve_usd`
  covers every drawn bench row.

## Symptoms
- `promptpotter/application/scoring/walk.py:467`: a replay's token line carries no role or arm; its `call_id` names the cell.
