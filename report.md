# st1: R06's first row is closed (`type_cycles` 6 -> 0)

Base `81e7d346c`; tip `1ae2221` (`arc/st1`); `origin/main` Fri Dec 18 12:00:05 2026 +0100.

| link | what | `promptpotter/` | test code |
|---|---|---|---|
| `6eb2da9` | `workspace_lines` to its one caller, `account.py`; cycles 6 -> 4 | +52/-52 | 0 |
| `4e46dbd` | `dataset_access` takes `root.py::DatasetRoots`; 4 -> 3 | +80/-83 | +15/-17 |
| `b31d893` | potter's registry beside `PotterView` in `facade.py`; 3 -> 1 | +96/-114 | 0 |
| `1ae2221` | `origin_readiness()` whole to `draft_build.py`; 1 -> 0 | +35/-39 | 0 |

- **LEAN:** package +263/-288, `package_lines` 110908 -> 110883; `piece_edges` 364 and `ladder_edges` 8 unmoved. No module, protocol or function-local import added.
- **Tests:** `test_lines` 16912 -> 16910, `test_facts` 231 -> 231. No fact added.
- **Re-test:** `BASELINE`'s `type_cycles` 6 before, 0 after, no module added to cut it. `Stores` probe 544/80 -> 534/78 (the ledger said 542/79).
- **Gate:** `--py --web --against 81e7d346c`: 32 checks green, 875 s. Run on the tip's tree; links 3 and 4 were reworded after, tree identical.
- **Equals-main:** all 115 leg lines UNMOVED.
- **Per link:** link 2's tree green on `--changed`. Link 1's own full `--changed` was red on `package_lines` alone; its fix was re-proven by mypy, surface-ledger and doc-claims only. Link 3's was red on the stale key file alone; the regenerated file is in the commit, not re-gated there. The tip covers both.
- **Digests:** `treatment:potter` `f1cc8406013a5e22` -> `5c41994145f58e82`, by its behaviour key (`21db0fe0c7bf43d6` -> `b9275cb0274e0fc8`, link 3): un-run code is keyed one list a file and changed file. The other five unmoved. It voids potter's banked origins.
- **Wipes:** none. **Paid calls:** none.

**Holdout re-point:** `scripts/offline_run.py`, three `resolve_dataset` calls (link 2).

**Decided in-run:** `DatasetRoots` is a value of three roots, not a protocol. `definition_version` had no caller and went. `Resolution` is untouched, so link 4 is a pure move.

**For the landing:** merged pairwise against ac1, cm1, er1, mc1, rs1 and wm1, only `behaviour_keys.json` conflicts (cm1, er1, rs1): regenerate it by the offline run. No old call survives in those merged trees (grep, not a gate). gt1 had no arc branch yet.

**Files near other chains:** `application/account.py` (ac1's area), `initialization/mint.py` (also cm1), `llm/spend_book.py` and `tests/edges/factories.py` (also mc1), `scripts/` and `tests/` (gt1).

## Rows closed
- R06, "The layering is fictional at runtime"

## Rows to file
None.

## Symptoms
None.
