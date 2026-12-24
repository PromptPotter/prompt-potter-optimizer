# rd1: every example runs as printed, and the changelog tells a v0.9.2 user what changed

Base `f8de4a29a`, tip `36e44598e` (`arc/rd1`), 10 commits. Gate `--py --web --against f8de4a29a`: 32 checks, 1 red: `surface-ledger`, `package_lines` 111215 against 111021. The base is over it too (111188). `equals-main`: every leg UNMOVED, derived UNMOVED. `test_lines` 16926 and `test_facts` 230, unchanged; no test added.

**Findings**
1. DSPy optimizer: fixed, `7c0adbd`. Base: `ImportError … partially initialized module 'numpy._typing'` after `import dspy`, else `pipeline.connector missing`. Tip: the README and guide examples run 5 of 5 rounds on the fake network and return a program. Four refused settings: base left `task.md` + `dataset.yaml` and `land-data --dry-run` exit 3 "survivor does not load"; tip leaves nothing, exit 0. Guide models now name their provider; a metric past 1 states its scale.
2. `fields_match`: fixed, `7b5999c`; also in `docs/specs/induced-judge.md`. Old formula refused `ScoringFormulaError`, the new one compiles.
3. Config examples: fixed, `91e3eed`. n8n: base `campaign.scoring: Extra inputs are not permitted`, tip compiles. Evaluator example and `AnswerContract.equates` too.
4. Breaking changes: fixed, `969f20f`, one heading; five existing lines moved under it. Checked by comparing both versions' OpenAPI files, every verb's flags, and each name a backend may report. Beyond the brief: 24 names are newly reserved, not 14; check-in draft fields moved under `held`; `POST /head-to-head/price` is `POST /start-preview`.
5. CAPO/GEPA knobs: fixed, `66dbe4e`. `36e44598` adds the DSPy fix, since v0.9.2 fails the same way.

**Sweep, by page: ran or parsed (not run)**
README 7 (2 pip, 1 clone) · 02-install 1 (3 pip/clone) · 03 3 · 04 5 · 05 2 (curl, pip) · access-model 1 (uvicorn proxy flags) · backend-integration 1 (3 docker) · datasets 2 · gate-readings 6 (`npm test`, the pytest timing lines) · mask-projection 5 · observability 3 (pip, clone, docker, mlflow server) · persistence-and-state 12, parsed only · dspy-optimizer 1 · node-standard 1 · offline-run 28, mostly parsed · refactor-arcs 3 · stable-api 5 (toml). `mint-campaign` was accepted by the API up to "backend not configured"; the poll route was asked for an unknown id only. `send-traces` ran to "extra not installed".
Found by it and fixed:
- `held-out` refused at the end of the README's own walk, as no rows are held out by default: `ae911ca` (README, 04). Tip: with `--set config.dataset_split.bench=20`, exit 0.
- `node-standard.md` pipeline JSON: `BackendAnswerError … at least one` field, now parses: `768328b`.
- `stable-api.md` export fetch: 422 `query.tier: Field required`, now 200: `f2c86e5`.
- `datasets.md` `evidence --metric latency`: refused with no subject, now names campaigns: `34c0c5f`.
No line of 02-install or 03-first-campaign changed.

**Defs touched outside my files:** `datasets/authored.py`: new `documents_definition`, called by `draft_definition`; `scoring/sample_measurement.py::node_figures` answers `None` where a program bounds no calls, so it is admitted call by call. In `embedded_run.py`: `_filed`, called by `run_campaign`.
**Size:** package code +41/-14, 27 lines of growth, all finding 1; nothing found to delete for it.
**Digests:** `behaviour_keys.json` moved for capo, capo-pobb, gepa and potter, and with them their `treatment:` digests. Not this chain's: the base's own offline run writes the same four keys.
**Generated files** remade: specs, types, served values, landing key; the specs and types were stale at base.

**Rows to file**
- `docs/specs/roadmap.md:586` still names `fields_match`; not mine to edit.
- A plugin on a dropped entry-point group (`promptpotter.matchers`, `promptpotter.judges`) is skipped in silence. `shared/plugin_registry.py:22`. Closes when an unread `promptpotter.*` group is named at start.
- A compile whose own `scoring` has no bound is refused at the mint, after the dataset is filed; the file loads, so no landing refuses it. `application/embedded_run.py::run_campaign`.
- The README's DSPy example on `gpt-4o-mini` needs the live price list: the bundled one lacks its output limit, so with no network it stops `no_rate`.
- For the owner: `dataset_split.bench` ships 0, so a first campaign can never give the held-out number the README says to quote. No default moved here.
