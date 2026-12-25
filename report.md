# dg1 report

Base `71734a1e9ede`, tip `fb27d135`, three commits on `arc/dg1`. `origin/main` was last committed 2026-12-18.

**1 · `d51a2b3b` a saved working copy keeps its log's place, not its last line.** `FileMark` holds the last line's length and SHA-256 instead of the line, so `holds_mark` stays the one identity rule.
- This differs from the brief, which rebuilt the mark at `_Frames.resumed`. I built that first: it was 22 lines more and passed the `package_lines` ceiling. This shape needs no conversion and no second check.
- One offline potter run (synthetic): checkpoints 1,159,977 bytes before, 405,113 after. Repeat runs at the tip gave 386 to 420 KB.
- All 23 folds resume at the last line once filed at rest. Base and tip answer alike: a grown log resumes; one cut before or inside its last line, rewritten at the same length, replaced, or gone is refused by all 23.
- The store's tests hold no case of a cut or replaced log, so the scratch script showed these. No test was added.
- *A log removed by hand:* nothing cleans its checkpoint. Only the app's own delete, move and unlink do.
- *After an update:* the landing does not drop old checkpoints. Their row is `Opaque`, proven by presence, so each stays unreadable on disk until its fold is filed again. Neither is a one-line mend.

**2 · `7e04e9c7` an answer's length limit is no longer read as a search target.** `max_tokens` left `_LIMIT_KEY_SUFFIXES`; `has_limit_node` and an unread tuple field went with it.
- 248 of 248 plain answers carried `retrieval_shortfall` before (0.00012, 1 of 8192); 0 of 248 after. `mean_retrieval_shortfall` is absent from readouts and round files, not 0.00.
- `num_results` and `max_sites` nodes keep their target (checked at base and tip). The binding's description names the limits it reads. No test stated the false number.
- `node_recall` does not stand on this word and is unchanged: see Rows to file.

**3 · `fb27d135` the storage page counts the saved working copies.** One line, `working_copy_bytes`, in the total: "Saved working copies — a cache: can be deleted, and is rebuilt from your runs' logs".
- It covers the account's own logs and its inner runs'. Seen rendered on an offline home. Two changelog lines cover the three commits.
- Not counted: the install's dataset fetch cache and the box log's checkpoint, which belong to no account.

**Lines:** package +41/−34, webapp +17/−4 (6 of the 17 generated), specs +7/−1, changelog +2, tests 0. The growth is commit 1's constructor (+4) and commit 3's field (+6); commit 2 is −3.

**Proof:** `gate.py --changed` green at commits 1 and 2; commit 3 went straight to the full gate. Full gate `--py --web --against 71734a1e9ede`: 31 of 32 green, `equals-main` red by the intended move. Mypy as linux: clean.
- Every trace compared is UNMOVED (111 legs), so no decision or request moved. `--digests` equal, behaviour keys unmoved.
- 116 of the 118 legs move derived files, `readout.log` and `rounds/*.json` alone. Every difference the check prints is `mean_retrieval_shortfall` leaving; it prints the first per file, and no round file gained an entry.

## Rows to file
- **A lone model's one answer is graded as a ranking.** `fitness_fold.py::cell_record` binds `node_rankings` for any node in the ranker role, so `node_recall` of a single model is an exact-text match of its answer (0.0 or 1.0 a cell, seen on the offline run) under a retrieval name. `matchers.py::backend_rank` already refuses this width-1 list. Closes when both ask one rule.
- **A fold checkpoint outlives its log or its code.** The landing keeps every `*.pickle` under `.cache/fold-checkpoints` unread, though a trailer states the code that wrote it. Closes when the landing drops one of other code, or whose log is gone.
