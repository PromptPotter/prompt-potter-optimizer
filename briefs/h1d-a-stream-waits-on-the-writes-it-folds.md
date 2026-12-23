# h1d: a stream waits on the writes it folds

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **A change is found by a stat walk on a clock, never
announced** (h1, 12-23). **The root sentence:** a stream is woken by the writer of what it reads. What no writer marks
has a known instant, which is the wait's deadline; what the kernel alone tells (a lock dropped) is turned into a write
by the one watch that hears it, and that watch outlives a fault.

**Rows it dissolves:** that row (links 3, 4) · **`sweep_deaths` never restarts after a fault** (link 2). Both are
struck in § Report. **Row out:** "The registry's capacity is a callable of a count nothing varies by" is chain h1c's
(12 files, 11 of them tests this chain does not own).

**Four links. No landing key, no step, no record.** `SERVED_CONTRACT` moves once, in link 4, by one docstring. Model:
Opus. Chain id `h1d`. Push only `wip/h1d`, `arc/h1d`, `out/h1d-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim. Start with `git checkout -B arc/h1d <BASE>`. Counts were read at
`928d7871d`; nothing was run. Cite defs, recount.
**TWO HALVES.** Links 1 and 2 need nothing unlanded. Links 3 and 4 need r24k (guard 1). If guard 1 fails at your base,
build 1 and 2, push them as `arc/h1d`, report, stop: that is a finished half. Links 3 and 4 are then chain `h1d-2`'s, of
this same brief, on its own `wip/h1d-2`, `arc/h1d-2` and `out/h1d-2-report`.
**NOT LANDED:** `git grep -c "class Listening" origin/release/next -- promptpotter` prints nothing (for `h1d-2`: `io.py`
1, and guard 8 still prints its counts). **WAITS-ON:** links 1 and 2 nothing; links 3 and 4 r24k and links 1 and 2.

**FILE SET** (any other file is a cut, but the generated files the gate writes for link 4's docstring):
- **Link 1:** `promptpotter/infrastructure/store/io.py`: `rung_until`, the comment over `_WAITS`, the Linux `_listen`
  (its mask, its docstring), `stamp_of`, and two new defs, `Listening` and `stamp_files`. Nothing of `_listened`, `_wake`,
  `_created`, `_ANCHORS`, the locks.
- **Link 2:** `promptpotter/application/jobs/reaper.py::{recorded, sweep_deaths, deaths_swept}`.
- **Link 3:** `application/hierarchy_listing.py::{FoldedLogs, store_version, account_version}`;
  `application/jobs/machine_status.py::machine_version`; `infrastructure/run_state.py::producer_stamps`;
  `infrastructure/store/dataset_access.py::definition_version` and one def beside it; `application/exhibit.py` (one def).
- **Link 4:** `application/cycle_reads.py::{_TAIL_POLL_INTERVAL_S, _FEED_TICK_S, _signed_ticks, cycle_event_frames,
  _still_reads, _Owned, _offered_definitions, feed_versions, feed_frames}`; `application/caller.py::Caller.still_signed`;
  `infrastructure/identity/accounts.py::still_carried`; `application/read_params.py` (the last sentence
  of `CycleEventsParams`' docstring); `infrastructure/CLAUDE.md` line 8; `docs/operations/access-model.md` and
  `docs/developer/stable-api.md` § 7b (one sentence each: "one tick"); `tests/edges/test_bearer_tokens.py` (the one
  `setattr` line naming `_FEED_TICK_S`).

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function.** Proof is the probes, printed throwaways, `gate.py --changed` per link, and at the tip
   `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report (this overrides
   `common.md` on ledger edits).
4. **No judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`, `application/maintenance/steps.py`,
   `infrastructure/landing_key.json`, `assets/behaviour_keys.json`. Both scripts call `rung_until`: its signature stays.
5. **Never opened:** `rung_until`'s callers (`dispatcher.py`, `host_surface.py`, `registry.py`, `spend_book.py`,
   `round.py`, `turns.py`), `jobs/interlock.py`, `main.py`, `deploy-linux/*`, `webapp/**` but generated files.
6. A refusal of the gate's surface-ledger or cost check is a stop, both numbers printed.
7. A link is one commit naming `h1d link N`; push `wip/h1d` after each. The co-author line names your model.

**GUARDS** (at `<BASE>`; run `\|` as `|`; a false one stops the links it names):

| Guard | Links | Check | Must print |
|---|---|---|---|
| 1. r24k landed | 3, 4 | `git grep -c "class FoldedLogs" <BASE> -- promptpotter` | `hierarchy_listing.py` 1 (nothing at `928d7871d`) |
| 2. h1e landed | all | `git grep -c "_created(subject" <BASE> -- promptpotter` | nothing |
| 3. every waiter | 1 | `git grep -c "rung_until(" <BASE> -- promptpotter scripts` | one each: `dispatcher.py`, `host_surface.py`, `registry.py`, `round.py`, `turns.py`, `spend_book.py`, `io.py`, `offline_run.py`, `offline_world.py` |
| 4. the Linux mask | 1 | `git grep -c "0x8 \| 0x80 \| 0x100" <BASE> -- promptpotter` | `io.py` 1 |
| 5a. the names are free | 1 | `git grep -nwE "Listening\|stamp_files" <BASE> -- '*.py'` | nothing |
| 5b. the wait stands | 3, 4 | `git grep -c "class Listening" <your tip> -- promptpotter` | `io.py` 1 |
| 5c. the floor's name is free | 4 | `git grep -nw "_FEED_FLOOR_S" <BASE> -- '*.py'` | nothing |
| 6. the watch's span | 2 | `git grep -c "deaths_swept(" <BASE> -- promptpotter` | `launching.py`, `reaper.py`, `main.py`, `launch.py`, `mcp/server.py` 1 each |
| 7. the sign-in's one reader | 4 | `git grep -c "still_signed" <BASE> -- promptpotter tests scripts` | `caller.py`, `cycle_reads.py` 1 each |
| 8. two clocks | 4 | `git grep -cE "_FEED_TICK_S\|_TAIL_POLL_INTERVAL_S" <BASE> -- promptpotter tests` | `cycle_reads.py` 4, `test_bearer_tokens.py` 1 |
| 9. the keys, recorded | all | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json` | as printed |

**`FoldedLogs` is known here by r24k's brief alone:** `stamped` (roots read by `stamp_of`), `files`, `unmarked`, a
computed `version`, and `logs` (`stamped` and `files`). Where the landed type differs in names, follow it; where it
differs in kind, stop on the green prefix and name the def. Never redesign it, never add a second type beside it.

## Symptoms at BASE
1. `feed_frames` re-reads every subject's stats each 2 s and `cycle_event_frames` its ledger each 0.5 s, per open page,
   through `_signed_ticks`. Line 8's probe names neither constant, so it passes with both standing.
2. **What a write-woken stream would miss on Linux.** The mask hears a close after a write, a move in and a making; it
   hears no delete and no move out. So unheard: a sign-out (`oidc.py::OIDCSessionStore.delete` unlinks the session) and a
   definition file removed.
3. `io.py::stamp_of` reads `.stamp-epoch` beside `.stamp`, and `_compact_stamp` ends in a truncate and a write to the
   epoch: a wait on `.stamp` alone misses the settled version.
4. `definition_files` lists the layers that stand, so a `family.yaml` added above a definition is on no list.
5. No write marks: a session's `expires_at`, and the beat's edge (`run_state.py::_beating`, the ledger's mtime plus
   `RUN_FRESH_S`), which the page shows as a wedged run.
6. **`sweep_deaths` ends whole on any fault.** `sweep`'s steps are each `recorded`, so what still raises is
   `await_free`, `read_box`, and `recorded` itself where its line cannot be filed; then the `except*` arm's own
   `recorded` raises too. The same raise ends `periodic.py::periodic_sweep`'s loop, against `recorded`'s docstring.
7. **A refused deploy's end is told to nobody.** `interlock.py::stamp_deploy_hold` stamps the take. `update.sh` can
   still exit "nothing changed" with the server up (`deploy-wait`'s second answer, `land-data --dry-run`): the kernel
   drops the lock, no write says so, and `registry.py::_heads`, which offered nothing while it was held, is asked again
   only at the next release or the periodic sweep. On a clock the page hides the first half.

## Decided
1. **One mechanism, one new shape.** `Listening` (a context manager in `io.py`) is `rung_until`'s own filing, listening
   and event, lifted out: `listen(*subjects)` files the places anew and unfiles the rest; `rung(until=None)` awaits the
   next wake, or the wall-clock instant `until`; its exit unfiles all. **A wake is latched:** one that came since `rung`
   last returned makes the next `rung` return at once; the latch is cleared as `rung` returns, so before the read, never
   after it. A `listen` that moves the places keeps it. `rung_until` becomes the first reader, its take where it is
   today, on the loop. The streams are the second, their read off the loop.
2. **Why the take of `rung_until` does not move off the loop** (h1b's census said it would): the takes of a run
   (`turns.py`, `spend_book.py::until_moved`, `round.py`) read state its loop owns, and a thread hop there could reorder
   what the legs judge (the planner's inference, untrialled). The streams need more than a thread
   anyway: a set of subjects that moves, and an instant.
3. **Only the sleep is ever cut short.** `until` bounds `Listening`'s event alone, never a read: `CycleLedgerTail.read_new`
   moves its cursor inside the read, so a read cancelled in its thread loses that batch.
4. **`stamp_files(root)`** is the one def of a stamp's two files; `stamp_of` reads it. No other file spells `.stamp-epoch`
   for a wait.
5. **The Linux mask gains `0x40 | 0x200`** (moved out, deleted). A wake is by name, so other names' deletes wake nobody.
6. **A fault ends the one wait it befell.** A death's own wait files its fault; the others stand. `recorded` logs a pass
   it cannot file (`logger.exception`, as `heartbeat.py` does) and never raises. A box that does not read now is read
   again at its next write. Only a refused listen ends the watch, filed under `DEATHS_STEP`; the periodic sweep then ends
   the dead. **Nothing retries on a clock, and nothing spins.**
7. **The deploy's lock is one more hold whose end the kernel tells,** so its watch joins `sweep_deaths`' group: once the
   jobs stamp says a deploy holds, `await_free` the lock, then `stamp` the jobs subject and `JobRegistry.promote`. The
   stream hears the stamp and races nothing. No new name on the span: the lock ends with its holder's process.
8. **`FoldedLogs` gains `until: float | None`:** the first instant its version moves with no write. The store's is the
   earliest beat's edge among the producers beating now. Its `logs` spell `stamp_files` for each stamped root.
9. **The sign-in is read once, whole.** `still_signed`'s bool becomes the sign-in's own folds or `None` where it no
   longer stands: the carrier's file (the session's, or the tokens'), the grants, the blocklist, the principal's and the
   delegator's `user.json`, and `until` the session's `expires_at`. No path of a session is ever logged or raised.
10. **The feed keeps its pace as a floor, after a send** (`_FEED_FLOOR_S = 2.0`): a busy run re-asks no read more often
    than today, against the caller's read bucket. An idle account wakes nothing. The tail has no floor.
11. **Accepted, said in a docstring:** two things are heard at the feed's next wake, not at once, since no name is known
    to listen for: a definition directory a hand makes, and the host's first sign-in while the exhibit is followed.
12. **Test ruling: no fact.** A lost death stands in `machine-status` and the periodic sweep ends it; a silent stream is
    recovered by a reload. The revoked token's stream is already held by `test_bearer_tokens.py`.

## Probes (`<BASE>` → after)
| Check | Before | After |
|---|---|---|
| `git grep -cE "_FEED_TICK_S\|_TAIL_POLL_INTERVAL_S\|_signed_ticks" -- promptpotter tests` | 2 files | nothing but line 8's probe |
| `git grep -c "STAMP_EPOCH_FILE" -- promptpotter/infrastructure/store/io.py` | 5 | no more than 5 |
| `git grep -c "except\*" -- promptpotter/application/jobs/reaper.py` | 1 | nothing |
| `git grep -c "asyncio.sleep" -- promptpotter/application/cycle_reads.py` | 1 | 1, the floor's |
| `landing_key.json`'s `key`, `behaviour_keys.json`, `--digests` | as at base | **equal** |

## Link 1: the wait is one thing its readers hold
**Owns.** Link 1's file set. **Change.** Decisions 1 to 5.
**Proof.** Printed throwaways on a scratch home, base and tip: (a) a waiter on a file that is then deleted, and one on a
file moved out: rung at the tip; (b) one stamp driven past `_STAMP_COMPACTS_AT` by a second process, a waiter on
`stamp_files`: its last read equals the settled `stamp_of`; (c) `rung(until)` returns at the instant with no write, and
at a write before it; (d) a write made after `rung` returned, its read still in a thread: the next `rung` returns at once
with no further write; (e) after each, `len(io._WAITS)` is 0. Every leg `UNMOVED`.
**Stop-if.** (d) sleeps. A leg moves: name the caller. A caller's take now runs a second time where it
ran once, other than at a delete.

## Link 2: a watch outlives a fault, and a hold's end is a write
**Owns.** `reaper.py`'s three defs. **Change.** Decisions 6 and 7.
**Proof.** Printed throwaways: (a) two producers holding a job each, the first one's wait made to raise: base files no
second END, the tip files it, and `unswept` names the fault; (b) `record_pass` made to raise once: the next death is
filed; (c) the box unreadable for one read: the next line's death is filed; (d) on Linux, a shell `flock`s
`jobs/.deploy.lock`, `deploy-wait` stamps it, the shell exits: the stamp moves again and a launch queued meanwhile is
offered, at base neither until the sweep; (e) processor time of an idle minute under a standing fault, near zero.
**Stop-if.** (e) spins. A leg moves with the added watch. `promote` from a process that serves no launches starts one
its account's limits would not.

## Link 3: a version names every write that moves it, or the instant it moves
**Census first, printed.** Each `unmarked` part of the landed `FoldedLogs`, and each input of `_still_reads`: the file
whose write moves it, or its instant. A box line already marks a job's asks, moves and swept death.
**Owns.** Link 3's file set. **Change.** Decisions 4 and 8. `definition_files` stays, so what a definition folds does not
move; one def beside it names what a version listens to: those files, and for each directory strictly between the tier's
root and the leaf its `family.yaml` and `dataset.yaml`, standing or not, an absent one's signature reading `None`.
`definition_version` reads that def. `exhibit.py` names what turns the exhibit on or off: the caller's own account and
the named campaign's stamp.
**Proof.** For each write of the census done once by its real writer: which file of `logs` it closed, moved or deleted,
and that `version` moved. `definition_layers` of every shipped definition, equal at base and tip. The six rows' 304s: base's
and the tip's equal over the `potter/resumed` leg's home.
**Stop-if.** A part has neither a write nor an instant and is not in decision 11: name the def, land the prefix.

## Link 4: the streams wait
**Owns.** Link 4's file set. **Change.** Decision 9, after a printed census of the sign-in's inputs (each one's file or
instant, no session path printed). One def beside the two streams holds the loop, and each stream is its reader:
listen to the logs; read, off the loop, the sign-in, the answer and the logs it folded; end where the sign-in is gone;
hand the answer on; where the read folded a log not listened to, listen and read again at once; else sleep until a wake
or the earliest `until`. So no stream sleeps on an answer read before its listen stood. The feed's logs are the union of its subjects'; the tail's are its ledger, the landing's stamp file, and the exhibit's where its address
is the exhibit's. Decision 10 is the feed's own sleep after it sends. The frames are the ones served today. Line 8's
probe regex gains the two dead constants; `_FEED_TICK_S` in the test becomes `_FEED_FLOOR_S`, no assertion touched.
**Proof.** The resumed-tail leg's `read.json` `UNMOVED`. A printed throwaway, base and tip, seconds from write to frame
and the frames in order, for: a ledger append, a command, a draft, a definition edited, one deleted, a `family.yaml`
added, a store appearing, a producer killed, a run wedged past `RUN_FRESH_S`, a deploy taken and refused, the exhibit
archived; a write made while the read stands in its thread, framed with no further write; and seconds to the stream's end
for a token revoked, a sign-out, an expiry, a block. Then an idle minute with
ten pages open (wakes, processor time), and a busy leg beside an open feed and tail (frames and reads per second, both
sides). Then each stream's client dropped: `len(io._WAITS)` is 0.
**Stop-if.** A frame base serves is not served, bar decision 11, or waits for a second write. A subject
frames more often than at base. An idle stream wakes itself: name the write its read makes. A sign-in cut off holds its stream past base's tick plus the floor.

## What moves
- **L, T, B and `--digests` hold; no step is owed.** Every leg `UNMOVED` under `--against <BASE>`.
- **P / SC moves once** (link 4): `CycleEventsParams`' docstring says "the first tick", and the contract hashes
  descriptions. Print the diff: that sentence alone.
- **Behaviour:** an idle page costs no read; a change shows as it is written; after a refused deploy the queue starts at
  once. An embedded host's stream outside `deaths_swept` hears a death at the beat's edge, not at the death: print it.
- **L4 seats.** `io.py` is on an outside manifest's import closure: print each seat's key at base and tip, name any that
  moved; the lander decides.

## Lander's checks
- The generated files (the OpenAPI document, `served_contract.py`, the webapp's) are regenerated on the merged tree, never
  merged by hunk; `SERVED_CONTRACT`'s diff is link 4's sentence. `--against <BASE>` and `--digests` on the merged tree.
- **Windows:** link 1's (a) to (e), link 2's (a) to (c), and link 4's table. There a listen holds a
  directory, so a directory above it cannot move: `move_tree`'s caller `accounts.py::claim_default` with a stream open on
  the terminal's account is one line of that table.

## Overlap: who shares what
- **WAITS-ON r24k** (links 3, 4), so after r24g. r24k makes `FoldedLogs`, `store_version`, `account_version`,
  `machine_version`, `feed_versions`, `_Owned.stores_found` and `_offered_definitions` what link 3 and 4 extend. r24g edits
  `cycle_reads.py::{CycleFrame, _batch}` and `CycleEventsParams`' route.
- **h1f** edits `io.py` (`_ANCHORS`, `_created`, an opening def) and `infrastructure/CLAUDE.md` (another section): no def
  shared, never beside, either order.
- **r24i** edits `read_params.py`; **r24l** rewrites `feed_versions` and the feed's subject: never beside links 3, 4.
- **cmp2a** edits `hierarchy_listing.py::_campaign_tags`: no def shared; never beside link 3. **h1c** edits
  `jobs/registry.py`: no file shared.

## Report
As `common.md` says, and: which half you built; link 3's census; each throwaway at base and tip; the keys,
`SERVED_CONTRACT`, each seat's key and `--digests` at both; `--against <BASE>` per leg. CHANGELOG lines: a page shows a
change as it is written, and an idle page asks for nothing; a queued launch starts as soon as a refused deploy ends.
**Ledger hunk.** § R24, after link 2: strike **`sweep_deaths` never restarts after a fault**. After link 4: strike **A
change is found by a stat walk on a clock, never announced**. After link 2 alone, that row stays, its chain "h1d links
3 and 4, after r24k".
**Proposed row, the lead's to file or refuse** (§ R24, chain h1g, WAITS-ON h1d; files `jobs/dispatcher.py`,
`host_surface.py`): `_settled` and `_task_result` fold a command log on the event loop. Print what one such take costs on
the longest log of a leg's home, so the lead decides on a number.
**Accepted, no row:** Windows listens with one thread per directory; print how many ten open pages hold.
**Symptoms, never fixed here:** `backend.py::_reachable_within` and `send_pacing.py::held_slice` wait on a clock, for what
is outside the box and writes nothing here.
