# x16-acct: wave 3 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`b2e042f76` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI) and LEDGER. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § ACCT below and `common.md`; where they differ, this brief wins. § ACCT was re-read at `43d935d0b`: a count
or def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is
a decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Four other chains build beside you** (CONN, L4MENU, ENVDOOR, ACCT and SCHEMA, minus you). They share only these
  files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `scripts/offline_run.py` | L4MENU `BehaviourTrace.inner_half`, `behaviour_keys`, `digests` · ENVDOOR the `send_pacing.cache_clear` line and the pacing setup |
| `scripts/offline_world.py` | ENVDOOR the `providers()` row (l.~288) and `RATE_LIMITS` (l.~1272) · CONN reads its endpoint lines, edits none |
| `infrastructure/store/{root,stores}.py` | ENVDOOR `Root` (rate caps, the pacing book) · ACCT `build_stores`, `Stores.stamps`, `sandbox_store` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/factories.py` | CONN l.~432 (`fake_connector`'s endpoint) alone; every other chain reports |
| `tests/test_identity.py` | CONN its three named call sites + its heading · L4MENU its heading |
| `tests/test_security.py` | ENVDOOR its named call sites · ACCT its heading |
| `tests/test_{spend,archive,connectors,world_edges,scoring,ruler}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § ACCT outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x16-acct` and the report as `out/x16-acct-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § ACCT. A follower's Account reaches one campaign; an unreadable sandbox owner is a typed row (links 3 and 5 only)
- **Owner**: `infrastructure/store/account.py::Account` and `store/stores.py::build_stores` (outside the fence). Links 1, 2, 4 are not
  in this chain (another chain builds them after it): this chain leaves `Account.descend`, the tier roots and the workspace anchor alone,
  and names below what it hands them. Re-read at `43d935d0b` (m); FEED landed there.
- **Owns** (at `43d935d0b`):
  - link 3: `store/account.py` (`Account`, `open_account`), `store/stores.py` (`build_stores`, `Stores.stamps`, `sandbox_store`),
    `store/campaign_store.py` (`__init__`, `iter_campaign_dirs`, `cycle_hops`, `load_campaign`), `application/exhibit.py::exhibit_stores`,
    `application/hierarchy_listing.py` (`account_version` l.575, `entries_version` l.585, its `draft_starts` term l.599),
    `application/cycle_reads.py` (`feed_versions` l.344, `_Owned` / `FeedFrame.subject` wording), `application/cycle_addressing.py`
    (`ActiveSessionResponse` l.74, `followed_cycle` l.90, `_EXHIBIT`), `webapp/lib/api/reads.ts` (the l.78-80 subject comment only).
    Greps (m): `exhibit_stores\(|read_stores\(` 9 hits / 4 files (`exhibit.py` 3, `read_params.py` 4, `cycle_addressing.py` 1,
    `cycle_reads.py` 1; the source's 12 counted import and comment lines); `ActiveSessionResponse\(` 3 constructions, all in
    `cycle_addressing.py` (l.95, 97, 101); `account_version\(` 3 (def, `cycle_reads.py` l.355, `entries_version`); `\.stamps\(` 6;
    `stores\.account\b` read nowhere in `promptpotter/` (m): `Account.asker/root/inside` have no reader today, so this link gives the type
    its first.
  - link 5: `store/layout.py` (`SandboxOwner`, `read_sandbox_owner` l.174, its `logger.warning` l.182), `maintenance/storage_report.py`
    (`WorkspaceStorageResponse` l.99, `workspace_storage` l.125), `maintenance/reset.py::_owned_sandboxes` l.56, `store/account_trail.py::workspace_lines`
    l.131-133, `store/campaign_store.py::delete_campaign` l.529-531, `webapp/components/account/AccountStorageTab.tsx`. Grep (m):
    `read_sandbox_owner` 9 hits / 5 files (`reaper.py` 2, `reset.py` 2, `account_trail.py` 2, `campaign_store.py` 2, `layout.py` 1).
  - **Read-only list (head): `application/jobs/reaper.py`.** `reclaim_orphan_sandboxes` l.45 reads `read_sandbox_owner` and KEEPS on `None`
    (an unreadable owner is kept, unreported). Left standing and named: it needs no edit, because `read_sandbox_owner` stays as the one-line
    projection below; the chain that rewrites `reaper.py` should read the row, fault an unreadable owner into its returned faults, and then
    delete `read_sandbox_owner`.
  - **Landing-owned, report the edit** (do not touch): `webapp/lib/api/types.generated.ts` (`WorkspaceStorageResponse` gains a field),
    `docs/specs/openapi.generated.json`, `scripts/complexity_ledger.py` (a served field: `p_served` +1), `docs/specs/code-debt-cleanup.md`
    (closes the row "A sandbox whose owner file does not parse is kept and reported nowhere", l.~102-108), `CHANGELOG.md`.
  - **Shared-test-file rule**: add facts to `tests/test_security.py` (link 3: its `exhibit` fixture l.1470 is reused, never edited) and
    `tests/test_archive.py` (link 5), each under a heading of its own; edit no existing test or helper. The existing exhibit facts
    (l.1481-1560: `entries_version([followed.stores(...)]) != entries_version([host])`, the offers table) must stay green untouched: they
    compare across identities, which still differ.
- **Links**:
  - (3) **A follower's `Account` reaches one campaign.** One field on `Account`: `reaches: str | None` (the one campaign it reads; `None` =
    the tenant's own), set by the one door that builds a follower, `exhibit.py::exhibit_stores` (`build_stores(..., reaches=settings.EXHIBIT_CAMPAIGN)`;
    `open_account(asker, root, inside, reaches)`). Everything a follower's reads stand on then follows from the Account, with no flag at a caller:
    (a) `CampaignStore` takes it and, at the account's own level (`inside == ()`; a sandbox's inner ids are content-addressed), lists and loads only
    that campaign: the three points are `iter_campaign_dirs` (feeds `list_campaign_ids`, `list_campaigns`, `match_*`, `dataset_names`), `cycle_hops`
    (its own `iterdir`), `load_campaign` (another id reads `None`, so `campaign()` is `NotFoundError`). (b) `Stores.stamps` stamps the reached
    campaign's dir and the archive home alone (never `base_dir`, `account_dir`, the account's state or drafts), and `sandbox_store` carries
    `stores.account.reaches` into a sandbox so an exhibit's inner read stands on the same stamps. (c) The account-level terms are asked only where the
    Account holds the account: one property `Stores.holds_account` (`account.reaches is None`) guards `account_version` (returns `()`) and
    `entries_version`'s `draft_starts` term (m: l.599 reads the host's drafts for the exhibit's validator today). (d) **The feed's subject includes
    the exhibit's:** `feed_versions` adds one subject, `store:exhibit`, where `exhibit_stores(stores)` is not `None`, at
    `store_version(exhibit, {EXHIBIT_CAMPAIGN})`, counted in the follower's own `_Owned` like any subject. **Decided:** the name is `store:exhibit`:
    every hop path holds `::` (`UNIT_SEP`, m `cycle_paths.py:21`), so it collides with no store's subject; the bare `store:` prefix every
    `STORES` read names (m: `reads.ts` l.83, `storeOf` of a root cycle) already covers it, and no read descriptor changes (a TS edit is the l.78-80
    comment alone). A follower with the switch off, blocked, or on a box naming none has no such subject (no key, never a zero).
    (e) **`ActiveSessionResponse` has one shape:** the wire stays `{hop, said}` (so `types.generated.ts` does not move), and the model gets one
    constructor path: `followed_cycle` picks `(hop, said)` from one table (`_SAID`: own = none, exhibit, nothing-followed) and builds the
    response once; a `model_validator` refuses `hop is None and said is None` (m: the one pair no outcome is; today the type can say it).
    **Decided** over a `whose` enum: the Stage prints the served `said` and a client holds no wording. **[U]**: the source's "one shape" is one
    sentence; if it meant the wire's three outcomes folded into one field, what would decide it is the operator's reading of
    `Stage.tsx` (l.20-35), which keys on `said !== null` and `hop !== null`; this reading changes no client.
    Not narrowed here (named): the host's datasets, ruler and archive stay tenant-wide behind a follower's reads (the exhibit's own dataset
    definition and rows are read through them); `Account.descend` (link 2) must carry `reaches` when it replaces `build_stores`/`sandbox_store`.
  - (5) **An unreadable sandbox owner is a typed row the storage report lists.** `layout.py`: `UnreadableSandboxOwner(sandbox, why)` and
    `type SandboxOwnerRow = SandboxOwner | UnreadableSandboxOwner | None` (`None` = no `owner.json`, the existing "nothing names it" state, kept
    and not listed), one reader `sandbox_owner_row(sandbox_dir)` (the `logger.warning` goes: the report is its surface), one door
    `sandbox_owner_rows(sandboxes_dir)` yielding `(sandbox, row)` for each directory, and `read_sandbox_owner` reduced to
    `row if isinstance(row, SandboxOwner) else None` (the reaper's standing reader; no second mechanism). `reset.py::_owned_sandboxes`,
    `account_trail.py::workspace_lines`, `campaign_store.py::delete_campaign` read the door in place of their own `iterdir` + reader (each
    keeps its rule: an unreadable owner is no tenant's, so kept, skipped, skipped). `storage_report.py`: `WorkspaceStorageResponse.unreadable_sandboxes:
    list[UnreadableSandbox] | None` (`UnreadableSandbox`: `key`, `bytes` from `_dir_size`, `why`). **Decided:** an unreadable owner names no
    account, so only the host's report lists them (`stores.identity.host`); every other account's field is `null`, not `[]` (an account cannot observe
    them: unknown, never zero). The webapp's Storage tab renders the host's list under the campaigns (`AccountStorageTab.tsx`); the CLI/MCP read
    derives from the same row (no edit).
    Surfaced, filed by the landing, not widened into: `workspace_storage.total_bytes` ("the tenant's real footprint") omits the account's readable
    sandboxes (they sit beside the tenant dir, `layout.py::inner_sandboxes_dir`); a sandbox with no `owner.json` is equally unattributed and unlisted;
    `reaper.py`'s own loop is a fifth `iterdir` over `inner_sandboxes_dir` until its chain reads the door.
- **Red at base**:
  - (3a) `tests/test_security.py`, new heading `# ACCT 3`, on the `exhibit` fixture: the exhibit's validator (`CycleDashboardParams(...).validated(Caller(follower)).version`)
    after `host.drafts.write_draft(<a draft>)` (builder idiom: `test_identity.py` l.2485) equals the one before. Red at base (moves through `account_version`
    and `draft_starts`: 1 assert). (3b) with a second host campaign minted (`_mint`), `exhibit_stores(follower).campaigns.list_campaign_ids() == [hop.campaign_id]`
    and `.campaign(other)` raises `NotFoundError`: red at base (lists both: 2 asserts). (3c) `feed_versions(follower, jobs, "store:")` holds `store:exhibit`;
    a `PricedKeyRecord` appended to the exhibit campaign moves its `n` and another host campaign's append leaves it: red at base (`KeyError`, key absent).
    (3d) `git grep -c 'ActiveSessionResponse(' -- promptpotter/application/cycle_addressing.py` 3 -> 1; `ActiveSessionResponse(hop=None, said=None)` raises (red: constructs).
    The existing `followed_cycle` outcomes (test_security l.1492-1519) stay green.
  - (5) `tests/test_archive.py`, new heading `# ACCT 5`: a sandbox under `inner_sandboxes_dir(stores.shared_root)` with a corrupt `owner.json` and a file of known size
    (`factories.py` l.834 lays a valid one: the corrupt file is written beside it with `write_text`, no helper edit): the host's `workspace_storage(host).unreadable_sandboxes`
    lists it with that `bytes` and a `why`; a non-host's is `None`; `reclaim_orphan_sandboxes(projects_root)` leaves it standing and still listed. Red at base:
    `unreadable_sandboxes` is not a field (`AttributeError`).
- **Report, not edit**: `reaper.py` l.45 (above, the one reader left standing); the `types.generated.ts` / `openapi.generated.json` regeneration (one field);
  the debt row's close (landing-owned) and the three rows to file (readable sandboxes absent from `total_bytes`; owner-less sandboxes unlisted; `reaper.py`'s loop).
  Shares defs with: any chain editing `hierarchy_listing.py` / `cycle_reads.py` / `read_params.py` (view versions), `storage_report.py` response models,
  `campaign_store.py` / `layout.py` (inner sandbox listing), `stores.py::build_stores` (root and path opening).
- **[est]** link 3 `+55 / -22` (account.py +6, stores.py +10/-3, campaign_store.py +12/-3, exhibit.py +3/-1, hierarchy_listing.py +5/-1, cycle_reads.py +12,
  cycle_addressing.py +7/-14); link 5 `+65 / -25` (layout.py +30/-10, storage_report.py +25, reset.py +4/-8, account_trail.py +2/-4, campaign_store.py +2/-3,
  AccountStorageTab.tsx +14); tests `+70`. **Wipes**: none (no run data's form moves; the new feed subject and field are wire-only). **Deps**: none inside
  this chain; links 1, 2, 4 build after it on `Account`/`build_stores` (they carry `reaches`); link 3 touches no `cli/commands` file, so TERM is not a dependency of these two links.
