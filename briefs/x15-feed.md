# x15-feed: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`0eb93b7e2` or later). It carries wave 1 (READS, RECS, OPT,
REFUSE, TERM, WORLD, GATE), x13-fold, x13-author, KEY, KERN and PAGEUI. Read `git log --oneline -12
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § FEED below and `common.md`; where they differ, this brief wins. § FEED was re-read at `0eb93b7e2`: a count or
def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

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
- **Four other chains build beside you** (ADMIT, DECIDED, CANDUI, FEED and NODEUI, minus you). They share only
  these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `optimizers/capo/members.py` | ADMIT `BlocksKnobs`, `ShotCrossover` · DECIDED the elected reading (`elects_on`) |
| `application/optimizer_contract.py` | DECIDED `RankingSelector.select`, `Ranking` · ADMIT one check at the `draws` validation |
| capo, gepa and levi manifests | ADMIT the `reasoning_effort: none` pins · DECIDED nothing |
| `webapp/components/node-surface/SnippetLibrary.tsx` | NODEUI alone (CANDUI leaves `FACET_LABEL`) |
| `application/hierarchy_listing.py` | CANDUI `candidate_lines`, the spawn rows · DECIDED `_bench_row` · FEED `store_version`, `entries_version` |
| `domain/cycle_state.py` | FEED `_fact` / `last_at` · DECIDED the `BenchReading` holder (l.~1080) |
| `domain/dashboard_rows.py` | CANDUI `LineArm`, `SampleCoverage`, `SampleRounds` · DECIDED the `BenchReading` join |
| `webapp/components/compare/channel-parts.tsx` | DECIDED the bench reading · CANDUI nothing |
| `webapp/lib/api/types.ts`, `scripts/build_ts_types.py` | NODEUI `Variant` / `L1Variant` · others none |
| `application/cycle_reads.py`, `application/read_params.py` | FEED its stamp rows, `feed_versions`, `_store_stats` · NODEUI none |
| `tests/test_world_edges.py`, `tests/test_scoring.py`, `tests/test_archive.py` | each chain appends facts under a heading of its own |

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

Push `arc/x15-feed` and the report as `out/x15-feed-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § FEED. A view's version is its campaign's stamp
- **Owns** (`feed_versions|_store_stats|_COUNTING|draftRead`, at `0eb93b7e2` (m)): `cycle_reads.py` 10, `read_params.py` 2,
  `routers/{reads,commands}.py` 2 each, `webapp/lib/api/reads.ts` 1, `lib/hooks/useIngestFlow.ts` 7 (callers; edit only if
  `draftRead`'s signature moves), `tests/test_security.py` 17 (read-only: report), `tests/test_archive.py` 6, `scripts/gate.py` 1 (l.518 allowlist row for
  `_store_stats::FileNotFoundError`: goes with it). Holders to add (m): `hierarchy_listing.py::store_version`/`entries_version`/l.361,499,
  `evidence/read.py::_files_read`, `views/measurement_log.py::CellsScope.version`, `domain/cycle_state.py::_fact` (l.233).
- **Links**: (1) a view keys on its campaign's stamp: `stores.stamps(campaign_ids)` and `entries_version(.., campaigns)` exist and
  `HierarchySubtreeParams` already uses them (test_archive l.2501); store-wide still (m, 5 sites): `_LeafServed.validated` l.254
  (`CycleDashboardParams`, `CycleRoundParams`), `EvidenceParams.validated` l.784 (`feed_versions(.., "store:")`),
  `evidence/read.py::_files_read` l.555, `CellsScope.version` l.269-270. (2) a sandbox is found off its owner's stamp; the walk
  (`_store_stats` recursing `cycle_hops()`, 3 hits (m)) and the one lock (`_COUNTING`, 2 hits (m)) go. (3) `draftRead`'s subject
  is `STORES_AND_ACCOUNT`, not `store:` alone (m; 7 reads use it, l.94,134,140,149,158,453,639); the draft's Start refusal reads the wallet,
  whose stamp is `account_dir`'s (in `Stores.stamps`, not in `account_version`). **Decided by one read, first thing in
  the link:** if the Start refusal's code path reads the account's charges or coupon (trace `draftRead`'s server read to
  its refusal), `account_version` takes `account_dir`'s stamp; if it does not, `draftRead` drops to the account's own
  version. Either way the draft reads one subject's version, never `STORES_AND_ACCOUNT`. (4) `span.last_at` is `facts.updated_at`, set only by `_CycleFact` records (m, `cycle_state.py::_fact`;
  an `LLMCallRecord`/`PricedKeyRecord` filing does not set it): the body lags while the validator (store-wide) moves. Served by
  `list_hierarchy`/`campaign_entry` (l.499) and `cycle_entry` (l.361), the `hierarchy`/`hierarchy-subtree` reads. Decision kept:
  `last_at` = the newest record's timestamp.
- **Red at base**: (1) with test_archive l.2501's fixture, append to `elsewhere` moves the validators of evidence, cells and a
  `CycleDashboardParams` (3 asserts, now red); 5 store-wide sites -> 0. (2) `cycle_hops` calls during `feed_versions` on an unmoved
  store >=1 -> 0; `git grep -c _store_stats -- promptpotter scripts` 4 -> 0, `_COUNTING` 2 -> 0. (3) `git grep -n 'subject: STORES_AND_ACCOUNT' -- webapp/lib/api/reads.ts`
  names `draftRead` (l.134) -> not. (4) append `PricedKeyRecord` (as l.2513): the validator moves, `span.last_at` does not -> it equals the record's timestamp.
- **Report, not edit**: test_security l.1961, 1982 (`_COUNTING`), l.1945 (`_OWNED`), l.1533-1539, 1924, 2873 break or pin on link 2/3; test_archive l.2484-2537
  `["store:"]` keys if the subject grammar moves. Debt row `code-debt-cleanup.md` l.58-69 closes (landing-owned). Shares defs with KEY
  (`evidence/read.py`), CANDUI (`hierarchy_listing.py`), DECIDED (`cycle_state.py`/`cycle_index.py` `_index_of`).
- **[est]** `+40 / −70`. READS landed (`cycle_reads.py`): `_store_stats`, `_Owned`, `feed_versions` re-read (m): shape unchanged.
