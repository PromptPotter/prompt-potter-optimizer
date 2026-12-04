# x25-land report

Base `93006d946`; tip `29905fe3a` on `arc/x25-land` (and `wip/x25-land`). `promptpotter/` +1204/−1005 overall.

**Commits (promptpotter +/−, all +/−)**
- `31440610f` limits +175/−175 (all +293/−222)
- `11acafccd` boxlog +467/−298 (all +1554/−779)
- `bbef9363d` store +211/−202 (all +315/−219)
- `3add2017e` envacct +62/−77 (all +98/−100)
- `df06f2cd1` review +166/−141 (all +186/−148)
- `29905fe3a` rows +133/−122, plus the Windows caps, CHANGELOG and baseline (all +212/−159)

**Conflicts**
- `holders.py`: limits' `holder_of(jobs, cycle, claimer)` is kept, and it reads the job through boxlog's `read_box`. `CYCLE_HOLDS` and `declared` are gone. `run_state` reads the claimer's refusal off the box.
- `data_root.py`: limits' 3 retired rows and boxlog's `jobs/**` row are both kept; the `box.jsonl` SURVIVOR row stays.
- `read_model.py`: `BoxLog.box` is now `line_view(BoxFold)` on store's rule. New test: a non-JSON line blocks BoxFold at its offset.
- `landing.py`, `persistence-and-state.md`, CHANGELOG, `complexity_ledger.py`: resolved by hand; nothing in `phases.py` collided.

**Moves**
- Landing key `bed2839e795911e9` → `c88d15d3f80c0a58` → **`547f028473e4248b`**.
- Contract `aae2b0f237c9deb4` → **`887cb7bb7786f785`**.
- Behaviour keys: all 5 optimizers moved, exactly to x25-review's keys (reported).

**Wipe:** retired rows `charges.jsonl`, the campaign and draft `.runtime/ledger.jsonl`, and `jobs/**`; this home held 0 campaigns.

**Baseline:** `package_lines` 99958 → 100157 (boxlog's fold, store's Doc, review's ClosingRound, rows). Every other dimension is unmoved.

**Gate (full, tip):** 30 of 31 green. `playwright` was red on `e2e/cold/launch.spec.ts:34`, the named flake: red on 1 of 5 reruns alone, green on 4.

**Not done**
- Limits link 2 (filed as a row).
- The boxlog commit `11acafccd` landed with a doc-claims miss, a wrong citation. It is fixed in `bbef9363d`, because there is no force-push.

## Rows filed
- Limits as holds: re-cut to link 2.
- A mint's reserve is off the book between its ask and LAND.
- A live job holds its cycle until it is released.
- The command id rides only a queued launch's box line.
- The box log grows without bound.
- `UserStore` keeps its document by hand.
- `ReviewReading.check_ids` is read by no one.
- `tenant_stores` survives in the jobs files.
- ENVDOOR's re-cut, noted on the `home_from_env` row.
- Recon symptom 4, added to "A failed claim stamp is swallowed into a note". Symptoms 1, 2, 3 and 5 closed (boxlog), 6 closed (limits).
