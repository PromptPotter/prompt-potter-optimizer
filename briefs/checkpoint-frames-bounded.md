# checkpoint-frames-bounded: a fold checkpoint's writer holds what its head names, a delete leaves nothing, a copy resumes

**VERDICT: build now, measure first.** Three build links behind one measuring link. No number in the plan was
measured by its planner or by this brief's author: link 0 is the "before".
**BASE:** `aea1aa00c` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator; NEVER a wipe (operator, 12-04). This chain ships
none: a link that needs one stops and is named. `gate.py --against` takes a revision.
**Keys:** NO behaviour key and NO landing key moves; no leg's requests or decisions move. At BASE
(`assets/behaviour_keys.json`): potter `8a4054bdd07e414c`, capo `a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`,
gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`. Landing key
`973c27ee2973b68d` (`application/maintenance/landing_key.json`). A checkpoint is `Fate.CACHE`, shape `_PICKLED`
(opaque, `data_root.py:137, :186`): its bytes may change. Its row's pattern (`**/*.pickle`) and fate may not: no
`KINDS` row is added, dropped or re-patterned. A moved key is a failed proof, never a regeneration.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `read_model.py::_Frames` (:431) numbers each interned value once per file epoch and holds it in `_values`
  (:441) for the epoch's life, values its fold has since dropped included. Ledger row :1362–1366 ties the desk's
  pytest peak (481 → 541 MB across s3c, cap 540 → 595, `scripts/gatehouse/graph.py:362`) to it. Root unmeasured.
- A checkpoint's write lock (`io.py::held_bytes` :607 → `write_lock` :1219, a `.{name}.pickle.lock` beside it)
  outlives the checkpoint and its mirror directory outlives both (row :1357–1361). A state on disk no read reports.
- A copied home refolds every ledger and rewrites every checkpoint, because `io.py::holds_mark` (:1329–1337) asks
  the inode first (row :1323–1326). The gate copies homes; so does a restored backup.
- **End shape checked:** `store/CLAUDE.md` keeps the checkpoint as a cache of folds filed by its subject's path
  under the home (`io.py::checkpoints_of` :386). Nothing here adds a second cache, a `Stores` parameter or a flag.

## Where the plan is wrong
- **Six rows are three builds.** "A cut frame still re-pickles its containers" (:1367) and "The first warm read
  … is slower" (:1370) are measurements: link 0 answers them, and each row is closed or restated with its
  number. "A read through the shared index writes a snapshot" (:126) needs a design call: Next pass 1.
- **`rmtree_robust` is this chain's, not the landing chain's.** It holds the checkpoint sweep (`io.py:380–382`),
  as `unlink_robust` holds the glob (:352–355). `landing-proof-reads-its-root` owns `link_tree` alone.
- **The 541 → 481 target is the desk's Windows suite.** A cloud runner cannot reproduce it. The proof is BASE
  against tip on one machine and one home; the lander reads the desk peak and lowers the cap (`gate-hubs`' file).
- **Row :1359 cites `campaign_store.py` for the glob.** It is `io.py:354`. Fix the citation or delete the row.
- **No fact pins the lock leak.** `tests/edges/test_read_model.py:90, :94, :113` ask `rglob("*.pickle")` (3
  lines), which a `.lock` never matches.
- **A format change needs no version field.** `read_model.py::_code_key` (:1166–1172) hashes every `*.py` of the
  package, so any edit here misses every old checkpoint (`_trailer` :537). Never add a second key.

## Links (one commit each; link 0 commits nothing)
**Doors:** every link lands below the five entry points. No route, served field, command or verb moves.
Regenerate types and specs and expect no diff.

### 0. Measure, on one home, at BASE [no commit]
- **The home:** `PROMPTPOTTER_HOME=/tmp/h0 python scripts/offline_run.py --optimizer=potter --straight --l4`
  (offline, zero spend). Keep it; copy it for each measure so no measure reads another's checkpoints.
- **Record, each with its command:** (a) a cold process's first read of every campaign there: wall, and peak by
  `tracemalloc`; (b) after that read, `len(_values)` against the count of numbers the last head names, per
  `_Frames`, summed; (c) under `.cache/fold-checkpoints`: bytes and file count, `*.pickle` and `*.lock` apart, and
  directories; (d) one multi-close checkpoint's bytes by frame kind (`_OBJECTS`, `_CUT`, `_HEAD`), each cut named
  (row :1367's re-test); (e) the first read by function (`cProfile`, top ten by cumulative; row :1370's re-test);
  (f) on a `cp -r` of the home: checkpoints rewritten by its first read, and its wall.
- **Then decide:** if (b) shows `_values` within a few of the head's count, link 1's premise is false: say so,
  restate row :1362 with what (a) names instead, and skip link 1. Never build a link its measure does not support.

### 1. A checkpoint's writer holds what its head and unwritten cuts name
- **Wrong:** `_number` (:451–457) adds to `_numbers` and `_values`; nothing ever removes. `_read_past` (:515–523)
  and `loaded` (:493–498) add every value of every objects frame a cut read passes.
- **The decision:** after a write lands (`write` :561–594), the writer keeps the numbers its head and its pending
  cuts named, and no others. A cut read (`cut` :551–559) loads the objects frames it needs into a table of its
  own, gone with the read. One numbering, one drop site, under `_held`.
- **The traps:** (1) `_numbers` is keyed by `id(obj)` and "its number keeps it alive" (:476): a value leaves
  `_values` and `_numbers` in one step, or a reused id names the wrong value. (2) A frozen model or a named tuple
  takes no weak reference: no `weakref` design. (3) `pickled` (:459–467) names a top-level interned value by
  number and never descends, so a nested value is reached only through its parent: decide whether the kept set
  is the head's direct names or their closure, and prove a nested value later met at top level is written once
  more, never misnamed. (4) `_cut` swallows `KeyError` (:695) into `None`: a dropped number turns a cut read
  into a silent whole refold. Count it.
- **Holders:** `read_model.py:431–594` (`_Frames`), `:685–702` (`_cut`).
- **Probe:** link 0's (b), dropped values held after N head replacements: measured → O(1) in N; a cut at an old
  close still answers from its frame after N replacements, 1 → 1 (a new fact; count `folded` calls as
  `test_read_model.py:225, :243` count `read_tail`); link 0's (a) peak, BASE → tip.

### 2. A checkpoint's delete leaves nothing under its mirror
- **Wrong:** `unlink_robust` (:345–355) takes `{name}.*.pickle` and leaves each `.{…}.pickle.lock` and the
  emptied mirror directories. `_Frames.write`'s late unlink (:593–594) re-enters it after `held_bytes` made
  the lock again. Whether `rmtree_robust`'s sweep (:380–382) leaves anything is UNVERIFIED: re-test first.
- **First, write the fact** (read `tests/CLAUDE.md`): after a campaign's delete, and after a single ledger's
  unlink, `rglob("*")` under its mirror is empty. Red at BASE on at least the unlink; say which.
- **The decision:** ONE def answers "this subject's checkpoints go": pickle, its lock, then each mirror
  directory left bare (`io.py::remove_bare_dir` :450). The three sites call it. No `KINDS` row and no new lock
  scheme: a lock under a keyed file (the archive's `keys.lock` shape) is a new file kind, so it is Next pass 3.
- **Windows (common.md):** a lock another handle holds cannot be deleted. The fact must exercise a second
  writer: say so in the report and gate that half with `sys.platform`. A held lock is retried by its holder's own
  late unlink, never left for a sweep.
- **Holders:** `io.py:345–355, :366–383, :606–614`; `read_model.py:593–594`; `test_read_model.py:84–113`.
- **Probe:** files under a deleted subject's mirror: link 0's count → 0; link 0's (c) lock count, BASE → tip.

### 3. A copied home resumes its checkpoints [verdict first]
- **Wrong:** `holds_mark` refuses on `st.st_ino != mark.inode` (:1334) before it reads a byte. A copy keeps every
  byte and no inode.
- **Verdict first:** `FileMark`'s own comment (:1321–1322) says only the bytes prove the file. Decide what a
  COLD resume (`_CheckpointedTail.__init__` :610–623, no handle held since the mark) must prove. A re-mint at
  the same path that shares the mark's last line at its offset and differs before it would resume wrongly:
  prove no writer can produce one (a fork's ledger starts with its own mint line), or carry what tells them
  apart in the mark. If neither holds without a read of the whole prefix, drop the link and restate the row.
- **The decision, if proven:** the cold resume proves the file by its bytes and adopts the handle's inode; the
  in-process tail keeps its inode test as it stands (`read_model.py:309–325`, `io.py:1359–1365`, 9 `.inode`
  lines in 2 files). One identity rule, said once in `holds_mark`'s docstring.
- **Holders:** `io.py:1315–1337`; `read_model.py:610–632`.
- **Probe:** link 0's (f): checkpoints rewritten by a copied home's first read, measured → 0; its wall, → tip.

## Owns
The defs and holders above, and these ledger rows by title: **A checkpoint's writer keeps every value it ever
numbered**, **A fold checkpoint's write lock outlives it**, **A copied store root folds every ledger again**,
**A cut frame still re-pickles its containers**, **The first warm read of a desk home after a landing is slower
than before S3c**. The last two are closed or restated by link 0's numbers alone. Not yours: row :126.
**Shared files** (edit only your defs):
- `infrastructure/store/io.py`: yours `unlink_robust`, `rmtree_robust`, `checkpoints_of`, `held_bytes`,
  `FileMark`, `holds_mark`. `landing-proof-reads-its-root` has `link_tree` (:393–406) and nothing else there.
- `infrastructure/store/read_model.py`: yours `_Frames`, `_CheckpointedTail`. No other chain drafted now names it.
- `tests/edges/test_read_model.py`: yours; a later tests chain rebases over it.
- `docs/specs/code-debt-cleanup.md`: shared by row; yours the five above.
**Never touch:** `application/optimizers/**`, potter's package, `domain/pipeline_manifest.py`,
`domain/pipeline_schema.py`, `maintenance/steps.py`, `bench/fork.py`, `runner/entry.py`, `cycle_state.py`,
`tests/edges/test_landing_steps.py`, `scripts/complexity_ledger.py` BASELINE, `behaviour_keys.json`,
`landing_key.json`; `scripts/processes.py`, `scripts/gatehouse/**` (`gate-hubs`: report the peak, never edit the
cap at `graph.py:362`); `maintenance/landing.py`, `migration.py`, `reset.py` (the landing chain);
`domain/bench.py` and `bench/line.py` (`bench-one-reading`); `jobs/launcher/**`, `jobs/registry.py`
(`one-start`); `pipeline_resolve.py` (`draft-refuses`); `data_root.py::KINDS`.

## Proof
- **The measured number, required:** link 0's (a) peak and (c) bytes and file counts, BASE → tip, same machine,
  same home, each with its command. A report without both pairs is a failed proof. Add `gate.py --only pytest`
  peak and wall, BASE → tip, labelled as the runner's, never the desk's.
- **Per link:** its probe and `gate.py --changed`; the surface ledger not raised. `package_lines` baseline is
  103246: if link 1 or 2 binds it, report the count and the raise you would make with its reason; never edit it.
- **At the tip:** the full gate, then `gate.py --against aea1aa00c`: every fingerprint, the estimator, `WORLD`,
  each leg's decisions and LLM requests UNMOVED. A checkpoint only resumes a fold, so any moved leg means a fold
  read differently: a failed proof, named by its leg.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing, and a
  BASE-written checkpoint is refolded and overwritten by the tip, never misread (one fact).
- **Docs, same commit:** `store/CLAUDE.md` and the docstrings of `_Frames`, `_CheckpointedTail`,
  `checkpoints_of`, `FileMark`. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `_cut` reads `KeyError`, an unpickling error and a gone file as one `None`: three states, one report.
- `_Frames.write` logs an `OSError` as a warning and returns: a checkpoint that never lands is reported nowhere.
- `write_lock_name`'s docstring says "never retired", true of a ledger's lock and false of a checkpoint's.
- `_take` and `_refresh` both stamp the mark's inode (`read_model.py:309, :318, :323`).

## Next pass (by def)
1. **A checkpoint is written by a writer, never a read** [no key; a design call]: `_refresh` → `_file` (:649–651)
   writes under an opened home. A reader-only process then never files one: price the cold read first.
2. **A cut is filed as what its close changed** [no key; opaque format]: only if link 0's (d) says containers
   are the larger part of a cut's bytes.
3. **Checkpoint locks ride one keyed file per home** [landing key: a new `KINDS` row, so a step].

**Push:** `arc/checkpoint-frames-bounded`. **Report** (`out/checkpoint-frames-bounded-report`, ≤400 words): link
0's six measures with commands; per link +added/−deleted; probes before → after; link 3's verdict; peak and
on-disk bytes BASE → tip; every key unmoved or named; `package_lines`; gate and `--against`; Rows; Symptoms.
