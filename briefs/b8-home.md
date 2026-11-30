# b8-home: the home is a value, and `Stores` carries it and its open handles (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `2e7c212c8`.

**The design is decided.** Read `origin/brief/wave-5:briefs/recon8-out.md` § A first. It holds the classification of all
154 home-reader lines, with every file:line.

**Why.** Seven `config/paths.py` names read the home from the environment at call time, at 154 call lines. Each
reader re-decides where the install lives, and the gate's legs and tests re-point the environment by hand. Stores
built from a home it is handed, holding that home's handles, is backbone move N6.

**Links.** Each link is one commit.
1. **`Root` is the one env read.**
   - Add `infrastructure/store/root.py::Root`: the home in long form, with its derived paths and `shadow(relative,
     shipped)` as members. It also gets `Root.from_env()`, the one environment read.
   - `Stores.root` is a field. `build_stores(identity, root=…)`. `land_at_entry() -> Root`, which derives the landing
     key once and files it under that root (recon8 § A, "Landing key").
   - The 25 door lines take the door's root. The 80 in-reach lines read `stores.root` or the session's store. The 19
     `jobs_dir(default_projects_root())` test lines read `Stores.jobs_dir`.
   - `_long_root`'s cache goes, and so does `initialization/wiring.py:199`'s `stores=None` default.
   - The tests' builder `factories.py::workspace` takes the fact's root from one fixture. Count the test doors first:
     each place that sets a home today becomes one door.
2. **Install readers take the root.** These are the 18 install lines outside `io.py` and `read_model.py`: `pricing.py`,
   `capabilities.py`, `model_catalogue.py`, `grants.py`, `outbound.py`, `visit_records.py`, `free_tier.py:29`,
   `health.py:300`, `account.py:457` and `optimizer_manifest.py`'s shadows.
   - Open the link by grepping the callers of the manifest shadows under `select_optimizer`. Many of them hold no
     `Stores`, so name the carrier each one takes.
3. **Held handles.** The Windows probe answered `brief/wave-5:briefs/handle-probe.md`:
   - A held read handle lets appends through and reads them.
   - `os.replace` onto it is refused under default open and under `FILE_SHARE_DELETE` alike.
   - A move of its directory is refused under default open, and succeeds under `FILE_SHARE_DELETE`.

   So `Stores` owns its ledger handles, opened with `FILE_SHARE_DELETE` on Windows, and every rewrite door (replace,
   compaction, a landing migration) closes the held handle first and goes through the `Stores` that holds it.
   - The placer and the fold snapshot read the held handle. That covers `io.py:179,482,507` and `read_model.py:707`.
   - `read_tail`'s re-open, `_holding` and `_poll_lock` go.
   - The producer token's life becomes the handle's, so `offline_run.py::traced` drops `atexit._run_exitfuncs` (the
     §14 row).
   - b7-io's two stat rows ride this link if they fall out of it: one fstat names a write's version, and one fstat
     serves an append's three reads.

**Done when:**
- `git grep -nE "\b(user_data_root|default_projects_root|block_packs_root|free_tier_path|optimizer_manifest_path|checkin_manifest_path|env_file_path)\(" -- promptpotter scripts tests ':!promptpotter/config/paths.py'`
  reads 2, both in `settings.py` (`:105`, the import door, and the comment at `:184`). After link 3, `io.py` and
  `read_model.py` read none.
- `git grep -n "Root.from_env(" -- promptpotter` finds the package's doors only, `landing.py::land_at_entry` and
  `embedded_run.py`. If an embedded host lands, it is one door.
- `git grep -n "_run_exitfuncs" -- scripts` reads 0.
- Measure on Windows if you can; otherwise give the Linux numbers. With cProfile on
  `tests/test_archive.py::line`'s build, report `_io.open` and `read_tail` calls before and after.
- The full gate is green, and `promptpotter/` nets negative over links 1–2.

**Owns:**
- `config/paths.py` and `infrastructure/store/{root,stores,io,read_model}.py`;
- `infrastructure/producer_lock.py` and `maintenance/{landing,landing_key}.py`;
- the home-reader call lines in the 34 package files of recon8 § A;
- the home lines of `scripts/{offline_run,offline_world,gate,smoke_wheel}.py`, of `tests/world.py`, of
  `tests/conftest.py` (`:11`, `:62`) and of the 7 test files.

**Shared by line:** `tests/world.py` and `scripts/offline_run.py` with b8-doors, which owns `World`'s doors and
`campaign_config`. `runner/entry.py` with b8-holds, which owns `close_cycle`. `initialization/wiring.py` with
b8-resolved-2, which owns `:285` and `:311`. `free_tier.py` with b8-holds, which owns `:189–190`.

**Not yours:** the four code-constant names (`install_datasets_root`, `research_datasets_root`, `optimizers_root` and
`checkin_assets_root`) and their 26 lines; the `send_pacing.cache_clear()` and `BOX_KEY_FILE` re-reads (a separate
row).

**Data.** The landing key's cache moves under `Root`; name the move. No SURVIVOR shape changes. Every leg must read
UNMOVED.
