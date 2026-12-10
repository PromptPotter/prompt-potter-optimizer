# s3-read-modelsb: the read-model chain, continued, with the review's findings fixed before it lands

**BASE:** `7be5c17c1` (release/next: G6's gate work landed; it touched `scripts/`, `tests/CLAUDE.md` and docs, none of
your code). **Continue from `arc/s3-read-models`** (`8bec466f4`, six links). Read `briefs/s3-read-models.md`, which
binds except where this brief decides. Then read its report (`out/s3-read-models-report`), then rebase the six links
onto BASE (`docs/specs/code-debt-cleanup.md` may need a hand merge). `common.md` binds you; where it differs, this
brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Why a second pass

An independent review read the diff against its brief. No path serves a wrong value. The findings below sit inside
the mechanism you built, so each is fixed before the landing. Each is one link, in this order, each with its probe.

1. **One checkpoint per subject, for real.** `read_model.py:326-329` names the file by `rel|name|code`, and `code`
   hashes `read_model.py`, all of `domain/**` and the fold modules. A commit that touches any of them leaves a full
   dead set beside the new one: about 3 MB per 13k-line ledger at every restart that follows such a commit. That is
   the orphan pile-up the brief exists to end, now at commit cadence. A deleted campaign's or cycle's checkpoint also
   stays forever. Fix:
   - Name the file by the subject alone (path under the home plus the fold name). Keep the code hash in the
     payload; a mismatch refolds and overwrites in place.
   - A deleted subject's checkpoint goes with its subject. If that takes more than one edit outside
     `infrastructure/store/`, file it as a row instead.
   - Make the docstring's "its ONE checkpoint" true.
   - **Probe:** across two restarts with a code-hash change between them, `.cache/fold-checkpoints` holds one file
     per live ledger and line file.
2. **No global lock across file I/O or hashing.**
   - `LedgerIndex.of` (`:711-713`) builds under `_registry_lock`, which includes the pickle load and the first
     `_code_of` hash.
   - `Log.append` (`:403`) takes `_LINE_TAILS_LOCK` plus `_registry_lock` on every append.
   - `_file()` (`:363-374`) pickles every screened fold under the index lock every 500 lines on read paths, so
     `land()` waits behind it.
   - Fix: build outside the registry lock and insert under it (first insert wins). An append takes no registry-wide
     lock. Pickle a copy taken under the lock, written outside it.
   - **Probe:** a test where one subject's cold open, held mid-load, does not block another subject's append.
3. **The key is the code the process runs.** `_code_of` (`:798-803`) hashes the disk at first use. Scenario: a server
   loaded code A, the desk fast-forwards to B, and the server's first hash of a newly reached module set (a line fold
   first viewed, or a `readers()` roster grown by a lazy import) files A-folded state under B's key. After a restart,
   B resumes it. Before your arc, a checkpoint died at the next append; now it outlives appends. Fix: hash once per
   process before any fold is written (for example over the complete roster at `complete_registries`), never from
   later disk. **Probe:** a test that edits a hashed file on disk after the process fixed its hash writes under the
   process's key.
4. **A multi-record batch reads nothing back.** `Log.append` (`:403-410`) feeds all N lines, then
   `CycleEventLog.append` (`ledger.py:42-43`) calls `land()` per record. For records 1..N−1, `_take` fails and
   `self._mark.end > at.stop` (`:676-679`), so each `land()` opens and reads the file: N−1 opens per batch where
   there were 0. Callers: `walk.py:161` on a basis change and `node_context.py:745`. Fix: each record's offset comes
   from the contiguous batch. **Probe:** the `read_tail` count profile shows 0 opens for a batch append.
5. **`_bells` keeps no partial address.** `io.py:881-886` caches `realpath`. A waiter that first asks before its
   subject exists, or before a link or junction lands, keeps a partly resolved address for the process. The writer
   then rings another address, and no timer wakes the waiter. Fix: cache only a resolved address of an existing
   subject, or drop the cache (it bought little). **Probe:** a wait registered before its subject exists is woken by
   the first write.
6. **The step deletes and counts exactly what it lists.** `steps.py:1274-1283`: `rmtree_robust` removes non-pickle
   leftovers (a crashed write's `.x.tmp`) that `tree._present` still lists. A later step globbing `.cache/**` would
   refuse ("gone since the step listed it"), and the count covers pickles only. Fix: list, delete and count the same
   set.
7. **The refusal stands where it stood.** `fitness_fold.py::level_of` no longer runs `declared_two_valued`. A sheet
   declared two-valued that holds 0.5 used to refuse in `fold_cells` (objective) and in narration; now it serves a
   mean. Honest traces: restore the refusal. The mean without the band stays.
8. **Names:** `SNAPSHOT_MIN_LINES` (`:236`) names the retired snapshot. Rename it, with its doc and every reader.
9. **Rows:** file the first report's three rows (a cold cut folds from line 0; the archive re-reads its own appends;
   archive lock files are never retired) and its `_LineTail` ABSENT-mark symptom in `code-debt-cleanup.md` § 02, as
   rows with Root and Re-test. Close any row this pass fixes.

## Owns

Everything `s3-read-models.md` owns, plus `infrastructure/store/ledger.py::CycleEventLog.append` (link 4) and the one
delete path link 1 reaches (grep every holder before editing; outside `infrastructure/store/` it is a row, per link 1).

## Beside it

`s4-surface-loads` lands on release/next meanwhile: `application/health.py`, `webapp/lib/`, and rows in
`code-debt-cleanup.md` § 10/§ 12. Never edit those files. Rebase on the tip if it has moved when you push.

## Proof

As `s3-read-models.md` § Proof, plus each link's probe. Run `gate.py --changed` per link and the full gate at the tip.
`gate.py --against 7be5c17c1` must show offline-run and equals-main green, and the digests must be unmoved.
Re-measure the first report's table on the same copied home (base, first pass, this tip) and add the
`.cache/fold-checkpoints` file count after a code-hash change. surface-ledger: if `package_lines` is red, state the
number and the reason; the landing raises the baseline.

**Push:** `arc/s3-read-modelsb`.
**Report:** `out/s3-read-modelsb-report`, at most 400 words: links as +/−; each probe; the table; the checkpoint count;
gate; LEAN; Rows; Symptoms.
