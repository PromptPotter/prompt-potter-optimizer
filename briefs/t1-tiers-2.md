# t1-tiers-2: the last three area suites filed by tier and production path

**BASE:** `facbbd4c8` (release/next with t1-test-tiers' first pass, g3-schedule, s2-holders and wb1-electionc
landed). `common.md` binds you; where it differs, this brief wins.
**SPEC:** `briefs/t1-test-tiers.md` (its Why, Shape and Proof bind you unchanged) and `tests/CLAUDE.md` as T1
rewrote it. This is T1's second pass, the one its report named as left.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. No new dependency; the suite stays one process.

## What is left at `a15038b00` (re-count at BASE)
- `tests/test_security.py` 6,440 lines, `tests/test_identity.py` 5,016, `tests/test_scoring.py` 4,628: area files
  whose chains (s0b-wake, s-scorer-presets, s2-holders) have landed.
- `tests/factories.py` 1,334 lines: T1 left it whole. Each builder moves beside the tier that uses it; a
  single-call builder moves into its test file; one helper per idea across files.
- `tests/test_gate.py`: G3 has landed, so it moves to its tier.
- One new rule table: `application/.../run_standing.py::lift_levels`, which every decider now reads (the § 10 row
  "`lift_levels` has no rule table"). Cover a root line, a fork climbing on its parent's ladder, a held round
  (lift 0), and an unread rung (None, never 0).
Each file lands in `tests/rules/` or `tests/edges/`, named for one production path and under ~800 lines,
its `# N.` sections becoming files where they are subjects of their own. A rule asks for no fixture.

## Owns
`tests/test_security.py`, `tests/test_identity.py`, `tests/test_scoring.py`, `tests/factories.py`,
`tests/conftest.py`, the files they become under `tests/rules/` and `tests/edges/`, `tests/CLAUDE.md` § Shape,
docs naming those test paths, and the § 14 rows this closes.
**Shared with `t2-journeys`, which runs beside you:** `tests/CLAUDE.md` (you edit § Shape, it edits § Three
tiers' journeys paragraph) and `pyproject.toml`'s pytest block (it adds `tests/journeys`; you change nothing
there unless a marker moves).
**Never touch:** `promptpotter/`, `scripts/`, `webapp/`, `uv.lock`, and `tests/journeys/`.

## Proof
As `t1-test-tiers.md` § Proof:
- Every fact that ran at BASE runs at the tip, by a name map, none weakened.
- `gate.py --changed` per link, and the full gate once at the tip.
- equals-main: every leg unmoved.
- Report the serial suite's wall at BASE and at the tip on the cloud box, and `pytest tests/rules` alone.
- Report pytest's memory peak too: the § 14 row "The suite's memory peak rose 70 MB with the tier filing" wants a
  second reading.

**Push:** `arc/t1-tiers-2`. **Report** (`out/t1-tiers-2-report`, ≤400 words): links as +/−; files and lines per
tier; suite wall and peak before and after; the rules tier alone; Rows closed; Rows to file; Symptoms.
