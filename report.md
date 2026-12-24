# cp1: a kept answer costs what changed, and a cycle is read by its own evaluator

Base `572ef9c717129340cb26f03fa764fe4a75afdc47`; tip `arc/cp1`, four commits, one a row. All four rows closed.

1. **The money book's checkpoint is its whole state**: closed in `perf(store): a filing of the money book costs what came since` (+56/-15).
   A filing at 4,000 / 40,000 bills: red `MoneyFold` 13.7 / 220.0 ms, `_Bills` 0.8 / 9.7 ms; green 1.3 / 1.5 ms and 0.3 / 0.3 ms. Sums over random histories with grants: `4af64647987acc7c` on both.
   **Departs from the brief:** the timed host bills are kept, not deleted. A v0.9.2 landing appends its `granted` line after bills the book already holds, with an earlier `since`, so zero-or-keep would misstate that account's coupon. They are sealed in parts like the rest. `_refunded` stays a plain list.
2. **A `derived` caller signs by hand**: closed by the brief's stop rule in `docs(debt): a kept answer's signature stays its caller's`; no code moved, `sig` stays.
   State in the key, one watched live campaign: 594 answers and 63.9 MB kept at poll 300, an idle campaign's first evicted at poll 286 (about 10 min at the feed's floor). With `sig`: 3 answers, 6.5 MB, none evicted in 343 polls.
3. **A comparison reads a fork through its root's evaluator**: closed in `fix(evidence): a reading is graded by its own cycle's evaluator` (+53/-32).
   A root under `evaluator_20f6d4d0`, its fork under `evaluator_36e90bd0`, beside a second campaign. Red: the fork and its bench read under the root's, both compared. Green: the fork reads under its own; both together refuse as `log_criteria_differ`.
   Such a campaign alone still reads: only a read of several is refused.
4. **A comparison serves a field no screen reads**: closed in `refactor(evidence): a comparison's row serves no purpose of its own` (+2/-4).

- **Net lines:** `promptpotter/` +111/-51 = **+60**, above the brief's "level or less": commit 1's two lists stay and commit 2 deletes nothing. No unused name was found in the owned files. `package_lines` ceiling 112723 to 112785, declared in commits 1 and 3. `test_lines` 16911 and `test_facts` 231 unchanged; no fact added; the holdout untouched.
- **Gate:** tip `--py --web --against <base>`: 32 checks green, `equals-main` UNMOVED on every leg. `--changed` on each earlier commit: 31 checks green on each of the three.
- **Digests:** none of the six moved (estimator and the five treatments). The served contract moved, `c1a4291f985d99ea` to `3a324e98c580d110`: one field gone. The landing key did not.
- One CHANGELOG line, for row 3. No run data is dropped; the checkpoint is a cache and folds again.
- `wip/cp1` holds the same tree in more commits; land `arc/cp1`.

**Rows to file:** none. For the lander: `decisions.md` § 0009 says "Every reading carries its purpose". With `HeadToHeadRow.purpose` gone, a comparison's row carries it only as its guard's label, so the sentence may want that word.
