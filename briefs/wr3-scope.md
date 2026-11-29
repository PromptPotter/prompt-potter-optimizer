# wr3-scope: RunScope holds only what no session holds (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr3-shared.md`.

**Root.** `infrastructure/run_scope.py::RunScope` types handles whose modules import it back. Through those cycles
it is the largest share of `type_cycles`, which is 19 at `5442906bd`. Its 27 reader files are listed by
`git grep -lE "import.*\brun_scope\b|from .*\brun_scope\b import" -- promptpotter`.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- each field of `RunScope` (`ledger`, `round`, `filed_as`, `priced`, `determinism`, `judge_cache`, `memory`,
  `account`, `book`, `abort_check`, `send_budget`, `stall_sink`, `reservation`, `instrument`) that a `Session` or
  a `Launch` already holds. A reader reads it there.
- each import cycle through `run_scope.py`. Run `python scripts/complexity_ledger.py --edges` at `5442906bd` and list
  them.

**The collapse.** `RunScope` holds only the ambient facts that no session holds, the ones a call deep in a
backend needs without a session in hand. Type each of them by a protocol or a value in `domain/`, never by an
`application/` class, so nothing imports `run_scope.py` back.

If a field cannot leave, say why: who reads it, and what holds no session there. This is the first link of the
store-hub move (N6r). Row **`run_scope.py` types six handles that import it back** closes only when its re-test
holds; otherwise narrow it to what stands.

**Data.** None. No re-key. Decisions, requests and derived files are unmoved on every leg.

**Owns:**
- `infrastructure/run_scope.py`;
- the import lines of its readers. The other wr3 chains own their bodies, so change a reader's body only where a
  field's read moves, and name every such file;
- `scripts/complexity_ledger.py`'s `type_cycles` baseline.

**Done when:**
- `python scripts/complexity_ledger.py --edges` lists no cycle through `run_scope.py`;
- `type_cycles` is measured (`5442906bd` 19), with each cycle that remains named;
- every leg is unmoved;
- the full gate is green.
