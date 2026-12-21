# r03b: a waiter is told by the kernel: of a write, of a key let go, of a death

`briefs/common.md` binds you; this brief wins where the two differ.

**ROOT R03** (`docs/specs/code-debt-cleanup.md` § R03): every holder is a job; one admission gate per jobs dir. Three
links, one commit each, in order. Link 1 lands even if you stop after it.
- **Model: Opus.** Chain id `r03b`. Push `wip/r03b`, `arc/r03b` and `out/r03b-report` alone. No paid call, no new test.
- **BASE: `fb75fbfde`** or a later `origin/release/next`. Re-find each cite by its symbol.
- **Chain b1b2 runs beside you.** Two files are SHARED: `application/scoring/walk.py` (`_claim_cell` and its helper `_taken`
  are yours, every other def is b1b2's) and `docs/specs/code-debt-cleanup.md` (yours: R03's lines and one Re-test of R07).
  Never edit its other files: `domain/scoring*`, the rest of `application/scoring/`, `store/campaign_store.py`,
  `maintenance/steps.py`, the generated contract files, `landing_key.json`, `complexity_ledger.py`'s `BASELINE`.

**WAITS-ON** (any false: stop, build nothing, say which):

| Check at BASE | Must print |
|---|---|
| `git grep -c "fcntl.lockf(" -- promptpotter/infrastructure/store/io.py` | 2 |
| `git grep -c "def _bells(" -- promptpotter/infrastructure/store/io.py` | 1 |
| `git grep -nE "^ +ring,$" -- promptpotter scripts tests` | one line, in `read_model.py` |
| `git grep -nE "_taken\(" -- promptpotter/application/scoring` | three lines, all in `walk.py`: the def, two calls |

## Symptoms
1. **Two runs on one bench hang each other (Linux).** A key's byte is a POSIX record lock, which belongs to the process. The
   kernel refuses a wait it reads as a cycle between two processes (`OSError 35`, `EDEADLK`), though two unrelated threads
   wait. The watch thread dies and its cell waits for ever. The same refusal can fail an archive append of a paid answer.
2. **One dead claimant wakes one waiter of several.** `KeyedLocks.watched` is armed once a wait.
3. **A press rings no run in another `/tmp`.** The units set `PrivateTmp`, `verb.sh` runs each verb in a unit of its own,
   and a run outlives a restart of its API (`KillMode=process`), whose next start has a new `/tmp`.
4. **A machine slot is held for its process's life** when its wait is cancelled in the loop turn that hands it over.
5. **A killed job's END is filed by a clock:** the server's 900 s tick or the next launch. A head-to-head's next arm, the
   terminal, an MCP task and the queue behind the dead job's slot all wait for it.

## Link 1: a key's lock is its open file's
In the POSIX half of `io.py`, `_lock_at` and `_unlock_at` go through one helper. macOS keeps `lockf`, and symptom 1 with it:
say so in the report. Write the numbers: a Python built on older headers has no `fcntl.F_OFD_SETLK`.
```python
    if sys.platform == "linux":
        def _byte(fd: int, how: int, at: int) -> None:
            kind = fcntl.F_UNLCK if how == fcntl.LOCK_UN else fcntl.F_WRLCK
            fcntl.fcntl(fd, 38 if how == fcntl.LOCK_EX else 37, struct.pack("hhqqi4x", kind, os.SEEK_SET, at, 1, 0))
    else:
        def _byte(fd: int, how: int, at: int) -> None:
            fcntl.lockf(fd, how, 1, at)
```
- `_byte`'s docstring says why: the open file's lock has no such refusal. `KeyedLocks`' docstring ("POSIX's record lock is
  the process's") and the comment above `_lock_at` are now true off Linux alone.
- It excludes a record lock of the release before, in both orders (printed), so a run left live is safe.
- `infrastructure/CLAUDE.md:7` caps lines naming `fcntl` at 10, and `io.py` stands at 10. Raise that cap in this commit to
  what `io.py` then counts (13 in the prototype), and again in link 3 (14).

## Link 2: the kernel tells a log's waiter, and hands a key over
**D1. The kernel tells the waiter; the writer rings nobody.** A wait listens to its subject's directory, so a writer in any
unit, user or release wakes it. Nothing is filed, so a killed waiter leaves nothing.
**D2. One listener a process.** `_WAITS: dict[Hashable, set[tuple[str, Callable[[], object]]]]` maps what is listened to onto
its waits: the name each waits on and what wakes it. `_wake(at, name="")` copies them under `_WAITS_LOCK` and calls them
outside it. An empty name wakes every wait at `at`; `at=None` wakes every wait there is.

**D3. `rung_until(take, *subjects: Path)` listens before EVERY read,** so no write falls between and a directory made anew is
found. Each turn: under `_WAITS_LOCK`, for each subject, `place = _created(subject, partial(_listen, subject))`, then file
`(subject.name, woken)` at `place`; then `take()`, returned where it answers; then `await rung.wait()` and `rung.clear()`.
- `woken` is `loop.call_soon_threadsafe(rung.set)` with `RuntimeError` suppressed. Unsuppressed, one closed loop kills the one
  thread that wakes every wait of the process (printed).
- The exit discards its rows and `_unlisten`s an emptied place under ONE hold of `_WAITS_LOCK`.
- `take` writes nothing in a subject's directory, or it wakes itself (Windows: 703 reads in 2 s). Say it in the docstring.
- `_created` makes the log's directory, so a wait on a deleted account's log puts its tree back, as an append does today.
  Accepted: that is R07's row on the workspace anchor. Add "or a wait on its log" to that row's Re-test.

**D4. The platform halves:** `_listen(subject) -> Hashable` (asked again, it answers the same place and opens nothing) and
`_unlisten(place)`. A refused listen raises its `OSError`: no fallback, no poll.
- **Linux** (yours to prove): `ctypes.CDLL(None, use_errno=True)`; one `inotify_init1(0o2000000)` (close on exec) and one daemon
  thread from the first wait; `inotify_add_watch(fd, parent, 0x8 | 0x80)` (closed after a write, moved in). The place is the `wd`.
  Raise `OSError(errno, "inotify: …", path)`, so `_created` reads `FileNotFoundError` and a full watch table is not read as a full
  disk. An event (`struct "iIII"`, then its name) with `wd` -1 calls `_wake(None)`. A reader that ends on any error empties its
  handle and calls `_wake(None)`: each wait listens anew or raises. Removing a watch the kernel dropped is no error.
- **macOS**: `select.kqueue`, `EVFILT_VNODE` on the subject, or on its directory until the file is there; one deleted or renamed
  is opened anew at the next read. Nobody can run it: keep it under 25 lines and say so in the report.
- **Windows** (it ran on the lead's desk; you cannot run it, so take it as it stands; `ctypes` is now a top import):
```python
    _kernel32.FindFirstChangeNotificationW.restype = _kernel32.CreateEventW.restype = ctypes.c_void_p
    _kernel32.FindFirstChangeNotificationW.argtypes = (ctypes.c_wchar_p, ctypes.c_int, ctypes.c_uint32)
    _kernel32.CreateEventW.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)
    _by_handles = (ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p), ctypes.c_int, ctypes.c_uint32)
    _kernel32.WaitForMultipleObjects.argtypes = _by_handles
    for _by_handle in ("FindNextChangeNotification", "FindCloseChangeNotification", "SetEvent", "CloseHandle"):
        getattr(_kernel32, _by_handle).argtypes = (ctypes.c_void_p,)
    # Each directory this process listens to, and the event that ends it.
    _LISTENING: dict[str, int] = {}
    def _listen(subject: Path) -> str:
        """Its directory, told of each file named, sized or written there and never which: a write is told as its
        handle closes. Its handle lets the directory be deleted or moved, never one above it moved."""
        at = os.path.normcase(directory := long_form(subject.parent))
        if at in _LISTENING:
            return at
        named, sized, written, forever = 0x1, 0x8, 0x10, 0xFFFFFFFF
        told = _kernel32.FindFirstChangeNotificationW(directory, False, named | sized | written)
        if told in (None, ctypes.c_void_p(-1).value):
            raise ctypes.WinError(ctypes.get_last_error())
        ended = _LISTENING[at] = _kernel32.CreateEventW(None, True, False, None)
        def hear() -> None:
            both = (ctypes.c_void_p * 2)(ended, told)
            while _kernel32.WaitForMultipleObjects(2, both, False, forever) == 1:
                if not (again := _kernel32.FindNextChangeNotification(told)):
                    with _WAITS_LOCK:
                        if _LISTENING.get(at) == ended:
                            del _LISTENING[at]
                _wake(at)
                if not again:
                    break
            _kernel32.FindCloseChangeNotification(told)
            _kernel32.CloseHandle(ended)
        threading.Thread(target=hear, name="listening", daemon=True).start()
        return at
    def _unlisten(at: Hashable) -> None:
        if (ended := _LISTENING.pop(str(at), None)) is not None:
            _kernel32.SetEvent(ended)
```
**D5. A key is handed over, never watched.** Two generics in `io.py`:
- `async _first_handed[T](takes: dict[str, Callable[[], T]], drop: Callable[[T], object]) -> T`: `await_lock`'s waiting half,
  over `_handing`. A hold nobody took would stand for its process's life, so `drop` gets it in each case: `first` is already
  done; its loop is closed; and **the wait is cancelled in the turn that handed it** (`await first` raises `CancelledError`
  while `first` holds a result: symptom 4). `_first` goes.
- `async handed_unless[T: HeldLock | KeyHold](handed: Coroutine[Any, Any, T], stopped, *subjects) -> T | None`: *handed* beside
  `rung_until(lambda: stopped() or None, *subjects)`; ``None`` where the stop comes first, plain `await handed` with no subject.
  Cancelled itself, it releases what *handed* got. A refused listen raises: no fault reads as a stop.
- `KeyedLocks.once_free(key) -> KeyHold` is `_first_handed` over `self.take(key, wait_s=math.inf)`.
  `ReplayFeed.claim_once_free(sample_key)` calls it.
- **`walk.py::_claim_cell`**: where `feed.claim` answers ``None``, inside today's `heartbeat`, `claim = await
  handed_unless(feed.claim_once_free(sample.key), control.pause_requested, *control.rung_by)`; ``None`` raises today's
  `CancelledError("claim wait aborted by a pause")`. Then `_taken`'s advance and replay, folded in, under the claim held either
  way: a row releases it, no row returns it, a raise releases it.
- **`backend.py::MachineSlots._wait`**: `await_lock(…)` through `handed_unless`, awaited alone where `run_scope().pause` is
  ``None``; `report_throttle_stall` and the "machine-slot wait aborted" message stay.

**Deleted here:** `_bells`, `ring`, `_file_bell`, `_unfile`, `watched`, `claim_rung`, `_taken`, the `Client`/`Listener` and
`hashlib` imports, and `Log.append`'s ring with its import.

## Link 3: a job's death files its END
**D6.** `io.py`: `async await_free(path) -> None` returns once nobody holds *path*. Its thread opens the file `O_RDONLY`
(`FileNotFoundError`: nobody holds it), waits on it SHARED, closes it. Never `_take`: that makes a retired producer's file
again, and its exclusive hold reads to `probe_lock` as a producer alive. POSIX: `fcntl.flock(fd, fcntl.LOCK_SH)`. Windows: give
`_lock_at` a `shared: bool = False` whose flags are `(0 if shared else exclusive) | (0 if block else at_once)`, then `_unlock`.
**D7.** `application/jobs/reaper.py`, `DEATHS_STEP = "deaths"` beside its other steps. The filer is the whole `sweep`, not
`reap_orphans` alone: it ends the cycle before the job, and a head-to-head's exit code reads that stop. Docstrings are yours.
```python
async def sweep_deaths(root: Root) -> None:
    def holding(box: Box) -> set[str]:
        # One queued with its ask filed waits on disk for any process (`holders.py::in_flight`).
        return {job.producer_id for job in box.jobs.values() if not job.released and job.job_id not in box.asks}
    async def outlive(producer_id: str) -> None:
        await await_free(producer_path(root.jobs_dir, producer_id))
        if producer_id in holding(read_box(root.jobs_dir)):
            await asyncio.to_thread(sweep, root)
    await asyncio.to_thread(recorded, root, DEATHS_STEP, list)
    waited, jobs = {await asyncio.to_thread(this_producer, root.jobs_dir), ""}, JobRegistry.attach(root.jobs_dir)
    try:
        async with asyncio.TaskGroup() as deaths:
            while True:
                for producer_id in await jobs.until(lambda box: holding(box) - waited or None):
                    waited.add(producer_id)
                    deaths.create_task(outlive(producer_id))
    except* Exception as faults:  # noqa: BLE001
        said = [fault_said(fault)[0] for fault in faults.exceptions]
        await asyncio.to_thread(recorded, root, DEATHS_STEP, lambda: said)
```
- An adoption is a box line, so its new producer is waited on too. Each producer is waited out ONCE: a job its sweep leaves
  standing (a line nobody can read) is the next sweep's, never a spin. Its fault stands in `machine-status`.
- `deaths_swept(root)`, an `@asynccontextmanager`, runs it as a task for its span. It stands in four places: `main.py::lifespan`
  beside `MCP_DOOR.running()`, `presentation/mcp/server.py::serve_stdio`, and around the two `until` waits
  (`launching.py::_arm_turn`, `cli/commands/launch.py::cmd_head_to_head`). `JobRegistry.until` keeps its body.
- Words now false: `reap_orphans`' "which no reader waits on"; `until`'s docstring (its waiter stands inside `deaths_swept`);
  `periodic_sweep`'s "the reclaim waits a tick" (a dead producer that left a job is not left to it).
- Windows alone: a waiter's open handle can refuse a clean exit's unlink, so a token file stays until the next sweep.

**The other waits**, re-checked in your census (a caller added since is a row of your report, never a stop):
`round.py::hold_for_operator`, `turns.py::wait`: an operator's command, no holder. `spend_book.py::until_moved`: its own process's
holds. `dispatcher.py::_settled`: reads a dead filer at its first read. `host_surface.py::_task_result`: link 3's END wakes it.

## Docs, in the link that makes each true
- `infrastructure/CLAUDE.md:8` (link 2): the kernel tells a log's waiter and hands a key over. Three rules: a waited log's writer
  opens and closes per call (Linux hears the close alone), a `take` writes nothing beside its subject, one local filesystem.
- `docs/developer/offline-run.md:34` (link 2): cite `io.py::_wake` in place of `io.py::ring`'s bell.
- `application/CLAUDE.md:67` (link 3): the sweep that releases a dead producer's job runs at its death (`reaper.py::deaths_swept`).
- `code-debt-cleanup.md` (link 2): delete R03's one row; its table line, heading paragraph and file list drop `ring` and say
  "0 rows". The lander sets the status word. File no row for symptoms 1, 4 or 5: this chain closes them. Only if you stop
  before link 3, file symptom 5 as R03's one row, its Re-test: kill an arm, and the next one mints with no sweep.

## Probes at the tip
- `git grep -nE "multiprocessing|gettempdir|Listener|_bells|_file_bell|_unfile" -- promptpotter/infrastructure/store/io.py`: nothing.
- `git grep -nE "claim_rung|\.watched\b|io\.py::ring" -- promptpotter docs` and `git grep -n "_taken(" -- promptpotter/application/scoring`: nothing.
- `git diff --name-only <your BASE> -- scripts tests '*.generated.json' '*landing_key.json'`: nothing.
- `mypy` on `io.py` under `--platform linux`, `win32` and `darwin`: clean at each link.

## Proof (throwaway scripts, never committed; printed at BASE and after each link)
Each process first calls `io.open_home(home)` and `io.complete_durable(("none",))`; A to C run the real code by import.
**Run A and B TEN times each on Linux; one lost waiter in one run is red.** "Lost" is not handed its key in 8 s.

| | Scene | BASE | Link 1 | Link 2 and tip |
|---|---|---|---|---|
| A | crossed: two processes, each holds two `KeyedLocks` keys and waits for the other's two; 1 s later each lets go | 2 of 4, ten times | 4 of 4, ten times | 4 of 4 |
| B | killed: a child holds a key; 3 waiters in each of two processes; the child is killed; each waiter holds the key 0.1 s | 1 or 2 of 6 | the same: link 2's | 6 of 6, ten times |
| C | `_claim_cell` (a stub feed over a real `KeyedLocks`) and `MachineSlots._wait`: handed; paused; cancelled; cancelled in the turn it is handed (block the loop while the holder lets go, then cancel) | the slot stays held after the last | the same | each hold free after, `_WAITS` empty |
| D | one waits on a log; a child under another `TMPDIR` appends with `Log.append`; the same with BASE's code writing | never in 5 s | the same | woken, both |
| E | 200 waits on one log, 2 s idle, one append | print it | print it | 200 idle reads, one `inotify` in `/proc/self/fd`, all woken |
| F | a wait whose loop is closed, an append, then a second loop's wait | print it | print it | the second is woken |

Link 3, BASE against tip, each process with its own `Root`; the waiters call `until(job.released)`, at the tip inside `deaths_swept`:

| | Scene | BASE | Tip |
|---|---|---|---|
| G | a child asks a job (`JobRegistry.create`) and is killed; 3 waiting processes; a thread probes `producer_alive` throughout | never, in 8 s | each ended, at most 1 sweep each; the dead producer never read alive again; its file gone |
| H | the child releases its job and exits | ended | ended, 0 sweeps, no file made again |
| I | a second child adopts the job; the asker is killed, then the adopter | never | still waits after the first, ended after the second |
| J | nobody waits; one process runs `sweep_deaths` | never | ended |
| K | the job has a line no fold takes, naming a live producer; its own producer is killed | 0 sweeps | 1 sweep in 4 s, no spin |

No new test: a lost wake hangs a run in plain sight. `test_a_keyed_lock_excludes_another_process_until_its_holder_dies` stays green.

## Stop-if
- A decision, a request or a digest of an offline leg moves, and a rebuild of the same tree moves it again.
- A `take` that `rung_until` runs reads `stamp_of`, or an offline script or a test needs an edit: name it.
- A wake still needs a timeout, a retry or a poll: name the lost write.
- `_created` refuses a directory the offline build waits on: print the caller and the path.
- `surface-ledger` raises a row other than `package_lines`. That one rises by about 145, plus the macOS half, in any correct
  build: no stop, and never edit `BASELINE`. The lander does.

## Lander's desk
Windows: scenes A to K and the full gate. WSL (`wsl -d Ubuntu -e bash units.sh /mnt/c/<worktree>`): two units under the box's own
hardening, one store, the tip's code. BASE printed `TimeoutError`; the prototype printed two `/tmp` inodes and `woken`.
```bash
W=$1; H=/var/lib/r03b-units; P=/root/pp/.venv/bin/python; rm -rf $H; mkdir -p $H/jobs $H/t
$P - "$W" $H/t <<'PY'
import re, sys; from pathlib import Path  # WSL's Python is older than the tree's: a copy is respelled for it
for file in Path(sys.argv[1], "promptpotter").rglob("*.py"):
    at = Path(sys.argv[2]) / file.relative_to(sys.argv[1]); at.parent.mkdir(parents=True, exist_ok=True)
    said = re.sub(r"^(\s*except )([\w.]+(?:, [\w.]+)+):", r"\1(\2):", file.read_text("utf-8"), flags=re.M)
    at.write_text(said if at.name == "__init__.py" else "from __future__ import annotations\n" + said, "utf-8")
PY
cat > $H/wait.py <<'PY'
import asyncio, os, sys, time; from pathlib import Path
from promptpotter.infrastructure.store import io
home = Path(sys.argv[1]); log = home / "jobs/box.jsonl"; io.open_home(home); io.complete_durable(("none",))
print(sys.argv[2], "/tmp", os.stat("/tmp").st_ino, flush=True)
if sys.argv[2] == "append": io.append_line(log, b"{}"); hasattr(io, "ring") and io.ring(log); sys.exit()
asyncio.run(asyncio.wait_for(io.rung_until(lambda: log.exists() or None, log), 10)); print("woken")
PY
source <(tr -d '\r' < "$W/deploy-linux/hardening.sh"); props=(-E PYTHONPATH=$H/t)
while IFS= read -r line; do [[ -z $line || $line == \#* ]] || props+=(-p "$line"); done < <(unit_hardening $H)
unit() { systemd-run --quiet --wait --pipe --collect --unit="$1" "${props[@]}" $P $H/wait.py $H "$2"; }
unit r03bw wait & sleep 4; unit r03ba append; wait; rm -rf $H
```
**After the deploy**: a run started before it stays deaf to later presses, and no code can reach it. SELinux on the box enforces,
and its units run as `unconfined_service_t` (read 12-21), which the policy does not hold back; 128 `inotify` instances a user.

## Report (`report.md` on `out/r03b-report`, at most 300 words, its tables not counted)
Both proof tables as printed, the probes, the other waits re-checked, `package_lines` at BASE and tip, what nobody ran (macOS),
and one CHANGELOG line a link, link 1's being: two runs on one bench no longer stall each other.
