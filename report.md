# ln20: the race's limit is 5% again, joined on the checkpoint — DONE

`arc/ln20` = `wip/ln20` = a62968821, on `df632a6bb`. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

1. **46af3e159** the third lever arm shares every request at any epsilon: `60213ac96` cherry-picked unchanged.
2. **f1e636d12** potter's race threshold back to 0.05: `a40707576` + `b470b2912` as one commit, `behaviour_keys.json` remade on the joined tree.
3. **a62968821** `offline_run.py::behaviour_keys` names each moved key, old and new, on its `wrote` line; no verdict changes. `d234-held` (README, `dataset.yaml`) says 150 rows a pass, 400 for a seat's held-out pass. Seen on link 2's remake: `wrote …/behaviour_keys.json (potter 3934b78a6790bc0e -> 7608f093c37acba3)`.

**Size:** promptpotter/tests/webapp +32/-31, no test touched. Holdout hunks: `LEVER_ARMS` (link 1) and `behaviour_keys` (link 3), both opened by the brief.

**Gate** (`--py --web --against df632a6bb`), one full run at the tip: 32 checks, 30 green, 2 red.
- `equals-main`: the intended moves. Potter's legs, nested and L4 included, plus `controlled/arm-capo`, `arm-gepa`, `lone` and `controlled-bare/arm-capo`, `arm-gepa`, the ones ep1 lists. Straight capo, capo-pobb, gepa and levi unmoved.
- `pytest`: one flaky fact, not from this chain (Symptoms). A re-run of `--only pytest` at the same tip was green.
- `offline-run` and `journeys` green.

**Digests:** `treatment:potter` alone, ce7d01a33ef89198 -> 852d64061d3a5ea7. Behaviour key: potter alone, as above; estimator unmoved.
**Facts added, wipes, paid calls, rows closed:** none.

**Symptoms:** `tests/edges/test_account_spend.py:66` "the ceiling never bound", run alone 25 times on each tree: red 4 at the base, 3 at the tip. Suspected root, by reading: `_burst` cancels every fifth send after a 5 ms sleep on the jumping clock, so which sends are out by then varies by run. Left alone: `tests/` is gt2's.
