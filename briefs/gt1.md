# gt1: the gate costs what it guards

You are chain **gt1**. Root **R30**, its rows that stand; then the two holdout rows of **R16** ("No leg proves a wait's close", "No leg ends a graded walk with rows back behind it"). Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`) and your rows in `docs/specs/code-debt-cleanup.md`. This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`release/next`): `git fetch origin release/next && git checkout -B arc/gt1 81e7d346c`.

## Links, one commit each, `wip/gt1` after each
1. First the row on `offline-run` saying `ok` for entries it did not build: a check never says `ok` for what it did not run.
2. **A journey fixture re-reads its leg's logs per fact**: parsed once per check.
3. **The judge holds no clamped cap**; then R16's two rows. These are holdout edits, allowed for these rows alone, each its own commit.
4. The Windows row and the worker-memory row only if one root closes both without a slower check; else leave them.
- The gate is every chain's cost: report its wall before and after, by check. No check, leg or fact is dropped to make it faster.
- Eight chains run beside each other on this base: `rs1` (`wiring.py`, `held_out.py`, `launching.py`, `origin.py`), `cm1` (`head_to_head.py`, `domain/bench.py`), `er1` (`application/scoring/`), `wm1` (wire models, webapp), `ac1` (accounts: `user_store.py`,
  `wallet_store.py`, `identity/`, `jobs/quota.py`), `mc1` (call and bill records, `bench/line.py`), `gt1` (`scripts/`, `tests/`), `st1` (type cycles). A file of another chain is touched only where a row cannot close without it; name it in the report.
- **Proof:** each row's own re-test, before and after. Full gate `--py --web --against 81e7d346c`, every moved leg and key attributed. LEAN: the package shrinks or the report says what grew it. Tests only by the repo's own rule. No paid call, no migration code, no
  xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/gt1`, `arc/gt1`, `out/gt1-report`, under 60 lines; closed rows leave the ledger, CHANGELOG in the user's words where a user can see it.
