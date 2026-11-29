# b7-tests: the slow tests take what their facts need, and the gate holds a phase ceiling (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`. Read `origin/out/b6-tests-diag-report:report.md` first: it is this chain's
design. It was measured at `935d07f6f`, so re-measure each row at your BASE.

**Why.** The operator holds that any test taking longer than its fact needs is a performance miss. The report's § 2
names about 12 s of cuts on Linux, a ~17% share, in rows 1, 2, 5–11, 13 and 16–18:
- **A fork or resume walks to the end of the line it came from**, because nothing in the fact bounds it. One
  `Budget(rounds=…)` or `step_rounds` per call closes rows 5, 6, 7, 17 and 18.
- **Duplicate shared builds:** rows 9 and 10.
- **Fewer cells:** rows 8 and 13.
- **Twins:** row 2's case `(2, "strict")`. Name the twin that asserts it.
- **Imports a fact never needs:** row 11 (the landing in-process, under a saved and restored umask) and row 16
  (iterate `app.routes`, not `app.openapi()`).
- **Row 1:** wait on an event, not on a child.

**Links.** Each link is one commit.
1. **The cuts.** Each fact asserts what it asserted before. Where one narrows, which rows 2, 5, 9 and 17 do, the
   commit names the narrowing and the test that still asserts the dropped half.
2. **A phase ceiling.** The gate's `pytest` check fails when a phase takes more than 2.0 s on the CI runner, with
   the session `dspy_child`/`cold_start` setup exempt at 4 s. That is the ceiling `tests/CLAUDE.md` § Budget
   already states.
   - Parse `--durations=0 --durations-min=2.0`.
   - Hold it in CI only (`CI=1`). The desk pays a per-append cost that b7-io is cutting, and a ceiling there
     would measure the machine.

**Old code reaches 0:** every row named above, by its def or its case.

**Data.** None. No offline leg or digest moves.

**Owns:**
- the tests and fixtures the rows name;
- `tests/conftest.py`'s `dspy_child`;
- `scripts/gate.py`'s `pytest` check;
- `tests/CLAUDE.md` § Budget.

**Not yours:** `promptpotter/`. b7-io runs beside you on the store's append path; neither touches the other's files.

**Done when:**
- The suite's Linux wall time is at or under 60 s serial, against 67.6 s at `935d07f6f`.
- No phase is over 2.0 s except the exempt one.
- The gate's ceiling fails on a planted 2.5 s phase.
- The full gate is green.
