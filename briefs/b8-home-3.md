# b8-home-3: `Stores` holds its ledger handles (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `821b67c68`. It holds b8-home's link 1 (`821b67c68`): `store/root.py::Root`,
`Stores.root`, and `Root.from_env()` read once, at `landing.py::land_at_entry`.

**This chain is `briefs/b8-home.md`'s link 3, alone.** Read that brief's link 3 and `briefs/handle-probe.md`. Link 2
(install readers and manifest shadows) is not yours: it waits for b8-doors-2, which owns `campaign_config`.

**The Windows facts (the probe, measured on the desk):**
- A held read handle lets appends through, and it reads them.
- `os.replace` onto a held handle is refused (WinError 5), under default open and under `FILE_SHARE_DELETE` alike.
- A move of the handle's directory is refused under default open (WinError 32), and succeeds under `FILE_SHARE_DELETE`.
- A delete succeeds under both.

**Links.** Each link is one commit.
1. **`Stores` owns its ledger handles.**
   - Open them with `FILE_SHARE_DELETE` on Windows. Python's `open` never sets it, so open through
     `_winapi.CreateFile` + `msvcrt.open_osfhandle`, or `os.open` with the share flag where the stdlib exposes it.
   - Every rewrite door closes the held handle first, and goes through the `Stores` that holds it: replace,
     compaction, and a landing migration.
   - The placer and the fold snapshot read the held handle: `io.py:179,482,507` and `read_model.py:707` (re-find them
     at BASE).
2. **What the held handle replaces goes.**
   - `read_tail`'s re-open goes, and so do `_holding` and `_poll_lock`.
   - The producer token lives as long as its handle, so `offline_run.py::traced` drops `atexit._run_exitfuncs` (the
     §14 row).
   - b7-io's two stat rows (§02) ride this link if they fall out of it: one fstat names a write's version, and one
     fstat serves an append's three reads.

**Measure.** On `tests/test_archive.py::line`'s build, run cProfile before and after, and report the `_io.open`,
`read_tail` and `money_on` cumulative times. You run on Linux; Windows is proven at landing on the desk, so name every
`sys.platform == "win32"` branch you add.

**Done when:**
- `git grep -nE "def (read_tail|_holding|_poll_lock)\b" -- promptpotter` reads 0.
- `git grep -n "_run_exitfuncs" -- scripts` reads 0.
- `io.py` and `read_model.py` read no home from the environment.
- The full gate is green, every leg reads UNMOVED, and the digests are equal at base and tip.

**Owns:** `infrastructure/store/{io,read_model,stores}.py`, `infrastructure/producer_lock.py`,
`scripts/offline_run.py::traced`, and the test lines that name these.

**Not yours:** `scripts/offline_run.py::campaign_config`, `World`'s doors in `tests/world.py`, and
`tests/conftest.py::pytest_collection_modifyitems` (b8-doors-2's); `select_optimizer` and its callers (link 2);
`spend_book.py` (b8-holds landed it).

**Data.** No SURVIVOR shape changes, and nothing is wiped. A run's ledgers stay byte-identical: the handles change
how they are read, never what is written.
