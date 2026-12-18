# r29c2: an interrupt lands where every scheduling reaches, and a served stamp ranks by its root

**ROOT:** R29 in `docs/specs/code-debt-cleanup.md`: "The offline world owns its clock and order and has a door for every
fact; no test seats a record by hand". The chain also closes one R30 row ("The gate and the suite cost only what they
guard: a check keys on the blobs it reads ..."), because its file is disjoint from B1's set and it pushes green alone.

Today a Ctrl+C leg's derived files depend on how fast the machine files the pause:
- `capo/interrupted` raises its SIGINT at cell 25 inside round 1's walk (`offline_world.py::FakeBackend.matches`).
- The CLI's first press (`presentation/cli/commands/launch.py::_ctrl_c`) schedules a `stop()` task on the run's own
  loop. That task files `PauseCyclePayload` through `CommandDispatcher.dispatch`, which takes about seven
  `asyncio.to_thread` hops before the pause stands on the command log.
- During those hops the walk keeps landing cells. So the cells the walk has taken when it reads `pause_requested()`,
  and the sure cells `phase_exit` banks, depend on thread timing.
- The derived `samples.cached`, `vs_reference.b.bought`, `launches_unreplayed` and `readout.log` therefore move
  between builds of one tree.
- Every chain since r30k reported this as noise beside its own `--against`: evj 5→4 cached and 15→16 bought; r21d2
  bought 17/16/17 and 15/17; eva 15/17/17; r16j, r21c and r21d cached 3 vs 4.

Link 1 makes the interrupt land at a point every scheduling reaches identically. From the press until the run reads
its pause, the world answers no cell. It wakes on the command log's ring, with no clock. Link 2 ranks a served stamp
by the root it was read off, never by the wall time of the build that wrote it.

**FILE SET** (every file this chain edits; each link's hunk names its lines, and § Census names every holder of what
it touches):
- `scripts/offline_world.py`:
  - one import;
  - the `INTERRUPT_AT_CELL` comment;
  - `FakeBackend.__init__`'s `acting` comment;
  - `FakeBackend.respond`, one condition and one comment line;
  - `FakeBackend.matches`' interrupt lines;
  - one new module function, `_until_paused`, between `_acted` and `_never`.
- `scripts/build_ts_types.py`: `_Held` (its docstring and `__init__`) and `served_values`' read loop and its `_Held`
  call.

**ROWS IT DISSOLVES:**
- R29 "A terminal leg's derived files race its interrupt" (r30k, 12-17).
- R30 "`served-values` ranks stamps across two entries by wall time" (r30k, 12-17).

§ Rows left names every other R29/R30 row and why it waits.

## House rules
**Model: Opus.** Two links, one commit each, link 1 first. Each link pushes green alone.

**BASE: `ef9b0bda2` or later.** That is evj's landing on `origin/release/next`: `origin/arc/evj` `ba3e1a6b1` plus the
lander's doc rows and its `scripts/metering.py` cap re-read. After a fresh fetch, record the sha of
`origin/release/next` at claim and use it everywhere `<BASE>` appears.
- Every `file:line` below was read at `ba3e1a6b1`. The landing touches neither file in § FILE SET, so the lines
  should hold. **Cite defs; recount every line and count at your base.**
- `briefs/common.md` binds you. Where this brief differs, this brief wins. **It differs:**

1. **Link 1 is a HOLDOUT change** (`tests/CLAUDE.md` § The holdout). common.md's "THE HOLDOUT IS NOT YOURS" is for code
   chains; you write the world's interrupt.
   - You edit **no file under `promptpotter/`, `webapp/`, `examples/`, `tests/` or `docs/`**.
   - You also leave `CHANGELOG.md`, `scripts/gate.py`, `scripts/gatehouse/`, `scripts/leg_store.py` and
     **`scripts/offline_run.py`** untouched. The last is in B1's set, and r16h's and B1's lander patches anchor on it.
   - Doc and ledger lines ride your report, verbatim.
2. **No new test.** The proof of link 1 is the leg itself: built repeatedly with the dispatch stretched, every build
   equal (§ Link 1, First step). The proof of link 2 is the `served-values` check, read on both build orders of two
   stored entries (§ Link 2). No `Invariant`, no fact.
3. **Trialled by hand at brief time, $0.** Both hunks were laid on a scratch copy of `ba3e1a6b1` and measured
   (§ Expected). **Your first step per link is still the trial on your own code,** with the Stops listed. Every reading
   that is not a Stop is reported beside the brief-time one, and you go on.
4. **Keys move as § Keys says, and only so.** `WORLD` stays `"5"`.
5. **$0.** No paid call, no installs. The co-author line names the model you run as. No xdist, no WSL gate.
6. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree, whatever `common.md` § Proof says.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop; each command as written):
- `git grep -c -E "_until_paused|rung_until" origin/release/next -- scripts/offline_world.py` prints nothing at
  `ba3e1a6b1`.
- `git grep -c -E "root_of|rooted" origin/release/next -- scripts/build_ts_types.py` prints nothing at `ba3e1a6b1`.

**A FRESH BUILD:**
- `git fetch origin && git checkout -B arc/r29c2 <BASE>`. If `origin/wip/r29c2` exists, continue from it (read its
  `git log` and `git show` first).
- ENV as `common.md`. Push only `wip/r29c2`, `arc/r29c2` and `out/r29c2-report`. Never `scn/`, `main` or
  `release/next`.
- Push `wip/r29c2` after every commit, and make a `wip:` commit at least every ~20 minutes.

**Each link ends** with:
- its trial's readings printed;
- `python scripts/gate.py --changed` green;
- one commit whose body names `r29c2` and the row it closes;
- `git push origin HEAD:refs/heads/wip/r29c2`.

The chain ends with the tip proof of § Keys and `git push origin HEAD:refs/heads/arc/r29c2`.

**WAITS-ON** (content checks at `<BASE>`, each `git grep -c -F "<text>" <BASE> -- <path>`). The first two guards print
1 only once evj has landed. If any guard is false, stop, build nothing, and say which.

| Guard | Text | Path | Must print (at `ba3e1a6b1`) |
|---|---|---|---|
| evj landed: its read-apart constant | `READ_APART_EVERY = 12` | `scripts/offline_world.py` | 1 |
| evj landed: its judges' legs | `SHIPPED_JUDGES = (` | `scripts/offline_run.py` | 1 |
| the interrupt as written | `if self.cells == INTERRUPT_AT_CELL:` | `scripts/offline_world.py` | 1 |
| the cell's synchronous answer | `if not lag and hook is None:` | same | 1 |
| the act every answer waits on | `self.acting: asyncio.Future[None] \| None = None` | same | 1 |
| the run's scope, imported | `from promptpotter.infrastructure.run_scope import run_scope` | same | 1 |
| the world's version | `WORLD = "5"` | same | 1 |
| the pause handle's read | `def pause_requested(self) -> bool: ...` | `promptpotter/domain/run_handles.py` | 1 |
| its doorbell | `def rung_by(self) -> tuple[Path, ...]: ...` | same | 1 |
| the clock-free wait | `async def rung_until[T](take: Callable[[], T \| None], *subjects: Path) -> T:` | `promptpotter/infrastructure/store/io.py` | 1 |
| the CLI's first press | `loop.call_soon_threadsafe(lambda: asked.add(loop.create_task(stop())))` | `promptpotter/presentation/cli/commands/launch.py` | 1 |
| the stamps by wall time | `stamps = sorted(set(_STAMP.findall(text)))` | `scripts/build_ts_types.py` | 1 |
| `_Held` read off one text | `held = _Held(json.dumps(picked, ensure_ascii=False))` | same | 1 |
| the legs' counts | `INTERRUPTED = {1: "interrupted", 2: "interrupted-twice"}` | `scripts/offline_run.py` | 1 |

(Grep the table's `\|` as a plain `|`.)

- **BASE green:** run `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
  `capo/interrupted` and `interrupted/new` may read a moved derived `cached` across builds: that is this chain's row.
  Any other red at base stops you, named.
- **Print, never assume:**
  - `--digests`;
  - `promptpotter/assets/behaviour_keys.json`'s `world` and each fingerprint;
  - `promptpotter/infrastructure/landing_key.json`'s `key`;
  - `served_contract.py::SERVED_CONTRACT`;
  - `sha256sum webapp/lib/served-values.generated.ts`.

**RUNS BESIDE (the holdout lane, serial; you wait on evj alone).**

The lane lands r29c2 link 1 first, then B1's lander patch, then the later links' legs (B2, C1, E1, E2), r22g's and
r24g's hunks, and **r19d last, before F**. Brief-time checks on this layout:
- **`r16h-holdout.patch`** (`offline_world.py`: a constant near `:340`, `FakeBackend.__init__` `:853-871`,
  `declared`, `matches`' web dict near `:989`; and **`offline_run.py::Knobs.world` `:933`**).
  - `git apply --check` passes before and after link 1, alone and in series with r21d's, in every order.
  - Your `__init__` edit is the `acting` comment alone. Your `matches` edit is its first lines alone.
- **`r21d-holdout.patch`** (`offline_world.py` imports `:38-44`, `_priced`, `openrouter_endpoints`).
  - Passes the same checks.
  - Your import is one line after `run_scope`'s (`:59`), clear of its hunk.
  - r21d2's landing still needs this patch. Its package moves `compute_usd` and `default_routes` to take `home`,
    while the world at `:290` and `:1084` calls the old form. Name it in the report if your base holds it.
- **B1's lander patch** (`offline_run.py:181`, `:3398`) and **r16h's `:933` hunk**: you touch no line of
  `offline_run.py`.
- **r24g** shares both of your files, at other defs:
  - in `offline_world.py`, `served_reads` (`:1424`);
  - in `build_ts_types.py`, the cycle-path grammar (`_emit_cycle_path_grammar`, lines near `:19`, `:547`, `:602-605`,
    `:641`).
  - You touch neither. Its patch lands after you and is re-cut on your tip where a line shifts.
- **r18f** touches none of your files.

## What this chain decides (final)
- **D1. The press stays where it is; the world holds what follows it.**
  - The SIGINT still lands at cell 25 inside round 1's walk. That is the leg's purpose: a Ctrl+C with cells out.
  - What varied is how many cells land between the press and the pause standing. After raising the SIGINT, `matches`
    sets `self.acting` to `_until_paused()`, the same act every lagged or hooked cell already awaits (`respond`, the
    `asyncio.shield(self.acting)` wait). It is reused: no new attribute, no new flag.
  - A cell with no lag and no hook answered synchronously and so skipped that wait. It now takes the waiting path
    while `self.acting` is set (`if not lag and hook is None and self.acting is None:`).
- **D2. Woken by the command log's ring, with no clock:**
  ```python
  rung_until(lambda: pause.pause_requested() or None, *pause.rung_by)
  ```
  - The pause is `run_scope().pause`, the run's `PauseHandle`. `tests/edges/test_pass_cancel.py:53` reads it the same
    way, and `offline_run.py:1131` already waits on `rung_until`.
  - Rejected: a `sleep(0)` poll, a busy loop whose turn count is itself scheduling; and a wall timeout, which is a
    clock in the world.
- **D3. Not `_acted`'s blocking form.** `_acted` runs an act whole in a loop of its own while the run's loop is
  blocked. The pause's `stop()` task runs on the run's own loop, so blocking it deadlocks.
- **D4. Not a canon cut.** Dropping `cached` or `bought` from the derived canon would hide the race behind the
  gate's reader, a patch. The ledger names the world as the root.
- **D5. Laid only where `interrupts > 0`** (`if self.cells == INTERRUPT_AT_CELL and self.interrupts:`).
  - Every straight leg, the nested L4 leg and every `resume` is answered as today.
  - With two SIGINTs, the second raises `KeyboardInterrupt` inside the raise loop, so the hold is never laid and
    `interrupted-twice` stays as it is.
  - Where an act completed earlier in a hooked leg, `self.acting` stays a done future. A no-lag cell then takes
    `answered()`, which yields no loop turn: `shield` of a done future returns it, and awaiting a done future does
    not yield. Its answer and order are unchanged. **This is by reading.** The legs it reaches are those whose
    `before_answer` was cleared (`offline_run.py::stepped`) after an act stood, e.g. the `--pause-in-walk` resumed
    ones. No hooked leg was built at brief time, so the tip's `--against` is the proof, and a move there is a Stop.
- **D6. A refused pause now parks `new`, and that is accepted.**
  - `_ctrl_c` prints a refusal to stderr and "the run goes on". With the hold, nothing lands after the press, so the
    child waits.
  - Nothing caps a terminal child: `offline_run.py::terminal`'s `subprocess.run` has no timeout, and
    `.github/workflows/ci.yml` names no `timeout-minutes`.
  - No clock is added. A refused Ctrl+C pause is the defect this leg exists to catch, and its words land in
    `new.log`. By reading `_ctrl_c` (not measured), at base such a run goes on to its end, so the leg's exit-130 fact
    reads red. After the link it reads as a hang naming its refusal in the log.
  - § Stop-ifs holds the reading.
- **D7. A served stamp ranks by the first root holding a value that carries it, then by its time.**
  - `served_values` records, per served type, the index of the root its value was first read off (`rooted`).
    `_Held` ranks each stamp by the least such index among the values carrying it, then by time.
  - The straight root's stamps (copied whole into the nested root) all rank first, and the nested L4 campaign's
    after them. Neither entry's build time ranks the other's stamps.
  - A cold build already orders them that way, so the committed `served-values.generated.ts` regenerates unchanged.
  - Minted ids keep their first-met order.
  - Rejected: first-met order for stamps, which re-spells today's committed file (in B1's set); and keying the
    generated file on a hash of its roots, which is wider than the row.

## Census (holders at `ba3e1a6b1`; print each at your base, and any new hit)
1. `.acting`: `offline_world.py:858`, `:945-946`, `:949`; `offline_run.py:1007-1008` (`stepped` awaits a standing
   act). `before_answer`: `offline_world.py:854`, `:933`; `offline_run.py:996`, `:1002`;
   `tests/edges/test_closed_rounds.py:60`; `tests/world.py:153`.
2. `INTERRUPT_AT_CELL`: `offline_world.py:79`, `:965` only.
3. `interrupts=` (the knob's holders): `offline_run.py:2304` (`run_terminal`), `:4122`, `:4467`.
4. `raise_signal`: `offline_world.py:967`; `tests/edges/test_pass_cancel.py:87`.
5. `rung_until` callers: `offline_run.py:260`, `:1131`. The pause handle read: `tests/edges/test_pass_cancel.py:53`.
6. Names, checked free:
   - `_until_paused` has no hit in the repo.
   - `_paused` is taken (`offline_run.py:1107`, a `PauseCyclePayload` maker), so the new helper is never `_paused`.
   - `root_of` and `rooted` have no hit in `scripts/build_ts_types.py`.
7. `_Held` and `_STAMP`: `build_ts_types.py:607`, `:722-749`, `:767`. `served_values`' readers:
   `scripts/gatehouse/offline_legs.py::served_values` (`:73`), `gatehouse/graph.py:353`, `:461`, `regenerators.py:7`.
8. `tests/journeys/` readers of the legs: `test_terminal.py` and `served_leg.py:2013-2035` (`INTERRUPTED[2]` in
   `_UNREAD`/`_UNREPORTED`; `stop_as_declared` on `interrupted/new`). Neither is edited.

## Symptoms (ride the report; none is a stop)
1. **The race hides on an idle desk.** At brief time, 13 builds of `ba3e1a6b1` were all equal, 7 unloaded and 6 under
   12 CPU and disk burners. It shows only when the dispatch's thread hops are stretched (§ First step), as a loaded
   cloud runner stretches them.
2. **D6's hang:** a refused pause, or a pause filed under a path outside `rung_by`, parks `new`. In the report, name
   whether a gate-level cap on a terminal child belongs to R30 (a row under it, for the lander).
3. The stretch covers the dispatcher's hops only (`application/commands/`). Other thread hops (store writes) were not
   stretched. If one moves a derived file under the same harness, it is another row: report it, not yours.

## Link 1: an interrupt lands where every scheduling reaches (`scripts/offline_world.py`, about +19/−6)

**The hunk** (brief-time, at `ba3e1a6b1`; recount at your base):
```diff
@@ imports (after :59)
 from promptpotter.infrastructure.run_scope import run_scope
+from promptpotter.infrastructure.store.io import rung_until
 from promptpotter.infrastructure.store.root import Root
@@ :78-79
-# Past the origin's panel, inside the first round's walk.
+# Past the origin's panel, inside the first round's walk; no cell lands from it until the run reads the pause
+# its SIGINT asked (`FakeBackend.matches`).
 INTERRUPT_AT_CELL = 25
@@ FakeBackend.__init__, the comment over `self.acting` (:855-857)
-        # Where an act lets one cell land (`_acted`); the rest of the act that did, which every other cell
-        # waits on, so that cell lands alone; and the cells that landed inside each act, in order.
+        # Where an act lets one cell land (`_acted`); the rest of the act that did, or an interrupt's wait for
+        # its pause (`_until_paused`), which every other cell waits on; and the cells that landed inside each
+        # act, in order.
@@ FakeBackend.respond (:935-937)
-                # in another order than sent, the same order in every process.
+                # in another order than sent, the same order in every process; while an act holds, it waits.
                 lag = draw("lag", prompt, payload["query"]) % 4 * self.lag
-                if not lag and hook is None:
+                if not lag and hook is None and self.acting is None:
@@ FakeBackend.matches (:965-967)
-        if self.cells == INTERRUPT_AT_CELL:
+        if self.cells == INTERRUPT_AT_CELL and self.interrupts:
             for _ in range(self.interrupts):
                 signal.raise_signal(signal.SIGINT)
+            # One SIGINT files its pause through thread hops a loaded machine stretches (a second quits above): the
+            # act holds every answer until the run reads it, so no cell lands between the press and the pause.
+            self.acting = asyncio.ensure_future(_until_paused())
@@ between _acted (:1093) and _never (:1124)
+async def _until_paused() -> None:
+    """Until the run whose task asks reads its pause, woken by its command log's ring: no clock."""
+    pause = run_scope().pause
+    assert pause is not None, "an interrupt lands inside a run"
+    await rung_until(lambda: pause.pause_requested() or None, *pause.rung_by)
```
Verify the comment text against the file at your base before replacing it. Keep every line within 120 characters.

**Probes** (print before and after; "at base → target"):
- `git grep -c -E "_until_paused|rung_until" -- scripts/offline_world.py`: nothing → 5.
- `git grep -c "self.acting" -- scripts/offline_world.py`: 4 → 6.
- `git grep -c 'WORLD = "5"' -- scripts/offline_world.py`: 1 → 1.
- `git diff --stat <BASE> HEAD -- promptpotter webapp examples tests docs CHANGELOG.md scripts/gate.py scripts/gatehouse scripts/leg_store.py scripts/offline_run.py`:
  empty.
- `git apply --check` of `r16h-holdout.patch` and `r21d-holdout.patch` (from `origin/brief/wave-5:briefs/`) on your
  tip, alone and in series: both pass.

**First step: build the interrupted legs by hand, base and tip, before the gate.** The leg store is keyed by content,
so a second `offline_run.py` on one tree builds nothing. Build in scratch workspaces outside the repo, never in the
store.

Two throwaway files, never committed. The first, `slow/sitecustomize.py`, stretches the dispatcher's thread hops as a
loaded machine does:
```python
"""Under R29_DELAY (seconds), each thread hop a command dispatch takes sleeps a draw of up to that long first."""
import asyncio, os, random, sys, time
_most = float(os.environ.get("R29_DELAY") or 0)
if _most:
    _real = asyncio.to_thread
    def _to_thread(func, /, *args, **kwargs):
        if "/application/commands/" not in sys._getframe(1).f_code.co_filename.replace("\\", "/"):
            return _real(func, *args, **kwargs)
        wait = random.uniform(0, _most)
        def slow(*a, **k):
            time.sleep(wait)
            return func(*a, **k)
        return _real(slow, *args, **kwargs)
    asyncio.to_thread = _to_thread
```
The second, `trial.py <tree> <outdir> <n> [interrupts]`, runs the interrupted leg as `offline_run.py::interrupted`
does, n times, and prints each build's readings:
```python
import gzip, hashlib, json, os, subprocess, sys
from pathlib import Path
tree, out, n = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3])
k = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sys.path[:0] = [str(tree / "scripts"), str(tree)]
import offline_run as o
def terminal(at, verb, sent):
    slow = Path(__file__).resolve().parent / "slow"
    path = f"{slow}{os.pathsep}{tree}" if os.environ.get("R29_DELAY") else str(tree)
    argv = [sys.executable, str(tree / "scripts/offline_run.py"), "--child", o.CLI_HOST, f"--rounds={o.TERMINAL_ROUNDS}",
            "--rows", "200", "--bench-trigger", "at_end", f"--terminal={verb}", f"--interrupts={sent}"]
    with (at / f"{verb}.log").open("w", encoding="utf-8") as f:
        return subprocess.run(argv, cwd=at, env=o.child_env() | o.leg_env(o.data_root(at)) | {"PYTHONPATH": path},
                              stdout=f, stderr=subprocess.STDOUT).returncode
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]
out.mkdir(parents=True, exist_ok=True)
for i in range(n):
    o.interrupted(terminal, ws := out / f"run{i}", k)
    line = [i, (ws / "new.exit").read_text().strip(), (ws / "resume.exit").read_text().strip(),
            sha(ws / "derived.json"), sha(ws / "new" / "derived.json")]
    if k == 1:
        vals = json.loads(gzip.decompress((ws / "derived-values.json.gz").read_bytes()))
        (key,) = [c for c in vals if c.startswith("campaign 0")]
        r = vals[key]["dashboard.json"]["current_round"]["candidates"][0]["reading"]
        line += [r["samples"]["cached"], r["vs_reference"]["b"]["bought"], r["launches_unreplayed"]]
    print(*line, flush=True)
```
Each line prints the `new` and `resume` exits, the `derived.json` sha prefixes of the resumed and `new` legs, and,
under one SIGINT, the resume's first arm's `cached`, `bought` and `launches_unreplayed`.

These two files are condensed from the brief-time harness. As written they were only compiled and linted, never run:
the desk was released before they could be. A harness error is fixed in the harness, never a Stop. Print its first
tip line beside § Expected before trusting it.

Run each command from a scratch directory holding both files, `<base>` being a detached worktree of `<BASE>`.
1. **Base, stretched, to show the race:**
   - `R29_DELAY=0.02 python trial.py <base> b20 3`, then `R29_DELAY=0.005 python trial.py <base> b5 3`.
   - Add `R29_DELAY=0.05 ... 3` if every base build reads equal.
2. **Tip, stretched and plain:**
   - `R29_DELAY=0.02 ... t20 3`, `R29_DELAY=0.005 ... t5 3`, `R29_DELAY=0.3 ... t300 3`;
   - `python trial.py <tip> t0 2`.
   - **Pass:** all 11 tip lines equal in every field, with exits `130 0`.
3. **Twice-interrupted, base and tip:** `R29_DELAY=0.02 python trial.py <tree> w 2 2`; read the two shas.
4. **The journeys over the tip's legs.** After the gate's `offline-run` built them, run
   `python -X utf8 -m pytest tests/journeys -q -k "terminal or interrupted"`. Then run the whole `tests/journeys`
   once.

**Stops (exactly these):**
1. Any tip build whose `new` does not exit 130 or whose `resume` does not exit 0. A `new` that never exits is D6's
   hang: after five minutes, stop the build by its own process id, print `new.log`'s last lines (a refusal names
   itself), and stop.
2. Two tip builds of `interrupted` differ in either sha, or in `cached`, `bought` or `launches_unreplayed`.
3. Two tip builds of `interrupted-twice` differ in either sha, or tip and base differ on it.
4. A journey fact over `capo/interrupted`, `interrupted/new` or `interrupted-twice` reads red at the tip:
   - `tests/journeys/test_terminal.py`: exits, phase paused, slot released, `minted_config`, one `start-run` on
     resume;
   - any `served_leg.py::INVARIANTS` rule over those roots, `stop_as_declared` on `interrupted/new` among them.

   At brief time only `new.json` and `resume.json` were read against `test_terminal.py`'s asserts. The rules never
   ran over the fixed point, where `new` holds one scored cell in round 1.
5. A probe misses its target, or a hunk is needed outside § FILE SET (name it; do not write it).

**Expected** (brief-time on the desk, Windows, Python 3.14; a different count is reported, never a stop):
- **Base, plain or under load:** 13 of 13 builds equal. Exits 130/0, `derived.json` `1dedfff02fda`, `new`
  `d7a625915e4c`, cached 3, bought 17, unreplayed 20.
- **Base, stretched:**
  - 0–20 ms: cached/bought 4/16, 5/15, 4/16.
  - 0–5 ms: 3/17, 4/16, 3/17.
  - Three distinct `derived.json` shas: `1dedfff02fda`, `b2d3df75ffad`, `cea2a9e9e65a`.
  - These are the reported moves, reproduced.
- **Tip:** 11 of 11 builds equal (3 at 0–20 ms, 3 at 0–5 ms, 3 at 0–300 ms, 2 plain). Exits 130/0, `derived.json`
  `9903a23e59f9`, `new` `08e5ae405ec1`, cached 1, bought 19, unreplayed 20. In `new`, round 1 holds one scored cell
  and the archive 25 rows; the resume scores 145 cells.
- **Tip, `new.json`** (as `offline_run.py::left` files it): phase `paused`, stop reason `paused` by command
  `Ctrl+C (pause by default)`, `held: false`, `minted_config: true`, `started: 0`. **`resume.json`:** phase
  `terminal`, `rounds_budget`, `started: 1`. Both are as at base.
- **Twice-interrupted:** base and tip equal (`85e06392ec06`, `new` `39eecf5e01ed`).
- Walls were not recorded at brief time: report each build's.

## Link 2: a served stamp ranks by its root (`scripts/build_ts_types.py`, about +16/−7)

**The hunk** (brief-time; recount at your base):
```python
class _Held:
    """The run's clock and minted ids, each held at one spelling of its own shape: an id in the order first
    met, keeping its length and its short form (`root ·4b32c6`); a stamp by the first root a value holding
    it was read off (*rooted*), then by its time, so one entry's build time never ranks another's stamps."""

    def __init__(self, picked: dict[str, object], rooted: dict[str, int]) -> None:
        text = json.dumps(picked, ensure_ascii=False)
        root_of: dict[str, int] = {}
        for name, value in picked.items():
            for stamp in _STAMP.findall(json.dumps(value, ensure_ascii=False)):
                root_of[stamp] = min(root_of.get(stamp, rooted[name]), rooted[name])
        stamps = sorted(root_of, key=lambda s: (root_of[s], s))
        # ...the rest of __init__ as it stands (self.stamps, minted, self.ids)
```
and in `served_values`:
```python
    found: dict[str, object] = {}
    # The root each value was first read off, which ranks its stamps (`_Held`).
    rooted: dict[str, int] = {}
    for at, root in enumerate(roots):
        for kind, answers in served_reads(root).items():
            for value in answers:
                _first_values(answer[kind], value, found)
        rooted |= {name: at for name in found if name not in rooted}
    ...
    held = _Held(picked, rooted)
```

**Probes:**
- `git grep -c -E "root_of|rooted" -- scripts/build_ts_types.py`: nothing → 8.
- `git grep -c "sorted(set(_STAMP" -- scripts/build_ts_types.py`: 1 → nothing.
- `git diff --stat <BASE> HEAD -- webapp`: empty.

**First step: both build orders, on stored entries, read in place.**
- `python scripts/gate.py --only offline-run` leaves a straight `potter` entry and a nested entry under the clone's
  `.gate_cache/legs/{straight,nested}/potter/<key>/potter/data`. On Windows, pass each root in its `\\?\` long-path
  form, since the nested campaign paths pass 260 characters.
- Read the pairs:
  - a **same-build pair**: the straight entry and the nested entry built on one run;
  - a **swapped pair**: a straight entry built *after* a nested one it did not seed, i.e. any newer straight entry
    beside an older nested one in the store. If the store holds only one of each, build a second straight root by
    hand, in a scratch workspace: the `runleg.py` harness of
    `briefs/evj-every-shipped-judge-has-a-banked-verdict-a-leg-replays.md` § The link, First step, run as
    `python runleg.py <scratch>/s2 potter`.
- For each pair, at base and at tip, run
  `python -X utf8 scripts/build_ts_types.py --served <straight data> <nested data>` and print its last line. Restore
  the generated file after every run: `git checkout -- webapp/lib/served-values.generated.ts`.

**Stops:**
1. The tip reads `wrote` on any pair. The file is in B1's set, so link 2 never moves it: cut link 2, report the
   pair and the first moved lines, and land link 1 alone.
2. The base reads `unchanged` on the swapped pair. Then the trial did not reproduce the row: say so, and land link 2
   only on a reproduced pair.

**Expected** (brief-time, on the desk store):
- **Same-build pairs:** two read `unchanged` at base and tip. A third read `unchanged` at tip; its base read was lost
  when the store evicted its straight entry mid-trial.
- **Swapped pair** (straight built at 15:49 beside a nested entry built at 13:57): base `wrote` (40 `diff` lines, the
  first `"timestamp": "2026-01-01T00:00:03Z"` → `"…:05Z"`); tip `unchanged`.
- The `served-values` check then reads green on both build orders, which is the row's re-test.

## Stop-ifs
- Any Stop above.
- Any existing leg other than the two interrupted ones moves under `--against` (§ Keys).
- `--digests`, `behaviour_keys.json`, `landing_key.json`'s `key` or `SERVED_CONTRACT` moves.
- `WORLD` needs a bump.
- `served-values.generated.ts`'s sha moves.

## Keys (the ledger's letters)
- **L, SC, T: untouched.** No file under `promptpotter/` changes.
- **P, B: none.**
  - `--digests` reads line-equal at base and tip, and the default run prints
    `unchanged promptpotter/assets/behaviour_keys.json`.
  - **`WORLD` stays `"5"`** (D5): no straight run's or nested L4 leg's decisions or requests move.
  - A world edit re-keys every stored entry (`last_green.py::OFFLINE_RUN_READS` holds `offline_world.py`), so every
    leg rebuilds once. That is the base cost, not a move.
- **Under `python scripts/gate.py --py --web --against <BASE>` at the tip:**
  - Every leg reads `UNMOVED; derived UNMOVED` except `capo/interrupted` and `capo/interrupted/new`.
  - Those two read derived MOVED once, by design: the base side still races, the tip side holds its fixed point.
    So `equals-main` reads red on exactly these two legs. **That is not a Stop**; a red on any other leg is.
    Brief-time, against base's usual 3/17:
    - `interrupted`: `dashboard.json` (12 entries: `samples.cached` 3→1, `cached_share` 0.15→0.05, `tokens.input`
      10268→11476, `tokens.output` 6868→7676, `vs_reference.b.bought` 17→19, two samples' `cached` true→false);
      `rounds/round_0001.json` (6 entries: `folds.C1.1.cached`, its tokens, `election.vs_reference.C1.1.b.bought`,
      two sheet cells' `cached`); `readout.log`.
    - `interrupted/new`: `dashboard.json` (38 entries: `launches_unreplayed` 3→1, `own.*.n` 3→1, `own.fitness.value`
      0.333333→0.0, …) and `readout.log`.
  - Print the lines as read. Any other file moving on them is reported.
  - `interrupted-twice` reads UNMOVED.
  - After this lands, two tip builds of one tree read them UNMOVED. That is the row's re-test, and the reading every
    later chain's `--against` inherits.

## Lander's checks
1. `git diff --stat <BASE> arc/r29c2` names only § FILE SET, two commits.
2. Run `python scripts/gate.py --against <BASE>` on the desk; it reads as § Keys. Then build the tip twice (a re-keyed
   store, or the trial at `R29_DELAY=0.02`): the interrupted legs are equal.
3. On this tip, `r16h-holdout.patch`, `r21d-holdout.patch` (r21d2's landing still needs it), r24g's patch and B1's
   lander patch apply. B1's patch is untouched, since `offline_run.py` is unedited.
4. `docs/developer/offline-run.md:81` takes the report's row text: the press lands inside round 1's walk, and every
   answer is held from it until its pause stands.
5. The ledger:
   - Delete the two rows (§ ROWS IT DISSOLVES).
   - R29's head goes to "6 rows stand" and names its next chain; R30's goes to "1 row stands".
   - The clamped-cap and step-facts rows each say "Rides with: R29's next chain". Re-point them per § Rows left.
   - Add a row under R30 if the report files D6's cap.
6. Nothing to `CHANGELOG.md` (no user-facing change).

## Rows left (named, for a later chain; none is in this chain)
- **R29 "A fact the world has no door for is hand-seated"**: `test_campaign_ceiling`'s door is a limits command at a
  named cell. `domain/records/` and `application/commands/` belong to another root's chain.
- **R29 "An L4 outer cell cut in flight"**: a `Leg` row in `offline_run.py` (B1's set). Rides with wave 6.
- **R29 "An admitted loss ... CAPO under an L4 outer"**: an `l4/` knob in `offline_run.py` (B1's set).
- **R29 "Two step facts rebuild older run data"**: no step home stands at v0.9.1's key (`f61d4c9329e8295a`); 11 homes
  stand, none at that key.
  - Its root needs a home written by v0.9.1's own tree. That is an old-tree build, not small.
  - `test_step_homes.py` walks every home through every step, so a home landed now is walked by B1's appended step.
  - It goes to the first chain after B1 that owns `tests/edges/step_homes/`.
- **R29 "The offline world's call ids are masked"**: the canon is in `offline_run.py` (B1's set).
- **R29 "A crossed leg's decisions move on a treatment move"**: `optimizers/capo/members.py` (B1's set).
- **R30 "The judge holds no clamped cap"**: a leg on a granted coupon is a `Knobs` field and a `Leg` row in
  `offline_run.py` (B1's set).

## Report (`report.md` on `out/r29c2-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; BASE green; which beside-chains' patches your base holds; the census (eight classes,
  counts, new hits);
- per link, the probes and the trial: each reading beside § Expected, every Stop checked;
- the tip:
  - `--against`: UNMOVED legs with their count, the two interrupted lines with their moved entries, `interrupted-twice`;
  - `--digests` at base and tip;
  - `behaviour_keys.json` and `WORLD`;
  - the landing key and served contract unmoved;
  - `served-values.generated.ts`'s sha at base and tip;
  - the patches' `git apply --check`;
  - the tip's diff by file.

**Then:**
- each commit, with +added / −deleted;
- `test_lines` and `test_facts` before and after (no fact added);
- each trial's wall;
- what was decided in-run;
- D6: whether a terminal child's cap belongs under R30, as one ledger row's text or "none".

**Appendices:**
- **`docs/developer/offline-run.md:81`**, the row text, verbatim, the lander's.
- **Rows closed:** the two of § ROWS IT DISSOLVES, each with its re-test read. **Rows to file:** D6's, if any.
- **Symptoms:** `file:line`, symptom, suspected root.
