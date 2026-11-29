# wr2-fold: a cycle is folded once; every surface is a view of `CycleState` (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3 item 2 (N7 step b). About 378 named lines stand, at most 630. wr-fold (`c2fa59f04`'s
last commit) already moved the readout, the live round and the run limits onto the one fold. Read its message
and `docs/specs/code-debt-cleanup.md` § 03 for the three rows it filed:
- "A facts Line still builds the rounds snapshot";
- "Two narrations beside the fold";
- "The standing budget folded twice".

These are yours.

**Old code.** Account for every item:
- `infrastructure/projections/live_dashboard.py::LiveDashboardProjection`: its fold half (≈323 lines against a
  ≈200 view), `fold_at` and `_start`;
- `domain/round_audit.py::RoundAudits` as a fold;
- `infrastructure/store/family_ray_queries.py::_RayTail`;
- `domain/cycle_state.py::_CycleFactsFold` and `::StandingBudgetFold`;
- `domain/hierarchy.py::SubtreeCampaign`, `::SubtreeCycle` and `::SubtreeCampaignFacts`;
- one of `infrastructure/store/read_model.py::_supersede_line` and `application/hierarchy_subtree.py::supersede_line`.

Two candidates the recon could not size. Size them, and fold them in if they are the same root:
- `domain/spend_rollup.py` into `domain/money_fold.py`;
- the re-parse in `event_stream.py::CycleLedgerTail`.

**Also close, or answer with a measurement** (they are the same root, per the end-state map's N7a):
- **A round's audit closes only at the next settle with content**;
- **`cycle_reads.py` copies the live round's candidates**: the round read serves unfiled arms from the fold;
- **The dashboard is rewritten ≈63 times a cycle**: count the `dashboard.json` writes per cycle first;
- **A line's walks are a flat list every reader re-scans**: its re-test already passes. Read
  `domain/pass_kinds.py:128` and `bench/held_out.py:198`, then close it or restate it;
- **A cold dashboard read races its facts' first write**;
- the symptom `read_model.py::LedgerIndex._open` drops a screened fold's `start` in silence. A screened fold
  should refuse a start instead.

**The collapse.** `domain/cycle_state.py::CycleState` is folded ONCE per ledger, and every surface is a view of
it: the dashboard, the audits, the ray tail, the subtree and the standing budget. No surface keeps its own
fold or its own snapshot.

**Data.** No wipe, as long as every written file stays byte-identical. This drops the fold-snapshot cache only;
name that cache's row. No re-key. Decisions, requests and every derived file are unmoved, and a fresh run's
`readout.log` and `dashboard.json` are byte-equal.

**Owns:**
- `infrastructure/projections/live_dashboard.py`, `domain/round_audit.py`, `infrastructure/store/family_ray_queries.py`;
- `domain/cycle_state.py`: wr2-shared's region;
- `domain/hierarchy.py`: the `Subtree*` region;
- `infrastructure/store/read_model.py`, `application/hierarchy_subtree.py`, `domain/spend_rollup.py`,
  `infrastructure/store/event_stream.py`, `cycle_reads.py`, `served_dashboard.py`.

**Done when:**
- every item is accounted for;
- the three rows are closed;
- derived files are byte-equal on every leg;
- package lines are measured;
- the full gate is green.
