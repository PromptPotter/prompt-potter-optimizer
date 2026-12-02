# x12-chart2b: the pinned dashboard read folds nothing it does not send, and the tree's overlap goes

BASE `origin/arc/x12-chart2` (1b2c58a9b, chart link 2, not landed yet), rebased onto `origin/release/next`
(436112d9f; it holds no file of yours past a3e2a239b but `tests/test_scoring.py`, `results_health.py`, `paired.py`).
SPEC is this brief; `common.md` binds the rest. Read `origin/out/x12-chart2-report:report.md` first. Your commits go
on top of 1b2c58a9b; the integrator lands the pair together. Runs beside x12-reply, x12-stop2 (cloud) and two local
chains: touch only your Owns.

## 1. The pinned read folds the campaign on every poll (re-trace it)
`served_dashboard.py::served_dashboard` builds `_Subset.of` (`mask/load.py::load_mask_record`: every cycle's standing
rounds, each closed round re-resolved against its scorer) on every read that pins `samples=`, and the webapp's poll
pins the viewed cycle's set on every poll (`webapp/lib/state/poll.tsx`). The closed line it feeds is elided whenever the
asker holds the series (`series_held`), yet `series_version` is hashed off the closed line's dumps, overlap included,
so the fold runs to compute a version the answer then elides. Root: the closed series' version is a function of the
closed state and the pinned set (hash the set's ids, never the fold's output), and the subset is folded only when the
closed line is sent. No cache, no TTL, no flag. Measure one poll on the offline world, pinned and series held, before
and after (wall time and `load_mask_record` calls); report both.
Fact (`tests/test_world_edges.py` § 4, beside chart2's): a pinned read whose asker holds the series reads no mask
(count the calls through the production function, not a spy on a process global); a read that sends the closed
line serves the subset's overlap as today; pinning another set moves `series_version`.

## 2. The tree's `facts.overlap` is a field no one reads
After chart2, nothing serves the bar's overlap off the tree: `domain/hierarchy.py` (`overlap`),
`application/hierarchy_subtree.py` (its stamp) and `mask/tree_lens.py::_Overlay` (its subset re-stamp) still write it.
Delete the field, its stamp and the overlay's re-stamp (keep `subset_rate`, the line's one rule). Regenerate the
contracts. Re-test: `git grep -c "overlap=" -- promptpotter/application/hierarchy_subtree.py` == 0 and no webapp read
of `facts.overlap` (`git grep -n "facts.overlap" -- webapp` empty). If a reader turns up, stop and report it.

## Owns
chart2's: `domain/{dashboard_rows,dashboard_fold}.py`, `application/{served_dashboard,read_params}.py`,
`application/mask/tree_lens.py`, `webapp/lib/{api,derivations,state,types}/**`, `webapp/components/{candidates,
searchpoint}/**`, `tests/test_world_edges.py` § 4; and `domain/hierarchy.py`, `application/hierarchy_subtree.py`,
the generated contracts (by script).
Not yours: `domain/{arm_reading,round,results_health,round_health}.py` (the next chain redefines `ArmSamples`),
`application/{run_stop,runner/**,jobs/**,scoring/**}`, `infrastructure/**`, `tests/{test_spend,test_scoring,
test_security,test_archive,test_identity,test_gate}.py`, `tests/test_world_edges.py` § 3 (x12-stop2), `scripts/*`,
`CHANGELOG.md`, `behaviour_keys.json` by hand, `complexity_ledger.py` BASELINE (report numbers: chart2 measured 113821
on a3e2a239b). Public repo: no box campaign or job id anywhere.
