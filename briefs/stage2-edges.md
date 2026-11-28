# Stage 2 · the edges: identity and accounts, connectors and backends, `infrastructure/llm`

Read at commit `2e984fe58` (the tree `wt-land-w7` now holds). Paths are under `promptpotter/` unless they
start with `scripts/`, `docs/` or `tests/`. **(m)** = measured, with its command (`gg` = `git grep -n … 2e984fe58 --`,
`wc` = `git show 2e984fe58:<path> | wc -l`). **(e)** = estimated. **(r)** = read in the file, not executed.
Moves here are **E1–E7**; N0–N14 and W are the backbone's.

Not read: `connectors/harbor.py` (1,624 lines) and `dspy_module.py` beyond their imports and hook
signatures, `identity/oidc.py`, `openai_compat.py`. The debt doc says an earlier chain read them against the
Target; this design does not re-check that. `docs/architecture.md` § 0 and § 0.5 were grepped, not read
through; the six memory rules were taken from their index lines.

---

## 1. Root

The three edges share one shape problem: **each is typed by something larger than itself, so the core's
aggregate leaks through it.** An account is spelled as the whole `Stores` (21 fields, of which an account's
readers use five); a connector's declaration imports the infrastructure that imports it and takes `Stores` in
four hook types that every built-in ignores; a model is described in five tables with three scopes, of which
only one small table (seven rows) actually needs a release. Because nothing narrow exists to hang it on, the
one write the product needs (`publish`) has no declared place, and "backends are read-only" is true today only
because no write door exists.

The end state gives each edge its own narrow type (`AccountRoot`, a `Connector` that imports `domain` and the
store root only, one `ModelCatalogue` row per model) and adds `publish` as a declared pair (write, read)
executed by one function that no run can reach.

---

## 2. Concepts

| # | Concept | One owning module | Replaces today (counts) | Reads the backbone through |
|---|---|---|---|---|
| A1 | **Account root**: who an account is and what it holds (identity, its dir, `users`, coupon, sealed keys, charge book, command log) | `infrastructure/store/account_root.py::AccountRoot` (new, ≈90 (e)) | `Stores` as the type of an account: `RunScope.account: Stores`, `spend_book.py::bound_account() -> Stores`, `wallet.py::read_coupon(stores)`, `cells_paid_by(stores, …)`, 24 `Stores` hits in `application/account.py` (m: `gg -c Stores -- application/account.py`). What those readers touch: `account.py` reads `.identity` ×15, `.users` ×7, `.projects_root` ×3, `.api_keys` ×2, `.base_dir` ×1 (m: `git grep -h -o "stores\.[a-z_]*"`); `bound_account`'s 3 callers read `tenant_id`, `api_keys`, `grant`, `charges`, `identity.host` (r: `wallet.py:81-136,286`, `send_pacing.py:520`, `backend.py:236`) | concept 12 (store root, N6). `AccountRoot` is built from `store/root.py`'s dirs; `Stores.account` holds it; a sandbox's `Stores` shares its owner's by reference. **Four fields leave `Stores` for it** (`users`, `grant`, `api_keys`, `charges`: 11 application files and `wallet.py` read them (m: `git grep -l -E "(stores?\|store\|account)\.<field>\b"`)). **`commands` stays on `Stores`**: its 11 reader files are launch and run files, none an account reader. **`identity` stays a `Stores` field and is the value `AccountRoot` is built from**: 35 files read `stores.identity` (73 hits (m)), and re-pointing them is a mechanical sweep with no type gained; it is the one doubled holder this design leaves, and says so |
| A2 | **Identity zone**: the files that say who may act (user, consent, sealed keys, tokens, delegations, blocklist, sessions) | `infrastructure/identity/` (exists; gains `user_store.py` and `api_keys.py`) | `store/user_store.py` (129) living in `store/` while `identity/accounts.py:31` imports it; `store/wallet_store.py` (189) holding three concepts: the coupon, the sealed keys, the charge book. Name collision: `wallet_store.py::GrantStore` (a coupon; 8 hits (m)) beside `identity/grants.py` (delegations) and KINDS rows "grant" / "grants" | survivor rule (decisions § 0011). No file's bytes or path move, so no migration |
| A3 | **Notice log**: every operator notice and its outcome | `infrastructure/outbound.py` (already the one poster, `infrastructure/CLAUDE.md`) + one `KINDS` row (`notices.jsonl`, install scope, **run data** by decisions § 0011: it is neither who an account is nor what the host told the accounts) | outcomes dropped at `browser_sign_in.py::ring` and `notices.py` (debt 13, row 1) | W's refund notice (fork F1 option (a)) is posted after that landing's wipe and files here, so a skipped one is readable until the next reshape |
| C1 | **Connector declaration** | `connectors/protocol.py::Connector`, importing `domain`, `shared` and `store/root.py` only | today it imports `llm/pricing.py` and `llm/send_pacing.py` at runtime and `Stores` for types (`protocol.py:30,31,35`), while `infrastructure/backend.py:16`, `llm/wallet.py:45` and `store/dataset_access.py:18` import it (m: `gg "from promptpotter.connectors" -- promptpotter/infrastructure`). Four hook types take `Stores`; of the built-ins' 6 implementations all name it `_stores` and read nothing (m: `gg "stores" -- promptpotter/connectors`: harbor ×3, n8n ×2, dbllmbench ×1). Only L4's connector (`runner/inner/spawn.py:418,423`) uses it | concept 12: hooks take the store root (backbone § 9 row 4). N6 retypes `protocol.py`; E2 finishes the implementations and cuts the two `llm/` imports |
| C2 | **Publish**: a connector's one write | `connectors/protocol.py::Publish` (the declaration) + `infrastructure/backend_publish.py::publish_leaves` (the one executor, new ≈170 (e)) | new. 0 hits for `class Publish` or `publish(` (m) | concept 25 (`domain/upgrade.py`, `domain/records/adoption.py`, `commands/adopting.py`). N13 presses it; W carries the record's shape |
| L1 | **Model catalogue**: one row per model, three sections kept apart (`profile` measured, `accepts` claimed, `rate`) | `infrastructure/llm/model_catalogue.py` (new ≈170 (e)); shipped rows in `assets/model_catalogue.yaml`; the host's rows in `<data root>/model_catalogue.yaml`, an INSTALL SURVIVOR row | `registry.py::_MODEL_PROFILES` (7 rows in code (r)); the per-workspace `model_capabilities.yaml` override (KINDS "model capability override", workspace, run data, with **no writer in the code** (m: `gg "CAPABILITY_FILE"` → reader and table only)); the per-workspace snapshot `.cache/model_capabilities.json` and the `workspace=` parameter it drags through 10 call sites in the package and 5 in `tests/` (m: `gg "resolve_model_capabilities\|context_window(\|sent_llm_bound(\|resolve_menu(\|resolve_schema_menu(\|ensure_model_capabilities\|refresh_model_capabilities"`, minus `capabilities.py`) and `InProcessWorkload.workspace` | fork F3 (settled: a host-edited file). N13's `retune` reads it. Pinned per run on the run-wiring record that already carries `model_capabilities` (`records/run_wiring.py:128`) |
| L2 | **Payer providers**: every provider a key may be held for | `infrastructure/llm/registry.py` (a keyed-provider table, of which the client specs are a subset) | `providers()` = the 3 client specs, so `host_key_attr("anthropic")` raises `KeyError` (debt 05, dbllmbench row) | concept "payer" (`wallet.py::sending_key`, unchanged) |

**Unchanged, owner stays:** `openai_compat.py` (clients as `ProviderSpec`), `send_failure.py`, `json_parse.py`,
`base.py`, `pricing.py`'s route ceilings, `identity/{oidc,sealing,tokens,grants,bulletin_board}.py`,
`store/visit_records.py`, `store/session_pointer.py`, `application/app_visits.py`.

### 2.1 What "model C is out" needs today (the inventory behind L1)

| Table | Where | Arrives with no release? |
|---|---|---|
| Price | bundled floor `llm/data/rates.json` (11,173 lines (m)) under the install's `rates.json`, fetched once a day (`pricing.py:136-158`, KINDS "model rates", CACHE) | **Yes**, once upstream lists the model. A model upstream never lists has no price and the host cannot type one |
| What a model accepts (params, context, max output) | per-workspace OpenRouter snapshot, 7-day TTL (`capabilities.py::ensure_model_capabilities`), under a per-workspace hand-placed override that carries only `reasoning_efforts` | **Yes** for an OpenRouter-listed model, up to 7 days late and once per tenant. No for a direct-provider model |
| Measured profile (`min_max_tokens`, `refuses_efforts`, `indistinct_efforts`) | `registry.py::_MODEL_PROFILES` | **No. Code.** |
| Default route (the host behind a gateway) | same table, `default_route` | **No. Code.** Read live at `bench/llm_call.py:238` |
| Menu (`available_models`) | each `dataset.yaml` / `pipeline.yaml`; `UploadDefaults.available_models` in `connectors/termnorm.py:163` | Partly: a tenant definition and a shadowed optimizer manifest are editable; a shipped dataset's menu and the upload default are the wheel's. An operator-typed model is legal (`pipeline_schema.py:1056`) |
| Free tier | `free_tier.yaml`, shadowed whole (`config/paths.py:125-133`) | Yes |
| Providers | `registry.py::_OPENAI_COMPAT_SPECS`, 3 rows | No, and correctly: a provider is a client spec plus a `.env` key |

So the catalogue is smaller than fork F3 reads (§ 6a): it must carry the measured profile and the default
route, let the host type a rate and an accepts card where no upstream lists one, and fold the workspace
override in. Fetched prices and fetched capabilities stay fetched.

### 2.2 The catalogue file

```yaml
# <data root>/model_catalogue.yaml  (KINDS: "model catalogue", INSTALL, SURVIVOR)
models:
  org/model-c:
    profile: {min_max_tokens: 8000, refuses_efforts: [none], default_route: [Together]}   # measured
    accepts: {reasoning_efforts: [low, medium, high], context_length: 200000}              # claimed
    rate:    {openrouter: {input_usd_per_mtok: 0.20, output_usd_per_mtok: 0.80}}           # where no list has it
    note: "listed 2026-11-12"
```

- **Laid over, per model and per section**, never a whole-file shadow: `config/paths.py::_shadowed` swaps the
  whole file (r), which would freeze the shipped rows at the day the host copied them. Order: shipped
  `assets/model_catalogue.yaml` (today's seven `_MODEL_PROFILES` rows, as data) < host file.
- **`llm/CLAUDE.md` holds as written.** `profile` and `accepts` stay two sections composed by today's code in
  `capabilities.py::resolve_model_capabilities`; measured still only narrows. `rate` is read by `pricing.py`
  alone, as one more layer over floor and fetch, and is no layer of the capability answer.
- **Pinned per run.** `model_capabilities` is already recorded at run init and compared at the mint
  (`jobs/mint.py:427` (r)), so a host edit reaches the next launch and a resume sees it as a divergence
  through the existing door. The default route is the one live read: `bench/llm_call.py:238` calls
  `default_routes()` per call, and `route_order` is in `hash_call` (`llm/CLAUDE.md`). Once the route is
  host-editable, that read moves the optimizer's reuse keys mid-run. E1 re-points it at the route the run
  pinned (`schema.default_routes`, already laid at `pipeline_resolve.py:453`).
- **A malformed row.** At a landing: a survivor that does not load refuses the landing (decisions § 0011), so
  the host learns before the new code serves. Between landings: the reader refuses with
  `FileUnreadableError(STORED_CONFIG)` naming file and key, as `capabilities.py::_overrides` does today, and
  a launch refuses with that reason. The file is the host's to edit by hand, as `free_tier.yaml` is. A
  command row that writes it (so the admin bot can say "model C is out") is not designed here:
  `store/CLAUDE.md` keeps YAML for what an operator authors and JSON for what code writes, and a file with
  both writers breaks that rule. It is a later question, not a move.
- **One snapshot per install.** The OpenRouter snapshot becomes an INSTALL CACHE file beside `rates.json`; the
  `workspace` parameter leaves `capabilities.py` (23 mentions (m)) and the 10 call sites.

### 2.3 The publish capability

```python
# connectors/protocol.py
@dataclass(frozen=True)
class Publish:
    write: Callable[[httpx.AsyncClient, str, Sequence[Leaf]], Awaitable[None]]     # (http, base_url, leaves)
    read: Callable[[httpx.AsyncClient, str], Awaitable[Mapping[str, Mapping[str, Any]]]] | None = None
    credential: AuthTokenFn                                                        # its own secret
class Connector:
    publish: Publish | None = None
```

- **Declared.** `publish` is a field like every other capability. `read=None` means "the served pipeline
  read" and is legal only where `Connector.serves_pipeline`; a connector whose declaration is static code
  (`n8n.py::_pipeline_declaration`) must supply its own `read` or `connectors/__init__.py::_validate` refuses
  it where the table completes. `credential` is separate from `auth_token`: the secret that runs an eval
  must not be able to write production. Unset at this install, the connector reads as having no publish.
- **`Leaf`** = `(node, key, was, now)`, from `domain/upgrade.py` (N13's): the pick's `loci()` against the
  origin's. `publish_leaves` takes an `Upgrade`, never a dict, so only a measured individual can reach it.
- **One executor, acked only after a read-back** (decisions § 0001: `applied` means the effect happened).
  `backend_publish.py::publish_leaves(connector, endpoint, upgrade) -> PublishOutcome`:
  1. read; a leaf whose served value already equals `now` is done; a leaf whose served value is neither `was`
     nor `now` makes the whole press **`stale`** (production moved since the origin), nothing written;
  2. file the adoption line as **`sent`**; write the remaining leaves;
  3. read again; every leaf equal to `now` → **`applied`**; else **`unconfirmed`** with the differing leaves.
     A transport error after step 2 is `unconfirmed` too.
  Step 1 makes a second press idempotent, so an `unconfirmed` press is re-pressed and only reads back.
- **No state without a reporter.** The line filed at step 2 is what reports a crash between write and
  read-back: a `sent` with no settling line reads "sent, not confirmed". Outcomes on the record:
  `sent`, `applied`, `unconfirmed`, `stale`, `exported`, `refused`.
- **Export is the fallback.** No `publish`, or no credential here: `adopt` writes the deploy tier
  (`views/render/export.py`, `export.json`) and records `route=export, outcome=exported`. Nothing reads as
  applied. **A gap for N13:** `domain/export.py::build_prompt_export` takes the cycle's `winner` (r), so
  today an export exists only for the declared pick. "Adopt selected" through export needs the export built
  for the submitted arm; that is N13's (`domain/export.py` is in its file set), named here so it is not lost.
- **Read-only during a run, as a mechanism:**
  1. *Static.* `Publish.write` is called in one function, in a module `BackendClient` does not import; a
     probe in `connectors/CLAUDE.md` counts `backend_publish` imports outside `commands/adopting.py` at 0.
  2. *In a run.* `publish_leaves` raises where `run_scope().book` is bound.
  3. *Across runs.* The `adopt` press holds the admission lock (KINDS "admission lock") for its seconds
     and is refused while a live job measures the same connector and endpoint. `domain/job.py` carries no
     endpoint (m: `gg "job.*endpoint\|endpoint:" -- domain/job.py` → 0 lines), so the check resolves each live job's dataset
     definition. (e): the cost of that read is unmeasured.
- **Who may press it.** The endpoint and its credentials are the host's config, and a publish changes what
  every account's next origin reads. So `adopt` with publish names its own capability (decisions § 0005),
  held by the host and delegable through `grant-delegation`; the export route needs only the campaign's
  read. This follows the existing `Press` rows and is not a fork.
- **Adopt selected** is N13's and N8's: the subset is a submitted arm through one held-out pass. The edge's
  part is a refusal, not a type: `publish_leaves` is handed the `Upgrade` and refuses (`refused`, nothing
  written) where its bench reading is absent. The field is N13's to name on `Upgrade`; the check sits in
  the executor because that is the one place every publish passes.
- **Fields W must carry on `AdoptionRecord`** (`domain/records/adoption.py`): `leaves`, `individual`
  (the measured arm), `route` (`publish | export`), `outcome`, `differing`, `connector`, `endpoint`,
  `read_back_at`. One kind, two lines per press (sent, settled).

### 2.4 Where each edge serves the carousel

| The page | Served by |
|---|---|
| n8n · Hermes · your API | one connector file each. n8n and the `/matches` wire exist. **Hermes has no code** (m: `gg -il hermes -- promptpotter docs` matches only `rates.json`); it is a new connector file (fork 1) |
| "model C out" | L1: C's rate, accepts card and profile are readable the day the host says so, with no release. `retune` refuses, with the reason, a model that has no rate, since the cost column would be empty |
| "within a budget you set" | A1: the group hold draws on the pressing account's `AccountRoot` (coupon, keys, charge book); L2 lets a container's send pay from the same wallet |
| cost −35 %, time +6 % | `pricing.py` with the catalogue's rate layer; the provider's bill where the gateway reports it |
| step 1 · model B → C, step 4 · threshold | the `Leaf`s of C2; a connector's `read` is what proves "B" was still served |
| Adopt all / Adopt selected / Skip | C2 behind `adopt`; Skip is a record with no leaves |
| the notice a re-tune or a landing posts | A3: filed with its outcome. Run data, so a reshape wipes it; the group record (W's) is what carries the dated ledger |

---

## 3. End-state module tree

Lines today are (m: `wc`). End sizes are (e).

```
infrastructure/
  store/account_root.py          new  ≈90    AccountRoot                                           [E3]
  store/stores.py                289  → ≈190 after N6 (≈200) and E3 (four fields → one)            [N6, E3]
  store/wallet_store.py          189  → ≈95  coupon + charge book; GrantStore → CouponStore        [E3]
  store/user_store.py            129  → 0    moves to identity/user_store.py                       [E3]
  store/account_trail.py         178  → ≈175 types CampaignStore + CommandLog (N6's retype)        [N6]
  store/account_packs.py          23         unchanged
  store/visit_records.py          60  → ≈65  keeps the day counting began                          [E4]
  store/session_pointer.py        93         unchanged (N6 owns its type edge)
  data_root.py                   832  → ≈835 (under store/ until N6 re-homes it) +catalogue, +notices, snapshot row moves, −override   [E1, E4]
  identity/user_store.py         new  ≈129   moved whole                                           [E3]
  identity/api_keys.py           new  ≈110   SealedKeys, TenantApiKeyStore (from wallet_store.py)  [E3]
  identity/{accounts,grants,tokens,oidc,sealing,bulletin_board}.py   1,473  unchanged
  backend.py                     500  → ≈490 cells_paid_by asks no account eagerly                 [E3]
  backend_publish.py             new  ≈170   publish_leaves, PublishOutcome                        [E6]
  docker_host.py                 208  → ≈205 claim keyed by jobs dir                               [E2]
  outbound.py                     74  → ≈120 files every notice and its outcome                    [E4]
  llm/model_catalogue.py         new  ≈170   rows, the overlay, the reader                         [E1]
  llm/registry.py                149  → ≈125 −profiles (≈40), +keyed providers                     [E1, E5]
  llm/capabilities.py            280  → ≈230 no workspace, no override reader                      [E1]
  llm/pricing.py                 587  → ≈600 the host rate layer                                   [E1]
  llm/wallet.py                  303  → ≈295 types AccountRoot                                     [E3]
  llm/spend_book.py              829  → ≈650 (N10); bound_account → AccountRoot                    [N6, E3, N10]
  llm/send_pacing.py             610  → ≈600 (N10: one ProviderHold filing)                        [N10]
  llm/telemetry.py               165  → ≈150 (N6: append_record leaves)                            [N6]
  llm/money_fold.py              434  → 0    (N7)                                                  [N7]
  llm/{base,openai_compat,send_failure,json_parse,heartbeat}.py   1,406  unchanged here (heartbeat re-homed by N6)
connectors/
  protocol.py                    372  → ≈385 −2 llm imports, −workspace, +Publish                  [N6, E1, E2, E6]
  termnorm.py                    179  → ≈215 publish declared                                      [E6]
  n8n.py                         152  → ≈150 (≈230 with publish, E7)                               [E2, E7]
  dbllmbench.py                  497  → ≈490 container keyed by sending_key                        [E5]
  harbor.py                     1624  → ≈1,615 hook signatures only                                [E2]
  dspy_module.py                 450  → ≈448                                                       [E1]
application/
  account.py                     696  → ≈690 types AccountRoot                                     [E3]
assets/model_catalogue.yaml      new  ≈30                                                          [E1]
```

---

## 4. Deletions, largest first

1. **The per-workspace capability path** (≈ −120 (e)): the `workspace` parameter on six functions of
   `capabilities.py` and its 10 call sites, `InProcessWorkload.workspace`, the override reader, two KINDS rows' worth of
   per-tenant files, one fetch per tenant of one public document.
2. **`Stores` as an account's type** (≈ −110 (e)): four fields and their "the account's, never a sandbox's"
   comments in `stores.py:206-232`, the eager `bound_account` in `backend.py:233-239`, the `Stores` imports
   in `wallet.py`, `spend_book.py`, `run_scope.py` and `account.py`.
3. **`_MODEL_PROFILES` as code** (≈ −40 (r): the `ModelProfile` class, the table at `registry.py:29` and `model_profile` at `:55`).
4. **`protocol.py`'s runtime imports of `llm/`** and the built-ins' `Stores` imports (≈ −15), `Endpoint.setting`
   (2 call sites (r)), `docker_host.py::_claimed`.
5. `GrantStore`'s name (a rename, 8 sites).

**Total deleted: ≈ 300 lines (e), honest range 200–400. Added: ≈ 750 (e)** (publish ≈ 330 with the
termnorm declaration, catalogue ≈ 230, account root ≈ 90, notice log ≈ 60, keyed providers ≈ 20). This stage
is net growth; the growth is the two capabilities the carousel needs. Moved, not deleted: ≈ 240
(`user_store.py`, the sealed-key half of `wallet_store.py`).

---

## 5. Moves

| Move | Root | Whole file set | After | Wipe / re-key | Size | Shares files with |
|---|---|---|---|---|---|---|
| **E1** | A model is one catalogue row; what a release held is data the host lays over. | `llm/{model_catalogue,registry,capabilities,pricing}.py`, `assets/model_catalogue.yaml`, `config/paths.py`, `store/data_root.py` (3 rows), `connectors/protocol.py` (`InProcessWorkload`), call sites: `connectors/{dbllmbench,dspy_module,harbor}.py` (4), `pipeline_resolve.py` (3), `pipeline_responses.py` (1), `initialization/wiring.py` (1), `datasets/ingest.py` (1), `preflight.py` (1), `bench/llm_call.py` (the pinned route), `assets/free_tier.yaml` (comment), `llm/CLAUDE.md`, `docs/operations/datasets.md` | none. Lands **before N4**, beside N0/N1/N12; its one line in `bench/llm_call.py` waits for N3 (running now) to land | drops two run-data kinds (the per-workspace snapshot, refetched; the override file, count it first with `land-data --dry-run`). Adds one SURVIVOR with no predecessor, so no migration. Re-key: none expected (e): no member imports `registry` or `capabilities`; the offline run judges | M (+260 / −170) | N1 and N9 (`pipeline_resolve.py`, three call lines): E1 after N1, before N9. N4 and N9 (`wiring.py`, one line). N6 (`data_root.py` re-home, `protocol.py`): E1 first. N3 (`bench/llm_call.py`, one line) |
| **E2** | The connector declaration imports nothing that imports it. `SEND_ATTEMPTS` moves to `domain/connector.py`; `Connector.priced_as` goes and its callers (7 lines in 3 files (m: `gg "\.priced_as("`)) call `priced_pair` with the declared flag; the hooks take the store root (retyped, not removed: L4's connector, the seventh implementation, resolves its inner datasets through it, and `connectors/CLAUDE.md` rules out a ContextVar as the other way to reach it); `Endpoint` derives its setting name; the docker claim is keyed by jobs dir. | `connectors/{protocol,harbor,n8n,dbllmbench,termnorm}.py`, `domain/connector.py`, `infrastructure/{docker_host,backend}.py`, `llm/send_pacing.py`, `runner/inner/spawn.py` (hook signatures), `jobs/quota.py` and `scoring/sample_measurement.py` (`priced_as`), `bench/llm_call.py` and `scoring/judges/call.py` (the `SEND_ATTEMPTS` import; 5 files hold the name (m: `git grep -l`)) | N6 | no / no | S–M (≈ −40) | N6 (`protocol.py`): N6 first. N10 (`quota.py`, `send_pacing.py`, `inner/spawn.py`) and N11 (`inner/spawn.py`): E2 before N10. N4 and N8 (`sample_measurement.py`), N3 (`llm_call.py`): one line each, E2 after them |
| **E3** | An account is `AccountRoot`, not `Stores`. The identity files sit in `identity/`. `wallet.py::cells_paid_by` asks for the bound account itself, only for a connector that holds its own sends. | `store/{account_root,stores,wallet_store,account_trail,account_spend}.py`, `store/user_store.py` → `identity/user_store.py`, `identity/{api_keys,accounts}.py`, `infrastructure/{run_scope,backend,data_root}.py`, `llm/{wallet,spend_book,send_pacing}.py` (one function each), `application/account.py`; the readers of the four fields: `jobs/quota.py`, `free_tier.py`, `commands/operator_acts.py`, `account_activity.py`, `hierarchy.py`, `served_dashboard.py`, `jobs/launcher/opening.py`, and what N10 leaves of `jobs/mint.py` and `jobs/shares.py` (`jobs/holds.py`); the other importers of the two moved modules: `browser_sign_in.py`, `jobs/install_spend.py`, `maintenance/migrations/sealed_api_keys.py`, `store/campaign_store.py`; one line each where a scope is laid (`runner/entry.py:243`, `jobs/launcher/admission.py:589,630`) (all (m): `git grep -l` per field and per module) | N6, N7, N8, N10 | no / no. **Survivors**: `user.json`, `consent.jsonl`, the sealed keys file, `tokens.json`, `grants.json` keep path and bytes; the move is of Python modules only. Proof: `land-data --dry-run` on a root with one account and one sealed key, before and after | M (+130 / −150, ≈240 moved) | The readers of `charges` are the money files N10 rewrites (`mint.py` and `shares.py` are deleted there), and `hierarchy.py` and `served_dashboard.py` are N7's and N8's. So **E3 lands after N10, N7 and N8 and before W**, on its own; earlier, it would re-point lines N10 then deletes. W (`spend_book.py`, `jobs/holds.py`): E3 first |
| **E4** | A notice is filed with its outcome, whoever it is about. Also: the visits digest reads the day counting began from its store. | `infrastructure/outbound.py`, `application/{notices,browser_sign_in,account,app_visits}.py`, `store/{data_root,visit_records}.py`, `presentation/admin_bot.py` (`/trail`) | none; **before W**, so W's refund notice has a reader | adds one run-data row / no | S (+90) | N12 (`admin_bot.py`), E1 (`data_root.py`) |
| **E5** | The wallet's providers are every provider a key is held for; a container's send is paid by `sending_key`. | `llm/registry.py`, `llm/wallet.py`, `connectors/dbllmbench.py`, `config/settings.py` (a key name, if absent) | E3 | no / no (who pays changes, the request does not (e)) | S | E1 (`registry.py`) |
| **E6** | A connector's one write is declared, run by one executor no run can reach, and acked after a read-back. | `connectors/{protocol,termnorm,__init__}.py`, `infrastructure/backend_publish.py`, the two places the rule is written: the repo `CLAUDE.md` line 6 ("backends are pluggable and read-only") and `connectors/CLAUDE.md` line 9 (m: a case-insensitive grep for `read-only`; `docs/architecture.md` holds no such sentence), each gaining "except a declared publish", `scripts/offline_world.py` (`FakeBackend` gains a writable pipeline; it already stands in for termnorm at `offline_world.py:1132`), TermNorm repo: `PUT /pipeline` | E2, W (the record's shape), `domain/upgrade.py::Leaf` (N13's first file; agreed here) | no / no | M (+330) | **N13** (`protocol.py`, "one connector"): E6 is N13's connector link, built beside it and landed first |
| **E7** | Publish for the connectors the page names. n8n: its own target map and REST read; Hermes: a new connector file. | `connectors/n8n.py`, a new `connectors/<hermes>.py`, `.env` blocks | N13, fork 1 | no / no | M each | — |

**Order.**

```
E1 (now; one line after N3) ── … N6 ── E2 ── N10 ── N11 ── E3 ── E5 ── W ── E6 ── N13 ── E7
E4 (any time before W)
```

E1 and E4 run now, beside N0/N1/N12. E2 waits on N6 and lands before N10. E3 waits on N10, N7 and N8 and
lands before W. Nothing here wipes at W's scale, and no survivor's bytes move.

---

## 6. Forks for the operator

**1. Which connector publishes first, and what Hermes is.** The page leads with n8n and Hermes. In the code,
the only backend with a live read of its own configuration is the `/matches` wire (`GET /pipeline`), which the
offline world can fake; n8n's declaration is static and its harness holds a *copy* of the production node, so
an n8n publish needs the n8n REST API, a workflow-and-node target per endpoint and a second credential.
Hermes has no code and no stated wire.
- **Recommend:** the `/matches` wire first (E6, TermNorm's `PUT /pipeline`, co-owned), n8n second (E7), and
  Hermes as a new connector file once you name its wire. Until then n8n and Hermes adopt through export.

**2. May an account file its own deletion?** (debt 13, held.) `delete-account` is host-only
(`command_kinds.py:453`), and Profile says nothing.
- **Recommend yes**: the account presses `delete-account` on itself behind a typed confirmation; the host
  keeps the press for any account. Erasure on request is a legal duty, and a host-only door makes each
  request the operator's manual work. If no: E4 renders the served reason on Profile and the row closes on
  wording.

No third fork. Settled from the code or a recorded decision: the catalogue is one file per install (the
per-workspace override has no writer); `adopt` with publish is its own capability (decisions § 0005); the
publish credential is separate from the eval credential.

## 6a. A backbone claim that is partly wrong

BACKBONE § 6 F3 (from TD F4): "The capability and price tables are code …, so 'model C is out' is a release
today." Evidence against, at `2e984fe58`:
- Prices are fetched daily into the install's `rates.json` over the bundled floor (`pricing.py:136-158,194-210`;
  KINDS "model rates", CACHE).
- Capabilities are fetched from OpenRouter into a 7-day snapshot (`capabilities.py:252-279`;
  KINDS "model capabilities").
- Only `registry.py::_MODEL_PROFILES` (7 rows) and `_OPENAI_COMPAT_SPECS` (3 rows) are code.

The decision (a host-edited file) stands and is designed above; its scope is the measured profile, the
default route, and a rate or accepts card for a model no upstream lists. The backbone's "without it the
promise waits on a PyPI release per model" is true only for those cases.

Second, smaller: backbone § 9 row 3 says "an account store types against the store root, not `Stores`". The
account *stores* already take paths (`UserStore(base_dir)`, `GrantStore(account_dir)`, `VisitRecordStore(root)`,
every function of `identity/`), with one exception, `account_trail.py::workspace_lines(stores)`, which N6
owns. `Stores` enters above them, as the type of an account (A1). The constraint is right; its object is the
account, not its stores.

---

## 7. Rows

**## 08 · Connectors, backends, LLM clients**

| Row | Closed by |
|---|---|
| A remote backend's cells ask the bound account | E3 |
| `Endpoint.setting` restates its env block's key | E2 |
| The docker host's producer claim is a process global | E2 |
| TermNorm serves no rewrite field | residual: TermNorm's repo |
| PromptPotter does not read TermNorm's served wire contract | residual: waits on TermNorm's `xconn` reaching the box (built on `hold/w11-termnorm-version`). E6's read-back should refuse another contract once it lands |
| TermNorm words a warning's step into its message | residual: TermNorm's repo |
| `SendBudget` stops at the relay's door | residual: the upstream redesign |
| The box keeps 21 dead producers' locks | residual: the next box read |

**## 13 · Identity, accounts, access**

| Row | Closed by |
|---|---|
| An operator notice with no account behind it leaves no readable outcome | E4 |
| An account cannot find how to delete itself | fork 2; E4 renders the reason either way |
| An empty visits digest says counting began at its own minute | E4 |

**## 05, the rows the backbone left residual**

| Row | Closed by |
|---|---|
| dbllmbench's cells send on the box's key | E5 |
| The default host pin is a trial with no verdict | residual: a paid measurement. E1 makes its verdict a one-row edit of the host's file |
| A landing that drops other accounts' run data refunds nobody | W's predecessor (option (a), settled). E4 gives its notice a filed outcome |
| A free account's refusal reads as a raw sentence | residual: words on a surface (served-reads stage) |

---

## 8. Weakest points, and what to measure

1. **Whether a publish can move a live run's measurements.** The design refuses `adopt` while a live job reads
   the same endpoint, on the assumption that a cell may fall back to the backend's served value for a leaf the
   overlay does not send. I did not verify whether the overlay carries every node value or only the tuned
   ones. *Measure:* on the offline world, change `FakeBackend`'s served config between two cells of one run
   and diff the requests and the cells' `config_key`s. If both are unmoved, guard 3 of § 2.3 can go, and with
   it the per-live-job dataset read.
2. **A sandbox's `users` store.** `stores.py` builds `users=UserStore(tenant_dir)` from `projects_root` while
   coupon, keys and charges are built from the shared root (r: lines 206-232), so inside an L4 sandbox
   `stores.users.load()` would read a directory that holds no `user.json`. I read this and did not run it.
   *Measure:* in a test, `sandbox_store(stores, hop).users.load()`. If it is `None`, E3 fixes a live defect;
   if some reader depends on that `None`, E3 changes behaviour and needs its fact.
3. **The catalogue and identity.** E1 claims no re-key. The shipped rows keep their values, but the route is
   re-pointed from a live read to the pinned one. *Measure:* `scripts/offline_run.py`'s request and decision
   diff per built-in before and after E1; then edit a host row mid-run on the offline world and confirm the
   optimizer's reuse keys do not move.
4. **The line estimates.** Every end size is an estimate from outlines; `harbor.py` and `dspy_module.py` were
   not read. *Measure:* the surface ledger's package-line row after each E move.
5. **TermNorm's `PUT /pipeline` does not exist.** E6's read-back half is testable on `FakeBackend` alone; the
   write half waits on the TermNorm repo. If that slips, N13 ships with export only, which the settled
   decision allows.
6. **The override file on the box.** E1 deletes a run-data kind whose files are hand-placed. *Measure:*
   `land-data --dry-run` on the box (a read) counts them before E1 lands.
