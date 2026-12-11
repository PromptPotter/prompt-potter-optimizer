# r25b-ray-page-past-the-bound: a ledger's ray rows are held whole, so a page is a slice and the stream tail keeps one cursor (R25 closes)

**WAITS ON (the dispatcher checks, you re-check by content):** r13 (+r13b) landed on `origin/release/next`.
`git fetch origin`; `git grep -c "class _DeclaredFold" origin/release/next -- promptpotter/domain/cycle_state.py`
is 1 (0 at `aad7e9f7c`, 1 on `origin/arc/r13b-facts-critique-amendments`). If it is 0: stop, report, build nothing.
**Lands BEFORE r05** (`r05-fork-ask-is-its-start`, which edits `cycle_state.py::_index_of` and
`CycleFacts.taken_forks`' line, and `read_model.py::round_audits`, `fork_line_owners`, `supersede_line`): you
touch none of those defs, so r05 re-reads this file as you leave it.

**BASE:** the tip of `origin/release/next` once the check above holds. No merge, no parent arc. **Read first:**
`docs/specs/code-debt-cleanup.md` § R25 (its one row), `git show aad7e9f7c` (r25, the landed parent: who files a
checkpoint, what a read no longer writes), `promptpotter/infrastructure/store/CLAUDE.md`, `tests/CLAUDE.md`,
`git show origin/brief/wave-5:briefs/common.md` (where it differs, this brief wins). NO wipe, no step expected.

**Every `cycle_state.py` line below was read on `origin/arc/r13b-facts-critique-amendments` (r13b branched at
`8b05fe366`, before r25); every other line at `aad7e9f7c`. All are RE-READ AT DISPATCH: find each def by name
and recount.** `origin/arc/r13b-facts-critique-amendments-2` differs in `cycle_state.py` by two hunks
(`StandingRounds` :258, `CycleState` :632), neither in `_Ray`, `forked` or `ray`.

**ROOT (R25):** a served value is its aggregate plus the live round. Its last term: the ray's rows are kept
whole by the fold that narrates them, and a page is a slice by cursor.
**WHAT STAYS OPEN OF R25 AFTER YOU:** nothing. § R25 reads **DONE**; nothing is filed as a new row. A fact you
cannot make green stops the chain with its reason, on a pushed green prefix.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## The decision (made on the tree; build it, or stop and say why it is wrong)

**What an "older" page reads past the bound: the same held rows.** `_Ray` (`cycle_state.py` :383–419) holds
every row of its ledger, not the newest `MAX_STEP_LIMIT`; a page, head or older, is a slice found by bisect on
`(epoch, offset)`, taken under the index's lock through `LedgerIndex.view(CycleState, read=…)`. No page folds,
no page reads a clock, no page opens a file. `MAX_STEP_LIMIT` stays what it says, a request's limit
(`read_params.py:490`), and leaves the domain fold.

**Why not "filed checkpoints plus a bounded window":**
- A cut is filed only at a round close, and a round outruns 1000 rows, so a page between cuts still folds: the
  row's Re-test ("feeds no line") is not met, and a home with no checkpoint (`checkpoints_of` → `None`, or a
  writer that has not filed) falls back to the fold. That is a second mechanism plus a fallback chain.
- `_Frames.cut` reads every objects frame from byte 0 to the cut (`read_model.py` :599–609): a page would cost
  an unpickle of the file's head per read.
- Whole rows are already the tree's shape for a per-line fact: `LedgerClock._at` is one float per line, whole.
- Measured now (3000 `round_warning` lines, a home under `PROMPTPOTTER_HOME`): `RayRow`, `Narrated` and `Said`
  are all `_interned`, so a row is written to the checkpoint once and a head names it by number;
  `CycleState`'s head pickle already grows with the ledger (45,377 B at 1000 lines, 89,394 at 3000, 155,415 at
  6000: ~22 B a line). That slope is a warnings-only ledger's (the audit keeps every warning): re-measure it
  on an offline leg's ledger before you lean on it. One reference per row should sit inside it.

**What whole rows must NOT cost (each a fact, and a stop rule):**
- **A copy of the fold copies no row.** `copy.deepcopy(CycleState)` runs in `forked` (:489–494, which copies
  the parent's ray and then drops it in `_start_own`), in `read_model.py::_fresh` for every `_prefix`, and for
  up to `PREFIXES_MAX` held prefixes. `deepcopy(_Ray)` is 13.3 ms at 2000 held rows today, flat because the
  deque is bounded. Rows are immutable and append-only: a copy shares them (a `__deepcopy__` on the holder, or
  the shape you find cleaner), and a copy fed on never writes into its source's rows.
- **A view copies no row list.** `_Ray.value` builds two lists on every call (`list(self._own)`, :419), the head
  page and each poll included. The page read returns only its `keep` rows.
- **One holder of rows.** The inner tail (`RAY_INNER_KINDS`) is a selection of the own rows, not a second copy
  of them fed beside.
- `RayTail` goes: with whole rows `total` is `len(rows)`, a field nothing needs. `CycleState.ray` is replaced
  by the page read; no caller keeps a whole-tail read but `scripts/offline_run.py::served_reads` (below).

**`CycleLedgerTail`'s second cursor goes.** It keeps `_byte_pos` beside the index's own mark and re-reads the
file twice over: `_park` (:69–80) reads the whole ledger per connect to turn a line number into a byte
(the 3000-line ledger above is 535,890 B; read off `_park`, not a measured read: measure it red), and `read_new` (:39–67) opens it per batch to learn each line's
`record_type`, which the index validated already. The tail frames EVERY registered line, not only narrated
ones, so the ray's rows cannot feed it. **Decision:** the same holder keeps each own line's kind (it "reads
every line's stamp" already, and `CycleState.feed`'s call at :513 hands it the record, so `feed` needs no
edit); the tail keeps ONE cursor, a line number, and one `view(CycleState, read=…)` returns the activity and
the kinds past that line at ONE head, so a frame's activity and its sequence cannot disagree. The kinds ride
`CycleState`, not `LedgerClock`, for that reason: two views are two heads. A line no fold took (blank) has no
kind and no frame, as today. `_park`, `_byte_pos` and every file import leave `event_stream.py`.

## Links (one commit each, in this order; each: probe at your base first; already at target → say so, build nothing)

### 1. The ray's rows are whole, and a page is a slice [no key]
- **Holders:** `domain/cycle_state.py`: `RayTail` (:372–374), `_Ray` (:383–419), `CycleState.ray` (:736–737),
  `forked` (:489–494) only if the copy rule needs it, the `deque` and `MAX_STEP_LIMIT` imports (:5, :39), the
  class docstrings that say "the latest `MAX_STEP_LIMIT`". `infrastructure/store/family_ray_queries.py`:
  `_tail`, `_read_curated` (:30–49), the `LedgerClock`/`RayTail` import (:11). `_CURATION_TAG`,
  `ray_validator_parts`, the cursor codec and `build_family_ray`'s pool, sort and silence stand.
- **The cursor rule, kept exact:** a row is below `bound` where `(epoch, encoded_path, offset) < bound`. Per
  ledger that is one bisect: its key below the bound's key takes `epoch <= bound.epoch`; equal keys take
  `(epoch, offset) < (bound.epoch, bound.offset)`; above takes `epoch < bound.epoch`. `dropped` is "rows stand
  below the page". A row with no epoch yet is still never a row (`_Ray.feed`'s first branch stands).
- **Probe (counts taken now):**
  `git grep -cE "deque|MAX_STEP_LIMIT|RayTail" -- promptpotter/domain/cycle_state.py` 9 → 0;
  `git grep -cE "LedgerClock|RayTail|until" -- promptpotter/infrastructure/store/family_ray_queries.py` 6 → 0;
  `git grep -c "MAX_STEP_LIMIT" -- promptpotter` 7 → 3 (`hierarchy.py` 1, `read_params.py` 2);
  `git grep -cE "CycleState\.ray\b|\.ray\(\)" -- promptpotter scripts tests` 2 in 2 files → 0 (the whole-tail
  read is gone; a third holder at your base is re-pointed and named).
- **The measured fact, red first** (new `tests/edges/test_family_ray_queries.py`; a spy on
  `read_model._Feeder.line`; the door is the production one: `world.minted()`, 3000 lines appended in batches
  through `world.ledger(hop).append`, pages read by `cycle_reads.py::open_family_ray(...).window()`, no cycle
  seated by hand; my numbers came from `_read_curated` on a hand-laid ledger, so re-measure through the door): walk the ray from the head
  down by `cursor_prev`, `limit=200`. **Measured at `aad7e9f7c`:** head and older pages 1–4 feed 0 lines; older
  pages 5–14, past the newest 1000 rows, feed 2000, 1800, 1600, 1400, 1200, 1000, 800, 600, 400, 200 lines
  (11,000 for ten pages). **Target: every page feeds 0 lines and opens no ledger file**, and the pages joined
  equal the one whole read, row for row (order, offsets, `gap_before_s`). That probe ledger holds no round
  close; with closes the base folds from the nearest filed cut instead of line 0. Say in the report which you ran.
- **The cost facts (same file, no clock asserted):** a `deepcopy` of the fold at 3000 rows constructs no
  `RayRow` (count by a spy on its `__new__`, or assert the copy's rows are the source's by identity); a fork's
  start (`forked`) holds no row; a copy fed one more line leaves its source's rows as they were. Report, as
  numbers not assertions: `deepcopy(_Ray)` ms at 1000 / 3000 / 6000 lines before → after (13.5 / 13.2 / 13.9
  before) and the head pickle's bytes at the same three sizes (45,377 / 89,394 / 155,415 before).
- **`scripts/offline_run.py::served_reads` (:1985–2005; shared with r29b/r30b, edit ONLY its ray lines):** it
  dumps both tails as `{"total", "rows"}` into what `gate.py --against … --derived` compares. Re-point it to
  the page read with no bound and no limit (every row; `"total"` is their count), so the derived files prove
  the ray moved nowhere. Byte-equal holds on a leg whose ledger narrates ≤ 1000 rows: count each leg's. A
  longer one moves by exactly the rows the deque dropped: name the leg and the count; that is not a stop.
- Existing `tests/edges/test_supersede.py::test_a_steps_silence_is_the_familys_wherever_a_window_cuts_the_ray`
  stays green unedited.

### 2. The stream tail keeps one cursor and opens no file [no key; frames unmoved]
- **Holders:** `infrastructure/projections/event_stream.py` (whole file, 80 lines); the kinds on link 1's
  holder; `tests/edges/test_event_stream.py` (r25's fact, 49 lines). `application/cycle_reads.py::_snapshot`
  and `cycle_event_frames` (:192–206) are read, and edited only if the tail's two method signatures move.
- **Unmoved, prove it:** the frames a connect and each batch yield (kind, `sequence`, activity) are equal
  before and after on one scripted ledger: a connect on a warm index, three single appends, one batch of three,
  a blank line. `ProjectionEnvelope` and `docs/developer/stable-api.md:110` stand.
- **A state to report, not swallow:** a ledger whose index restarted below the tail's cursor (a file
  re-created shorter). `_park`'s comment says it "walks the bytes" for that case. First prove what a
  subscriber gets today (frames, none, or wrong offsets); keep that behaviour if it misses no line, else the
  tail restarts on a `stream_snapshot` at the new head. Name which in the report. Never a silent stall.
- **Probe:** `git grep -cE "_byte_pos|_park\(|open_bytes_robust|read_bytes_optional|complete_lines|file_stat"
  -- promptpotter/infrastructure/projections/event_stream.py` 13 → 0. Fact, red first: a connect plus three batches on a 3000-line ledger open the ledger file 0 times
  THROUGH THE TAIL (spy `io.open_bytes_robust` and `io.read_bytes_optional` as `test_read_model.py` spies
  `read_tail`); at base a connect reads the whole file. The index's own `read_tail` of another process's
  appends stands and is not this fact's.

### 3. A tail that met its file absent takes a whole batch [no key]
- **Wrong (reproduced at `aad7e9f7c`; r25's report branch was never pushed, so this is the citation):**
  `read_model.py::_LineTail._take` (:315–331). Its absent-file branch sets the mark and leaves `_sig` `None`
  unless the file's size equals that ONE line's `at.stop` (:329); in a batch it never does, so line 2 meets
  `self._sig is None` (:323) and returns `False`, `Log.append`'s loop breaks (:806–808), and the next view
  re-reads the file. **Measured:** a batch of 3 onto an absent file: `_take` returns `[True, False, False]`,
  1 `read_tail` open. `test_read_model.py:319–334` covers two single appends only, and passes.
- **The decision:** fix the state, add no flag: "this tail has read its file up to `_mark`" is the mark's own
  fact (an inode and an end), and `_sig is None` must stop standing in for it. Keep :328's rule: a signature
  that is not the file's has the next view read on.
- **Probe:** `git grep -c "_sig is None" -- promptpotter/infrastructure/store/read_model.py` 1 → 0. **Fact:** in `tests/edges/test_read_model.py`, the fact at :319 becomes the batch's (it subsumes the
  single appends: one fact, not two), asserted on what it reads, not on `_take`'s returns: the view sees 3
  lines and `read_tail` opened 0 times (1 at base). Edit that one function only; the file's fixtures and marks are r29's.

### 4. R25 is DONE in the ledger [docs]
`docs/specs/code-debt-cleanup.md`: § R25's status line and its roots-table row read DONE in the form R28's do
(`:49`, `:833`), its one row deleted, its probe line updated to what stands. `docs/operations/gate-readings.md`
only where an R25 reading names the bound. No other section. **Probe:**
`git grep -c "older.*page past a ledger" -- docs/specs/code-debt-cleanup.md` 1 → 0.

## Owns / Never touch
**Owns:** `infrastructure/store/family_ray_queries.py`; `infrastructure/projections/event_stream.py`;
`tests/edges/test_event_stream.py`; new `tests/edges/test_family_ray_queries.py`; § R25 of the ledger and its
table row.
**Shared files (edit only the named def):**
- `domain/cycle_state.py`: `RayRow`, `RayTail`, `_Ray`, `CycleState.ray`, `forked` (the copy rule alone), the
  one `self._ray = _Ray()` line in `_start_own`, the two imports, the two docstrings. NOT `CycleState.feed`
  (r13b's hunks sit in it), `_index_of`, `CycleFacts`, `LedgerClock`, `SCREENED`, or anything r13 added.
- `infrastructure/store/read_model.py`: `_LineTail._take` alone. Not `Log.append`, `LedgerIndex.land`,
  `_prefix`, `_fresh`, `round_audits`, `fork_line_owners`, `supersede_line` (r05), `line_walks` (r13),
  `shielded` (r29).
- `scripts/offline_run.py::served_reads`: its ray lines.
- `tests/edges/test_read_model.py`: the one fact at :319.
- `scripts/complexity_ledger.py`: BASELINE's `test_files` 145 → 146, that line alone, its reason in the commit
  body (the ray's reads get the file `tests/CLAUDE.md` names for their path); and any ceiling your deletions lower.
- `application/cycle_reads.py`: `_snapshot` / `cycle_event_frames`, only for a moved tail signature.
**Never touch:** `domain/records/**`, `domain/narration.py`, `domain/hierarchy.py` (`MAX_STEP_LIMIT` stays),
`read_params.py`, `served_dashboard.py`, `data_root.py::KINDS`, `steps.py::STEPS`, `landing_key.json`,
`behaviour_keys.json`, `tests/world.py`, `conftest.py`, every test helper, `scripts/gatehouse/**`,
the rest of `scripts/complexity_ledger.py`, `webapp/**`. Chains abreast: r29b/r30b own `scripts/` (but `served_reads`' ray
lines) and the test helpers; r23c owns `evidence/head_to_head.py`, `records/lineage.py`, the CLI's read verbs. A holder outside Owns is cut, one line
in the report; three cuts stop the chain.

## Stop rules (each stops the chain with its reason, on a pushed green prefix)
- A copy of the fold, a head page, a poll, a fork's start or a checkpoint head costs more than at base, beyond
  one reference per row and one kind per line in the head and nothing per row in the other four: the holder's shape is wrong; do not ship it with a cap.
- The frames of link 2 differ from base on the scripted ledger.
- Any behaviour key, `WORLD`, the landing key or a leg's derived file moves.
- The fix needs `Log.append`, `LedgerIndex.land`, `CycleState.feed` or a def of r05's or r13's edited.
- You find yourself adding a bound, a cache beside the fold, a file, or a fallback to a fold "for long ledgers".

## Proof
- Per link: its probes and facts red at your base, green at the tip; `gate.py --changed`; +added/−deleted.
- At the tip: the full gate green; `gate.py --against origin/release/next --derived`: decisions, requests and
  every derived file UNMOVED (`served_reads`' ray included); every behaviour key, treatment digest and `WORLD`
  UNMOVED; **the landing key UNMOVED and no step** (nothing filed changes shape: a checkpoint is a cache keyed
  by `_code_key`, so a home's old ones refold and are overwritten). Paste `land-data --dry-run` on a copied
  base offline leg home: it names nothing to translate.
- **Package size:** `complexity_ledger.py`'s `package_lines` (104,160 at `aad7e9f7c`; recount at base) does not
  rise: `_read_curated`'s prefix arm, `RayTail`, `_park` and the byte cursor leave. If it rises, the report
  names why with both numbers; no surface-ledger row is raised unsaid.
- **The gate gets no slower:** the new facts write their ledger by hand, spawn nothing, and total under 2 s
  (`pytest --durations=10` for your three files, pasted). No fact asserts a wall time.
- A fact holds on Windows: no symlink, no rename under an open handle, no mtime as a version.

## Symptoms (a smell one edit closes in an owned def is FIXED and listed; any other is one line naming its root)
- `_Ray` keeps a running clock (`_last_epoch`) beside `LedgerClock._at`, the same maximum folded twice, with
  different answers before the first stamp (no row vs `-inf`). Not this chain's: `LedgerClock` is outside Owns
  and `Moment` reads it. One line in the report under R25's parent root, no row.
- `family_ray_queries.py::build_family_ray` reads every cycle's ledger for every page while
  `ray_validator_parts` already knows what moved. After link 1 each read is a slice; say what a page of an
  N-cycle family costs, and fix it only if one edit in that def does.

## Push / Report
Push `HEAD:refs/heads/wip/r25b-ray-page-past-the-bound` after EVERY link;
`HEAD:refs/heads/arc/r25b-ray-page-past-the-bound` at the green tip (the only arc you may push). Report to
`out/r25b-ray-page-past-the-bound-report` (`report.md`, ≤300 words), first line
`ARC: arc/r25b-ray-page-past-the-bound on <base commit>`, then "R25 DONE, nothing open" or what stands and why:
per link, probe before → after and +added/−deleted; lines fed per older page before → after; the copy and
head-pickle numbers at three sizes; the tail's file opens before → after and the restarted-index verdict;
`_take` before → after; keys UNMOVED; `package_lines` before → after; the gate and `--against`; the row closed
(bold title). **No "Rows to file" section.**
