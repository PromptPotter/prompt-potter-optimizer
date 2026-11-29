# b6-clock: an L4 outer cell has no clock of its own (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `935d07f6f`. b5-node, b5-refusal2, b6-gate and b6-pool run beside you, and none
touches a file you own.

**Operator decision (11-29).** An L4 outer cell's own clock goes. The inner run is already bounded:
- its rounds;
- its spend;
- each inner cell's own envelope;
- each optimizer call's `bench/llm_call.py::_chat_under_deadline`;
- each judge call's attempts under `infrastructure/llm/base.py`'s `httpx.Timeout`.

A second clock on the same run measured the provider's speed and cut candidates for it. The launch's wall clock
(`require_spend_book(...).clock_left()`) still bounds an outer cell when the launch sets one.

**Why.** `application/inner/spawn.py::cell_envelope_s` gives an outer cell `OUTER_SAMPLE_WALL_S_PER_ROUND` (600 s)
per round left. Since `ff68a9883`, no held time of the inner run is given back to that clock, so throttling cuts
the candidate. Before that, the give-back was partial and double-billed. This closes the debt row "An L4 outer
cell's clock gets back none of its inner run's held time".

**One link, one commit.**
- `connectors/protocol.py::Connector.cell_envelope_s` (and `CellEnvelopeSeconds`) returns `float | None`, where
  `None` means the cell has no clock of its own. Update its field docstring, the contract.
- `inner/spawn.py::cell_envelope_s` returns `None`. `OUTER_SAMPLE_WALL_S_PER_ROUND` goes, and so do the
  reads only it needed: `_seated`'s use there and the banked-rounds count, if nothing else reads them.
- `scoring/sample_measurement.py`: the cell's budget is the launch's `clock_left()` when the connector gives
  `None`, and the smaller of the two otherwise. With both `None`, the envelope is unbounded:
  `SendBudget(None, …)` already means a clock that never fires.
- `scoring/cell_envelope.py::CellEnvelope` takes `budget_s: float | None`. Its expiry message covers only a
  bounded cell.
- Re-point `tests/test_spend.py`'s outer-clock test (line 1076) to the new fact: under throttling, an L4 outer
  cell is not cut, and the launch's wall clock still cuts it. Re-point `docs/operations/backend-integration.md:93`
  if it names the outer cell.
- Delete the debt row from `docs/specs/code-debt-cleanup.md` in the same commit.

**Old code reaches 0 by def:** `OUTER_SAMPLE_WALL_S_PER_ROUND`, and `inner/spawn.py::cell_envelope_s`'s rounds
arithmetic.

**Data.**
- None, if every offline leg reads UNMOVED.
- If a derived file prints the outer cell's envelope seconds, name the file and its line. That moves derived
  files only, which is accepted.
- No re-key is expected. Print `--digests` and name any digest that moves, old → new.

**Owns:**
- `connectors/protocol.py::{Connector.cell_envelope_s,CellEnvelopeSeconds}`;
- `application/inner/spawn.py::{cell_envelope_s,OUTER_SAMPLE_WALL_S_PER_ROUND}` and its `Connector(` line;
- `application/scoring/sample_measurement.py`'s budget lines (530–540 at BASE);
- `application/scoring/cell_envelope.py`;
- that test, that doc line and that debt row.

**Not yours:** the other connectors' `cell_envelope_of(...)` values, `bench/llm_call.py` (b5-node's), and
`origin.py`.

**Done when:**
- `git grep -n OUTER_SAMPLE_WALL_S_PER_ROUND -- promptpotter tests` is 0 [2].
- The test shows that an outer cell survives throttling and is cut by the launch's wall clock.
- Every leg is UNMOVED. The full gate is green.
