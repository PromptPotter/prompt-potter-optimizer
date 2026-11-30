# b9-placer: a write is placed in the home that opened it; the landing key is read, never derived (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `94820ce74e6b`.

**Why.** These are the measured costs of a run on Windows. Desk cProfile of `tests/test_archive.py::line`'s build, 40 s
profiled at `f7b60b8a7`:
- `paths.home_from_env` takes 4.4 s over 4,067 calls, and 3,488 of those are from `io.py::_from_root`. This is a
  regression: `821b67c68` deleted the home's cache, so every write resolves the home again.
- `derived_landing_key` takes 4.0 s and `_code_digest` 0.5 s more. They are paid once per process on a fresh home:
  pytest, and each child the suite spawns. They cost about 1 s on CI's Linux and 0.5 s on the box at each start.

This chain re-cuts the unlanded `origin/arc/b8-home-3` (`51f21f897`), keeping two of its three parts and dropping the
third (critique 6, `.scratch/wave-10/standpoint6.md` § 3):
- **Keep the opened-homes placer:** `open_home`, `_placed` and `home_of`. It is a book keyed by home beside
  `_STAMPS`, deepest first, so two homes in one process place correctly.
- **Keep `Root.close` with `retire_producer`.**
- **Drop the held read handles:** `_READS`, `_held_read`, `held_tail`, `_open_held` and `_shared_open`. On Windows they
  make another process's `os.replace` onto a tailed file fail every time (`compact-archive`, the archive index,
  landing). The standing row "On Windows a replace is refused while a reader holds the file" stays as it is.

**Links.** Each link is one commit.
1. **The placer.**
   - `io.py` and `read_model.py` resolve a path's home from the `Root` that opened it, never from the environment.
     This removes `home_from_env(` at `io.py:179,482,507` and `read_model.py:707`.
   - A write under a home no `Root` opened raises, naming the path. On the arc, `_from_root` answered `None` there and
     the write stamped nothing: a state the system can enter but not report.
2. **A producer's life is its home handle's.**
   - `Root.close` retires the producer token.
   - Delete `io.py::_holding`'s per-token `atexit`, `producer_lock.py`'s process-life retire, and
     `scripts/offline_run.py::traced`'s `atexit._run_exitfuncs()` (`:2285`).
   - The §14 row "A pooled leg retires its producer token through `atexit`" closes.
3. **The landing key ships with the code.**
   - `scripts/build_specs.py` writes `derived_landing_key()`'s value as package data beside
     `maintenance/landing_key.py`. The gate's specs probe (`gate.py:2080`) already refuses a stale generated file;
     its `reads` take the new file.
   - `landing_key()` reads that file, and the wheel ships it: check `pyproject.toml`'s package data and
     `scripts/smoke_wheel.py`.
   - Delete `_code_digest`, `config/paths.py::LANDING_KEYS_DIR`, its `data_root.py:329` CACHE row (the landing drops
     the files and says so), and the `root` parameter of `landing_key` at `landing.py:615,667`.
   - The §14 row "A process's first entry derives the landing key…" closes.

**Done when:**
- `git grep -n "home_from_env(" -- promptpotter/infrastructure/store` reads 1, `root.py`.
- `git grep -nE "_run_exitfuncs|_code_digest|LANDING_KEYS_DIR" -- promptpotter scripts` is empty.
- A fact writes under an unopened home and reads the raise.
- On Linux, cProfile of `line`'s build reads `home_from_env` at no more calls than the `Root`s it opened, and
  `land_at_entry` under 0.1 s. Name both numbers before and after in the report.
- `promptpotter/` nets negative over the chain, the full gate is green, every leg reads UNMOVED, and the digests are
  equal at base and tip.

**Owns:**
- `infrastructure/store/{io,read_model,root}.py`, `infrastructure/producer_lock.py`, `maintenance/landing_key.py`
  and its new data file, and `scripts/build_specs.py`.
- In shared files, only these lines: `infrastructure/data_root.py:24,329`; `config/paths.py:78`;
  `maintenance/landing.py:615,667`; `scripts/offline_run.py::traced`; the gate probe's `reads`; `pyproject.toml`'s
  package data.

**Not yours:** b9-selection runs beside you. It owns `config/paths.py:124`, `offline_run.py:459–471`,
`landing.py:142,152,509` and every `select_optimizer` and install-reader line. Leave `stores.py` too: b9-exhibit
narrows it.

**Data.** The `landing key` CACHE files under the install cache are dropped by the landing, which names them. No
SURVIVOR shape changes.
