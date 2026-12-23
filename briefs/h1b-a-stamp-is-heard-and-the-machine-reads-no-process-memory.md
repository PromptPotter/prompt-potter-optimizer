# h1b: a stamp is heard, and the machine's version reads no process's memory

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **A change is found by a stat walk on a clock, never
announced** (h1, 12-23): its two named blockers, and the one under them. **The root sentence:** every move of the
machine's version is a write a waiter can hear. A subject's stamp is closed as it is written; the machine admits the
operator's ceiling, read from no process's memory; the running release stamps a deploy's hold.

**Rows it dissolves,** new and never filed (texts in § Report): **a subject's stamp is written through a held handle,
so no waiter hears it** (link 1) · **admission reads one process's memory of its sends** (link 2) · **a deploy's hold
moves the machine's notice with no write** (link 3). **The stat-walk row stays,** its "Blocked by" clause re-worded: the
streams' wait is the successor's (§ What h1b leaves). No declaration lands here: a read's `folds` / `FoldedLogs` is r24k's.

**Three links. No landing key, no step, no record. `SERVED_CONTRACT` moves in link 2 alone.** Model: Opus. Chain id
`h1b`. Push only `wip/h1b`, `arc/h1b`, `out/h1b-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim (`5732c279b` when planned: h1, cmp1, p1 landed). Start with
`git checkout -B arc/h1b <BASE>`. Every count below was read at `5732c279b` by `git grep`; the planner trialled no link.
The critic ran link 1's symptom and cost on Windows; nothing was run on Linux. Cite defs, recount.

**FILE SET** (any other file is a cut):
- `promptpotter/infrastructure/store/io.py`: `_stamped`, `_STAMPS`, `_STAMPS_HELD`, `_open_stamp`, `move_tree`. Nothing
  of `rung_until`, `_created`, the listeners or the locks. `infrastructure/CLAUDE.md` line 8 (rule one names the stamp).
- `promptpotter/infrastructure/llm/send_pacing.py`: `_STALL_WINDOW_S`, `_stall_events`, `_stall_lock`, `_prune_stalls`,
  `throttle_stall_seconds`, `report_throttle_stall`, `_held`. `infrastructure/backend.py::{MachineSlots._wait,
  BackendClient._reachable_within}` (their one call each).
- `promptpotter/application/jobs/`: `capacity.py` (`_STALL_BUDGET_S`, `resolve_run_capacity`, `SlotBound.THROTTLE`, its
  `SLOT_BOUND_WORDS` row); `registry.py::JobRegistry.attach` (and its import); `interlock.py::{admission_closed,
  deploy_lock}`; `machine_status.py::{MachineStatusResponse, machine_status, machine_version}`.
- `promptpotter/application/views/render/answers.py` (the machine lines);
  `promptpotter/presentation/cli/commands/reads.py::cmd_deploy_wait`; `config/settings.py` (one comment).
- `webapp/components/account/AccountUsageTab.tsx` (the machine block); the generated types and `SERVED_CONTRACT`.
- `docs/operations/access-model.md` (one table row).

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function.** Proof is the probes, printed throwaways, `gate.py --changed` per link, and at the tip
   `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. **No judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/*`, `application/maintenance/steps.py`,
   `infrastructure/landing_key.json`, `assets/behaviour_keys.json`.
5. **One wire move, link 2's:** `MachineStatusResponse` loses two fields and `SlotBound` one member.
6. **Never opened:** `application/{read_params, cycle_reads, hierarchy_listing, host_surface}.py`,
   `infrastructure/run_state.py`, `store/stores.py`, `scripts/complexity_ledger.py` (the successor's, r24k's, e1's and
   b2's); `deploy-linux/*`; `domain/records/*`.
7. **Entry-point parity:** the ceiling is `application/`'s; no door gains a rule.
8. A link is one commit naming `h1b link N`; push `wip/h1b` after every commit. The co-author line names your model.

**NOT LANDED:** `git grep -c "_stall_events" origin/release/next -- promptpotter` prints `send_pacing.py` 5, and
`git grep -c "_STAMPS\b" origin/release/next -- promptpotter` prints `store/io.py` 8.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| the stall is process memory | `git grep -cE "throttle_stall\|_stall_events\|_STALL_" <BASE> -- promptpotter` | `capacity.py` 4, `backend.py` 3, `send_pacing.py` 10 |
| a run is its own process | `git grep -c "WORKER" <BASE> -- promptpotter/application/jobs/spawning.py` | 2 |
| a stamp's handle is held, in one file | `git grep -c "_STAMPS\b" <BASE> -- promptpotter` | `store/io.py` 8 |
| `move_tree`'s two callers | `git grep -c "move_tree(" <BASE> -- promptpotter` | `accounts.py` 1, `draft_store.py` 1, `io.py` 1 |
| the listener hears a close | `git grep -c "0x8 \| 0x80" <BASE> -- promptpotter/infrastructure/store/io.py` | 2 |
| the kernel's wait for a freed lock | `git grep -c "await_free" <BASE> -- promptpotter` | `reaper.py` 2, `io.py` 1 |
| the bound's holders | `git grep -c "THROTTLE" <BASE> -- promptpotter/application/jobs` | `capacity.py` 2, `machine_status.py` 1 |
| the served model's holders | `git grep -lE "SlotBound\|MachineStatusResponse" <BASE> -- promptpotter scripts tests webapp/lib webapp/components` | eight files: none under `scripts`, `tests`, `domain` or `infrastructure` |
| the judge names none of it | `git grep -cE "machine-status\|SlotBound\|deploy.lock\|throttle_stall" <BASE> -- scripts/offline_run.py scripts/offline_world.py tests/journeys` | nothing |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json` | `c009b60e7da50df3`; as printed; as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE
1. **The stall is one process's memory.** `send_pacing.py::_stall_events` is a module deque; `throttle_stall_seconds`
   sums it and `_prune_stalls` ages it by clock. `capacity.py::resolve_run_capacity` reads the deque of whichever
   process asks. A campaign run sends from its worker (`jobs/spawning.py::start`, `application/worker.py::work`). The
   API or MCP server's own sends are a **scoring pass** (`commands/measuring.py::{verify_candidate, held_out}`, in the
   dispatcher's process on a machine slot), a check-in and a chat turn.
2. **Where it binds, only with a ceiling above one.** In the server: every ask, `machine-status`, every promote and the
   sweep, by the server's own sends. In a worker or a terminal's run: the promote at its release
   (`registry.py::release` → `_heads`), which offers no head while another run is live. No write re-promotes when the
   window ages out. A launch asked at the server while workers are throttled is admitted. With a ceiling of one it
   never binds.
3. **The stall mixes waits that are no throttle.** `report_throttle_stall` has three callers: `MachineSlots._wait`
   (queueing for a sandbox slot), `BackendClient._reachable_within` (an outage) and `send_pacing.py::_held` (a rate
   window, a cooldown, a resend). It also gives the wait back to the task's `SendBudget`: that stays.
4. **A stamp is unheard.** `io.py::_stamped` appends through a handle it keeps (`_STAMPS`). The Linux listener asks for
   close-after-write and moved-in; the Windows one is told of a write as its handle closes. The critic ran it on
   Windows: held, no wake; closed per write, one wake per stamp.
5. **A deploy's take writes nothing.** `deploy-linux/update.sh` opens `jobs/.deploy.lock` and `flock`s it;
   `interlock.py::admission_closed` probes it, after the landed stamp. Under the lock the deploy asks the running
   release `deploy-wait` a second time (`cli/commands/reads.py::cmd_deploy_wait`).
6. **`machine_version`'s docstring** says no write marks a producer's death; `main.py` stands inside
   `reaper.py::deaths_swept`, which files it as an END line.

## Decided
1. **Unify-check.** A throttle stall is no `SendWaiting` (a money-room wait, filed once at `spend_book.py`'s door). Its
   filed neighbour is `ProviderHoldRecord` / `ProviderEasedRecord` on the sending run's ledger. The deploy lock is
   already a root row (`data_root.py`, "deploy lock") and kernel-held, so a crashed deploy closes nothing: it stays a
   lock. A new box line would move L.
2. **The throttle bound is deleted (the lead, ruled).** The machine admits `settings.MACHINE_RUN_CAPACITY`, read live
   by the callable `JobRegistry.attach` passes. No admission rule replaces it. The served name that survives is
   `ceiling`, the quota model's word for the same number.
3. **A stamp obeys line 8's first rule:** its writer opens and closes it per write. No listener changes.
4. **The stamp's lock stays (the lead, ruled).** One lock covers a stamp's open-to-close and `move_tree`'s rename, so
   this process holds no stamp open under a move; the rename runs under `_retried` for another process's. `_stamped`'s
   second try goes: a subject deleted between its open and its write loses that one byte, accepted.
5. **A deploy's take rides the jobs subject's stamp,** written by the running release at its answer under the lock.
   Announcer and waiter are one release, so no deploy runs skewed after this lands; `update.sh` is not edited.
6. **A deploy's release is the kernel's** (`io.py::await_free`), never the lock file's close: Linux tells of the close
   before it drops the lock. Nothing waits on it here; the successor's machine wait races it while it reads DEPLOY.
7. **A refusal of the gate's cost check is a stop,** both sides' numbers printed; never a baseline raise by the runner.

## Probes (`<BASE>` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c "_STAMPS\b" -- promptpotter` | `store/io.py` 8 | nothing |
| `git grep -cE "throttle_stall\|_stall_events\|_STALL_\|resolve_run_capacity" -- promptpotter docs/operations` | 6 files | nothing |
| `git grep -c "THROTTLE" -- promptpotter/application/jobs` | 2 files | nothing |
| `git grep -c "stamp(" -- promptpotter/presentation/cli/commands/reads.py` | nothing | 1 |
| `landing_key.json`'s `key`, `assets/behaviour_keys.json`, `--digests` | as at base | **equal** |
| `SERVED_CONTRACT` | `c009b60e7da50df3` | moved once, by link 2 |

## Link 1: a stamp is closed as it is written
**Owns.** `io.py::{_stamped, _STAMPS, _STAMPS_HELD, _open_stamp}` on both platforms, `move_tree`; line 8.
**Change.** Decisions 3 and 4. `_stamped` opens the stamp, appends its byte, reads its size and closes, under the lock.
The handle table goes; `_names_its_file` stays for `KeyedLocks`. `move_tree` closes nothing and renames under the same
lock, retried.
**Proof.** A printed throwaway on a scratch home, base and tip, on each platform you run: one process waits in
`rung_until` on a workspace's `.stamp`; another appends one ledger line; the waiter's take runs again at the tip and
not at base. A second: a thread stamping under a directory while `move_tree` moves it, every move landing. The cost:
one offline leg's stamped writes counted and its run timed, both sides. Every leg `UNMOVED`.
**Stop-if.** The waiter is not rung on a platform you run; a move is refused; decision 7; a leg's decisions move.

## Link 2: the machine admits the operator's ceiling
**Owns.** The `send_pacing.py`, `backend.py`, `capacity.py` and `machine_status.py` defs of the file set;
`JobRegistry.attach`; `answers.py`; `AccountUsageTab.tsx`; the generated contract; `settings.py`'s comment;
`access-model.md`'s row.
**Change.** Decision 2. What is left of `report_throttle_stall` is the give-back to the task's `SendBudget`, renamed
for it at its three callers. `MachineStatusResponse` keeps `ceiling` and loses `capacity` and `bound`;
`machine_version` drops its capacity part and its docstring's stale clause, and nothing else of it moves (r24k rewrites
it later). The quota's `SlotBound.MACHINE` stands. `JobRegistry.__init__` keeps its parameter (§ What h1b leaves).
**Proof.** A printed throwaway: `machine-status`'s body, base and tip, differs in the two fields alone. `npm test` and
the typecheck green. Every leg `UNMOVED`.
**Stop-if.** A leg's decision or queue order moves: name the leg and the stall that lowered its capacity at base. A
reader of `bound` or `capacity` outside the set.

## Link 3: the running release stamps a deploy's hold
**Owns.** `interlock.py::{admission_closed, deploy_lock}`; `cli/commands/reads.py::cmd_deploy_wait`.
**Change.** Decision 5. One def in `interlock.py` says the deploy lock is held (the probe alone, never
`admission_closed`, which answers the landed key first); `admission_closed` reads it. After its read under the
admission gate, `cmd_deploy_wait` stamps the jobs subject (`io.py::stamp`) where that def says held, so its first ask,
before the lock, stamps nothing. It answers the same words.
**Proof.** A printed throwaway on Linux over a scratch root: `deploy-wait` with the lock free moves no stamp; a shell
`flock`s the lock and runs it again, and `stamp_of(jobs_dir)` moves once; `await_free` on the lock returns at the
shell's clean exit and at its kill.
**Stop-if.** `io.py::stamp` places nothing for the verb's root; `update.sh` would need an edit.

## What moves
- **L, T and `--digests` hold; no step is owed.** No landing-key input names `SlotBound` or `MachineStatusResponse`;
  the stamp's row is opaque, the deploy lock's a held file, the box log gains no line.
- **B holds where every leg reads `UNMOVED`:** a built-in's behaviour key hashes its trace alone.
- **P / SC moves once** (link 2). No leg's served reads hold `machine-status`.
- **Protection lost, for the operator in plain words:** with a ceiling above one, a throttled scoring pass or check-in
  in the server no longer holds back a new launch, and a throttled run's exit no longer holds a queued one. Each
  process's `Backpressure` still slows its own sends. With a ceiling of one nothing changes.
- **Also moves:** `machine-status` serves one number; a stamped write opens and closes its stamp (measured on Windows,
  under a running gate: a ledger append, which writes two stamps, about doubled; Linux unmeasured).
- **L4 seats.** A built-in's seat is held by the legs. A manifest outside the package is keyed by its import closure
  (`optimizer_manifest.py::behaviour_key`), and `io.py`, `send_pacing.py` and `backend.py` are on that path: such a
  seat re-keys. Print each seat's key at base and tip and name any that moved; the lander decides.

## Stop-if (every link)
- A leg reads other than `UNMOVED`; the landing key, `behaviour_keys.json` or a `--digests` line differs.
- A change needs a file of house rules 4 or 6.

**Never a stop:** a generated file.

## What h1b leaves, by chain
- **h1d, the streams' wait** (WAITS-ON h1b and r24k, which lands after r24g, e1 and b2). Both streams wait on
  `FoldedLogs.logs`; it strikes the stat-walk row. **Its opening census, each to be solved before a link is cut:**
  1. `io.py::rung_until` runs its take on the event loop; both streams take in a thread today. The wait listens, then
     takes off the loop.
  2. A wait re-makes a deleted subject's directory (the row filed now, below). A wait makes none; an absent subject is
     listened for at its nearest standing parent, and a gone anchor's `NotFoundError` is handled.
  3. The map's missing parts: `stamp_of` reads `.stamp-epoch` too, and a compaction ends in a truncate with no close of
     `.stamp`; a deleted definition file, or a `family.yaml` added above one, is unheard on Linux; the exhibit's
     campaign manifest and the host account's existence turn `_still_reads` and the `store:exhibit` subject;
     `reaper.py::sweep_deaths` stops for good on a fault.
  4. A definition directory made by hand (this brief's former decision 8), the beat's edge as a deadline
     (`run_state.py::_beating`), the feed's floor (h1's decision 7, unanswered), and decision 6's race.
  5. Windows listens with one thread per directory: one more per definition directory.
- **r24k:** `folds` / `FoldedLogs`, the one declaration; `_task_result`; the version defs. It shares only
  `machine_version` with h1b, and its `unmarked` list is shorter by links 2 and 3.
- **h1c** (a mechanical sweep; WAITS-ON b2 and h1b): `JobRegistry.__init__`'s `capacity` is a callable of a live count
  nothing varies by. Files: `jobs/registry.py::{__init__, capacity, has_room, _heads}` and the 16 `capacity=lambda`
  sites in 11 files under `tests/edges` (b2 holds `test_host_coupon.py`).

## Overlap: who shares what
- **e1, b2** (running): no file. With the streams' link out, `hierarchy_listing.py`, `read_params.py`,
  `store/stores.py` and `complexity_ledger.py` are not in this set; neither's keys, step or judge files are yours.
  `SERVED_CONTRACT` and the generated types are regenerated by the lander, never merged.
- **cmp2** shares `answers.py` (its own lines). **Never beside** a chain that edits `store/io.py`, `send_pacing.py`,
  `backend.py` or `application/jobs/*`.

## Report
As `common.md` says, and: each throwaway's output at base and tip, per platform; link 1's cost numbers; the keys,
`SERVED_CONTRACT`, each seat's key and `--digests` at both; `--against <BASE>` per leg. CHANGELOG lines: machine status
shows one ceiling; a throttled pass, check-in or exiting run no longer holds a launch back. **Doc line for the
lander:** `deploy-linux/README.md`'s deploy-lock paragraph, the stamp added.
**Ledger hunk.** § R24, "A change is found by a stat walk on a clock": its "Blocked by" clause becomes "the streams'
wait is h1d's, after r24k". File, and strike those a landed link closed:
- **A subject's stamp is written through a held handle** (h1b). Root: line 8's first rule, r03b's. **Re-test:**
  `git grep -c "_STAMPS\b" -- promptpotter` prints nothing.
- **Admission reads one process's memory of its sends** (h1b). **Re-test:** `git grep -c "throttle_stall" --
  promptpotter` prints nothing.
- **A deploy's hold moves the machine's notice with no write** (h1b). **Re-test:** link 3's throwaway.
- **A wait re-makes a deleted subject's directory** (file NOW; stays; h1d). `io.py::rung_until` listens through
  `_created`, which makes every missing parent that is no anchor (`_ANCHORS`: a campaign, a cycle, a draft). **Live
  today, by reading:** `commands/dispatcher.py::_settled` and `host_surface.py::_task_result` wait on the account's
  command log (`<account>/.workspace/commands.jsonl`), and `spend_book.py`'s wait on its charges book; none sits under
  an anchor. An account erased while a keyed retry, a host's `tasks/result` or a run's send waits has its directory
  re-made. The critic ran the mechanism on a workspace's stamp. Root: a wait makes no directory. **Re-test:** a waiter
  on a deleted workspace's log leaves no directory.
- **`sweep_deaths` never restarts after a fault** (stays; h1d): `reaper.py::sweep_deaths`' `except*` files it and ends.
- **The registry's capacity is a callable of a count nothing varies by** (stays; h1c).
**Symptoms, never fixed here:** `send_pacing.py::RateLimiter` is one bucket per process for a cap that is the key's;
`backend.py::_reachable_within` and `send_pacing.py::held_slice` wait on a clock; `maintenance/periodic.py` sweeps on
one; `deploy-wait` is a door in neither table that makes a directory and now stamps; `run_state.py::producer_stamps`'
docstring says a death writes nothing; `webapp/lib/hooks/useMachineStatus.ts` holds the served type, reading neither
dropped field.
