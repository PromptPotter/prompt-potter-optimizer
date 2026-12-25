# ms1: a hold, a judge's bill and an unread send are each read at one place

`arc/ms1` = `42ab2954`, base `2fbe1c60` (`arc/ln28`; not an ancestor of `release/next`, which I read wave-9's waiver to cover). Three commits, one a row, then two small ones tidying row 2's annotations.

1. **Closed, `e6ab2e33`: a send is admitted at what its hold was taken for.** Whoever takes the hold prices it once (`asked_of`) and hands the figure to the wait and the door. A grader's row files one hold an ask, and each ask draws on its own.
   Probe: two graders under `overshoot`, cap $0.0008, means $0.0002, both orders, first bill 180 or 300 tokens (8 cases).
   Base: `ab -> SendRefusedError: b on gpt-x was not sent`, `ba -> both asked, lost={}`. Tip: `both asked, lost={}` in all 8.
2. **Closed, `501b54a0`: every DSPy call in a cell is billed.** One door on `BaseLM.__call__`/`acall`, live inside the cell's own context alone. The mixins, the class swap and the adapter override are gone, as the row asked to look at.
   Probe, calls billed of (program + judge). Base: judge called directly 1 of 2, through `dspy.context` 1 of 2, own adapter 1 of 2, parallel 1 of 3, composite model 1 of 2; past `max_calls` 4 sent, scored 1.0.
   Tip: all billed; past `max_calls` the cell halts. A host's own DSPy call beside us: `sent 2, history 2, marked=False`.
3. **Closed, `7ecd6d01`: a failed outer cell states its inner run's unread sends.** Read off the account's book on every error ending whose row files no step.
   Re-test (a seat that lays its inner campaign, two inner sends at no price, then ends): base refused `0`, unscoreable `0`, untyped `None`; tip `2`, `2`, `2`. Nothing sent: `0` at both. A row with steps is unchanged (they state it).
   The probe drives the real cell path with a stand-in seat, not a whole L4 run. The counter in `backend.py` stays: remote cells and dropped sends are read off it.

**Same shape, closed on the way**: one part asked twice was refused as two graders were (row 1); a composite model's inner ask was a second send (row 2).

**Net**
- `promptpotter/` 183 added, 120 deleted; `tests/` 3 added, 4 deleted. `package_lines` 113046 to 113109, `test_lines` 16907 to 16906, `test_facts` 232 to 232.
- The growth is row 1's (+53): a hold for each ask, and one price handed to both doors. Rows 2 and 3 add 10.
- No new fact; the existing judge fact's setup now asks its model directly. Holdout untouched.

**Proof**
- Full gate at the tip, `--against` the base: 32 checks, 2 red. `surface-ledger`: `package_lines` 113109 against `release/next`'s 112739; the base is already over at 113046. Its ceiling is `scripts/`, not mine.
- `equals-main`: only `potter/graders-capped` and `-reversed` moved, row 1's own move. At base a row's second grader was refused after the first had been asked (193 requests); now both are asked (194) and the run halts at the next row, with the same bench result. The capped, crossed and every other leg UNMOVED.
- `--changed` on the first two commits: 28 checks, `surface-ledger` alone red. The third had the full gate instead: the same two reds, plus `any_params` over by 3, which the fourth commit undoes.
- `--digests`: base and tip identical, all six.

**To know**
- A judge called directly now counts to `max_calls`, needs an OpenAI-compatible provider key the app holds and, under a dollar cap, a `max_tokens`, as a `Predict` judge already did. In the changelog.
- Not seen by the DSPy door: an `LM` subclass overriding `__call__` without `super()`, a model called on a bare thread (it carries no DSPy settings), and `dspy.Embedder`.
- A cell holding its whole reservation (dspy with `max_calls`) now asks its send's bound, capped at that hold, where `overshoot` asked the mean. A send inside its own open hold goes even if settled spend has since passed the cap.
- Row 3's count is what the book holds unread. A send dropped with no bill closes as a release, which the book reads as no cost, so it is not counted (row to file).

**Rows closed** (R16, 6 to 3): the grader's hold, the DSPy judge, the outer cell's unread sends.

**Rows to file** (R16)
- **A send dropped with no bill is not told from one never sent** (ms1, 12-25): `spend_book.py::Admission.close` settles both as a `Release`, so an inner run's timed-out sends are in no count its outer cell can read. Root: the book's close says whether the send left. It changes a filed line, so it moves key L. **Re-test:** an outer cell whose inner send timed out and that ends typed states 1.
- **A cell that holds its own sends files 0 for one of them that closed unread** (ms1, 12-25): `backend.py::BackendClient.run_query` counts the sends it admits, and a DSPy program's are admitted at the connector's door. Root: a cell's unread sends are its ledger's. **Re-test:** a DSPy cell whose first ask times out and whose second answers files 1.
