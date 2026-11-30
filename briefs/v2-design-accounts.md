# Design: ACCOUNTS, the opened account at the edge (2026-11-30, tree `adfdae41d`, read-only)

**The one object.** `infrastructure/store/account.py::Account`, frozen: `asker: IdentityContext` (who asks, what
they may do), `root: Root` (the home Host opened) and `inside: CyclePath` (the sandbox it stands in). It holds no
store. Only `Root.open(asker, inside=())` mints one, so holding an `Account` proves `io.open_home` ran (the
invariant of `98e2c9cc0`). Each piece opens its own files from it.

## 1. Today (`git grep` over `promptpotter/`)

| Fact | Holder | Written | Read |
|---|---|---|---|
| who asks | `shared/identity.py:107 IdentityContext` | built at `identity/accounts.py:197`, `:240`, `shared/identity.py:126`; re-cut by `exhibit.py:33` `replace` | `stores.identity` 69 reads in 34 files |
| verified once | `identity/oidc.py` (533; `OIDCSessionStore:462`), `tokens.py::token_of`, `accounts.py::identity_of_carrier` | `middleware/oidc.py:51`, then `deps.py:46 resolve_identity` | re-verified per stream tick: `caller.py:29 still_signed` (its only def; 93 `Caller` hits in 13 files) |
| the request rate | `jobs/quota.py:169 refuse_request_rate` | | `deps.py:103`, `host_surface.py:437` |
| which home | `store/root.py:11 Root` | `Root.from_env` at doors; re-made from a path at `stores.py:168`, `held.py:53`, `health.py:282`, `browser_sign_in.py:110` | `stores.root` 20 reads in 12 files |
| which home, again | `config/paths.py:60 home_from_env` | | 12 calls in 8 files; Accounts' is `grants.py:69 default_identity_paths` (9 calls: `account.py` ×6, `health.py:238`, `main.py:72`); `sealing.py:54`, `:59` read `os.environ` for the box key |
| the bag | `store/stores.py:46 Stores`, 19 fields + 7 properties | `build_stores(` 10, `tenant_stores(` 9, `local_stores(` 16, `sandbox_store(` 6, in 17 files | 68 application files; `stores: Stores` is a parameter 408 times in 77 files; `session.store` 127 in 25 |
| the bag in a job | `domain/job.py:210 LaunchedAs`: identity + 5 paths | `held.py:36` | `held.py:51` rebuilds a `Stores` |
| the sender of a send | `run_scope.py:52 RunScope.account: AccountHandle` | `admission.py:279`, `:320`, `runner/entry.py:206` | downcast `held(bound_account(), Stores)` at `llm/wallet.py:128`, `docker_host.py:35` (a Host fact, `jobs_dir`) |
| a second carrier | `session.py:162 Launch.identity` | `wiring.py:273` | none (`section0-topdown.md:59`) |
| the user | `user.json` (`user_store.py:16`), in the SANDBOX's tree (`stores.py:157 UserStore(tenant_dir)`) | `account.py:184`, `:292`, `jobs/quota.py:340` (Money's limit), `accounts.py:54 claim_default` (renames the terminal's tree) | `UserStore(` 8 in 5 files |
| what it agreed to | `consent.jsonl`, `ConsentLine` | 1: `account.py:91` | `account_trail.py:123`, `accepted_terms` |
| what it did | `AccountEventRecord` on the workspace ledger (`.workspace/events.jsonl`, run data) | 1: `account.py:102` | `account_trail.py:57` |
| grants, tokens, blocklist | `grants.json`, `tokens.json`, `blocklist.json` + 2 audit logs (`grants.py:27 IdentityPaths`) | `grants.py:121`, `:229`, `tokens.py:81`; grants and blocks are written twice (file, then audit) | `accounts.py`, every request |
| what it owns: datasets | `tenant_dataset_store.py` (219), `dataset_access.py` (440; 8 defs take `Stores`); tier roots are 2 bag fields | `write_own_definition`, `put_bank`, `relabel`, `record_cut` | `resolve_dataset(` 12 in 8 files; `stores.tenant_datasets` 29 in 15 |
| keys, coupon, charges | `wallet_store.py` (192): Money's, on the bag | | `api_keys` 8, `charges` 19, `grant` 3 |
| install settings | `config/settings.py` global | parsed once | 54 reads in 29 files; Accounts' are `MAX_ACCOUNTS` 3, `HOST_ADMIN_EMAIL` 2, `BOX_KEY_FILE` 2, `USER_RATE_*` 3, `PROMPTPOTTER_AUTH` 1 |

The wrong shape: `sandbox_store` rebuilds 19 fields to move four; the bag mixes three owners and one address.

## 2. The end state

**Events.** The account's log (`<account>/account.jsonl`, at the OWNER's tree, never a sandbox's): `AccountOpened`,
`SignedIn`, `TermsAccepted`, `SettingsSet`, `KeyPut` / `KeyRemoved` (provider and last4; the sealed secret stays
in its vault file), `Uploaded`, `RequestRefused`, `DatasetDefined`, `BankLabelled`. The host's log
(`identity/log.jsonl`): `GrantGiven` / `GrantRevoked`, `TokenMinted` / `TokenRevoked`, `EmailBlocked` /
`EmailUnblocked`, `AccountDeleted`. Money's family rides the account's log and is Money's to define.

**Folds** (pure, `domain/account_state.py`): `AccountState` (the user, settings, accepted terms, labels) and the
host's `DoorState` (grants, live tokens by digest, the blocklist). `user.json`, `grants.json`, `tokens.json` and
`blocklist.json` are no longer written: each is a fold, snapshotted as any fold is.

**Commands**: the existing `CommandKind` rows. Each handler takes an `Account` and appends; none takes a path.
**Views**: `me`, tokens, the trail and activity stay `ReadKind` rows over the two logs.

**One owner per fact:**
- who asks: `infrastructure/identity/accounts.py`, the only maker of an `IdentityContext`. Decisions § 0002 is
  amended: `Account` is the carrier past the seam, and `IdentityContext` is its `asker`.
- which home: Host's `Root`, the only reader of the environment, and the only minter of an `Account`. The dataset
  tier roots are `Root`'s fields (tests, `offline_run.py:960` and `exhibit.py:38` override them today).
- the account's tree versus a sandbox's: three functions over `Account` in `store/layout.py` (`account_dir`,
  `workspace`, `archive_home`), replacing 14 `tenant_workspace(` calls and `Stores`' 7 properties.
- what it owns: `store/datasets.py::Datasets(account)`: the tenant store and the three-tier resolution, one class.

**Imports.** `store/account.py` imports `shared/identity.py`, `domain/cycle_paths.py` and `store/root.py`
(→ `store/io.py`, which imports no `run_scope`). `run_scope.py` sits on the same ladder rank (`gate.py:226`), so
`RunScope.account` is typed `Account`: no Protocol, no downcast, no cycle. `identity/` reads no environment.

## 3. Boundaries (what crosses, as data)

| With | Crosses | Type |
|---|---|---|
| Host | Host reads the environment, opens the home, and hands the install's values. A job file carries `asker`, `home` and `inside` as JSON, no credential; the child re-opens with `Root.at(home).open(asker, inside)`. `jobs_dir` is Host's derivation from `root` | `Account`; in a job, `LaunchedAs{job_id, asker, home, inside}`; `Install` (frozen settings) `[U]` name, Host's |
| Money | Money opens its book from the account's tree; the concurrency limit and the coupon are folds of its events, never fields of `User`. Money hands nothing back | `Account` in; `KeyPut` names a key, the secret never crosses |
| Pipelines | a dataset resolved once | `ResolvedDataset` (`dataset_access.py:59`) |
| Runs | Runs' handle is the sandboxable remainder of the bag: `Workspace(account)` with `campaigns`, `drafts`, `commands`, `ruler`. Descent changes `account.inside` and nothing else | `Account`, `CycleHop` |
| Records | the archive opens from `archive_home(account)`; a row never names the account | `ArchiveHome` |
| Control | the door verifies, opens, and passes `Account`; a capability is checked at dispatch | `Account`; `Principal` on each event |

## 4. Deletions

| `file::def` | Lines |
|---|---|
| `application/caller.py` whole; `still_signed` moves to the stream's door | 45 |
| `stores.py::Stores` 14 fields and 7 properties, `build_stores`, `tenant_stores`, `sandbox_store` | ~120 of 219 `[U]` |
| `run_handles.py::AccountHandle`; the two `held(bound_account(..), Stores)` | 5 |
| `domain/job.py::LaunchedAs` 5 path fields; `held.py:36-58` | ~25 |
| `session.py:162 Launch.identity`, `wiring.py:273` | 2 |
| `grants.py::default_identity_paths`, `IdentityPaths`; `account.py:480-519`, six wrappers that only add the path | ~90 |
| `account.py::registered_or_default_identity`, `local_stores`, `_record`, `_consent`, `_tokens_file` | ~45 |
| `UserStore.save/update/_write`, `grants.py::_write/_append_audit/_write_emails`, `tokens.py::_write` | ~60 `[U]` |
| `deps.py::build_stores_from_identity`, `_caller`, `mounted_caller` | ~30 |
| `records/workspace.py::AccountEventRecord`, `AccountEvent` | 12 |

Added: `store/account.py` (~40), `domain/account_state.py` (~100), two migrations (deleted a release later).
**Net package lines: about −250 `[U]`** against ~430 removed.

## 5. Data

- **Survivors, migrated** (one-shot, under the landing): `user.json` + `consent.jsonl` → `account.jsonl`;
  `grants.json`, `tokens.json`, `blocklist.json` and the two audits → `identity/log.jsonl`. `api_keys.json`,
  `bulletins.json`, `oidc.json` and the sessions are untouched. Rows: `data_root.py:289-297`, `:375-379`.
- **Wiped:** `account_event` lines on the workspace ledger; a sandbox's own `user.json`.
- **Unaffected:** every cycle ledger, the archive, the caches. Job files are survivors: A2 ships their migration.

## 6. The falsifier

- **`tests/test_security.py`:** `test_a_delegate_acts_in_its_delegators_tenant_on_its_grant_clamped_to_the_owner_set`,
  `test_a_bearer_reads_as_its_account_and_commands_only_within_its_scopes`,
  `test_a_token_is_kept_as_its_hash_and_served_once_and_never_outranks_its_account`,
  `test_the_ceiling_counts_accounts_on_disk_and_never_refuses_an_existing_one_or_the_host`,
  `test_the_hosts_first_sign_in_takes_the_terminals_account_in_one_act_or_asks_again`,
  `test_concurrent_account_edits_and_an_acceptance_all_survive`, `test_a_survivors_write_reaches_the_disk_before_it_returns`,
  `test_a_write_is_placed_in_the_home_that_opened_it_and_one_before_any_raises`,
  `test_an_accounts_trail_holds_its_sign_in_consent_and_commands_in_time_order`;
  `tests/test_identity.py::test_a_sandboxed_mint_moves_no_account_label`.
- **Offline run** (`docs/developer/offline-run.md` § What lands where), every leg UNMOVED: `warm`, `pressed`,
  `resumed`, `pressed-resumed`, `skipped`, `skipped-resumed`, `every-adoption`, `potter/bench-paused`,
  `potter/arrived`, `diverged`, `rebased`, `gated`, `replicated`, `healed`, `unhealed`, `l4`, `interrupted`,
  `interrupted-twice`, `controlled`. `l4` is the leg that walks `inside`; `interrupted` crosses the process
  boundary. `--digests` stays equal on every link: a moved digest means a path leaked into a key.

## 7. The links (each one commit)

| # | What goes | Owns | Done when (`git grep -cE … -- 'promptpotter/*.py'` = 0) | Difficulty; easier after |
|---|---|---|---|---|
| A1 | `Account` lands; `Stores.identity`, `.root`, `.tenant_id`, `.shared_root`, `.projects_root` become `stores.account`; the handle and both downcasts go | `store/account.py`, `root.py`, `run_handles.py`, `run_scope.py`, `stores.py`, `llm/wallet.py`, `docker_host.py` | `AccountHandle\|held\(bound_account` | 2; nothing |
| A2 | a job carries the account as data; tier roots move to `Root`; `Launch.identity` goes | `domain/job.py`, `held.py`, `session.py`, `wiring.py`, a migration | `install_datasets_root` in `domain/job.py`, `stores.py` | 3; Host's "the job file is a survivor" link |
| A3 | one opener: `Root.open`. The 17 builder files shrink to four reasons: a door, a child, Host's walk over accounts, a re-cut asker (`exhibit.py`, `browser_sign_in.py`) | `root.py`, `account.py`, `deps.py`, the CLI commands | `tenant_stores\(\|local_stores\(\|registered_or_default_identity\(` | 3; A1 |
| A4a | Money's three stores leave the bag | Money's link owns the files | `stores?\.(api_keys\|charges\|grant)\b` | 2; Money's "one book" |
| A4b | Records' three leave | Records' link | `\.(archive\|optimizer_reuse\|judge_reuse\|archive_home)\b` on a `Stores` | 3; Records' archive link |
| A4c | `Datasets`: tier resolution and the tenant store as one class; `users` leaves; the rest is renamed `Workspace` | `dataset_access.py`, `tenant_dataset_store.py`, `stores.py` | `\bStores\b`; `tenant_datasets` | 3 (wide, mechanical); A4a, A4b |
| A5 | `identity/` reads no environment | `grants.py`, `sealing.py`, `account.py`, `health.py`, `main.py` | `home_from_env\|os\.environ\|settings\.` in `infrastructure/identity` | 2; Host's `Install` link |
| A6 | the account's log: `user.json`, `consent.jsonl` and `AccountEventRecord` become one log and one fold; the limit leaves `User` | `user_store.py`, `account.py`, `account_trail.py`, `records/workspace.py`, a migration | `AccountEventRecord\|users\.(save\|update)` | 4; Money's limit fold, A4c |
| A7 | the host's log: grants, tokens, blocklist | `grants.py`, `tokens.py`, `accounts.py`, a migration | `_append_audit\|GrantsFile\|TokensFile` | 3; A6 (same recipe) |
| A8 | `Caller` goes; a door hands `Account` | `caller.py`, `deps.py`, `mcp/server.py`, `admin_bot.py`, `host_surface.py` | `Caller\(\|import Caller` | 2; Host's "a run's process is a worker" (removes `Caller.jobs`) |

## 8. Forks

1. **One account log or two.** `decisions.md:77` calls what an account agreed to, authored and was charged run
   data; `data_root.py:377` already files the consent trail SURVIVOR. One log makes uploads, refusals, dataset
   events and Money's lines survivors, so each later reshape owes a migration. **Recommend two files, one recipe:**
   `account.jsonl` (SURVIVOR: opened, signed in, terms, settings, keys) and the workspace ledger (RUN: the rest,
   as today). Then A6 deletes only `user.json`'s writers, and `AccountEventRecord` stays.
2. **Is `user.json` a fold?** Recommend yes (A6): it removes the two-write order `account.py:1-6` documents and
   four writers. The cheaper stop is A1–A5 plus A8.
3. **The host's log (A7).** Recommend yes, after A6. `[U]`: grants and tokens are read on every request, so the
   fold needs its snapshot or the per-request cost rises.
4. **`application/datasets/` (12 files).** Its draft and origin editors edit a pipeline's origin. Recommend they
   sit with Pipelines; Accounts owns only `store/datasets.py`.
