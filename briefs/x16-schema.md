# x16-schema: wave 3 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`b2e042f76` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI) and LEDGER. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § SCHEMA below and `common.md`; where they differ, this brief wins. § SCHEMA was re-read at `43d935d0b`: a count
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

  A "Decided (exception…)" line in § SCHEMA outranks the read-only and test rules above for exactly the lines it names.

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

Push `arc/x16-schema` and the report as `out/x16-schema-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § SCHEMA. A schema is only ever sent with the model that validates its reply
- **Owner**: `infrastructure/llm/base.py::ChatRequest` (the one door a request is built through; `wire_schema` is what the
  provider receives and `hash_call` keys on).
- **Owns** (`response_schema` at `43d935d0b` (m)): `infrastructure/llm/openai_compat.py` 9 hits (l.358 `SENDS`, 494, 499, 508,
  554, 566, 640, 674, 721: `_chat`, `_request_params`, `_climb_retry_ladder`, `_one_attempt`), `infrastructure/llm/json_parse.py` 2
  (l.40, 48: `parse_response_content`), `infrastructure/llm/base.py` 3 (l.94 field, 111 `wire_schema`, 177 `parsed`'s
  description). Holders that stay untouched (they pass a schema WITH their model, m): `application/bench/llm_call.py`
  (`llm_call`, `answer`, `_call_record`'s payload key), `bench/node_context.py::answer`, `optimizer_contract.py` l.370,
  `optimizers/potter/l1.py` l.147 (`response_model=build_l1_response_model(..)` + `response_schema=output_schema`).
  Tests: `tests/test_spend.py` (add under a heading of your own: shared-test-file rule; the cut-reply tests sit at l.760-808),
  `tests/test_identity.py` (read-only: report; `ChatRequest` keying tests l.1005-1040 never pass a bare schema (m)).
  Derived, regenerated by the landing and reported: `docs/specs/data-root.generated.json` l.2608, 3589 (`LLMResponse.parsed`'s
  description). Debt row `code-debt-cleanup.md` § 08 l.~573 ("A response schema without a response model is never validated")
  closes (landing-owned: report). None of these files is on the head's read-only list.
- **One link** (a single decision): a schema never travels without the model that validates its reply. `response_schema` stays
  as the model's narrowed wire form (L1 sends the roster-built schema with its model, the only production use (m: 5 call sites
  of `llm_call`/`answer` all carry `response_model=reply`; judges and harbor send no schema)); alone it has no validator in the
  repo (no `jsonschema` dependency (m)), so a bare schema is the one request shape whose reply is parsed and never checked: a
  cut reply passes through `repair_json`, an unparseable one lands as `parsed=None`.
  **Decided:** the provider receives the schema under the model's name, always; `ChatRequest.__post_init__` refuses a
  `response_schema` with no `response_model` (a `ValueError` naming the pair), once, for the send and its `hash_call` key
  alike. That deletes, at the root, the pair threaded through three defs: `_chat`, `_climb_retry_ladder` and `_one_attempt`
  read `request.response_model` only (their `response_schema` parameters go), `parse_response_content` drops its
  `response_schema` parameter and its `response_model is None` branches (returns the parsed dict path no caller reads), the
  `"response_schema"` schema-name fallback in `_request_params` l.554 goes, `SENDS` keeps the key, `LLMResponse.parsed`'s
  description loses "plain dict when only `response_schema` was supplied". The debt row proposed guarding on the schema; the
  guard would need a JSON-schema validator (a new dependency, § 0006) for a shape nothing sends, so the shape is refused instead
  (no second mechanism, no backward compatibility).
- **Red at base**: in `tests/test_spend.py` (offline router, as l.790-808): `ChatRequest(_MESSAGES, "m", response_schema=S)` with
  a first reply `completion('{"plan": "abc', ...)` at `finish_reason="length"` then a whole one: at base `chat` returns the
  CUT reply as `parsed` with `schema_repair_errors == []` (the test asserting the climb, `["length"]`, is red); at the tip the
  construction raises (`pytest.raises(ValueError)`) and no send reaches the router. Second fact, same file: a request with
  `response_model=_Plan, response_schema=S'` puts `S'` on the wire under `json_schema.name == "_Plan"`
  (`offline.llm` body, green at base: pins that the override form survives). Counts: `git grep -c response_schema --
  promptpotter/infrastructure/llm` 14 -> 4 (`base.py` field, `wire_schema`, the new refusal, `SENDS` name).
- **Wipes**: none; `hash_call` keys on `wire_schema`, which every real request keeps unchanged (offline equals-main: UNMOVED,
  no digest or behaviour key moves).
- **[est]** `+8 / -26`. **Deps**: none. Shares `openai_compat.py` with any chain that edits `ProviderSpec` or `_post`
  (none named in this batch); `tests/test_spend.py` is shared (own heading, no edit of an existing test).
