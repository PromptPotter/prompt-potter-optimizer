# wv-audit: the round audit and the run limits are views of CycleState (cloud · Opus)

**Binding.** `briefs/wv-shared.md` binds you (BASE `3c3fde9bb`).

**Root.** A round's audit and a run's limits are folds kept beside `domain/cycle_state.py::CycleState`, so each one
folds the ledger again and settles on its own clock.

**Kill list** (spans at BASE): `domain/round_audit.py::RoundAudits` 74 (it becomes a view of the fold; `_settle`
goes), one of `cycle_state.py::_RunLimitsFold` 20 or `StandingBudgetFold` 12 (one fold takes
`StandingBudgetRecord`), `fold_at` 6 and `run_limits_at` 6 (the reads go through the fold). The dashboard's 15
`_handle_*` stay: they hold live state the fold lacks (the flight, samples in the air, the active node).

**Closes:** **A round's audit closes only at the next settle with content**, **The standing budget is folded
twice**, **A facts Line still builds the rounds snapshot** (a facts read goes through `LedgerIndex.live`, never
`.value()`), **A cold dashboard read races its facts' first write**. Also file or fix the symptom
`read_model.py::LedgerIndex._open` dropping a screened fold's `start` in silence (a screened fold refuses a start).

**Owns:** `domain/{round_audit,cycle_state}.py`, `infrastructure/store/{read_model,campaign_store}.py`,
`infrastructure/projections/live_dashboard.py`, `served_dashboard.py`, `cycle_reads.py`.

**Done when** the kill list greps 0, the four rows are gone, every leg's decisions and requests are unmoved, and
derived files are unmoved except `finished_at` on the audit row's cycles (name them). Full gate green.
