# r24k: a read row names what it folds, once (interim)

BASE `eb88f9824` (`085dd0e08` + `c3f35f463`). Links 1 to 4 are built; `wip/r24k` holds them. The tip's full gate is running.

**Link 1 is proven** (h1d and r24i may stand on it): `hierarchy_listing.py::FoldedLogs` (`stamped`, `files`, `unmarked`;
`version`, `logs`) is what `store_version`, `account_version` and `machine_version` each return. The feed's frames by
subject are equal to base for: nothing, a ledger append, a command filed, a draft saved, a definition edited, a producer
holding, a producer killed. `machine_version` moved from `jobs/machine_status.py` to `hierarchy_listing.py`.
