# s3-read-models: derived state resumes from a kept mark, never refolds from line 0

**BASE:** `5cecb61d3` (release/next). `common.md` binds you; where it differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. Honest traces (architecture §0): a kept value is exactly the value
a fresh fold would serve, and unknown stays unknown. The ledger stays the append-only trace; `readout.log` and
`rounds/` stay plain files. No new dependency, no second mechanism beside a canonical one.

**SPEC:** two independent investigations on 12-10, on the desk's real home (a 5.9 MB, 13,199-line ledger; a
41,425-line money book). Their lines were read at `4d5880dcb` and `5cecb61d3`; quote them again at BASE.

## Links, by leverage
1. **Spend is re-banked on every read.**
   - The path: `CampaignStore.spend` (`campaign_store.py:283`) → `spans_spend` (`cycle_state.py:1191`) →
     `priced_by_round` (`money_fold.py:531`). It walks every usage line on every hierarchy, subtree and
     dashboard read, twice per `campaign_entry`. That is 92–99% of a warm read under cProfile.
   - With the result reused: hierarchy 970 → 17 ms, subtree 1,284 → 129 ms, dashboard 510 → 17 ms.
   - Root: the rollup is folded incrementally (in the fold, or a `read_model` derived view keyed by the ledger's
     and the book's line counts), never re-banked per read.
   - **The trap:** a part the book has not priced yet is unread, and it must be re-priced when its bill lands. A
     kept "unread" would be a wrong number.
   - **Prove:** a test where a bill lands after the read that saw its part unpriced.
2. **The ledger snapshot dies on any append**, and the dead ones pile up.
   - Its key hashes the ledger's file signature (`read_model.py:682-687`), and it is written only at a process's
     first open (`:665-674`).
   - A restart mid-campaign refolds everything: first browser load 26.9 s, against 8.5 s with valid snapshots.
     On a 13,199-line ledger one appended line takes a cold open from 0.13 s to 4.50 s.
   - The desk home holds 662 dead pickles (1.9 GB of 2.3 GB), and nothing deletes them.
   - Root: one checkpoint per ledger, keyed by its path under the root plus the fold's code hash, resumed from
     its `FileMark` and folding only the tail. Ride `_CheckpointedTail` (`read_model.py:932-961`, `holds_mark`
     `io.py:1189`), which does exactly this for line files.
     - A fork's seeded `CycleState` start (`read_model.py:627-633`) rides in the payload.
     - Keying by path also closes `code-debt-cleanup.md:1248`.
     - The old `.cache/ledger-folds/` files are retired with the change (a cache, not run data).
   - **Prove:** a restart after an append folds only the tail; a rewritten ledger (new inode, or other last-line
     bytes) refolds whole.
3. **Narration computes a Clopper-Pearson band per scored sample and reads only `.value`**
   (`narration.py:524-525, 535-536`; `fitness_fold.py:274-275` computes the mean apart). It is 73% of a profiled
   cold fold, and −21% wall unprofiled. It also runs per sample in the live writer. Read the mean. **Prove:**
   served bodies byte-identical before and after.
4. **Prefix reads refold whole.** `view(CycleState, until=N)` took 3.46 s cold against a 0.21 s open; `_prefix`
   holds 16 entries and no snapshot (`read_model.py:689-696`). Callers: `event_stream.py:26`,
   `family_ray_queries.py:31`, `read_line` at a moment (`:792`), a fork's parent (`:760`). Root: a prefix starts
   from the nearest kept checkpoint (a round close) once link 2 lands.
5. **Who re-opens a just-appended file?** The writer feeds its own appends (`land` → `_take`,
   `read_model.py:573-578`), yet cProfile of two `tests/edges` tests shows 706 `read_tail` opens (`io.py:1215` →
   `:347`, 6.4 ms each on Windows, 26% of the edge wall).
   - Candidates: `RowTail` (`:129`), the whole-file read at `io.py:1232`, a second index on the same path, or
     `_take` missing on `_sig=None`.
   - Name the readers with a profile, then close the root. If they are tests building fresh stores, say so and
     cut nothing.
6. **The append door's `_bells(subject)`** runs realpath and sha256 per append (`io.py:880-883`). Cache it by
   subject. Lock files under the archive are never retired (1,937 on the desk, `io.py:1075`): retire them where
   their owner's last writer leaves, or file a row naming why not.

## Owns
- `promptpotter/infrastructure/store/`, `promptpotter/domain/` (narration, the folds, `cycle_state.py`,
  `money_fold.py`), and `promptpotter/application/` read paths that call spend.
- Their tests, and § 10/§ 14 rows.
- **Never** `scripts/` or `.github/` (g6 owns them), `application/health.py` or `webapp/` (s4 owns them).

## Proof
- `gate.py --changed` per link, and the full gate at the tip.
- equals-main: no decision moves, and any digest move named.
- Report, at BASE and at the tip, on one copied home:
  - the first `/api/v1/hierarchy` after a restart that follows an append;
  - the warm hierarchy, subtree and dashboard reads;
  - the `.cache` size after three restarts.

**Push:** `arc/s3-read-models`. **Report** (`out/s3-read-models-report`, ≤450 words): links as +/−; the
measurements; Rows closed; Rows to file; Symptoms.
