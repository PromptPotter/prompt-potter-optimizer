# sc33 — commits 36 to 40 of `regroup/2026-12-25-check6`, each as it will stand

Checker: `check_range.py` from `regroup/2026-12-25-check-tool`, unmodified (it reads `check6`). Laid series: `arc/sc33` @ `55822d3d2`.
Main: `git log -1 --format=%cd origin/main` = Fri Dec 18 12:00:05 2026 +0100.

## Faults

None. `faults.json` is `{}`.

| commit | what | cause | change of the plan |
|---|---|---|---|
| — | none | — | none |

## Passing states

| n | series | laid | checker | time |
|---|---|---|---|---|
| 36 | 73c688682 feat(launch): a task text given at launch frames that campaign only | 967b881d4 | ok | 113 s |
| 37 | 026824876 refactor(store): a dataset is read by its roots, not through the whole store | f8096fe61 | ok | 89 s |
| 38 | 695e78e8e feat(spend): a call reserves its own size, and waits for the calls already out | 2ca65d43d | ok | 97 s |
| 39 | 3da3dcb74 feat(preview): a self-optimization start says what its inner runs come to, beside its cap | 74bcf90fe | ok | 95 s |
| 40 | 85bd3d631 feat(runs): a winner is asked the original's samples again only on request | 55822d3d2 | ok, offline legs + journeys green | 584 s |

Each: ruff, import of the app, generated files, mypy (win32), page types, commit hook, subject check.

## New since check5 (range-diff), read

- 36: `root_lay(...)` in place of `lays[root.label]` is context an earlier commit moved; ledger rows R18 "0 rows" and R23 "1 row" are context too. True at 36.
- 38: R37's ledger row gains `mo1`; belongs to the spend subject.
- 39: only context moved (the import block of `launching.py`).
- 40 (was 43): the message's new second line (a winner whose rounds held every origin row is still read at no cost) is what `measure_overlap` does (`short(...)` filter, `OverlapReading.unasked`). `OverlapReading.unasked`, `ReadingState.NOT_TURNED_ON` and its wording, `halt_at_fitness` wording, the `results_health` "origin_incomplete" text, `WinnerStanding`'s use of `ROUND_ADVANCE_INFO` (already at base), `masthead_best` (a trim of its old text) and the CHANGELOG / `stable-api.md` / `verdict-resolution.md` lines all hold at 40 and are not replaced later in the series. Check5's removals of `origin_panel_cells: 0` from `promptpotter-self` yamls are gone because no commit lays those lines any more (`git log -G'origin_panel_cells' -- research/` shows only 40, which adds `pin: 8` and `smoke: 2`): clean.

## Messages to mend

None.

## Tests at commit 40

- `gate.py --only pytest`: green (42.4 s).
- `gate.py --only vitest`: green (2.3 s).
- `--only offline-run`, `--only journeys`: run by the checker at 40, green; not run again.

No paid call, no PR, nothing changed by hand.
