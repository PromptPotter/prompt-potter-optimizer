# x18-dbpay: wave 4 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`00bfbb4f8` or later). It carries waves 1-3 (READS through NODEUI,
LEDGER, SCHEMA, ACCT, L4MENU, ENVDOOR links 1-2, SMALL, CONN, BENCHROWS, SNIPFORK). Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § DBPAY below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at
the commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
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
  - `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own, numbered after the file's last `# N.` section and with no chain id in it. A leg change in
  `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs it; name it in the report.
- **Two other chains build beside you** (UNREAD, SCORER and DBPAY, minus you). They share only these files, and each
  touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/read_params.py` | UNREAD `CycleEventsParams` · SCORER `DatasetCellsParams.logged` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_identity.py` | SCORER its four named lines only |
| `tests/test_{world_edges,scoring,connectors}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § DBPAY outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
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

Push `arc/x18-dbpay` and the report as `out/x18-dbpay-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § DBPAY. A dbllmbench cell is paid by the key that sends it, and filed as that payer's
- **Fact**: `connectors/dbllmbench.py::_model_entry` (l.177) hands the container `settings.<KEY>` (l.~182, ~205), so an
  account's own key never pays a dbllmbench cell, and `holds_own_sends=False` (the `Connector` default,
  `protocol.py` l.215) files every cell host-paid through `wallet.py::cells_paid_by` (l.137). The debt row is
  `docs/specs/code-debt-cleanup.md` § 05, "dbllmbench's cells send on the box's key read off `settings`, not
  `sending_key`" (read it whole: it names the symptom under it and the blocked door).
- **Held commit to build on**: `bbbf6d791` on `origin/arc/x16-envdoor` ("the container carries the wallet's paying key":
  `_model_entry` takes `sending_key(provider)`, `registry.py` gains one `_HOST_KEY_ATTRS` table with `anthropic`, a
  fact in `tests/test_connectors.py`). It was held from landing because ALONE it hands the container the account's
  key while `cells_paid_by` still files the cell host-paid: the account's key spends and the box's book is billed.
  **Decided:** cherry-pick it as your link 1's first commit (resolve against BASE), then make the payer true in the
  same link, so no commit of yours bills one payer for another's send.
- **Owner**: the connector. Model: `connectors/harbor.py::_installed_run` (l.1283): `sending_key(provider)`, the
  secret into the container's env, the send `admitted(...)` in-module with `paid_by=key.paid_by`, closed
  `answered(Billed(...))` off the harness's token read, `failed_send(exc)` on a raise; and `CONNECTOR` declares
  `holds_own_sends=True` (harbor l.1601).
- **Link 1 (the payer)**: dbllmbench declares `holds_own_sends=True`, and each container run is admitted in-module
  as `_installed_run` does, `paid_by` the key's, billed off the harness's reported tokens (`_spent`, l.~264, which
  already sums them [U: re-read]). A run whose harness reports no tokens is billed unknown (`answered(None)`), never 0.
  **Fact (red at BASE):** a cell run on an account holding its own openai key files `paid_by="user"` on the book and
  sends that key; on a host key, `"host"` and the coupon refusal `sending_key` raises past it.
- **Link 2 (`anthropic` reaches only the harnesses that send it)**: with `anthropic` in `providers()`,
  `connectors/dspy_module.py:109` and `harbor.py:461` admit it, and `get_llm_client` raises "Unknown LLM provider"
  later. **Decided:** both ask `openai_compat_spec(provider)` for an OpenAI-compatible client, and refuse at
  admission with the provider named. **Fact (red at link 1):** a dspy or harbor node naming `anthropic` is refused
  where it is admitted, before any cell.
- **Decided (exception to the head's read-only and test rules, these lines only):** `connectors/harbor.py` l.455-470
  (the `providers()` check) and `infrastructure/llm/registry.py` (the table bbbf6d791 adds) are yours.
  `infrastructure/llm/wallet.py`, `infrastructure/backend.py` and `application/jobs/` stay read-only: the
  `backend.py::BackendClient.cells_paid_by` symptom (it asks for the bound account for a remote backend) is
  reported, not fixed.
- **Owns**: `connectors/dbllmbench.py`, `connectors/dspy_module.py` (l.~100-115), the two exception files above,
  `tests/test_connectors.py` (a heading of your own; bbbf6d791's fact moves under it).
- **Re-test**: `git grep -n "api_key_attr).get_secret_value\|ANTHROPIC_API_KEY.get_secret_value" -- promptpotter/connectors`
  is empty; `git grep -n "holds_own_sends=True" -- promptpotter/connectors` names dbllmbench and harbor.
- **Equals-main**: no offline leg runs dbllmbench [U: confirm]; legs UNMOVED, or each move named.
- **Close** the debt row above. **Wipe:** none expected; name one if a persisted shape moves.
