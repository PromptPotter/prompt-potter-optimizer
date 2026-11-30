# b8-doors: a fact reaches its state through the world's doors; the bench's hand build goes (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `2e7c212c8`.

**The design is decided.** Read `origin/brief/wave-5:briefs/recon8-out.md` § D (the 16 hand seats with their doors) and
§ C (the bench).

**Links.** Each link is one commit.
1. **Three doors on `tests/world.py`:**
   - `World.walking(until=RunPhase.RUNNING)` is an async context manager. It launches the campaign as a task and yields
     the hop once the run's own ledger reads *until*. For RUNNING it parks at `FakeBackend.before_answer`; for GATE the
     run parks at its operator hold. Leaving the block lets the run end.
   - `World.campaign(budget=…)`: the launch's budget is handed to `run_campaign`, where `world.py:230` fixes `Budget()`
     today.
   - `World.vanished()`: a child-process run killed mid-walk, so the cycle says RUNNING and no producer holds it.
   - First check the recon's `[U]`s: whether `run_child` can be killed at a named cell, and whether a declared budget
     cuts `:4502` and `:4616` at the same cell. A door that cannot be built is named in the report, not faked.
2. **The 16 lines take their doors.** These are `state=Running()` (9) and `execute_round(` (7), each per recon8 § D.
   - Each fact asserts what it asserted before. Name any narrowing, and the fact that keeps the dropped half.
   - Done when `git grep -cE "state=Running\(\)|execute_round\(" -- tests` is empty. If `execute_round` has no reader
     left outside tests, it goes from the package too.
3. **The world's knobs, and the payers:**
   - `scripts/offline_run.py::campaign_config` lays the caller's knobs last, so `ROUND_CELLS` no longer overwrites a
     sampler-size knob (§14 row).
   - `tests/conftest.py::pytest_collection_modifyitems` names the session payers from the items that will run, after
     `-k` deselects (§14 row).
4. **The bench's hand build goes (recon8 § C).**
   - `_Paired.spec` defaults to `ROUND_LIFT_SPEC` (`paired_reading.py:621`).
   - `UnreadPair.of` takes the optional `cell_set`, `scope` and `instrument_id`, so `bench/line.py:394–402` calls it.
   - `BenchScope.dataset` becomes a required `str`.
   - `BenchStatus` stays. Its three unread fields (`trigger`, `stop`, `subject`) go only if a grep finds no reader in
     the package, the webapp, `webapp/e2e` or the tests.
   - Restate the `UnreadPair` row as "two builders: one memberless, one membered". Drop the stale "Held: l4-runs" note,
     and file "A multi-dataset bench's levels are served and rendered nowhere".
   - Done when `git grep -c "spec=ROUND_LIFT_SPEC" -- promptpotter` is 0 and `git grep -n "UnreadPair(" -- promptpotter`
     finds only `paired.py` and `paired_reading.py`.

**Owns:**
- `World`'s door methods in `tests/world.py`, and `scripts/offline_world.py`'s child-run door;
- the 16 lines and their facts in `tests/{factories,test_scoring,test_security,test_spend}.py`;
- `tests/conftest.py::pytest_collection_modifyitems` and `scripts/offline_run.py::campaign_config`;
- `domain/{bench,paired_reading}.py`, `application/bench/line.py` and `application/scoring/paired.py`.

**Shared by line:** `tests/world.py`, `tests/conftest.py` and `scripts/offline_run.py` with b8-home, which owns their
home lines (`world.py:139,170,176,198,421,426`, `conftest.py:11,62`, and `offline_run.py`'s `build_stores` lines).

**Not yours:** `jobs/holds.py`, `spend_book.py`, `config/paths.py` and `infrastructure/store/*`.

**Data.** Tests and world only, except link 4, which changes the wire (regenerate the served values). No SURVIVOR is
touched. Every leg must read UNMOVED, and the digests stay equal.
