# h1f: an account is made by its opening alone

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **A write or a lock open re-makes an erased account**
(h1e, 12-23). **The root sentence:** what a delete removes is an anchor, and an anchor is made by its one opening. An
account and an inner tree are removed by a delete (`account.py::delete_account`, `campaign_store.py::
delete_inner_tree`) and are missing from `store/io.py::_ANCHORS`, so every write and lock open under one re-makes it.
They join the anchors; each is made by its opening, and every other writer finds it or answers `NotFoundError`.

**Rows it dissolves:** that row, whole. **Unify-check with h1e, ruled:** one family (nothing re-makes what a delete
removed), two defs. h1e takes the wait off `_created`; h1f completes `_created`'s own list. Neither closes the other:
with h1f alone a wait still makes `.workspace/` on a standing account and raises out of the listen; with h1e alone
the filing re-makes the tree. h1e's brief was right not to own it. No kept answer survives an erase (nothing of the
account may stay, `dispatcher.py::Handled.erases_filing`), and no check in `dispatcher.py` is added: a check before
the write is a race the anchor does not have.

**Two links. No landing key, no step, no record, no wire move; the command log's shape holds.** Model: Opus. Chain id
`h1f`. Push only `wip/h1f`, `arc/h1f`, `out/h1f-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, WITH h1e landed (guard 1). Start with `git checkout -B arc/h1f <BASE>`.
Counts below were read at `5e68f59b4` (h1b; before h1e). Cite defs, recount. A refusal of the gate's surface-ledger
check is a stop, both numbers printed.

**FILE SET** (any other file is a cut):
- `promptpotter/infrastructure/store/io.py`: `_ANCHORS`, its comment, `_created`'s docstring, `refuse_off_workspace`,
  and ONE new def, the opening (decision 2). Nothing of `rung_until`, the listeners, the locks.
- The openings, one call each: `application/account.py::arrive`; the terminal's entries `presentation/cli/main.py`
  and `application/embedded_run.py` (their one `build_stores` site each); the inner tree's,
  `infrastructure/store/stores.py` (its inner `build_stores` site, line 176 at `5e68f59b4`).
- The judge's own openings, the same one call each, nothing else in the file: `tests/factories.py::workspace`,
  `tests/edges/factories.py`, `tests/journeys/conftest.py`, `tests/world.py`, `scripts/offline_run.py`,
  `scripts/offline_world.py`, `scripts/smoke_wheel.py`, `scripts/gatehouse/definitions_open.py`.
- `tests/edges/test_host_surface.py`: one fact (decision 6). `promptpotter/infrastructure/CLAUDE.md` § One deleter:
  one sentence and its probe.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **One new test function, decision 6's, and no other.** Proof beside it: the probes, printed throwaways,
   `gate.py --changed` per link, and at the tip `scripts/gate.py --against <BASE>` and `offline_run.py --digests`.
2. **No designed red.** Any red at base stops you, named. Link 1's census runs on a patch you never commit.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. **No step, no key file:** `application/maintenance/steps.py`, `infrastructure/landing_key.json`,
   `assets/behaviour_keys.json`, `scripts/leg_store.py`, `scripts/gate.py`. A judge file of the set gains its one
   opening call and no other line.
5. **Never opened:** `commands/dispatcher.py`, `commands/account_acts.py`, `host_surface.py`, `spend_book.py`,
   `store/command_log.py`, `presentation/api/deps.py` (a request opens nothing).
6. **Entry-point parity:** the opening is one def; no door spells the rule.
7. A link is one commit naming `h1f link N`; push `wip/h1f` after each. The co-author line names your model.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| h1e landed | `git grep -c "_created(subject" <BASE> -- promptpotter` | nothing |
| the anchors, in one file | `git grep -c "_ANCHORS" <BASE> -- promptpotter scripts tests` | `store/io.py` 2 |
| a workspace's shapes | `git grep -c "WORKSPACE_SHAPES" <BASE> -- promptpotter` | `io.py` 5, `file_kinds.py` 2, `layout.py` 1, `application/CLAUDE.md` 1 |
| the one opening of an account | `git grep -c "users.save(" <BASE> -- promptpotter` | `application/account.py` 1 |
| the erase holds the accounts lock | `git grep -c "ACCOUNTS_LOCK" <BASE> -- promptpotter/application/account.py` | 3; `arrive` and `delete_account` both |
| who builds stores | `git grep -c "build_stores(" <BASE> -- promptpotter scripts tests` | 24 files, 45 sites |
| no fact erases an account | `git grep -c "delete_account" <BASE> -- tests` | nothing |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json` | as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE (the planner ran these on Windows; `h1e-throwaways/{retry,trials,anchor}.py`)
1. **A retry that outlives its account re-makes it.** Two self `delete-account` calls under one idempotency key on
   one `Stores`, the second 10 ms behind: the first erased the account; the retry's `_settled` ended `None`; the
   dispatcher FILED the retry; `projects/<id>/` came back holding `.workspace/commands.jsonl` (the command, naming the
   erased id and its token id) before the act answered `NotFoundError`. 3 of 3.
2. **What the run did not walk:** the API's auth. The run reused a `Stores` built before the erase, which is a
   request that authenticated before it. A request arriving after it meets its dropped token at the door. The live
   window is a call in flight across the erase, by the account or its delegate.
3. **Every maker is open to it.** `_created` has eight sites: `claim_dir`, `write_bytes` (2), `held_bytes`,
   `_append_held`, `open_append`, and the lock opens `_take` and `KeyedLocks._opened`. One `commands.file()` through a
   stale `Stores` re-made `.stamp`, `.workspace/`, its lock, its stamp and the log.
4. **`arrive` opens on any act.** `account.py::account_of` ("opened first where none is") is reached by a launch's
   quota and three account acts: a call in flight across an erase can write `user.json`, the email in it, anew.
5. **`_ANCHORS`' comment says "what a delete removes"** and lists a campaign, a cycle, a draft.
6. **The shape, patched in from outside** (`anchor.py`: both workspace shapes appended to `_ANCHORS`, the opening
   stood in for): the same retry answered `NotFoundError: account '<id>' is gone` and left nothing, 3 of 3.

## Decided
1. **`_ANCHORS` gains both `WORKSPACE_SHAPES`:** `projects/*` as "account", `.inner/*/*` as "inner tree". `_created`
   is not otherwise edited: its climb already refuses under an absent anchor, at any depth.
2. **One opening def in `io.py`,** beside `claim_dir`: it refuses a path off `WORKSPACE_SHAPES`
   (`refuse_off_workspace`, folded in if that leaves it one caller) and makes the directory if absent. It is the only
   way a workspace comes to stand; grep the name you give it for collisions first.
3. **Who opens.** An account: `account.py::arrive`, inside the accounts lock it already holds, before `_consent`;
   `delete_account` holds the same lock, so an opening and an erase never interleave. The terminal's account, which no
   sign-in opens and no delete removes (`host_undeletable`): its two entries. An inner tree: where its `Stores` are
   built for a launch. `claim_default`'s `move_tree` makes the signer's directory by rename: no opening call.
4. **A request opens nothing.** `build_stores` and `api/deps.py` stay as they are. A call in flight across an erase
   answers `NotFoundError("account '<id>' is gone")` from its first write or lock: `_created`'s words, a 404.
5. **`arrive` on an erased account (symptom 4) is link 2's census, not a redesign.** Print each caller of
   `account_of` and whether a signed-in account can reach it with no `user.json`. If none can, `account_of` loads and
   refuses where none stands, and the terminal's entries arrive. If one can, stop with the list.
6. **Test ruling: one fact.** A retention keeping what it must delete is silent and unrecoverable, and its guard is a
   list at one choke point (`tests/CLAUDE.md` rung 3: pinned by ONE fact, or deleting the row is green). One function
   in `tests/edges/test_host_surface.py`, the dispatcher's door file: an account files one keyed command, is erased by
   the real `delete_account`, and the same call retried on the `Stores` built before answers `NotFoundError` with no
   `projects/<id>/` standing. No second case, no row per maker.

## Probes (`<BASE>` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c '"account"\|"inner tree"' -- promptpotter/infrastructure/store/io.py` | nothing | as landed |
| the opening def's callers, `git grep -c "<its name>(" -- promptpotter scripts tests` | nothing | the file set's, one each |
| `landing_key.json`'s `key`, `behaviour_keys.json`, `SERVED_CONTRACT`, `--digests` | as at base | **equal** |

## Link 1: the census, then the anchors and the openings
**Owns.** The file set but `account_of`. **Change.** Decisions 1 to 4.
**First act, uncommitted:** append the two shapes to `_ANCHORS` and run `gate.py --py`. Every red is a workspace no
opening made. Print them grouped by the `build_stores` site (or bare path) that should have opened it. They must
reduce to the file set's openings. Then land anchors and openings in ONE commit: no commit stands red.
**Proof.** The fact, green. A printed throwaway, base and tip: symptom 1's retry; a `commands.file()`, a
`take_lock` and a `claim_dir` under an erased account through a stale `Stores`, each answering `NotFoundError` and
leaving nothing; an inner tree deleted under a stale inner `Stores`, the same. A first sign-in still opens (`arrive`
on a fresh id leaves `user.json`). Every leg `UNMOVED`.
**Stop-if.** The census names an opening outside the file set, or more than one per file: print the list, land
nothing. A leg or journey writes under an identity no entry opened and the fix would be a second opening rule. A
maintenance step or the landing writes under a workspace it must first make. `refuse_off_workspace`'s callers move.

## Link 2: `account_of` opens nothing
**Owns.** `application/account.py::{account_of, arrive}` and decision 3's terminal entries.
**Change.** Decision 5. **Proof.** The census printed; a throwaway: `account_of` on an erased account's stale
`Stores` raises and leaves nothing; the terminal's first `new` on a fresh home still runs (one offline leg).
**Stop-if.** Decision 5's stop. A refusal word is needed that no existing error carries.

## What moves
- **L, T, B, P / SC and `--digests` hold; no step is owed.** No file's shape moves: every workspace on a landed home
  stands already. `file_kinds.py::Kind.WORKSPACE` reads `WORKSPACE_SHAPES`, which is not edited.
- **Behaviour:** a call in flight across an erase ends `404 account '<id>' is gone` and writes nothing; a write under
  a workspace nobody opened refuses where it once made it.
- **L4 seats.** `io.py` is on an outside manifest's import closure: print each seat's key at base and tip, name any
  that moved; the lander decides.

## Stop-if (every link)
- A leg reads other than `UNMOVED`; a key, `SERVED_CONTRACT` or a `--digests` line differs.
- The change needs a file of house rule 4 or 5, or a second line in a judge file.

## Overlap: who shares what
- **WAITS-ON h1e** (guard 1). **Never beside** a chain editing `store/io.py`, `application/account.py` or
  `store/stores.py`. **h1d** (queued, `rung_until`) runs after or before, never beside; say which you met.
- **e1, b2** (live; holdout and judge lane, `steps.py`): they hold `scripts/offline_run.py` and judge files. h1f's one
  line in each is a share: claim only once neither is live, or stop at the census and report.

## Report
As `common.md` says, and: the census list; each throwaway at base and tip; the keys, `SERVED_CONTRACT`, each seat's
key and `--digests` at both; `--against <BASE>` per leg. CHANGELOG line: a request still running when its account is
deleted is refused and leaves nothing behind.
**Ledger hunk.** § R24: strike **A write or a lock open re-makes an erased account** (text in § Ledger row below).
**Symptoms, never fixed here:** `delete_account` refuses for a live job and for no live command; `reaper.py` and
`reset.py` walk `projects/*` by directory, `account_dirs` by `user.json`.

## Ledger row (for the lander, under § R24, filed at h1e's landing)
- **A write or a lock open re-makes an erased account** (h1e, 12-23; chain h1f, after h1e): `store/io.py::_created`
  makes every missing parent that is no anchor, and `_ANCHORS` lists a campaign, a cycle and a draft, never an account
  or an inner tree, which a delete also removes. A call in flight across `account.py::delete_account` files on the
  gone account (`dispatcher.py::_filed`) and `projects/<id>/` returns holding its command log; `account_of` can write
  `user.json` anew (run on Windows on a `Stores` built before the erase: 3 of 3; the API's auth not walked). Root: an
  account and an inner tree are anchors, each made by its opening alone. **Re-test:** a keyed command retried on a
  `Stores` built before its account's erase answers `NotFoundError` and leaves no `projects/<id>/`.
