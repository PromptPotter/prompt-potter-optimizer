# w-rounds: W chain (a), one Round, closed at its election; round 0 is a round (cloud · Opus)

**Binding and spec.** `briefs/common.md`, `briefs/bb-shared.md` and `briefs/w-shared.md` bind you. BASE is
`origin/release/next` at `<BASE>`. The spec:
- `briefs/backbone.md` § 4 row **W** part (a);
- § 2 rows 7 and 8;
- § 5 V3, V5 and V7;
- § 10.3;
- decision 4 (settled): a round closes at its election, and ADAPT opens the next round.

**The root.** A round is written by three classes, read through six shapes, and stated twice:
- `results.py::RoundOutcome` → `RoundResult`, and `records/rounds.py::RoundStatement(RoundOutcome)` →
  `RoundClosedRecord`. The statement stores `run_standing` and `panel_precision`, and builds `summary()`.
- `runner/round.py:484` appends an `ElectionRecord` beside the close that carries it (`:572` for round 0).
- ADAPT runs between the election and the close (`settle_owed_outputs` `:193`, `_adapt_beside_overlap` `:489`).
  So a round sits with `optimizer_state=None`, and a late write restates a closed round on its own ledger:
  `node_context.py::restate`, and `emit`'s at-offset `_bank` (`:783-818`, re-anchor after B8).
- Round 0 has its own walk: `loop.py::open_origin_round` `:109`, `walk_round_zero` `:162`, `bench_line_origin`
  `:192`, and `round.py::emit_origin_round` `:564`.

**The move.**
- Make ONE `Round` in `domain/round.py`: a struct, with `RoundRows` by composition.
- A round closes at its election, in one statement. ADAPT is the next round's first step, which is its recovery
  path today.
- Round 0 walks the round walk: the origin is the population the plan yields for an empty population
  (`optimizer_manifest.py`). The door's origin gate, noise floor, bench set-aside and hole repair ride the round
  (V3).

**Build the collapse first, in this order** (spans measured at `dc59cdead` with `ast`):
1. `results.py` (340 lines) and `RoundStatement` (78) become `round.py` (≈380).
2. The election and close machinery: `ElectionRecord` (6), `settle_owed_outputs` (32), `_adapt_beside_overlap`
   (30), the same-ledger restatement (21) and their callers.
3. Round 0's walk: 97 lines in `loop.py`, plus 13 in `emit_origin_round`.

The readers' re-points come after these three, and the carried rows last.

**Decided along the root:**
- `health` stays stamped (V5).
- `run_standing`, `panel_precision` and `summary()` leave the statement, and `CycleState` derives them (35, 13 and
  3 lines).
- A fork's branch round (`entry.py:410`, the contract's `reelected`) is a statement on the child's ledger: the
  one way a closed round is stated again. The contract's `restate` goes (potter `members.py:599` calls it).
- These read shapes fold into `Round`, `RoundClosedRecord` and the served round, each found by its symbol
  (re-anchor after B8): `StandingRound`, `IndexRound`, `RoundSummary`/`ServedRound`, `HierarchyRound` and
  `RoundAudit`. Report which ones bb-cycle already folded.

**Carry these:**
- (01) "A closed round banks its election twice". Re-test: `git grep -c "ElectionRecord(" -- promptpotter` is 0
  (4 at `dc59cdead`).
- (04) "`Election.deciding_pair` is typed wider": closed at `dc59cdead`. `results.py:112` types it
  `ReadPair | None`, and the crown grep is empty. Delete the row in link 1; do not build it.
- (02) "A restated close seats no arms in the narration folds": if it is still open, it closes with same-ledger
  restatement, on its own re-test.

**What you reshape** (RUN, wiped):
- `round_closed`;
- `election`, which is deleted;
- the origin gate's `decision`;
- `rounds/*.json`, and the round rows of `index.json` and `dashboard.json`.

No data-root row changes, and no CACHE or SURVIVOR is touched.

**Identity.**
- Every built-in re-keys: members bind `RoundResult`, `RoundStatement`, `RoundOutcome`, `RoundEnding` and
  `restate`. Publish the name map old → new; `w-passes` and `w-status` build on it, and the orchestrator applies
  it to `w-money`.
- Report the offline decision trace per built-in before and after (§ 10.3). Decisions stay unmoved, while the
  ledger and the derived files move. A moved decision stops the chain with its leg.

**Owns:**
- `domain/{round,results,run_standing,origin_panel,dashboard_rows,export,fork,narration,results_health,round_audit}.py`,
  `domain/l4/proxies.py` and `domain/records/{rounds,decision}.py`;
- `runner/{round,loop}.py`, `origin.py`, `bench/{cycle,difficulty,resume}.py`, `scoring/{closed_rounds,round_analysis}.py`,
  `optimizer_contract.py`, `optimizer_manifest.py` and `cycle_reads.py`;
- `mask/*`, `intelligence/{earned_blocks,rasch,indexes/axis}.py`, `views/readout.py` and `views/render/*`;
- `served_dashboard.py`, `hierarchy_subtree.py`, `domain/hierarchy.py`, `domain/cycle_state.py` and
  `projections/live_dashboard.py`. These, together with `run_standing`, `dashboard_rows`, `narration`,
  `cycle_reads`, `closed_rounds` and `readout`, re-anchor after B8; w-shared lists the files batch 7 moved;
- the round-class lines everywhere else: 38 code files and 12 member files name the four classes
  (`git grep -lwE "RoundResult|RoundStatement|RoundOutcome|RoundEnding" -- promptpotter`), and 14 webapp files read
  a round shape;
- §0's round boundary.

w-shared names the owner of every shared file. `w-money` runs beside you. `w-passes`, then `w-status`, start
from your tip.

**Done when:**
- `round.py` holds the one round class, and `git grep -nE "^class (RoundResult|RoundStatement|RoundOutcome)\b"`
  is empty;
- `git grep -nE "def (open_origin_round|walk_round_zero|bench_line_origin|emit_origin_round|settle_owed_outputs|_adapt_beside_overlap)" -- promptpotter`
  is empty (6 at `dc59cdead`);
- the re-tests pass;
- decisions are unmoved, each key move is attributed to the name map, and the derived files are named;
- package lines are given against ≈ −250 net, with `type_cycles` and `ladder_edges`. The −250 is the 199
  measured deleted lines plus the 418 → ≈380 merge, less what the round must carry of the door. The read-shape
  folds (BU D3, not re-counted) come on top;
- the full gate is green.
