# r21d report: STOPPED at link 1 (a `piece_edges` raise); work saved on `wip/r21d`

## Checklist
- BASE `b3c08fa447d9b653be85e6ce22bd193c0e6149d7` (`origin/release/next` at claim). `origin/main` last commit: Fri Dec 18 12:00:05 2026 +0100. TAKEN.
- WAITS-ON: all 10 guards printed as the brief requires (eva 1, evd 1, r16j 1, PassArm 1, cell_hop none, _arm_selection 1, `choice: OptimizationConfig` 3, OptimizerChoice none, both picks `commit`, the patch applies). TAKEN.
- BASE green: `gate.py --only offline-run` ok (180.7 s); journeys green. L `bab7c413be88e943` = the tail step's to-key; SERVED_CONTRACT `56190b21bbe010b6`. TAKEN.
- Census: 15 lines in 6 files, and the 53-file sweep matches the brief file for file. The only hits outside the file set are the brief's listed false hits. 0 cuts. TAKEN.
- Link 1 probes: `enter(ed)?_home` 15 → 0; `def billing_ledger` 1 → 0; `bound_account(` is 1 each in telemetry, harbor, openai_compat and dspy_module, and 0 in base and backend; the leaf-signature probe prints `[]`; `test_search_point.py` and `test_telemetry.py` run alone go red → green. TAKEN.
- Proof 1 (fresh process, no home entered): the landing planned (unknown [], rows []), `check_treatment` was reached at the shadow's home, and `model_row` answered `'host row of home A'` from one home and `''` from the other. TAKEN.
- Proof 1b (head-to-head through `CommandDispatcher`, no account bound): `cell_bound` = `SendBound(94536 in, 24576 out, usd=0.019284, unpriced=())`, and `hold_ceiling` was reached for `openrouter/openai/gpt-oss-20b:nitro` off the home it was passed. No scope read raised. TAKEN.
- `gate.py --changed`: 23 of 24 checks ok, journeys included. **`surface-ledger` FAIL**: `piece_edges` 386 → 389, `package_lines` 111338 → 111391, `test_lines` 18032 → 18046. **STOPPED: Link 1 stop-if, "a raise of … `piece_edges`: stop and print the edge."**
- `--against` at link 1, first run: 103/105 legs UNMOVED. `capo/interrupted(/new)` moved derived files only (cached 3→4, `bought` 17→16). The same tree's capo legs, rebuilt: **105/105 UNMOVED**. Verdict: a flake (it moves on one run only). It is filed below.
- `--digests` at base and link 1: line-equal. L and the served contract are unmoved.
- Links 2 and 3: not built, because they cherry-pick onto link 1.

## The three edges (Pipelines → Runs)
```
connectors/dspy_module.py -> infrastructure/run_scope.py
connectors/harbor.py -> infrastructure/run_scope.py
infrastructure/llm/openai_compat.py -> infrastructure/run_scope.py
```
They are D2's scope reads exactly as written, and the brief's own probe (`bound_account(` = 1 in each file) requires them. The brief contradicts itself here, so I stopped rather than redesign anything.
- `harbor.py` and `dspy_module.py` already import `wallet.py`. Its `account_stores(what)` is `held(bound_account(what), Stores)`, the same read, so that route would add 0 edges. It would also move that probe to 0.
- `openai_compat.py::request_bound` has no import that reaches the account. Avoiding its edge means reading the home in `reuse_cache.py::LLMReuseCache.answer` and passing it in, and the brief marks `reuse_cache.py` "read, never edited". Otherwise the lead accepts +1 `piece_edges` with that reason.

## Commit (on `wip/r21d`, not on `arc/r21d`)
`0e0fbcf2d` wip: link 1. It changes 35 files under `promptpotter/` (+254 / −201) and 14 test files (+66 / −52). `scripts/smoke_wheel.py` takes −4 lines only. `test_facts` 246 → 246, `test_lines` 18032 → 18046. The test changes are the setup rewires the brief lists, plus the re-indented loop in `test_telemetry.py`. The holdout patch was applied in the tree, never staged. `arc/r21d` = BASE (the green prefix is empty).

## Decided in-run
- `telemetry.py::_at_our_rate` returns `None` before reading the account when the model or provider is `None`, which matches what the old code returned. That keeps to "reads the account only once it has a pair".
- `periodic.py::_PRICES` keeps a typed lambda for rates. `refresh_release` is bound beside it, outside `_PRICES`.

## Rows to file
- **`capo/interrupted` flakes under `equals-main`**: on one tree (`0e0fbcf2d` + the holdout patch), the first build's derived files moved against base (`dashboard.json` `samples.cached` 3→4, `launches_unreplayed` 3→4, `round_0001.json` `election.vs_reference.C1.1.b.bought` 17→16, `readout.log`). A rebuild of the same key was UNMOVED. The leg's interrupt timing decides a replay hit against a buy. This is the same signature as r21c's unexplained red at `0fccc6a92`.
- **D2's scope reads raise `piece_edges` by 3** (above). Re-brief link 1 with one of: reading through `wallet.account_stores` in harbor and dspy, plus a decision on `request_bound`; or an accepted, named raise.

## Symptoms
- `wallet.py::account_stores` and `run_scope.py::bound_account` are two doors into one scope read (R21, owner: the re-brief of r21d).
