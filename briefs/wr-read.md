# wr-read: a closed round is read through one shape; the statement stores no derivation (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
The spec is `briefs/backbone.md` § 4 row W part (a), "`run_standing`, `panel_precision`, `summary()` off the
statement". Read `briefs/w-rounds.md` § Decided along the root and `out/w-rounds-report` § Decided in-run. Where
they differ, the later one wins.

**The collapse (build it first).**
- **Stamps, not derivations.** `RoundClosedRecord` stores `run_standing` and builds `summary()`. Instead, the
  close files the two stamps only it knows, `search_usd` and `worked_s`, and `domain/cycle_state.py::CycleState`
  derives run standing from them and the lives config (`domain/run_standing.py`). `summary()` goes. w-rounds
  showed `panel_precision` reads graded rows' pipeline data, which no fold holds, so it stays stamped.
- **One read shape.** These shapes fold into `Round`, `RoundClosedRecord` and the one served round:
  `cycle_state.py::StandingRound`, `cycle_index.py::IndexRound`, `dashboard_rows.py::RoundSummary` and
  `ServedRound`, `hierarchy.py::HierarchyRound`, and `round_audit.py::RoundAudit`. A shape that carries a
  reader's own extra field stays as a view that composes `Round`, never one that restates it. Name which.

**Re-tests:**
- `git grep -nE "run_standing|def summary" -- promptpotter/domain/round.py promptpotter/domain/records/rounds.py`
  names only the two stamps' derivation inputs;
- `git grep -cE "^class (StandingRound|IndexRound|RoundSummary|ServedRound|HierarchyRound|RoundAudit)\b" --
  promptpotter` drops from 6, each one left named with the reader that needs it.

**Wipes (RUN):** `round_closed` (the stored standing and the summary leave it), `rounds/*.json`, and the round
rows of `index.json` and `dashboard.json`. The webapp's generated types move. Decisions and requests are
unmoved. A served number that changes value is a stop: name it.

**Owns:** `domain/{round,run_standing,cycle_index,dashboard_rows,hierarchy,round_audit}.py`, `domain/records/rounds.py`,
`domain/cycle_state.py` (wr-shared's region), `served_dashboard.py`, `hierarchy_subtree.py`, `cycle_reads.py`,
and the webapp's readers of a round shape.

**Done when** the re-tests pass, every served round number is unmoved on every leg, package lines are measured,
and the full gate is green.
