# b7-tests-2: every phase fits 2.0 s on CI, and the gate holds it (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `ce71e5822`. It holds b7-tests' cuts and b7-io's links 2–3 (one readout append per event, a flushed settle); b7-io's held lock handles did not land.

**Why.** b7-tests' link 2 (`origin/arc/b7-tests` @ `4702b9fd7`: `gate.py::_slow_phases` and `tests/CLAUDE.md` § Budget)
held the ceiling, and CI's `check` job failed it on 6 phases at `6708afb30`. That run was on ubuntu with 4 cores:
- 5.25 s setup, `test_archive.py::test_a_cell_banked_under_one_formula_reads_under_another_as_a_fresh_walk_would`
- 3.81 s call, `test_security.py::test_a_host_over_stdio_acts_in_the_terminals_account_as_the_in_process_door_does`
- 3.05 s setup, `test_archive.py::test_a_controlled_arm_remembers_only_the_answers_its_campaign_walked`
- 2.84 s call, `test_scoring.py::test_a_round_the_budget_cuts_elects_only_past_the_panel_gate_and_stands_once_closed`
- 2.71 s call, `test_scoring.py::test_a_round_file_the_disk_refuses_is_one_warning_and_the_next_round_files_its_own`
- 2.20 s setup, `test_archive.py::test_a_forks_own_ledger_displaces_its_parents_prefix_once`

The ceiling was taken back out. The rule is right, and these facts take more than they need.

**Links.** Each link is one commit.
1. **Each phase over 2.0 s takes what its fact needs.**
   - The setups are shared world builds. Run the fewest rows and rounds their readers assert, and share one build
     between facts that read the same world.
   - The stdio host's child starts at collection's end, as `dspy_child` does (`tests/CLAUDE.md` § Budget, the
     child rule). The fact then reads it.
   - The two `test_scoring` calls: re-measure at your BASE first, since b7-io cut their appends.
   - Each fact asserts what it asserted before. Name any narrowing, and the test that keeps the dropped half.
2. **The ceiling again.** Re-apply `4702b9fd7`'s `gate.py` and `tests/CLAUDE.md` hunks as they were.

**Measure.** Your machine is about 1.6× slower than CI's runner. Run `CI=1 python scripts/gate.py --only pytest`. Every
phase must be at or under 2.0 s on your machine, which leaves CI its margin. Report the slowest ten phases, before and
after.

**Owns:** the six facts, their fixtures, `tests/conftest.py`, `scripts/gate.py::_slow_phases` and its pytest-check
lines, and `tests/CLAUDE.md` § Budget.

**Not yours:** `promptpotter/`.

**Done when:** no phase is over 2.0 s under `CI=1` on your machine except the exempt session setup, the full gate is
green, and no fact asserts less without saying so.
