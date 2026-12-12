**It changes the deploy script in the repo; the live box is never touched by a chain.**

# r18b-deploy-wait-and-closure: a step is proven on a home its leaving code wrote; a landing waits on the key; a deploy in flight is a lock

## House rules
**BASE:** `origin/release/next`. Every file:line, count and key below was read at tree `c5cabde56` (2026-12-12):
recount every one in your census at your base. `briefs/common.md` binds you; where it differs, this brief wins.
**It differs on data:** no wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure
translator from the shapes the key it leaves wrote; a file it cannot translate refuses the landing, named.
**It differs on the ledger:** the edits named under WHAT STAYS OPEN are yours, whatever `common.md` says of it.
**WAITS-ON (content checks on your base, never a sha: history may be regrouped; each false one stops you):**
- `git grep -q "def landing_key_table" -- scripts/build_specs.py`
- `git grep -q "def write_json" -- promptpotter/application/maintenance/migration.py`
- `STEPS`' last step enters `03f23c97cd1c9e0c` and `landing_key.json`'s `key` is that, with a `kinds` table
- `git ls-files tests/edges/fork_mint_step_home | wc -l` prints 14
**Keys that move:** the LANDING key, ONCE, in link 2 (three `BOX_LINE` arms lose a field, one arm goes, one
`KINDS` row is added: one move, one step, one commit). The key you leave is `03f23c97cd1c9e0c`, the fork step's
`enters`; read `STEPS`' tail and chain after whatever landed first. Link 1 moves NO key. **No behaviour key,
`WORLD`, treatment digest, cell address, decision or request moves:** no file under `optimizers/**`, the toolkit
or `variation/` is yours; a moved one is a bug, never a regeneration.
**ROOT (R18):** a step is pure and repeatable, proven on what its leaving code wrote; a landing and a deploy wait
on nothing they do not read.
**ROWS IT DISSOLVES (two; text and Re-test at your base, ledger § R18):**
- **A step has no generic proof** (link 1). Its Re-test is rewritten in link 1's commit to the fact link 1 lands.
- **A landing waits on every live producer on another commit, whether or not the ledger shape moved** (link 2).
**WHAT STAYS OPEN, said in the ledger in your last commit:**
- R18 **A deploy moves the live tree under the running server**: its root (CI's wheel installed beside the live
  release, switched at the stop) is proven only by a deploy on the live box, which needs the operator's word. Not
  built, not re-filed. Add one sentence to it: the window this chain's lock covers shrinks to stop→start when
  that row lands. R18's heading loses "needs: a design pass…(`r18b`)"; its count and table row (`:42`) follow.
- R03 **A doorbell rings only the tmp namespace it shares**: this chain edits `interlock.py::landing_of` alone,
  never `AdmissionGate` or `store/io.py::ring`. Its "rides the first link that opens `interlock.py`" (heading
  `:151`, table `:33`) is rewritten to what it rides: the link that moves `ring`'s bells beside their subject.
**You file NO new ledger row and no new fork:** what you cannot close stops the chain on a pushed green prefix
and is said in the report, under R18.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **THE BAR:**
readability first. **Model:** Opus. Every design decision is made below; where the tree contradicts one, stop on
the green prefix and say which, never redesign. **A chain that cannot make a link's fact green stops there.**

## Link 1 [no key]. A step is proven on a home its leaving code wrote
- **Wrong:** `migration.py::steps_from` and `landing.py::walk_steps` are proven per step by hand-built facts on
  shapes built from today's files (`tests/edges/test_landing_steps.py`). The planned gate check `step-proof` was
  never built: it measured 24.8 s of gate against 0.08 s of facts removed, and nothing in the leg store maps a
  revision to its entries (`docs/operations/gate-readings.md:11`; `scripts/gatehouse/graph.py:115` still names
  it). One step has a home its leaving code wrote, as a one-off: `tests/edges/fork_mint_step_home/` (14 files).
- **The decision (one mechanism; the `--against` walk is not built, and its two mentions go):**
  - **Homes are filed by the key they were written under:** `tests/edges/step_homes/<key>/`. The fork step's
    home was written by commit `afb85e8d7` (`test_fork_mint_step.py:280`), whose key file says
    `437e5045d3700d5a`: it moves there under THAT key (`git mv`, bytes untouched; its readers in
    `tests/edges/test_fork_mint_step.py` re-pointed), so its walk also crosses the empty `fates` step. Check
    the key with `git show afb85e8d7:promptpotter/application/maintenance/landing_key.json`; another answer stops
    you.
  - **One generic fact walks every home through every step after its key** (a new
    `tests/edges/test_step_homes.py`: one function, a `for` over the directories it finds, no list beside them
    and no `parametrize`, `tests/CLAUDE.md` § Shape): on a copy, `steps_from(<home's key>, landing_key(), STEPS)`
    is walked by `walk_steps` (a home ships no stamp, so `land`/`_pending` would walk nothing; never a second
    walker); `plan_landing` proves the result (every file loads); a second walk changes no byte outside the two
    stamp files the walk itself writes (`jobs/.landed-schema`, `jobs/.stamp`) and counts nothing (twice = once,
    `translate=None` steps included).
  - **Every step with a translator, from the oldest home's key on, must bite:** some home's walk reports a
    non-zero count for it, else the fact fails naming the step: its author adds a home, written by the code at
    the key the step leaves. `tests/CLAUDE.md` gains one paragraph beside the landing rows: how (check out that
    key's commit, run the world there, commit the smallest tree the step reads), that this is every later
    L-chain's duty, and that step homes are the one exception to § Shape's "never a frozen file". Steps before
    the oldest home's key leave keys no home was written under; the fact names the oldest key, and no home is
    forged for them.
  - A home is walked by every LATER step too, so link 2's step is walked over this same home. Its
    `jobs/box.jsonl` holds 8 `asked` lines with `code_revision` (40 lines: asked, admitted, landed, started,
    ended ×8) and no `claimed`, `adopted` or `landing_closed` line: the home proves the `asked` arm and the
    untouched lines; the other three arms keep hand-built facts in `test_landing_steps.py`, said in the report.
- **What goes:** from `test_fork_mint_step.py` and `test_landing_steps.py`, each fact the generic one now states
  (twice = once, the result loads) for a step the homes cover; a fact about what a step translates TO stays.
  `gate-readings.md:11`'s struck line and `graph.py:115`'s `step-proof` clause go (the comment keeps its point).
- **Probe:** `git grep -c "step-proof" -- scripts docs` 1 (`graph.py`) → 0; the generic fact red on
  a deliberately broken copy of a step (run once, said in the report, not committed), green at the tip;
  `tests/edges` wall before → after, said (the gate must not get dearer: if it does, say by how much and why).
- **Ledger, this commit:** the row closed; R18's Re-test for it reads "`pytest tests/edges/test_step_homes.py`
  walks every step from `437e5045d3700d5a` on over a committed home".

## Link 2 [L]. A landing waits on the key; a deploy in flight is a lock; no line closes admission
### Why
- `JobRegistry.close_for_landing` (`registry.py:323–330`) holds a landing on `job.code_revision != target`: any
  live job on another COMMIT, though a landing reads shapes. A deploy that moves no shape still waits for every
  run to end.
- `LandingClosed` is a line nothing withdraws: `update.sh` killed after `close-admission` (`update.sh:114`)
  leaves every launch refused with `landing` until another deploy lands.
- Three facts are tangled in that one line. Each gets its one holder, and the line goes:
  1. *A deploy is in flight* → an OS lock the deploy script holds; the kernel drops it with its holder.
  2. *This landing must wait* → derived: the target's key differs from `landing_key()` and a job holds spend.
  3. *Code the root has moved past is never admitted* → derived: the landed stamp names another key than this
     process's `landing_key()`.

### The decision
- **Admission closes on two reads, no line** (`interlock.py::landing_of(box)` is replaced by one def that
  answers why admission is closed, or `None`; name it by what it answers, grep for collisions):
  - **DEPLOY:** the deploy lock (below) is held. It refuses only an ask whose job starts its own process from
    the tree (`holder.slot == "machine"`; your census names each slot value's spawn site and puts it on one
    side by that rule) and holds the queue (`_claim_head`). An ask a live run makes inside its own process (an
    L4 outer run's inner spawn, `inner/spawn.py:267`, slot `spawner`; a paid call, `admission.py:377`) is
    admitted, as today a worker on the target is (`interlock.py:21`).
  - **OTHER_KEY:** the landed stamp names a key and it is not `landing_key()` (older or newer). It refuses
    every ask. A stamp with `key=None` (written at `landing.py:590` and by `walk_steps`, `:669`) and no stamp
    (a root never landed) close nothing.
  - The answer is a `StrEnum` of those two; ONE table holds each member's words. `registry.py::create`'s
    refusal (`:134–139`, code `landing` unchanged) and `machine_status.py::machine_notice` (`:100–106`) both fill
    from it; `MACHINE_NOTICE_INFO[LANDING]` (`:85`) loses `{commit}`. The words carry no server path (the notice
    is served to every account): DEPLOY says a deploy is in flight and launches resume when it ends; the lock's
    path and `lslocks` live in `deploy-wait`'s answer and the README alone. `machine_version` (`:146`) takes the
    member, not a commit. No generated file holds the word `commit` (`webapp/lib/api/types.generated.ts:234`
    types the notice as `Said | null`): regenerate and expect no diff; a diff is said in the report.
  - Readers: `registry.py::create :134`, `_claim_head :254`, `landing :320` (renamed with its answer),
    `machine_status.py:146, :183`.
- **The key and the stamp's lax read get one home below `jobs/`** (`landing.py` imports the registry and
  `registry.py:13` imports `interlock.py`, so neither can stay): a new module
  `promptpotter/infrastructure/landed.py` (grep the name first; a collision picks the nearest free one, said)
  holds `SHIPPED_KEY` and `landing_key` (`landing.py:116–122`), `_LandedAs` (`:466–472`), `_landed_as_stamped`
  (`:475`) and `_stamp` (`:601`), named without the underscore where another module reads them. The key file
  moves beside its reader in this link (`landing_key.json`; `pyproject.toml:214` and the generator follow), so
  the path `update.sh` learns below is the one it keeps. Holders of the moved names: `landing.py` (imports them
  back; `_newer :460`), `scripts/build_specs.py:15, :156`, `scripts/smoke_wheel.py:92`,
  `tests/edges/test_landing.py:26`, `tests/edges/test_landing_steps.py:15`.
- **The deploy lock:** one new `MACHINE` row in `data_root.py::KINDS` beside `admission lock` (`:192`), its name
  in `config/paths.py`, fate as its neighbours'. Probed by `store/io.py::probe_lock`. `flock(1)` in the script
  meets only `fcntl.flock`; `probe_lock` takes a shared non-blocking `fcntl.flock` (`io.py:147`), so a
  `flock(1)` holder reads as held and a `flock -w` taker rides a probe out. `HELD` kinds are never parsed, so
  `land-data` does not refuse on the held lock: write both as facts.
- **The wait is a read verb.** `close-admission <commit>` closes nothing and writes nothing after this, so its
  name goes: the CLI-only verb becomes `deploy-wait` (grep the name; `cli/main.py:655–664` registration and
  help, `reads.py::cmd_close_admission` renamed). It takes no argument and reads the TARGET's
  `landing_key.json` on stdin with a lax model (`key` alone, `extra="ignore"`: the running code reads a file a
  later release may have reshaped). It prints `clear <the deploy lock's path>` when the key equals
  `landing_key()` or no job holds spend, else `held` and one line per job holding spend (as `reads.py:79–89`
  prints them today). Exit codes as today. No door gains or loses a verb; the wait is the registry's
  (`close_for_landing` becomes a read of `list_holding_spend()`, renamed for what it answers, no append).
- **No arm is added, no producer files a key.** `land` refuses any non-empty walk under a live producer
  (`landing.py:788–793`) and every entry lands, so every live job is on the root's key.
- **`code_revision` goes** from `box.py::{JobAsked, JobClaimed, JobAdopted}`, `moved` (`box.py:153`),
  `domain/job.py:160–161` and `registry.py::_producer` (`:117`, which then returns the token alone; its three
  call sites `:140–152, :283–284, :316–317`). `LandingClosed` (`box.py:98–102`), its union member (`:123`), its
  `told_line` clause (`:137`), `Box.landing` (`:194`) and its fold clause (`BoxFold` `:223, :230–231`) go.
  `settings.py::{UNVERSIONED, _git_head, _code_revision, CODE_REVISION}` and the comment (`:63–104`) then have
  no reader and go, with `reads.py:86`'s `on {code_revision[:12]}` tail, unless your census names a reader this
  one missed.
- **`update.sh`, in order (stated in the script as comments of one line each):**
  1. Outside the re-exec'd copy (`:109`): `git -C "$INSTALL_DIR" show "$target:<the key file's new path>" |
     as_unit deploy-wait` (`as_unit` runs under `systemd-run --pipe`, which hands stdin through, `verb.sh:28`).
     A target holding no key file there: "not landed", nothing changed. `held`: print it, exit 1, nothing
     changed (as `:119–123`).
  2. On `clear <path>`: open the path on a descriptor (`exec 9>>`, never `9>`; the verb makes the jobs dir
     before it answers, so the path's parent stands) and `flock -w <a few seconds>` it (never `-n`: a probe's
     shared lock of an instant reads as a holder, `producer_lock.py:15–16`). Not taken: "another deploy holds
     <path>", exit 1, nothing changed. Export the descriptor's number beside `UPDATE_REEXECED` so the re-exec
     (`:130`) inherits lock and knowledge of it.
  3. **Ask `deploy-wait` again, now under the lock:** this answer binds (no machine launch is admitted while
     the lock is held). `held`: print it, exit 1, nothing changed.
  4. **Children inherit the descriptor on purpose:** a deploy whose script was killed while `uv sync` or the
     webapp build still writes the tree IS in flight until that child ends. No `9>&-` on a child.
  5. **`start_services` (`:66–69`) closes the descriptor first** (`exec 9>&-`), on the landing path and the
     roll-back path alike: the API it starts admits launches at once, and the backend block and health run
     unlocked.
  6. `roll_back` (`:147–163`) asks no verb: `:155–159` go (the `source verb.sh` line, its comment and the
     close).
  7. **The script holds no branch for the one deploy that carries this link.** That deploy is closed by the OLD
     script's line; the re-exec'd new copy skips the block (`:109`), holds no lock, and the step drops the line
     at the landing. If that one deploy rolls back, the put-back code stays closed on its line until the lander
     runs `./verb.sh close-admission <the put-back commit>` by hand: say so in the report and the `CHANGELOG.md`
     entry, with that command. Also there: from this release on, `update.sh <a release before this one>`
     refuses and ends `stuck` (the older script's roll-back asks a verb this code no longer has); the way back
     is `./update.sh <this release>`.
- **After the lock drops** nothing appends a box line; the queue's head starts at the next release
  (`registry.py:353`), the next launch's sweep (`launching.py:190`) or the server's tick (`reap_orphans :497`,
  `reaper.py:23`). Add nothing; write the fact that after a deploy killed with a launch queued and a slot free,
  machine-status reports it queued (never refused) and a sweep starts it. `launching.py` is R01's: read it.
- **Windows** has no deploy script: no holder, so DEPLOY never answers there; the fact uses the repo's own
  `take_lock` as the holder.

### The one step
`Step("03f23c97cd1c9e0c", <regenerated>, "landing: a job line names no commit; no line closes admission; the
deploy lock is a row", …)` over `jobs/box.jsonl` alone: `code_revision` dropped from each `asked`, `claimed`,
`adopted` line; each `landing_closed` line dropped; every other line byte-equal; a log with neither is not
rewritten; a second walk finds neither. An untouched line keeps its raw bytes (`StepTree.lines`/`write_lines`
re-escape non-ASCII, and refusal words hold it: write the fact on a line holding a non-ASCII word). Counts: `job line(s) no longer naming a commit`, `closure line(s)
dropped`. `steps.py:845, :865` (the box-lines step) keep writing `code_revision`: this step reads that step's
output. `scripts/build_specs.py` shows the key moved BEFORE the step is written (if it did not, the type is not
stating the change). The key file's diff against your base (across its move) changes `key`, the `box log`
digest and adds the lock row, nothing else. Link 1's generic fact walks it over `step_homes/437e5045d3700d5a/`
with a non-zero first count and a zero second one (the home holds no closure line);
`tests/edges/test_fork_mint_step.py:425`'s hand-built `landing_closed` line becomes a line the step drops, or
goes. **`FrozenModel` forbids extras** (`strict_model.py:12`), so today's `read_box` faults on the home's 8
`asked` lines once the field goes: `test_fork_mint_step.py:291–306` (the `leaving` fixture, read at `:296`)
walks its copy to `landing_key()` before it reads the box, and `test_landing_steps.py:615` drops
`code_revision` from `_asked` (its `:637` asserts no fault).

### Holders by def (shared files, edit only these; recount)
`domain/records/box.py` and `domain/job.py` as above; `jobs/registry.py`: `_producer`, `create`, `_claim_head`,
`move` (CLAIM), `adopt`, `landing`, `close_for_landing`; `jobs/interlock.py::landing_of` and its import `:11`;
`jobs/machine_status.py:85, :100–106, :146, :183`; `config/settings.py:63–104`; `config/paths.py` (one name);
`infrastructure/data_root.py` (one row); `maintenance/landing.py` (the key and stamp defs moved, `_newer`) and
the moved names' holders listed above; `pyproject.toml:214`; `maintenance/steps.py::STEPS`; generated:
`landing_key.json`, `docs/specs/data-root.generated.json`;
`presentation/cli/commands/reads.py::cmd_close_admission`, `presentation/cli/main.py:655–664`;
`deploy-linux/update.sh:66–69, :108–131, :147–163`, `deploy-linux/README.md:208–213` (rewritten to what a
killed deploy leaves now: the lock drops with its last child; after the checkout the old server stands on the
target tree with admission open, and on a moved key a launch then refuses at its worker's entry landing,
`worker.py:66`, under the live server: trace that path and write what you find, as a fact where it can be one);
docs: `docs/decisions.md:79`, `docs/operations/persistence-and-state.md:41`
(both name `close-admission`), a `CHANGELOG.md` entry; tests: `edges/security_world.py:27, :89`,
`edges/test_job_registry.py:20, :81, :102, :183, :186`, `edges/test_job_worker.py:23, :285, :289`,
`edges/test_landing_steps.py:615`, `edges/test_fork_mint_step.py:425`; `scripts/complexity_ledger.py::BASELINE`.

### Probes and facts (each fact red at base, green at the tip, or said why it cannot be red)
- `git grep -c CODE_REVISION -- promptpotter deploy-linux tests scripts` 13 in 6 → 0.
- `git grep -ciE "code_revision" -- promptpotter deploy-linux tests scripts` 39 in 13 → `steps.py` (its two old
  lines plus this step's own, counted and said) and the committed home's `jobs/box.jsonl` (8, never edited).
- `git grep -c "close-admission" -- promptpotter deploy-linux docs/operations docs/decisions.md tests` 6 files →
  0 (the hand command lives in `CHANGELOG.md` and the report alone).
- A landing to an EQUAL key answers `clear` with a run live, and that run's launch door stays open; to another
  key it answers `held` naming the job.
- A child process takes the deploy lock by the SCRIPT's primitive (a python child calling `fcntl.flock` on
  POSIX, `take_lock` on Windows; one fact with the `flock(1)` binary itself where the house rules allow a
  platform-bound fact, else said in the report): a machine launch refuses `landing` with the DEPLOY words; the
  child is killed (SIGKILL); the next launch is admitted; no box line was written in between. With a
  grandchild holding the inherited descriptor the launch stays refused until the grandchild ends.
- Under the held lock, a live `spawner` run's inner ask is admitted, and the queue's head is not claimed.
- A second taker under a held lock gives up after its wait and changes nothing.
- A process that entered under key K refuses every ask with the OTHER_KEY words once the stamp names another
  key, having minted no producer token; a `key=None` stamp and a missing stamp admit (a registry over a bare
  jobs dir, as most tests build one, admits).
- No import cycle: `python -c "import promptpotter.application.jobs.registry"` and the gate's piece-order check.
- `bash -n deploy-linux/update.sh` clean; the stdin read of a key file with an unknown extra field answers.
- The script's first run is the operator's next deploy: say so in the report, with the lines it changed.

## Owns
The defs and holders above, wherever they lie; no whole file is yours except the new `tests/edges/test_step_homes.py`
and the moved `tests/edges/step_homes/`. **Shared (the named defs alone):** everything § Holders lists;
`steps.py::STEPS` and the generated key files are every L-marked root's: append your ONE step, regenerate for
your own proof; the lander re-cuts `leaves`/`enters` once at the landing. `infrastructure/producer_lock.py`,
`main.py`, `docker_host.py`, `spawning.py`, `deploy-linux/verb.sh`: read, not edited.
**Never touch:** `application/commands/`, `jobs/launcher/`, `runner/entry.py`, `command_*` (R01); the rest of
`domain/records/`, `domain/cycle_state.py` (R13); `scripts/offline_world.py`, `scripts/offline_run.py`,
`tests/world.py`, `scripts/gatehouse/` beyond `graph.py:115`'s clause (R29, R30); `reset.py`; `AdmissionGate`
and `store/io.py::ring` (R03); any other translator's meaning; `optimizers/**`, `variation/`, every
`pipeline.yaml`; `install-service.sh`, `hardening.sh`; **the live box**.

## Proof
- **Each link:** its probes and `gate.py --changed`; link 1 lands green alone.
- **At the tip:** the full gate, then `gate.py --against <your base>`: every behaviour key, fingerprint,
  estimator, `WORLD`, treatment digest and each leg's decisions and requests UNMOVED (`potter/l4` among the
  lines); the landing key moved once, named old → new; `scripts/complexity_ledger.py --rebaseline` in the last
  commit, no row raised unsaid. `land-data --dry-run` on a copied base leg home names the step's counts; the
  lander runs it on the desk's real home.
- **Parity (`refactor-arcs.md` five-door row):** the entry landing (`land_at_entry`) walks the step at all five
  entry points; the closure is the registry's, below every door; `deploy-wait` is a CLI-only verb renamed.
- **Docs, same commit as the code they describe.** No paid call.

## Symptoms (a smell one edit closes in an owned file is fixed in the link; list every one you meet)
- `close-admission` is filed under `cli/commands/reads.py` and writes a box line (dissolves: it becomes a read).
- `settings.py:84–99` reads a checkout's refs by hand for a revision nothing reads after this link.
- `cli/main.py:659–663`: the verb's help and argument say "commit".

**Push:** `arc/r18b-deploy-wait-and-closure` (and `wip/…` after every commit). **Report**
(`out/r18b-deploy-wait-and-closure-report`, `report.md`, ≤400 words): +added/−deleted; probes before → after;
`tests/edges` wall before → after; the landing key old → new once, the step's dry-run lines and the generic
fact's count for it; where the stamp's lax read now lives; the carrying-deploy hand command; the lock primitive
`probe_lock` uses; the `update.sh` lines changed and that its first run is the operator's next deploy; every
behaviour key unmoved; gate; the two rows closed (bold titles), the deploy row and R03's row standing; Symptoms.
