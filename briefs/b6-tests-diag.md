# b6-tests-diag: where the slow tests spend their time (cloud · Opus · design only, no code commit)

**Binding.** You are bound by `briefs/common.md` and `briefs/b6-shared.md`. This chain commits no code: your one
output is `out/b6-tests-diag-report`, whose `report.md` is at most 120 lines.

**BASE.** `origin/release/next` at `935d07f6f`. Seven chains edit test files beside you, so nothing you write may touch
`tests/`.

**Why.** The operator holds that any test taking longer than it needs is a performance miss. Measured on the desk at
`935d07f6f` (serial, `pytest --durations=60 --durations-min=1.0`):
- 710 tests passed and 4 skipped, in 644 s.
- The slowest 60 take 426 s: 47 test bodies take 256 s and 13 setups take 170 s.
- The worst body is `test_scoring.py::test_a_round_the_budget_cuts_elects_only_past_the_panel_gate_and_stands_once_closed`
  at 40.7 s.
- The worst setup is `test_archive.py::test_a_cell_banked_under_one_formula_reads_under_another_as_a_fresh_walk_would`
  at 26.9 s.
- The setups look like first-use builds of `Shared` lines (`tests/world.py`), each running a real campaign. The
  19 s setup of `test_connectors.py::test_a_resent_dspy_call_spends_one_of_its_programs_max_calls` may be
  first-use import of dspy instead.

**Do.**
1. Run the same `--durations` on your machine. Then, for the top 25 by time, attribute each one's seconds by
   phase, with stdlib `cProfile` or `-X importtime` (install nothing):
   - import;
   - a shared line's build (which `Shared`, how many rounds and cells, used by how many tests);
   - real sleeps or clock waits;
   - the round walk;
   - file I/O and locks.
2. For each, name the cut, by def, in one of these forms:
   - fewer rounds or cells than the readers need;
   - a shared build that two fixtures duplicate;
   - a sleep that an event or the jumping clock can replace;
   - a test that asserts what another test already asserts (delete it, and name the twin);
   - an import paid by a test that never needs it.
   Give each cut its expected seconds saved, and say whether any leg, digest or asserted fact moves.
3. Name the shape behind most of the time, if there is one. Example: every `Shared` line builds through a full
   run init, where its readers need one round.
4. Give a budget the suite can hold: the wall time after your cuts, and a per-test ceiling the gate could enforce.

**Never:** edit `tests/`, `promptpotter/` or `scripts/`; make a paid call.

**Done when:** `report.md` lists the top 25 with attribution and cut, the shape behind them, and the budget.
