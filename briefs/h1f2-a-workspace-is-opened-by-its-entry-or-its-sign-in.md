# h1f2: a workspace is opened by its entry or its sign-in, and by nothing else

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **A write or a lock open re-makes an erased account**
(h1e, 12-23). **The root sentence:** what a delete removes is an anchor, and an anchor is made by its one opening. An
account and an inner tree join `store/io.py::_ANCHORS`. Three openings make them: a writer process's entry opens the
BOX's workspace, a sign-in opens a PERSON's, a launch's walk opens an INNER TREE. Every other write, lock, read or
request finds its workspace or answers `NotFoundError`.

**It replaces h1f,** which stopped at its census (`origin/out/h1f-report:report.md`; read it, and its
`h1f-throwaways/`). What that stop found, and how this brief answers it:
- The server's boot, the auth-off host's first command and a refused sign-in all write the box's workspace
  (`health.py::box_stores`) before any opening. **Answer:** the box's workspace has its own opening, at the entry.
- `stores.py::inner_tree` is every read's walk. **Answer:** it opens nothing; the launch's walk does.
- `account_of` still re-made an erased account, because `arrive` was an opening. **Answer:** `arrive` opens nothing.
  It writes a person's record into a workspace that stands, so h1f's link 2 is gone: no edit to `account_of`.

**One link. No landing key, no step, no record, no wire move; the command log's shape holds.** Model: Opus. Chain id
`h1f2`. Push only `wip/h1f2`, `arc/h1f2`, `out/h1f2-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/land/b2` at your claim (`2a7ecf5d0` when planned; h1e is in it, guard 1). Start with
`git checkout -B arc/h1f2 origin/land/b2`. Cite defs, recount. A refusal of the gate's surface-ledger check is a stop.

**FILE SET** (any other file is a cut):
- `promptpotter/infrastructure/store/io.py`: `_ANCHORS`, its comment, `_created`'s docstring, `refuse_off_workspace`,
  and ONE new def beside `claim_dir`, the opening (decision 2).
- The three openings, one call each: `application/maintenance/landing.py::land_at_entry` (the box's);
  `application/account.py::sign_in` (a person's); `application/inner/spawn.py::_resolve_inner_cell` (an inner tree's).
- The judge's own openings, one call each and no other line: `tests/factories.py::workspace`,
  `tests/edges/factories.py::minted_inner_tree`, `tests/edges/conftest.py` (the token box, `writer-1`),
  `tests/edges/test_queued_grants.py::_owned` (`owner-9`), `scripts/offline_run.py::stand_in_fetch`.
- `tests/edges/test_host_surface.py`: one fact (decision 7). `promptpotter/infrastructure/CLAUDE.md` § One deleter:
  one sentence and its probe.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **One new test function, decision 7's, and no other.** Proof beside it: the probes, printed throwaways,
   `gate.py --changed`, and at the tip `scripts/gate.py --against <BASE>` and `offline_run.py --digests`.
2. **No designed red. Two reds stand at base and are not yours** (h1f's report): `gate.py --only offline-run` rewrites
   the five `behaviour_keys.json` fingerprints on Linux, and `doc-claims` cites `domain/archive_row.py::Grading`. Print
   both at base and tip; the tip must rebuild the SAME five as the base rebuild. Any other red at base stops you.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. **No step, no key file:** `maintenance/steps.py`, `infrastructure/landing_key.json`, `assets/behaviour_keys.json`,
   `scripts/leg_store.py`, `scripts/gate.py`.
5. **Never opened:** `main.py`, `presentation/cli/main.py`, `presentation/admin_bot.py`, `application/embedded_run.py`,
   `application/worker.py`, `application/health.py`, `application/browser_sign_in.py`, `presentation/api/deps.py`,
   `store/stores.py`, `commands/dispatcher.py`, `host_surface.py`. Each already reaches an opening (§ The entries).
6. **Entry-point parity:** the box's opening is spelled once, where every entry already lands; no door spells it.
7. One commit naming `h1f2 link 1`; push `wip/h1f2` after it. The co-author line names your model.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| h1e landed | `git grep -c "_created(subject" <BASE> -- promptpotter` | nothing |
| the anchors, in one file | `git grep -c "_ANCHORS" <BASE> -- promptpotter scripts tests` | `store/io.py` 2 |
| every writer entry lands | `git grep -l "land_at_entry" <BASE> -- promptpotter/main.py promptpotter/presentation promptpotter/application` | `main.py`, `cli/main.py`, `admin_bot.py`, `worker.py`, `embedded_run.py`, `landing.py` |
| the box's identity, one def | `git grep -c "registered_or_default_identity(" <BASE> -- promptpotter` | `account.py` 1, `health.py` 1, `embedded_run.py` 1, `admin_bot.py` 1, `api/deps.py` 1, `cli/main.py` 1 |
| one sign-in, one arrival | `git grep -n "arrive(stores" <BASE> -- promptpotter/application` | `account.py` 3: the def, `account_of`, `sign_in` |
| the launch's inner walk | `git grep -c "inner_tree(" <BASE> -- promptpotter/application/inner/spawn.py` | 2 (`_resolve_inner_cell`, and `_ran_where`, a read) |
| no fact erases an account | `git grep -c "delete_account" <BASE> -- tests` | nothing |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key` | as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE
1. **A call in flight across an erase re-makes the account.** h1f ran it at this base: after `delete_account`, a
   `take_lock`, a `claim_dir`, a ledger append and `account_of` through a stale `Stores` each re-made the tree, 4 of 4.
   The planner ran the keyed retry on Windows before h1e: the dispatcher filed it and `projects/<id>/` came back
   holding its command log, 3 of 3 (the API's auth not walked: the `Stores` was built before the erase).
2. **`_ANCHORS`' comment says "what a delete removes"** and lists a campaign, a cycle, a draft.
3. **The box's workspace is made by whoever writes first:** `health.py::_recorded` at boot, the auth-off host's first
   filing, `browser_sign_in.py::sign_in_refused`, a terminal verb's first write.
4. **A person's workspace is made by its first write too,** which `arrive` (through `account_of`) can be for an
   account erased a moment before.
5. **An inner tree is made by its first campaign's `make_dirs`**, under a walk every read shares.

## Decided
1. **`_ANCHORS` gains both `WORKSPACE_SHAPES`:** `projects/*` as "account", `.inner/*/*` as "inner tree". `_created`
   is not otherwise edited.
2. **One opening def in `io.py`,** beside `claim_dir`: it refuses a path off `WORKSPACE_SHAPES` and makes the
   directory if absent. `CycleEventLog.open_workspace` holds that name already: pick another, grep it first.
3. **The box's opening rides `land_at_entry`,** on every path that returns (landed already, or landed now): the
   workspace of `health.py::box_stores(root)` (`landing.py` imports `health` already), which is also the
   auth-off caller's, and the terminal's, the bot's and the embedded host's default. All five entries call it today,
   so the lead's "server boot, after landing, before `health.check`" holds with no line in `main.py`, and the bot
   started before any server and the CLI's first command on a fresh home are the same fact. The host's account is
   never deleted (`host_undeletable`), so this re-makes nothing a delete removed.
4. **The box's opening writes no `user.json`.** Read from the code: `arrive` on the host's first sign-in must still
   answer `opened=True`. `browser_sign_in.py::ring` announces an account, and files it to the CRM, only then, and
   `arrive` files `account_created` with the device. `claim_default` moves `projects/default` to the signer and
   rewrites a `user.json` it finds; a record written at boot would make that first sign-in an old account. It would
   also put a `default` row in every `read_accounts` walk and one in `count_accounts` before anyone arrived (no
   admission change at `MAX_ACCOUNTS=0`: the host is exempt and every other is refused already). The host does go
   through the one opening def; the record stays `arrive`'s, written when a person or a launch first needs it.
5. **A person's opening is `account.py::sign_in`,** before its `arrive`. `arrive` opens nothing: on an erased
   account its `_consent` append answers `NotFoundError`, so `account_of` re-makes nothing and is not edited. A
   bearer's and a delegate's account signed in before they existed. An account named at the terminal (`--tenant`,
   an embedded host's own `stores`) must stand: naming an erased id re-makes nothing.
6. **An inner tree's opening is `_resolve_inner_cell`,** on the tree `inner_tree` hands it. `_ran_where` reads.
7. **Test ruling: one fact,** as h1f's: one function in `tests/edges/test_host_surface.py`. An account signs in and
   files one keyed command; the real `delete_account` erases it; the same call retried on the `Stores` built before
   answers `NotFoundError`, `account_of` on it raises too, and no `projects/<id>/` stands.

## The entries, walked by reading (prove each row in § Proof)
| Entry | On an empty home | For an erased account |
|---|---|---|
| CLI, a verb that lands (and `/potter-run`) | `land_at_entry` opens `projects/default`; the verb writes | `--tenant <id>`: first write `NotFoundError`, nothing made |
| CLI, a read or an as-is verb | opens nothing, writes nothing | reads empty |
| `embedded_run.py::enter` | lands, so the box stands; `run_campaign` writes | its own stale `stores`: `NotFoundError` |
| server boot (REST, webapp, the HTTP MCP door) | `_open_server` lands first, so `health.check`, a refused sign-in and the auth-off first command find the box | a call in flight: 404 `account '<id>' is gone`; `main.py::_bank_refusal` swallows the same; the next request meets its dropped token |
| a browser sign-in | `sign_in` opens the person's, `arrive` writes the record | a returning person opens a new account |
| the admin bot, before any server | `land_at_entry` opens the box | `--tenant <id>`: refused, nothing made |
| a worker | lands; its job's account stands (an erase refuses a live job) | not reachable |

## Link 1
**Change.** Decisions 1 to 7, in ONE commit: no commit stands red.
**First act, uncommitted:** anchors plus the three openings and the judge's, then `gate.py --py`. The census must be
empty but for the two base reds. h1f's census had 175 facts red with no opening and five sites left with its set.
**Proof,** printed throwaways on a scratch home, base and tip (h1f's `doors.py`, `act.py`, `inner.py`, `erase.py` are
the starting point): the server boots on an empty home; the auth-off host's first command answers 200; a refused
sign-in is filed; a read through `inner_tree` leaves `.inner` absent, and absent again after `delete_inner_tree`;
`erase.py` re-makes nothing in all four, the keyed retry added as a fifth; a first sign-in on a fresh home answers
`opened=True` and `count_accounts` is 0 before it; every row of § The entries. Every leg as at base.
**Stop-if.** The census names a site this set does not open: print it, land nothing. A fact or leg needs
`--tenant` or an embedded `stores` to MAKE an account. The host's first sign-in answers `opened=False`. The box's
identity read at entry (`host_user_id`, one account walk) shows in a leg's timing: print both sides.

## What moves
- **L, T, P / SC and `--digests` hold; no step is owed:** no file's shape moves, and every workspace on a landed home
  stands. **B:** the same five as the base rebuild (house rule 2). `Kind.WORKSPACE` reads `WORKSPACE_SHAPES`, unedited.
- **Behaviour:** a call in flight across an erase ends 404 and writes nothing; a workspace nobody opened refuses a
  write; `projects/default` stands after any writer's entry on a home with no registered host.
- **L4 seats.** `io.py` is on an outside manifest's import closure: print each seat's key at base and tip.
- **Windows is the lander's:** the keyed retry (`h1e-throwaways/retry.py`) there before the landing.

## Stop-if
- A leg moves from its base reading; a key, `SERVED_CONTRACT` or a `--digests` line differs.
- The change needs a file of house rule 4 or 5, or a second line in a judge file.

## Overlap: who shares what
- **r16h, r24g** run beside you and share files only: name each shared file and your hunk in the report. **Never
  beside** a chain editing `store/io.py::_created`, `account.py::{arrive, sign_in}` or `landing.py::land_at_entry`.

## Report
As `common.md` says, and: the census; each throwaway at base and tip; the entries table as run; the keys,
`SERVED_CONTRACT`, each seat's key, `--digests`; `--against <BASE>` per leg. CHANGELOG line: a request still running
when its account is deleted is refused and leaves nothing behind.
**Ledger hunk.** § R24: strike **A write or a lock open re-makes an erased account**.
**Symptoms, never fixed here:** `delete_account` refuses for a live job and for no live command; `reaper.py` and
`reset.py` walk `projects/*` by directory, `account_dirs` by `user.json`; a terminal `--tenant` typo is refused in the
anchor's words ("is gone") for an account that never stood.
