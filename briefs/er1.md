# er1: a campaign's evaluator is one map

You are chain **er1**. Root **R32** (its rows and probes stand in the ledger). Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`) and your rows in `docs/specs/code-debt-cleanup.md`. This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`origin/arc/ln17`): `git fetch origin arc/ln17 && git checkout -B arc/er1 81e7d346c`.

## Links, one commit each, `wip/er1` after each
1. Read all its rows and probes first. State in one paragraph the ONE cut that dissolves the most of them, its whole file set and the rows it closes; build that. Rows left over are not started.
2. If it is not already in that cut: **`fit_rasch` treats graded scores as coin flips**. The outer L4 cells are graded (a held-out lift), so a θ and its interval read from them are wrong. A graded score is read as graded, or no θ is said for it.
- The evaluator's end state is David's: any formula is one object, and nothing beside it knows how a score is made. A digest move is accepted where a grade or a reading really changes; name each.
- Four chains run beside each other on this base: `rs1` (one `Resolution`: `wiring.py`, `held_out.py`, `launching.py`, `origin.py`), `cm1` (campaigns of roots: `head_to_head.py`, `domain/bench.py`), `er1` (the evaluator: `application/scoring/`), `wm1` (wire
  models and webapp). A file of another chain is touched only where a row cannot close without it; name it in the report.
- **Proof:** each row's own re-test, before and after. Full gate `--py --web --against 81e7d346c`, every moved leg and key attributed. LEAN: the package shrinks or the report says what grew it. Tests only by the repo's own rule. No paid call, no migration code, no
  xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/er1`, `arc/er1`, `out/er1-report`, under 60 lines; closed rows leave the ledger, CHANGELOG in the user's words where a user can see it.
