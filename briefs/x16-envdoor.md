# x16-envdoor: wave 3 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`b2e042f76` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI) and LEDGER. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § ENVDOOR below and `common.md`; where they differ, this brief wins. § ENVDOOR was re-read at `43d935d0b`: a count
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

  A "Decided (exception…)" line in § ENVDOOR outranks the read-only and test rules above for exactly the lines it names.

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

Push `arc/x16-envdoor` and the report as `out/x16-envdoor-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § ENVDOOR. The home and the install are read once, at the door
- **Owner**: `infrastructure/store/root.py::Root`, the value a process door builds (`Root.from_env()` reads
  `home_from_env()` and, after link 2, `settings.RATE_LIMITS`) and hands down. This batch builds the FREE half: link 4
  (the public host) is out; the readers `pricing.py` (3), `capabilities.py` and `model_catalogue.py` stay (see Fork).
- **Owns** (all re-run at `43d935d0b`, (m)):
  - `git grep -c 'home_from_env(' -- promptpotter` 12 over 8 files (m): `config/paths.py` 2 (the def, `env_file_path`; both
    stay: the door), `store/root.py` 1 (the door; stays), `identity/grants.py:70`, `store/visit_records.py:71`,
    `outbound.py:82,87` (these four = link 1's builds), `llm/capabilities.py:88`, `llm/model_catalogue.py:64`,
    `llm/pricing.py:134,375,398` (left standing, see Fork). Target after this chain: 12 -> 8.
  - Holders of link 1's readers (m): `default_identity_paths` in `application/account.py` (l.482-511, six verbs),
    `application/health.py:238` (`probes`), `main.py:72`; `default_visit_record_store` in `application/app_visits.py:82,261,270`;
    `filed_notices` in `account.py:353,407,436`; `notify_operator` callers: `application/notices.py` 7, `commands/operator_acts.py:79`,
    `presentation/admin_bot.py:192`, `application/browser_sign_in.py:128,134` (FENCED). Door callers that already hold a `Root`:
    `main.py::_open_server`/`lifespan` (`app.state.root`), `admin_bot.py` (`run_bot(root, ...)`, `_Duties`),
    `commands/operator_acts.py` via `dispatched.dispatcher.stores.root`, `presentation/cli/commands/reads.py` (`args.root`).
  - Link 2: `infrastructure/llm/registry.py::send_pacing` (the `lru_cache`, l.89-93) and `_rate_caps` (the one `settings.RATE_LIMITS`
    read), `get_llm_client` (l.96), `infrastructure/llm/wallet.py::keyed_client` (l.303, the one caller; it has `account_stores(what)`
    so `stores.root`); `send_pacing\.cache_clear` in `scripts tests` 3 over 2 files (m): `scripts/offline_run.py:3914`,
    `tests/world.py:604,609`; the settings pokes beside them: `tests/world.py:601`, `scripts/offline_world.py:1272` (`RATE_LIMITS = {}`).
  - Link 3: `connectors/dbllmbench.py::_model_entry` (l.177-216; the source's l.182/205 moved): `settings.` reads 2 (l.189, 212) (m),
    the `settings` import l.21 (goes if no other use: `git grep -c '\bsettings\b'` on the file is 3 = import + those two);
    `infrastructure/llm/registry.py::providers` (l.44), `host_key_attr` (l.49), `host_key` (l.54); precedent for the call:
    `connectors/harbor.py::_installed_run` (l.1286-1290, `sending_key(provider)` into the container's env); provider-set holders
    that gain `anthropic` by iterating `providers()`: `application/account.py:582-584` (a key may be set for it),
    `application/free_tier.py:66-69`, `application/jobs/holds.py:953` (FENCED: report only), `connectors/harbor.py:459` (FENCED),
    `connectors/dspy_module.py:109`, `scripts/offline_world.py:288`.
  - Tests: new facts in `tests/test_world_edges.py` (links 1, 2) and `tests/test_connectors.py` (link 3), each under a heading of
    its own; `tests/world.py` (edit: its `offline_network` drops 3 lines for link 2; not on the shared list).
- **Fenced / shared files this chain touches: report the edit instead of making it** (the tree is red at these until the landing
  applies them, each mechanical):
  - `application/browser_sign_in.py:128,134` (`notify_operator(...)` gains `root`; `ring(signed, bundle)` needs the `Root`, its one
    caller `presentation/api/routers/auth.py:173` holds `request.app.state.root`).
  - **Decided (exception to the head's test rule):** the `tests/test_security.py` call sites of the defs this chain
    changes ARE yours to edit, mechanically and nothing else in that file: `default_identity_paths()` 11 sites (l.1190, 2212,
    4905, 4934, 4988, 5581, 5627, 5703, and the import l.289), `default_visit_record_store()` 2 (l.1045, 1077),
    `app_visits.mark_told(...)` 2 (l.1054, 1080), `filed_notices()` l.5689, `health.probes()` l.3187: each takes the `Root`
    the fact already holds (`factories.py:449` `Root.from_env()` helper). Your tree is green, not red-until-landing.
  - `presentation/mcp/server.py`, `llm/pricing.py`: not edited. `pricing.py`'s three `home_from_env()` calls are left standing;
    another chain rewrites that file.
- **Fork (decided here, the debt row's open fork):** the debt row's "callers hold neither" is stale for these four: every one of link 1's four readers is reached
  from a door that holds a `Root` (the API's `app.state.root`, the bot's `root`, a command's `stores.root`, the CLI's `args.root`),
  so the readers take `Root` as a parameter and the env fallback goes. Capabilities and the catalogue are different: they are read
  under a send by `pricing.py` (`catalogue_sig()` l.205, 210), so their signature moves force a `pricing.py` edit; they leave with
  `pricing.py`'s rewrite, not this chain.
- **Decided:** (1) The four readers take `Root`: `IdentityPaths(root.projects_root)` replaces `default_identity_paths()` (delete the
  def; the six `account.py` verbs take the `Root` their operator-act caller holds: `dispatched.dispatcher.stores.root`; the bot's
  `blocked_emails()`/`grants()` reads get `root`); `visit_record_store(root)` replaces `default_visit_record_store()`;
  `notify_operator(text, *, ring, root, about="")` and `filed_notices(root)`; `notices.py`'s functions that told without a `Root`
  (`tell_landed`, `tell_shutdown`, `tell_power`, `tell_visits_digest`) take it, and `check_and_tell`/`forward_trail_to_briefing`/
  `tell_poll` take the `Root` where they took `projects_root` for that alone. No new carrier, no `root or from_env()` default.
  (2) A pacing book is owned by the process's `Root` (the value its door hands down), not by a module `lru_cache`: `Root` gains the
  rate caps value (`Root.from_env()` reads `settings.RATE_LIMITS` once; `Root.at(home)` takes none by default) and one
  `SendPacings` book keyed `(provider, key digest, paid_by)` with the `_ACCOUNTS_PACED = 256` bound kept. `get_llm_client(provider,
  key, pacings)` takes the book; `keyed_client` passes `account_stores(what).root`'s. A world is its own `Root`, so it starts
  with no pacing and the three `cache_clear` calls, `world.py:601`'s patch and `offline_world.py:1272` go. (3) `_model_entry` takes
  `sending_key(provider).secret` (the account's paying key, the coupon refusal included), for both branches, as `_installed_run`
  does; `registry.providers()` gains `anthropic` through one provider-to-key-attribute table that `host_key_attr` reads
  (`_OPENAI_COMPAT_SPECS` stays the OpenAI-compatible set; `openai_compat_spec("anthropic")` stays `None`; `keyed_specs()` stays
  spec-based so `health.probes` probes no anthropic key).
- **Links** (one decision each):
  1. The four free readers take `Root` and the process's env is read at the door alone. **Red at base**: a fact in
     `tests/test_world_edges.py`: open `Root.at(a)`, then `monkeypatch.setenv("PROMPTPOTTER_HOME", b)`; `filed_notices(root)`,
     `visit_record_store(root)` and `IdentityPaths(root.projects_root)` read under `a` (they read `b` at base: the fact fails as
     written, and `default_identity_paths` is not importable at the tip). Count: `git grep -c 'home_from_env(' -- promptpotter`
     12 -> 8; `git grep -n 'default_identity_paths\|default_visit_record_store' -- promptpotter` 11 -> 0 (m).
  2. The limiter comes from a value the door hands down. **Red at base**: `git grep -n 'send_pacing\.cache_clear' -- scripts tests`
     3 -> 0; `git grep -n 'lru_cache' -- promptpotter/infrastructure/llm/registry.py` 1 -> 0; `git grep -n 'settings\.RATE_LIMITS'
     -- promptpotter` 1 -> 0 outside the door. Fact (`tests/test_world_edges.py`): two `Root`s over one process pace separately
     (a cap set on one `Root.from_env()` limiter does not bind the other's send), and one `Root` shares one limiter across two
     clients of one key (the property the cache existed for); at base the second `Root` reads the first's limiter.
  3. The dbllmbench container takes the wallet's key. **Red at base**: a fact in `tests/test_connectors.py`: an account holding its
     own `openai` key (and one holding an `anthropic` key) runs `_model_entry`; the container env carries the account's key, not the
     host's (it carries the host's at base: `settings` is read), and a host key is refused as `sending_key` refuses it when the
     coupon is run out. Count: `git grep -c 'settings\.' -- promptpotter/connectors/dbllmbench.py` 2 -> 0;
     `registry.providers()` contains `anthropic` (a one-line assert in the same fact).
- **[U] left:** (a) whether `RateLimiter`'s state (it reads `bound_account` per send, `send_pacing.py:545`) survives a book per `Root`
  when `build_stores` is called twice over one `Root` in a test: read `tests/world.py`'s `own_home` and the 22 `Root.from_env()`
  sites in `scripts/offline_run.py`; a test that built two `Root`s expecting one shared limiter decides it. (b) Whether
  `free_tier.py:66-69` and `holds.py:953` (fenced) change a decision once `providers()` has `anthropic`: the offline run's keys
  settle it; report the line if a decision moves.
- **Wipes:** none. **Deps:** link 1 and 3 are independent; link 2 touches `Root` (`store/root.py`), which link 1 also reads, so
  build it first. Another chain in this batch likely edits `application/account.py`, `application/notices.py`, `main.py`,
  `infrastructure/llm/wallet.py`, `infrastructure/store/root.py`, `application/health.py`, `scripts/offline_run.py`,
  `scripts/offline_world.py`, `tests/world.py`.
- **[est]** `+90 / −110` (link 1 `+45/−55`, link 2 `+30/−40`, link 3 `+15/−15`; the fenced and shared-test edits are reported, not counted).
