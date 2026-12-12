# r30c-gate-row: a run stops paying for the process it runs in, and R30's refuted pool row goes (R30)

## House rules
**BASE:** `origin/release/next`. Every file:line, count and reading below was taken at tree `f57e41520` (2026-12-12):
recount every one in your census at your base. `briefs/common.md` binds you; where it differs, this brief wins.
**It differs:** no wipe and no step (no stored file is reshaped); **no xdist, no WSL gate** (operator, 12-10); no
`/tmp/hb` home (`gate.py --against` takes a revision); the co-author line names the model you run as.
**WAITS-ON (content checks on your base, never a sha; each false one stops you):**
- `git grep -q "def import_closure" -- promptpotter/shared/import_walk.py` and
  `git grep -q "def normalized_module" -- promptpotter/shared/hashing.py`
- `git grep -q "^_HOMES: list\[str\]" -- promptpotter/infrastructure/store/io.py`
- `git grep -q "A cold gate on 4 cores is CPU-bound behind the leg pool" -- docs/specs/code-debt-cleanup.md`
  (the row this chain deletes still stands)
- `git grep -q "so a narrower pool is no fix" -- docs/operations/gate-readings.md` (the refutation it cites)
- `git ls-files scripts/gatehouse/tests_owning.py` prints nothing (per-test narrowing stays deleted)
**Keys that move:** NONE held in the tree: no built-in's behaviour fingerprint (`scripts/offline_run.py::unrun`
keys member files and the toolkit under `optimizers/` alone, `_toolkit` :2167–2169; neither file below is one),
no `WORLD` (5), no landing key (`03f23c97cd1c9e0c`, `promptpotter/application/maintenance/landing_key.json`:
it hashes shapes, never code), no cell address. Link 1 returns the same string from fewer parses; link 2 places
the same path in the same home. A moved held key is a bug: stop on the green prefix and report it. **Said, not
a move:** a home's or a plugin's optimizer keys by the engine code it can reach (`behaviour_key` :1125–1146), and
`import_walk.py` and `store/io.py` are in that reach, so such a key differs between your base and your tip as
it does across any engine edit. No file in the tree holds one.
**ROOT (R30, its heading as the ledger spells it at `:634`, unchanged by this chain):** the gate answers from
what changed: a check keys on the blobs it reads, engine-free, and the engine's cold import is cheap.
**ROWS (one stands; its Re-test read at `f57e41520`):**
- **A cold gate on 4 cores is CPU-bound behind the leg pool**: its Re-test (a changed gate with 0.84 reserved
  on an engine edit, six interleaved runs) re-tries a lever built and cut twice (r30, r30b) and refuted on the
  desk (`gate-readings.md:40`: "so a narrower pool is no fix"). The row is DELETED by link 3, its lever's
  numbers kept in the reading that refutes it. R30 then reads 0 rows, DONE. No row is retitled, rewritten or
  added anywhere.
**Not this chain's:** the suite's slow facts (a fact over the charter's 2 s). They are `r30d-slow-facts`, held
on the operator's word. You edit no test but the one function link 2 adds.
**What the planner measured (desk: i5-1340P, 16 threads, Windows 11, idle, on mains; one run each; a ranking,
never your target):**
- `python -X utf8 -m pytest --durations=0 -q -p no:cacheprovider`: 304.4 s wall, green. Phases 289.8 s over
  745 facts: call 235.5, setup 50.1, teardown 4.3; edges 281.8, rules 8.1.
- The same suite under cProfile (507 s profiled; a profile inflates call-heavy Python, so read shares, not
  seconds): `optimizer_manifest.py::behaviour_key` 28.5 s, all of it 9 calls of `import_walk.py::import_closure`
  (1,746 `normalized_tree`s, 22.0 s); `store/io.py::_placed` 23.5 s cumulative over 235,786 calls, 95.3 million
  `str.startswith` under its generator (404 homes scanned per call on average).
**Levers refuted or decided against; do not rebuild one:** per-test narrowing by import closure or by ran
lines; a narrower or re-reserved leg pool, a re-ordered schedule (r30, r30b); xdist, a WSL gate (operator,
12-10); a phase ceiling in `gate.py` or CI (`6089e67`, taken back out); a test-only switch that skips an
fsync, a stat or a lock; a timeout or cap of any kind.
**You file NO new ledger row.** What you find and cannot close inside your files goes in the report under
Symptoms, with its number and the root it belongs to. **FOREGROUND:** never end your turn on a running
background sub-agent or command. **No paid call.** **THE BAR:** readability first. **Model:** Opus. Every
design decision is made below; where the tree contradicts one, stop on the green prefix and say which.
**Links 1–3 are the whole chain, in this order; each lands green alone.** It runs abreast of every other
chain: its Owns is the short list in § Owns and nothing else.

## Census first (no commit)
On your box (name it: cores, OS, Python), at base, nothing else running:
- `python scripts/gate.py --only pytest`, cold, three runs: `secs`, `cpu_secs`, the median.
- `python -X utf8 -m pytest --durations=0 -q -p no:cacheprovider` once, kept as a file: the phases at 2 s, 1 s
  and 0.5 s or more (count, sum). Reported, not worked: the list is `r30d`'s.
- **The profile the readings owe** (`gate-readings.md:120`, "root unmeasured on Linux"): the same command under
  `python -X utf8 -m cProfile -o <file> -m pytest -q -p no:cacheprovider`, its top 25 by cumulative time
  inside `promptpotter/` and `tests/`, and by own time. Say for `import_closure`, `normalized_tree`, `_placed`
  and its generator: calls, own, cumulative. Where a link's cost does not show on your box (under 1 % of the
  profile), say so and build it all the same: the desk reading above stands for it, and the desk is where the
  operator's gate runs.

## Link 1 [no key]. A module's normalized code is read once per text
- **Wrong:** `shared/import_walk.py::import_closure` (:96–115) parses and `normalized_tree`s every module its
  walk reaches on every call (194 modules a call here), and `optimizer_manifest.py::behaviour_key` (:1125–1146)
  calls it for each treatment of a manifest outside the package: a home's own optimizer, a plugin. Production
  pays it at each such mint; the suite 9 times. `shared/hashing.py::normalized_module` (:58–61) already holds
  the memo, on the text, so an edit on disk is never answered by an older read.
- **The decision:** the walk keeps its one parse for the names (`_named(parsed, …)`: the names are read off the
  parse, and the walk needs them on every call), and takes each module's code from `normalized_module(text)`;
  `seen[rel] = normalized_tree(parsed)` goes, with the import it alone used, and the docstring's "off the one
  parse its walk read" says what is true. `normalized_module` itself is read, not edited. *Dropped:* a second
  memo in `import_walk.py` of names and code together (a second mechanism beside `normalized_module` to save
  one parse on a miss); a memo of the whole closure keyed on the reached set (stale on any edit, or a stat per
  module to refuse it).
- **Check before the edit:** `normalized_tree` mutates the tree it is handed; `normalized_module` parses its
  own, so the walk's parse is no longer mutated: confirm `_named` and `resolved` read nothing the mutation
  changed (they run before it today, :109–113), and that both spellings return one string for every package
  module (a one-off loop, not committed).
- **Holders:** `promptpotter/shared/import_walk.py::import_closure` and its imports; nothing else. Callers
  (`git grep -n "import_closure(" -- promptpotter scripts tests`: `optimizer_manifest.py:1140` alone) are read,
  not edited.
- **Probe:** `normalized_tree` calls in the suite's profile, census → the distinct texts read: about the
  reached set (194 here) plus what `optimizer_manifest.py::_files_hash` and `hashing.py::module_source_digest`
  read ·
  `tests/rules/test_optimizer_manifest.py::test_a_folder_of_rows_alone_is_an_optimizer_its_rewrites_made_of_their_rows_data`
  (three keys; 2.13 s on the desk) census → tip · on ONE tree (your tip), `import_closure` of one reached set
  equals, module by module, the dict the old body returns (the old body kept in a scratch file, not
  committed): the value is the same, only its cost moved · what the memo holds, said as one number: the sum
  of `len(text) + len(code)` over the reached set (the memo keeps each reached module's text and code for the
  process's life, as `module_source_digest` already does for the modules it reads; the package's source is
  4.66 MB here). Report it; it is no stop and the memo is not bounded.
- **Fact:** none new. The memo's key is `normalized_module`'s own and no fact in the suite rewrites a package
  module in-process; the one fact over `behaviour_key` (`tests/rules/test_optimizer_manifest.py:153–155`) stays
  green, and the scratch equality loop above is the proof that no value moved.

## Link 2 [no key]. A path is placed by its own parents, never by a scan of every home the process opened
- **Wrong:** `infrastructure/store/io.py::_HOMES` (:201) is a list of every data root the process opened,
  never shortened, and `_placed` (:211–213) scans it, a `startswith` per home, for every stamp, durable check
  and created parent. Its callers by def, each read and none edited: `_from_root` :216 (the one caller of
  `_placed`), and through it `homed` :224, `stamp` :229, `_durable` :534, `refuse_off_workspace` :546 (its read at :548),
  `_created` :564. So the cost of placing a path depends on how many homes the process opened, which is no
  property of the path. **Whose saving it is, said plainly:** `promptpotter/` opens a `Root` at three sites
  (`worker.py:41`, `landing.py:761`, `:829`), so a serving process scans one or two homes and gains nothing;
  it trades one `startswith` for a slice and a hash per path level (about a microsecond per placed write). A
  pytest process opens one home per fact, so a fact's writes cost more the later it runs. The reason for the
  edit is the first sentence; the seconds are the suite's.
- **The decision:** `_HOMES` is a `set[str]` of the roots as spelled: `_spelled(home)` stored verbatim, never
  stripped (a home at a drive root keeps its separator and matches no path, as today), added under the lock it
  has (`open_home` :204–208, its sort gone), and `_placed` walks `at`'s own parents, deepest first: for each
  `os.sep` from the right at index `i`, `at[:i] in _HOMES` answers `(at[:i], at[i + 1 :].replace(os.sep, "/"))`.
  The answers are the ones the scan gave: the deepest opened root strictly above the path, `None` for a path
  under none and for a home no other opened home holds; a home nested in another opened home is placed in the
  outer one, as today (`_placed(outer/nested)` answers `(outer, "nested")`). `_from_root`'s resolved second try
  stays as it is. *Dropped:* closing a home when its `Root` goes (a second lifecycle the store has no owner
  for); a per-test reset of the list (a test seam; the cost would still follow the process, not the path).
- **Holders:** `promptpotter/infrastructure/store/io.py`: `_HOMES` :201, `open_home` :204–208, `_placed`
  :211–213, and the comment above them (:199–200: "the deepest first" stays true, said of the walk). The one
  other reader of `_HOMES` in the package, `_durable`'s `if not _HOMES` (:537), reads it as a container and is
  not edited. Nothing else in `io.py` moves.
- **Fact:** one new function in `tests/edges/test_store_stamps.py`, below `:109`, over two real homes
  (`fact_root().home` and `Root.at(outer / "nested").home`, as the standing fact at `:97` builds them), read
  through `store_io.homed`, a table in a `for`: a path under the inner → the inner's, with its `/`-joined
  remainder; a path under the outer alone → the outer's; the inner home itself → `(outer, "nested")`; the
  outer home itself and a path beside both → `None`; a path spelled with `..` → what its normal form answers.
  Red with the walk taken shallowest first (run once, not committed). In the standing fact, `:105`
  `monkeypatch.setattr(store_io, "_HOMES", [])` becomes `set()`; **lines `:97–104` are not edited** (R20's
  chain rewrites `:102`; a conflict there is the lander's, one line wide). Paths are built with `/` on `Path`
  and compared as `Path`s, never a literal separator in a string.
- **Probe:** `str.startswith` calls under `_placed` in the suite's profile, census → 0 · `_placed`'s
  cumulative share, census → tip · one fixed world fact's call time alone against the same fact run last in
  the suite (by node id, `--durations`), at base and tip: the gap closes or is said.

## Link 3 [no key]. The refuted pool row goes; R30 reads 0 rows
Ledger and readings only, one commit, after links 1 and 2 are green.
- `docs/specs/code-debt-cleanup.md` § R30: the bullet **A cold gate on 4 cores is CPU-bound behind the leg
  pool** is deleted whole, its sub-bullets with it (`:640–651`). The lane line (`:636`) reads **DONE**, `0 rows
  stand`, as the DONE roots read at your base (§ R27, § R28); the table row (`:51`) reads `DONE`, `none yet ·
  0 rows`. The heading (`:634`) is not edited. Nothing is added to § R30, § Nits or any other section.
- `docs/operations/gate-readings.md`, two places and no other line (an R18 chain edits `:10–12`; the lander
  rebases):
  - the entry **Pytest is the changed gate's wall, and doubles beside the stack** (`:14–41`), at its sentence
    "so a narrower pool is no fix" (`:40`): one clause carrying what the deleted row held and no reading
    holds yet: re-reserving 0.84 of a slot per process on an engine edit was built and cut (r30b, 4 cores:
    202.6–203.7 s over 4 runs against 180.3–206.6 s at `8b05fe366`, interleaved, inside the box's drift).
  - the entry **A world run costs a production run's price** (`:109–124`): its owed Linux profile in one
    line (your census's top cumulative entries), then this chain's reading: box, the three cold medians
    census → tip with their spread, `import_closure` and `_placed` calls and cumulative census → tip. Its
    Re-test stays as it is.
- `scripts/complexity_ledger.py::BASELINE`: `--rebaseline` in this commit if links 1–2 moved a row, never a
  hand edit; the lander re-runs it on the merged tree.
- Nothing in `scripts/gatehouse/` is edited by this chain.

## Owns
- `promptpotter/shared/import_walk.py::import_closure` and the module's import line (link 1).
  `promptpotter/shared/hashing.py::normalized_module` is read; if your base makes an edit there unavoidable,
  stop and say why.
- `promptpotter/infrastructure/store/io.py`: `_HOMES`, `open_home`, `_placed` and their comment (link 2). The
  callers listed in link 2 are read, never edited.
- `tests/edges/test_store_stamps.py`: the one new function below `:109`, and `:105`'s `[]` → `set()`.
- `docs/operations/gate-readings.md`: the `:14–41` entry at `:40` and the `:109–124` entry, alone.
- `docs/specs/code-debt-cleanup.md`: § R30 (`:634–651`) and its table row (`:51`), alone.
- `scripts/complexity_ledger.py::BASELINE`, by `--rebaseline`.
**`store/io.py` is named by other roots' rows** (R02 `stamp`, R03 `ring`, R07 `_created`): you edit the three
names above and nothing those rows name.
**Never touch:** every other file. In particular: `tests/conftest.py`, `tests/edges/conftest.py`, every
factory, `tests/world.py`, `tests/journeys/`, every other test file, `tests/CLAUDE.md`; `scripts/gatehouse/`;
`promptpotter/` outside the defs above; `webapp/`; every `pipeline.yaml`;
`promptpotter/assets/behaviour_keys.json`; `promptpotter/application/maintenance/landing_key.json`.

## Proof
- **Each link:** its probes and `python scripts/gate.py --changed`; each lands green alone. Links 1 and 2 edit
  the engine: each also runs `python scripts/gate.py --only offline-run` and reads `unchanged`.
- **Cheaper overall, never dearer (the operator's bound):** `gate.py --only pytest` cold median at the tip is
  not above the census median on your box; where it is below by more than the runs' spread, say by how much,
  and where the spread exceeds the difference, say so and do not call it lower. A tip above the census by more
  than the spread stops the chain on the green prefix.
- **At the tip, once:** the full gate, then `python scripts/gate.py --against <your base>`: every built-in's
  fingerprint, the estimator, `WORLD`, each leg's decisions and requests `UNMOVED`; `landing_key.json`
  unmoved; the surface ledger raises no row (`package_lines` 105534 at base; links 1–2 are a handful of lines
  either way).
- **Parity (`refactor-arcs.md` five-door row):** links 1 and 2 change no decision at any door; link 1's
  saving reaches every door that mints under a home's or a plugin's optimizer.
- **Windows (`common.md`):** link 2's walk reads `os.sep` as `_spelled` wrote it (normcased, short form); the
  fact creates no symlink and names no separator. Junctions and long paths ride `_from_root`'s unchanged
  resolved retry; say in the report that you did not exercise them.
- **Docs in the commit of the code they describe.**

## Symptoms (seen by the planner, in files that are not yours: report each with your box's number; fix none)
- `domain/cycle_state.py::feed` :553 rebuilds its notices list on every narrated line: 19.4 million calls
  over 63,948 feeds in the suite, 8.2 s profiled (R13's file).
- `store/io.py::_bells` :948 resolves its subject's real path at every ring: 55,978 calls, 8.4 s profiled on
  Windows (R03's row "a doorbell rings only the tmp namespace it shares" is the same def).
- A send's durable rows fsync once each: 12,668 fsyncs, 9.7 s on the desk.
- `intelligence/rasch.py::_map_fit`: 24,623 fits, 15.2 s cumulative profiled.
- `shutil.copy2` 12,346 copies, 6.3 s: `World.adopt` and a fork copy a whole home per reader (R29's file).
- `import_walk.py::package_modules` is `@cache`d per tree (:25), so a module added to the package in a living
  process is not walked.
List every further one you meet.

**Push:** `arc/r30c-gate-row` (and `wip/r30c-gate-row` after every commit). **Report**
(`out/r30c-gate-row-report`, `report.md`, ≤400 words): first line, pytest's cold median census → tip on your
box with the spread; the profile's top entries at census; per link +added/−deleted and each probe before →
after; keys: none moved, `--against` `UNMOVED`; the ledger hunks (the row deleted, the two lines changed);
Symptoms with numbers. **For the lander, one line each:** the phases at 2 s or more on your box at the tip,
count and sum (`r30d`'s input); and, where your profile shows it, what a `World.walking` park costs, as a
second sighting for R29's parked-facts row (`code-debt-cleanup.md` § R29), which the lander files, not you.
**For the lander, on the idle desk, on mains:** `python -X utf8 -m pytest --durations=0 -q -p
no:cacheprovider` (304.4 s at `f57e41520`), read against that.
