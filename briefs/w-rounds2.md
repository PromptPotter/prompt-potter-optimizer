# w-rounds2: W chain (a), links 2 and 3: a round closes at its election; round 0 is a round (cloud · Opus)

**Binding and spec.** `briefs/common.md`, `briefs/bb-shared.md`, `briefs/w-shared.md` and `briefs/w-rounds.md`
bind you: you are w-rounds' successor, and its brief is your spec (§ The root, The move, Decided along the root,
Carry these, What you reshape, Identity, Owns, Done when). Your BASE is **`a3fe5f887`** (`arc/w-rounds-2`), w-rounds'
link 1. `common.md`'s ancestor check is against it, not `origin/release/next`; report it.

**What link 1 left.** One `Round` (`domain/round.py`, `RoundRows` composed; `RoundClosedRecord(Round,
CycleRecord)`, rows filed as addresses). Its name map: `RoundResult`/`RoundOutcome` → `Round`, `RoundStatement` →
`RoundClosedRecord`, `rr.cells`/`rr.panel_rows` → `rr.held_rows.cells`/`.panel`, `ended_on(rows=)`,
`domain.results` → `domain.round`. It re-keyed every built-in by those names alone; no decision or request
moved. Read `git show origin/out/w-rounds-report:report.md` first.

**Your two links are the collapse; build them before anything else.**
1. **A round closes at its election; ADAPT opens the next round.** w-rounds' design: ADAPT and the controller's
   `act` run as round N+1's opening and write N+1's pending state; round N's close carries the controller's
   banked rule, so a re-entry re-acts; `seat_walk` restores outputs and slices once N+1's walk is banked.
   Re-point potter's `recall(Critique, prior)` (`members.py`, `facade.py`, by symbol). Then
   `node_context.restate`, `_bank`, `Cycle.emit`'s restatement, `settle_owed_outputs`, `_adapt_beside_overlap`
   and `ElectionRecord` go. Risk named: step records' `round` stamps move N → N+1; potter's requests must stay
   unmoved, and a moved request or decision stops the chain with its leg.
2. **Round 0 walks the round walk:** `loop.py::open_origin_round`, `walk_round_zero`, `bench_line_origin` and
   `round.py::emit_origin_round` go; the origin is the population the plan yields for an empty population
   (`optimizer_manifest.py`), and the origin gate, noise floor, bench set-aside and hole repair ride the round (V3).

**Decided (from w-rounds' run):** `panel_precision` stays stamped on the close (it reads graded rows' pipeline
data that no fold holds). `run_standing` is derived by `CycleState` from two stamps the close files
(`search_usd`, `worked_s`), the rest folded.

**Then** the batch-7 rows w-shared assigns to w-rounds, each on its own re-test, and the read-shape folds.
A link you do not reach is reported with its design, as w-rounds did; never a carried row in its place.

**Report** as w-rounds' brief asks, plus the key moves against `a3fe5f887` (re-key 2 continues; name each
mechanism) and your tip sha: `w-passes` builds on it.
