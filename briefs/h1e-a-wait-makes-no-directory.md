# h1e: a wait makes no directory

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **A wait re-makes a deleted subject's directory** (h1b,
12-23). **The root sentence:** a wait reads and listens, and writes nothing. An absent subject is listened for at the
nearest directory that stands, inside its data root, and the wait arms itself deeper as each level appears; what a gone
subject means is its take's to say, never the listen's.

**Rows it dissolves:** that row, whole (struck in § Report). It also closes item 2 of h1d's opening census
(`h1b-…md` § What h1b leaves). **One row is found, never fixed here** (§ Report): a write or a lock open re-makes an
erased account. **h1e alone does not close the erasure:** a retry that outlives its account still FILES, and the filing
re-makes the tree. h1e removes the wait's part; the found row's chain removes the rest.

**One link. No landing key, no step, no record, no wire move.** Model: Opus. Chain id `h1e`. Push only `wip/h1e`,
`arc/h1e`, `out/h1e-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, WITH h1b landed (guard 1). Start with
`git checkout -B arc/h1e <BASE>`. Counts below were read at h1b's commit `5e68f59b4` (over `798e16de1`). Cite defs,
recount. A refusal of the gate's surface-ledger check over the new def is a stop, both numbers printed.

**FILE SET** (any other file is a cut):
- `promptpotter/infrastructure/store/io.py`: `rung_until`, the three `_listen` (Windows, Linux, kqueue), `_refused`'s
  docstring, the comment over `_WAITS`. Nothing of `_created`, `_ANCHORS`, `make_dirs`, `stamp`, the locks.
- `promptpotter/infrastructure/CLAUDE.md` line 8: the wait's rules gain "a wait makes no directory", with its probe.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function** (§ Decided 9). Proof is the probes, the printed throwaways, `gate.py --changed`, and at the
   tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. **No judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/*`, `application/maintenance/steps.py`,
   `infrastructure/landing_key.json`, `assets/behaviour_keys.json`. Both scripts call `rung_until`: its signature stays.
5. **No caller is edited.** `commands/dispatcher.py`, `host_surface.py` (r24k's), `spend_book.py`, `jobs/registry.py`,
   `runner/round.py`, `scoring/{turns,walk}.py`, `infrastructure/backend.py` are read, never opened for a write.
6. One commit naming `h1e link 1`; push `wip/h1e` after it. The co-author line names your model.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| h1b landed | `git grep -c "_STAMPS\b" <BASE> -- promptpotter` | nothing |
| the wait listens through the maker | `git grep -c "_created(subject" <BASE> -- promptpotter` | `store/io.py` 1 |
| the maker's sites | `git grep -c "_created(" <BASE> -- promptpotter` | `store/io.py` 9 |
| every waiter | `git grep -c "rung_until(" <BASE> -- promptpotter scripts` | one each: `dispatcher.py`, `host_surface.py`, `jobs/registry.py`, `runner/round.py`, `scoring/turns.py`, `spend_book.py`, `store/io.py`, `offline_run.py`, `offline_world.py` |
| the Linux mask | `git grep -c "0x8 \| 0x80" <BASE> -- promptpotter/infrastructure/store/io.py` | 2 |
| the Windows flags | `git grep -c "named \| sized \| written" <BASE> -- promptpotter` | `store/io.py` 1 |
| the anchors are the maker's | `git grep -c "_ANCHORS" <BASE> -- promptpotter` | `store/io.py` 2 |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json` | as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE (the planner ran these on Windows; scripts in `h1e-throwaways/`, real stores, real `delete_account`)
1. **A wait makes a directory with no delete involved.** A pause wait on an account that never filed a command
   (`RunControl.rung_by` = its `.workspace/commands.jsonl`) made `.workspace/` and `.workspace/.stamp`: a read wrote, and
   the workspace-state subject's version moved. 15 of 15 (`trials.py`, case `pause`).
2. **Erased under that wait, the account came back,** 15 of 15, the wait still parked. The door refuses this erase
   today (`account.py::delete_account` answers `account_running` while a job of the account is live): the mechanism.
3. **REPRODUCED on a real caller: a retry that arrives after the erase** (`late.py`). `dispatcher.py::_settled` asked on
   a `Stores` built before `delete_account` ran: 10 of 10 it answered `None` and left `projects/<id>/` holding `.stamp`,
   `.workspace/`, `.workspace/.stamp`. A `retry_keyed` call in flight across the erase walks this (the API's auth unrun).
4. **Parked BEFORE the erase, Windows, 15 each:** `_settled` left nothing and ended `None`; `host_surface.py::
   _task_result` left nothing, its take raising `NotFoundError("no command …")`; `spend_book.py::until_moved` (its
   `reading` stubbed over a real `ChargeBook` path) left `projects/<id>/.stamp` 1 time in 15. Windows tells of each
   file's delete while the directory still stands, so the take usually ends the wait before the listen is asked again.
   A real `ChargeBook.money()` on an erased account read no holds and made nothing.
5. **Linux, by reading plus one probe** (`ino.py`, stdlib, WSL): under the mask `0x8 | 0x80` an `rmtree` of the account
   tells a watch on `.workspace/` ONE event, `IGNORED`, after the directory is gone; the listen asked again answers
   `ENOENT`. `rung_until` listens before it takes, so there symptom 4's parked waits re-make it too. Nobody ran the
   real callers on Linux: **you do, first** (§ Proof 1).
6. **A gone anchor raises out of the listen.** A waiter on a deleted cycle's ledger (`_task_result`'s `folded`,
   `offline_run.py`) gets `NotFoundError("cycle … is gone")` from `_created`, before its take is asked.
7. **Filings pile up.** `rung_until`'s `filed` set only grows: a directory made anew is a second watch (Linux) or a
   second thread (Windows) held until the wait ends.

## Decided
1. **`rung_until` calls no maker.** It never reaches `_created`, `make_dirs` or `claim_dir`.
2. **An absent directory is itself a subject, heard at its parent.** `_listen(subject)` listens at `subject.parent` for
   `subject.name`; where that parent is absent the wait asks `_listen(subject.parent)`, and so on up. The wait files the
   name of the level it reached, so a wake by name still finds it. One small def beside `rung_until` holds the climb.
3. **Listen, then look.** After a listen lands above the subject, the level it waits for is looked at; where it stands
   by then, the climb starts over from the subject. Without it the wait is deaf: the planner's first prototype missed
   the append (levels made between the failed deep listen and the listen above). With it, 50 waits each raced by a
   writer on Windows: 50 rung, none made a directory, the climb started over 32 times.
4. **The climb stops at the subject's data root** (`_from_root`): an absent home raises the listen's own
   `FileNotFoundError`, as does an absent directory of a subject off every home. The prototype without this listened
   at the directory above the home.
5. **Every listener hears a directory named.** Linux: one mask for every watch, `0x8 | 0x80 | 0x100` (a second
   `inotify_add_watch` on a directory replaces its mask); probed: the parent's watch tells `CREATE|ISDIR <name>`, and a
   file's first write tells `CREATE` then `CLOSE_WRITE` (one more take, harmless). Windows: the flags gain `0x2`
   (`FILE_NOTIFY_CHANGE_DIR_NAME`); prototyped, it rang. kqueue: the same climb over its `_listen`, still untested.
6. **A wait is filed where it listens now.** Each pass unfiles the places it no longer listens at, and unlistens one
   left with no wait.
7. **The take says what a gone subject means; no caller changes.** `_settled`: a gone log holds no key, so the wait
   ends `None` (what happens next is the found row). `_task_result`: `read_command` raises `NotFoundError`; a deleted
   cycle's or campaign's ledger no longer raises from the listen, and its take answers (unread by the planner: proof 4
   prints how that wait ends). `until_moved`: an erased
   book reads no holds, the wait ends, the caller's next read refuses or admits. The pause waits (`round.py::
   hold_for_operator`, `turns.py`, and `walk.py`, `backend.py` through `handed_unless`), `registry.py::until`, the two
   scripts: they wait as before, on a log that may not be there yet.
8. **`_ANCHORS` stays, and the wait stops reading it.** It is the maker's rule (what `_created` may never re-make). To
   a wait every absent directory is one thing, a parent that does not stand; "anchor" is no word of the wait's.
   `_created`'s eight other sites keep it: `claim_dir`, `write_bytes` (2), `held_bytes`, `_append_held`, `open_append`,
   and two lock opens, `_take` and `KeyedLocks._opened`. Deleting `_ANCHORS` means nothing makes a directory its owner
   did not claim: the found row's root, its own chain.
9. **Test ruling: no fact here; the loss is real.** A directory named by an erased id is a retention keeping what it
   must delete (`oidc.py::create` sweeps a user id off disk for the same reason). Here two rungs hold it: the shape
   (decision 1: the wait holds no call that makes) and a gate check, line 8's probe
   `git grep -cE "_created\(subject" -- promptpotter/*.py == 0`. The found row's one fact, if its chain's rungs do not
   hold it, is a row in `tests/edges/test_host_surface.py` (the one file naming `DeleteAccountPayload`; no fact calls
   `delete_account` today). The lander may rule otherwise.

## Probes (`<BASE>` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c "_created(subject" -- promptpotter` | `store/io.py` 1 | nothing |
| `git grep -c "_created(" -- promptpotter` | `store/io.py` 9 | 8 |
| `git grep -c "0x100" -- promptpotter/infrastructure/store/io.py` | as printed | one more |
| `git grep -c "_ANCHORS" -- promptpotter` | `store/io.py` 2 | 2 |
| `landing_key.json`'s `key`, `behaviour_keys.json`, `SERVED_CONTRACT`, `--digests` | as at base | **equal** |

## Link 1: the wait climbs to what stands
**Owns.** The file set. **Change.** Decisions 1 to 6; the docstrings of `rung_until`, `_listen` and `_refused` say it
(`_refused` names `_created` today).
**Proof,** printed throwaways on a scratch home on Linux, base then tip (write your own; the planner's are Windows-run
and import the tree as it was):
1. **Erase under each wait, real callers.** An account with `user.json`; one parked wait per case: `_settled` (a
   filed, unended keyed command), `_task_result` (the same), `until_moved`, a pause wait on an account with no command
   filed; then `account.delete_account`. And the late retry: `_settled` asked after the erase, on the `Stores` built
   before it. 15 each. Print what the wait made before the erase, what the erase left, how the wait ended. Tip: the
   wait made nothing and nothing is left, in every case.
2. **Re-arm under a racing writer.** A waiter on `projects/<new>/.workspace/commands.jsonl`, no level of it standing; a
   thread appends the log's first line. 200 times: every one rung, no directory made by the waiter, and the number of
   climbs started over printed.
3. **Nothing held after a wait ends.** After proofs 1 and 2: `len(io._WAITS)` is 0 and no watch stands.
4. **A gone cycle.** `_task_result` parked on a launch's task, its cycle then deleted by the real `delete_cycle` act:
   base raises from the listen; at the tip print how the wait ends and which write woke it.
5. **Cost.** One offline leg timed and its takes counted, both sides. Every leg `UNMOVED`.
**Stop-if.** At base on Linux no case of proof 1 leaves a directory AND the pause wait makes none: report the row false
as written, land nothing. A waiter of proof 2 is not rung. Proof 4's wait is left parked with no writer to wake it:
name the state, never add a raise to the listen. A listen on a directory mid-delete raises other than
`FileNotFoundError`: print it, never swallow it. A caller waits off every home on an absent directory. A leg, a journey
or a digest read a directory only a wait made.

## What moves
- **L, T, B, P / SC and `--digests` hold; no step is owed.** No file's shape moves; a home loses only directories a
  wait made. A bare `projects/<id>/` already on a box is no account and no step's subject; the lander may read the
  box for one.
- **Behaviour:** a home where no command was filed holds no `.workspace/` until one is; a wait on a deleted cycle
  takes, never raises from the listen; one more take at a watched file's creation on Linux.
- **L4 seats.** A manifest outside the package is keyed by its import closure, and `io.py` is on it: such a seat
  re-keys. Print each seat's key at base and tip and name any that moved; the lander decides.
- **Windows is the lander's.** A cloud runner proves Linux; the lander runs proofs 1 and 2 on Windows before the
  landing (`h1e-throwaways/{trials,late}.py`; `proto.py` is the shape measured there).

## Stop-if
- A leg reads other than `UNMOVED`; a key, `SERVED_CONTRACT` or a `--digests` line differs.
- The change needs a file outside the set, a caller's edit, or `_created` / `_ANCHORS` touched.
- **Never a stop:** a docstring's wording; the kqueue branch unrun.

## Overlap: who shares what
- **Never beside** a chain that edits `store/io.py`. **h1d** (queued) rewrites `rung_until`'s take off the loop: h1e
  lands first, h1d rebases onto it. **h1b** is its base.
- **e1, b2** (live; holdout and judge lane, `steps.py`): no file shared; neither's keys, step or judge files are yours.

## Report
As `common.md` says, and: each proof's output at base and tip; the keys, `SERVED_CONTRACT`, each seat's key and
`--digests` at both; `--against <BASE>` per leg; the cost numbers. CHANGELOG line: a wait no longer creates a folder.
**Ledger hunk.** § R24: strike **A wait re-makes a deleted subject's directory**. File, for the lander to place:
- **A write or a lock open re-makes an erased account** (h1e, 12-23; its own chain). `store/io.py::_created` makes
  every missing parent that is no anchor, and a workspace is none; its eight sites are every write and two lock opens.
  Run by the planner through the real door (`retry.py`): two self `delete-account` calls under one idempotency key,
  the second 10 ms behind. The first erased the account; the retry's `_settled` ended `None` on the gone log;
  `dispatcher.py` then FILED the retry, and `projects/<id>/` came back holding `.workspace/commands.jsonl` (the
  command, naming the erased id) before the act answered `NotFoundError`. 3 of 3; sent together, one is refused
  `idempotency_key_acting` and nothing is left. Root: a workspace is made by its opening alone, and every other write
  or lock finds it or refuses in the product's words. **Re-test:** a self `delete-account` retried under its key
  after the erase leaves no `projects/<id>/`.
**Symptoms, never fixed here:** `_task_result` and `_settled` take on the event loop (h1d's census 1); a pause wait
whose account is gone would park for good, listening at `projects/` (unreachable while `account_running` refuses the
erase); a Linux watch follows a moved directory to its new place, and no name tells it (`accounts.py`'s `move_tree`).
