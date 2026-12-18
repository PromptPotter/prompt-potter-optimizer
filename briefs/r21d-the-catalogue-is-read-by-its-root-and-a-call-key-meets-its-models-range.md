# r21d: the install's files are read by the home their caller's `Root` holds; a call key meets the range its model states, at the one selection and the two target doors

**ROOT:** R21's last two rows. `config/paths.py::entered_home` is a process global standing in for the keyed `Root`
every caller already holds. Four install files are read through it: the model catalogue, the capabilities snapshot,
the rate list and the route answers. After this chain, each is read by the `home` of the `Root` its caller passes,
and `enter_home` and `entered_home` are gone. On that root, r21c's links 4 and 5 land; they are built and stopped on
`origin/wip/r21c`. With them:
- every call key meets the range its model's catalogue row states, at the one selection and at the two target
  doors;
- the run-wide clamp guesses no cap.

**FILE SET** (every file this chain edits; § File set names each def and holder):
- `promptpotter/config/paths.py`
- `promptpotter/domain/`: `run_handles.py`, `connector.py`, `pipeline_params.py`, `campaign.py`
- `promptpotter/infrastructure/llm/`: `model_catalogue.py`, `capabilities.py`, `pricing.py`, `registry.py`,
  `base.py`, `openai_compat.py` (the client's `home`, two `hold_ceiling` calls), `registry.py::get_llm_client`,
  `wallet.py::keyed_client` (one line), `telemetry.py`, `spend_book.py` (the nit: two calls,
  one import), `CLAUDE.md`
- `promptpotter/infrastructure/backend.py`
- `promptpotter/connectors/`: `protocol.py`, `dbllmbench.py`, `dspy_module.py`, `harbor.py`
- `promptpotter/application/`:
  - `optimizer_manifest.py`, `pipeline_resolve.py`, `pipeline_responses.py`, `preflight.py`, `free_tier.py`,
    `origin.py`
  - `initialization/`: `mint.py`, `scoring_scope.py`, `wiring.py`, `open_cycle.py`
  - `bench/`: `node_context.py`, `task_context.py`, `children.py`
  - `datasets/ingest.py`, `scoring/sample_measurement.py`, `inner/tasks.py` (the nit: one call, one import)
  - `jobs/launcher/admission.py` (one call in `sends_on`)
  - `maintenance/`: `landing.py` (`entry_root`), `periodic.py`, `steps.py` (one tail step)
- `promptpotter/assets/model_catalogue.yaml` (its header comment alone)
- `scripts/smoke_wheel.py`: the `cache_path` import and its assert are deleted. `cache_path(root.home)` lies under
  the home by construction, and the `projects_root` assert just above already pins it.
- Test setup rewires, each named in its commit body:
  - `tests/factories.py::fact_root`, and one docstring line in `tests/conftest.py`
  - `tests/edges/`: `dspy_child.py`, `spend_world.py`, `test_call_cost.py`, `test_campaign_config.py`,
    `test_rates_refresh.py`, `test_wiring.py`, `test_connector_cells.py`, `factories.py` (one `BackendClient(`),
    `test_send_bound.py` (one `BackendClient(`)
  - `tests/rules/`: `test_search_point.py`, `test_pipeline_params.py`, `test_telemetry.py`
- **Not yours, and it lands with you:** `briefs/r21d-holdout.patch`. It makes two call hunks and one import in
  `scripts/offline_world.py`. The fake provider prices a reply with `compute_usd` and lists OpenRouter's hosts with
  `default_routes`, and each of those now takes the home. The lander applies it in the same landing. You apply it in
  your working tree to run anything, and never stage it (house rule 4).
- Generated, by their scripts: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`,
  `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`,
  `promptpotter/presentation/api/served_contract.py`, `scripts/complexity_ledger.py::BASELINE`

**ROWS IT DISSOLVES:** both rows § R21 holds, and with them R21:
- **The model catalogue is read off the process's home, never the selection's** (link 1; its re-test is the landing
  journey with link 2's judge laid, link 2's Proof 7);
- **L2's `temperature` steer is bounded by nothing its model declares** (links 2 and 3).

It also empties one § Nits line: `telemetry.py::billing_ledger`, 1 → 0. Link 1 owns `telemetry.py`, so the alias goes
there, and its four calls call `bound_ledger`. No other row is in, and none is spawned.

## House rules
**Model: Opus.** Three links:
1. the install's files read by their caller's home; the global deleted;
2. r21c's link 4 re-applied on link 1: the range judge at the selection, and the clamp's guessed cap deleted;
3. r21c's link 5 re-applied: the same judge at the two target doors.

**BASE: `<BASE>`** = `origin/release/next` at claim. It holds r21c's links 1–3, r16j, eva's link A and evd's
validation split; WAITS-ON checks each by content. Record its sha after a fresh fetch and use it everywhere.

Every `file:line` and count below was read at `3261b58bc` (r21c and r16j landed; eva and evd not yet), where
`package_lines` is 111157. eva and evd land in between:
- eva reflows `pipeline_resolve.py`'s `formula.matchers` import (`:40`) and edits `Resolution.labels`;
- evd appends a `STEPS` tail step and moves the landing key and the served contract.

Lines in those files shift. **Cite defs; recount every line and count at your base.** `briefs/common.md` binds you;
where this brief differs, this brief wins. **It differs:**
1. **No new test, no judge hunk.** The judge is the legs and the journeys as they stand. Each link proves itself by:
   - its probes;
   - one printed throwaway, never committed;
   - `gate.py --changed`;
   - at the tip, `--against <BASE>` and `--digests`.

   Under `--against`, decisions, requests, digests and raw stay UNMOVED on every leg. The test hunks are the setup
   rewires § File set names, each named in its commit body. No assertion is ported or changed.
2. **No designed red:** `gate.py` and the journeys are green at `<BASE>`. Any red there stops you, named. There is
   one expected red, and it is a probe, not a check: link 1's last probe. `tests/rules/test_search_point.py` and
   `tests/rules/test_telemetry.py`, each run alone, are red at base (Symptom 3).
3. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim.
4. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`.
   - Link 1 moves two signatures that `scripts/offline_world.py` calls: `_priced`'s `compute_usd` and
     `openrouter_endpoints`' `default_routes`. **That hunk is written for you and is the lander's:**
     `briefs/r21d-holdout.patch`. It is how the judge reaches the code, a renamed call. It reads the home off the
     environment (`config/paths.py::home_from_env`), as the world's `optimizer` already reads `Root.from_env()`.
   - Apply it in your working tree after link 1's first edit, before any leg, pytest or gate run:
     `git show origin/brief/wave-5:briefs/r21d-holdout.patch | git apply`.
   - Never stage or commit it. Before every commit, `git diff --cached --stat -- scripts/offline_world.py` prints
     nothing. At the tip, `git diff --stat <BASE> arc/r21d -- scripts/offline_world.py` prints nothing.
   - If link 1's signatures come out other than the patch assumes (`compute_usd(home, model, …)`,
     `default_routes(home)`), stop and name the difference. Never edit the patch.
5. **The co-author line** names the model you run as.
6. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says.
7. **Entry-point parity:** every door this chain moves sits in `application/` or below it, so all five entry points
   (CLI, `/potter-run`, embedded, REST, webapp) meet it on their existing channel. No adapter takes a hunk.
8. **Data (operator, 2026-12-17): "its fine if any data is gone. we want a clean beautiful codebase."** Link 2 ships
   one step that re-files nothing (`translate=None`).
9. **The journeys close every link:** `python -X utf8 -m pytest tests/journeys -q` runs after `gate.py --changed`.
   It is the check that stopped r21c.
10. **`BASELINE` is never cherry-picked.** `wip/r21c`'s commits edit a `BASELINE` built on 111135. Take the file from
    `HEAD`, then run `python scripts/complexity_ledger.py --rebaseline` and name each raise, with its reason, in the
    commit body.

**NOT LANDED** (on `origin/release/next`; otherwise say which link is there and build from the first one missing):

| Link | Check | Prints at `3261b58bc` |
|---|---|---|
| 1 | `git grep -cE "enter(ed)?_home" origin/release/next -- promptpotter tests scripts` | 15 in 6 files |
| 2 | `git grep -c "le=2.0" origin/release/next -- promptpotter/domain/campaign.py` | 1 |
| 2 | `git grep -c "ranges" origin/release/next -- promptpotter/infrastructure/llm/model_catalogue.py` | nothing |
| 3 | `git grep -c "stated_range" origin/release/next -- promptpotter/application/bench/children.py` | nothing |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/r21d <BASE>`. If `origin/wip/r21d` exists, continue from it (read
  `git log` and `git show` on it first).
- ENV as `common.md`. Push only `wip/r21d`, `arc/r21d` and `out/r21d-report`.
- Commit as soon as your first edit compiles. Push `wip/r21d` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**Each link ends** with:
1. its probes read;
2. `python scripts/gate.py --changed` green;
3. `python -X utf8 -m pytest tests/journeys -q` green;
4. one commit whose body names `r21d` and the link;
5. `git push origin HEAD:refs/heads/wip/r21d`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `3261b58bc` |
|---|---|---|---|
| eva's link A landed | `git grep -c "class Function" <BASE> -- promptpotter/application/scoring/formula/functions.py` | 1 | nothing (the file is eva's) |
| evd landed | `git grep -c "def _splits_hold_validation" <BASE> -- promptpotter/application/maintenance/steps.py` | 1 | nothing |
| r16j landed | `git grep -c "def _campaign_directory" <BASE> -- promptpotter/application/jobs/launcher/admission.py` | 1 | 1 |
| r21c link 1 landed | `git grep -c "class PassArm" <BASE> -- promptpotter/domain/paired_reading.py` | 1 | 1 |
| r21c link 2 landed | `git grep -c "def cell_hop" <BASE> -- promptpotter/application/inner/spawn.py` | nothing | nothing |
| r21c link 2 landed | `git grep -c "def _arm_selection" <BASE> -- promptpotter/application/inner/spawn.py` | 1 | 1 |
| r21c link 3 landed | `git grep -c "choice: OptimizationConfig" <BASE> -- promptpotter/application/optimizer_manifest.py` | 3 | 3 |
| r21c link 3 landed | `git grep -c "OptimizerChoice" <BASE> -- promptpotter tests scripts docs` | nothing | nothing |
| r21c's picks stand | `git fetch origin wip/r21c && git cat-file -t d9dfc1b92 && git cat-file -t 0fccc6a92` | `commit` twice | `commit` twice |
| the patch applies | `git show origin/brief/wave-5:briefs/r21d-holdout.patch \| git apply --check` | nothing, exit 0 | applies |

- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
  Run both with the patch NOT applied: its signatures are not there yet.
- **Print, never assume, the keys you leave.** Each depends on the base, so print it and use what you print:
  - `landing_key.json`'s `key`. It was `32e6e59479390a39` at `3261b58bc`. evd moves it, and `arc/evd` held
    `bab7c413be88e943` when this was read.
  - the to-key of `steps.py::STEPS`' last `Step`, which is evd's step. If it is unequal to the key, stop.
  - `served_contract.py::SERVED_CONTRACT`. It was `8a857057c18b0b79` at `3261b58bc`; evd moves it too.
  - every part of `landing_key.json`, kept to compare at link 2;
  - `--digests`.
- **Where the landed tree contradicts a decision below, stop that link on the green prefix and name the def and the
  contradiction; never redesign it.**

**ALREADY LANDED IN YOUR BASE** (WAITS-ON checks each; nothing runs beside you; build over their text):
- **eva's link A** touched `application/pipeline_resolve.py` at two places: the `formula.matchers` import (`:40` at
  `3261b58bc`, reflowed to six lines) and `Resolution.labels`.
  - Your edits in that file are in `ParamLayers`, `schema_as_run`, `configured`, `Resolution.schema`/`_laid`/`chain`
    and `Resolution.refuse_unrunnable`, plus two import lines (below).
  - `Resolution.schema` sits directly above `labels`. Keep your hunk inside `schema`'s body.
- **evd** appended `STEPS`' tail step and moved the landing key and the served contract. Your step's from-key is
  evd's to-key, as you print it.
- **r16j** reworded `_wipe_campaigns`' docstring and edited `jobs/launcher/admission.py`'s money defs. Your one call
  in `sends_on` (`connector.priced_as(cfg)`, `:630` at `3261b58bc`) is untouched by it.
- Generated files and `BASELINE` are regenerated, never merged.

## What the root decides (final)
- **D1, the key is the home.** Every reader of an install file takes `home: Path` as its first positional parameter,
  and it is always a `Root.home`. It is not the `Root` itself for one reason: three doors these reads pass sit behind
  domain types, and the domain cannot type `Root`:
  - `domain/connector.py::CellConnector.priced_as`;
  - `domain/connector.py::SentSpendBound`;
  - `domain/run_handles.py::AccountHandle`.

  `layering` counts a `TYPE_CHECKING` import as crossed (`scripts/gatehouse/layering.py:326`). The derived reads are
  already keyed by that path: `("model catalogue", path)` and `("rates", home)`.
- **D2, who passes it: an argument wherever one reaches.** A caller holding a `Root`, `Stores`, `Launch`/`Session`,
  `Resolution` or `ManifestSelection` passes its root's home.
  - **Planning reaches the send readers with no account bound.** Head-to-head planning runs under
    `CommandDispatcher`, which binds no account; the package's only binders are `admission.py:403,458` and
    `runner/entry.py:157`. The path:
    - `commands/launching.py::_arms_asked` (`:634`) and `_Acting.minted` (`:418`);
    - → `initialization/mint.py::arm_plans` → `scoring/sample_measurement.py::cell_bound`;
    - → `node_figures`, which reaches both `_node_spends` → `BackendClient.node_spend_bound` and
      `_attempt_bound` → `base.py::hold_ceiling`.

    So these readers take the home as an argument:
    - `base.py::hold_ceiling(home, model, provider, *, hosts)`. `sample_measurement.py::_attempt_bound` hands it
      from `node_figures`' `session.store.root.home`, which `:350` already holds for `priced_as`.
    - **`BackendClient` holds `home: Path` from its construction, beside `jobs_dir`**, and `node_spend_bound` and
      `cells_paid_by` read `self._home`.
      - Its two builders each hold `stores`: `wiring.py::_session` and `pipeline_resolve.py::served_pipeline`.
      - This differs from the critic's per-call `node_spend_bound(node, cfg, home)` for one reason:
        `cells_paid_by`. `wallet.py::cells_paid_by` (`:52-53`) reads no account for a connector that holds no sends
        (TermNorm, n8n). A scope read in `BackendClient.cells_paid_by` would therefore raise where today nothing
        reads an account.
  - **`OpenAICompatibleClient` holds `home: Path` from its construction**, by the same rule.
    - `wallet.py::keyed_client` (`:80`) already holds `account_stores(…).root` and hands the client its `.pacings`.
      Now `registry.py::get_llm_client(provider, key, root: Root)` builds `OpenAICompatibleClient(…, home=root.home)`
      from `root.pacings` and `root.home`. `registry.py` already imports `store/root.py`.
    - `_chat` reads `self._home`. `keyed_client` is `get_llm_client`'s only caller, and `registry.py:97` is the
      client's only builder.
  - **The scope is read only where no argument reaches.** The reader is `run_scope.py::bound_account(what).root.home`.
    **The invariant that keeps these reads safe:**
    - Every scope that can price or replay binds the account:
      - `runner/entry.py:152-157`, the run;
      - `jobs/launcher/admission.py:403`, `paid_call`;
      - `jobs/launcher/admission.py:458`, `paid_pass`.
    - A book is bound only inside those scopes; `open_cycle.py:88` rescopes it under the launch.
    - So a reader reached only where a book is read, or a replay or price is filed, finds the account bound. That
      holds whether or not a key is read there: a replay goes out on no key (`bench/llm_call.py:108-110`), and a
      backend step's stamp is priced with no admission open.

    The four reads:
    - `openai_compat.py::request_bound` (`:365`). Its only caller is `reuse_cache.py::LLMReuseCache.answer`'s replay
      bound, guarded by `bound_book() is not None` (`:174`).
    - `dspy_module.py::_ProgramCalls._admit` (`:138`). `admitted` (`:140`) reads the book in the same context, beside
      `sending_key` at `:93`.
    - `harbor.py::_episode`. On every harbor cell (`holds_own_sends`, `harbor.py:1470`) the account has already been
      read at `backend.py:342` → `wallet.py:54`.
    - `telemetry.py::_at_our_rate`, reached only by `call_price`, in three places:
      - an admission's close, under the book;
      - a replay (`reuse_cache.py:163`; `walk.py:421` → `sample_measurement.py::emit_replayed_step_tokens`);
      - a backend step's stamp (`sample_measurement.py::_reported_usage` and `_at_our_rate`, `harbor.py:882`).

      All three run under the binders above. It reads the account only once it has a pair to price.
  - `domain/run_handles.py` gains `RootHandle(Protocol)` (`# store/root.py::Root`, one `@property home -> Path`).
    `AccountHandle` declares `root` as a **`@property`** returning `RootHandle`, as `tenant_id` already is
    (`:22-24`). A plain protocol member is settable and invariant, and mypy would refuse the frozen
    `Stores.root: Root` against it. `Stores.root` then meets it structurally, so `Stores` takes no hunk.
  - Not taken: importing `Stores` into `base.py`, `telemetry.py` or `pricing.py`. `store/stores.py:9` imports
    `llm/reuse_cache.py`, which imports all three, so it would make a cycle.
  - **What the planner's trial missed.** The trial laid the first draft's five scope reads: `hold_ceiling`,
    `_at_our_rate`, `node_spend_bound`, `cells_paid_by` and `_episode`. Under them, `pytest tests/rules tests/edges`
    ran 182 passed and 1 failed (`test_telemetry.py`). That cannot see the planning path above, because
    `tests/conftest.py::own_home` binds an account in every fact. Link 1's throwaway (Proof 1b) is the check that
    can.
- **D3, the global goes.**
  - `config/paths.py`: `_entered`, `enter_home` and `entered_home` are deleted.
  - `landing.py::entry_root` enters nothing. Its docstring loses the clause naming `enter_home`.
  - `tests/factories.py::fact_root` enters nothing. Its docstring says it reads the home `own_home` set.
- **D4, the connector's priced pair takes the home.**
  - `CellConnector.priced_as(self, cfg, home, /)` and `connectors/protocol.py::Connector.priced_as` pass it on to
    `pricing.py::priced_pair`.
  - `SentSpendBound` gains `home` as its fourth argument, `(node, cfg, pair, home, experiment)`.
    `BackendClient.node_spend_bound` hands it, and each connector's `_sent_spend_bound` passes it to
    `capabilities.py::sent_llm_bound`.
- **D5, the param fold carries the home.** `ParamLayers._floors` reads a running model's menu through
  `schema_as_run` when the schema's menu lacks that model.
  - `ParamLayers` gains `home: Path`, a field before `laid`.
  - The signatures become `schema_as_run(home, schema, params)` and `configured(home, point, schema)`.
  - `origin.py::resolve_origin_opt_search_point` takes `home` from its two callers, `mint.py`'s plan and
    `origin.py::launch_origin`, each holding a session.
- **D6, rules that read a home through the global take one,** as five rule files already take `fact_root()`. These
  are setup rewires, named:
  - `test_search_point.py`: `default_routes(fact_root().home)`, `configured(fact_root().home, …)` and
    `ParamLayers(schema, …)` at `:89`, which takes the home too;
  - `test_pipeline_params.py`: `ParamLayers(…, fact_root().home, …)`;
  - `test_telemetry.py`: its loop under `scoped(account=workspace())`;
  - `tests/edges/factories.py::backend_client(jobs_dir, **declared)` holds no root. It takes
    `home=fact_root().home` in its body, so its callers (`spend_world.py:340`, `test_send_bound.py:161`) take no hunk.
  - These `BackendClient(` builds each gain `home=` from the root the fact holds:
    - `tests/edges/test_send_bound.py:59`;
    - `tests/edges/dspy_child.py:58` and `:200` (`:153` already opens `fact_root()`);
    - `tests/edges/test_connector_cells.py:105`.

  The planner ran `test_search_point.py` and `test_telemetry.py` alone at `origin/arc/r21c`, and each fails on
  `entered_home`'s `RuntimeError`. In the suite they pass only because an earlier fact entered a home.
- **D7, the nit:** `telemetry.py::billing_ledger` (`return bound_ledger(what)`) is deleted.
  - Its four calls call `infrastructure/ledger.py::bound_ledger`: `open_cycle.py:80`, `inner/tasks.py:336`,
    `spend_book.py:805` and `spend_book.py:851`.
  - Each import is re-pointed.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **Every reader of the global.** `git grep -nE "enter(ed)?_home" -- promptpotter tests scripts` finds 15 lines in 6
   files:
   - `paths.py` 2, `landing.py` 3, `model_catalogue.py` 2, `capabilities.py` 2, `pricing.py` 4;
   - `tests/factories.py` 2.

   The only doc that cites either name is the R21 row in `docs/specs/code-debt-cleanup.md`, and that is the lander's
   (house rule 3).
2. **Every install-file reader, and each caller's home.** This is the link's whole call graph; mypy finds a missed
   caller.
   - **The 34 leaves**, each taking `home` first:
     - `model_catalogue.py`: `host_catalogue`, `catalogue_sig`, `_laid`, `catalogue`, `model_row`.
     - `capabilities.py`: `snapshot_path`, `_cached`, `resolve_model_capabilities`, `unlisted_model`,
       `context_window`, `sent_llm_bound`, `resolve_menu`, `resolve_schema_menu`, `ensure_model_capabilities`,
       `refresh_model_capabilities`.
     - `pricing.py`: `cache_path`, `refresh_rates`, `_cached`, `load_rates`, `_catalogued`, `lookup_rate`,
       `priced_pair`, `compute_usd`, `rate_ceiling`, `route_ceiling`, `route_priced`, `remembered_priced`,
       `refresh_route_answers`, `_route_answer_path`, `_route_answer`, `_remembered`, `_openrouter_answer`,
       `listed_price`.
     - `registry.py::default_routes`.
   - **Callers holding a root**, which pass its home:
     - `optimizer_manifest.py::_effort_floors`, from `_chosen(choice, root)`.
     - `pipeline_resolve.py`:
       - `Resolution.schema` (`default_routes` and `resolve_schema_menu`), `Resolution._laid` and
         `Resolution.chain`, each off `self.root`.
       - `schema_as_run`, from `ParamLayers._floors` and `Resolution.chain`.
       - `configured`, from `bench/node_context.py`'s `child` and `edit` (`self._cycle.session.store.root`), and
         from `origin.py::resolve_origin_opt_search_point`.
     - `pipeline_responses.py`:
       - `optimizer_setup`, off `selected.root`;
       - `_admitted_menu` (`remembered_priced`), off `res.root`;
       - `_response` and `resolve_pipeline_for_dataset`, off `stores.root`.
     - `preflight.py`:
       - `refuse_below_reasoning_floor` gains `home`, handed by `mint.py::runnable_partition` (`res.root`) and
         `scoring_scope.py::arm_diagnostic_scoring` (`session.store.root`);
       - `unpriced_routes` and `_unlisted_refusal`, off `res.root`.
     - Off `stores.root`: `bench/task_context.py::checkin_call_context`, `datasets/ingest.py::_open_checkin`,
       `initialization/wiring.py::_session`.
     - `initialization/open_cycle.py::open_launch`, off `session.store.root`.
     - `free_tier.py::free_fence` and `jobs/launcher/admission.py::sends_on`: `priced_as`, off `stores.root`.
     - `scoring/sample_measurement.py`, off `session.store.root`:
       - `node_figures` and `measure_sample` hand it to `priced_as`;
       - `node_figures` also hands it to `_attempt_bound`, which hands it to `hold_ceiling` (`:263`).
     - `BackendClient`'s two builders (`wiring.py::_session`, `pipeline_resolve.py::served_pipeline`) pass
       `home=stores.root.home`, and `node_spend_bound` and `cells_paid_by` read `self._home` (D2). The four callers of
       `cells_paid_by` take no hunk: `line.py:590`, `turns.py:302`, `origin.py:143`, `open_cycle.py:62`.
     - `wallet.py::keyed_client` hands `get_llm_client` the account's `root`, and `_chat` reads the client's
       `self._home` (D2).
     - `periodic.py::_PRICES`: the two price runs, `refresh_rates` and `refresh_route_answers`, are typed
       `Callable[[Path], list[str]]`. `periodic_sweep(root)` binds each with `functools.partial(run, root.home)`, so
       mypy holds the arity. `refresh_release`, which reads no home, is bound beside them unchanged.
       - Nothing else reaches this: `reaper.py::recorded` swallows a raise into a recorded fault, and no test runs
         the lifespan (`TestClient(app)` is used without `with`).
   - **Readers on the scope** (D2), four reads: `openai_compat.py::request_bound`,
     `dspy_module.py::_ProgramCalls._admit`, `harbor.py::_episode` and `telemetry.py::_at_our_rate`. Their callers
     take no hunk:
     - `reuse_cache.py::LLMReuseCache.answer`, both its replay price (`:163`) and its replay bound (`:176`);
     - `spend_book.py::Admission._price`;
     - `sample_measurement.py::emit_replayed_step_tokens` (`:202`, from `walk.py:421`);
     - `sample_measurement.py::_reported_usage` and that module's own `_at_our_rate` (`:379-401`), which stamp every
       cell's `billed` and `_reply_spend` (`:599`);
     - `harbor.py::_step_tokens` (`:882`).
   - **The connector door** (D4): `connectors/protocol.py::Connector.priced_as`; the `_sent_spend_bound` of
     `dbllmbench.py`, `dspy_module.py` and `harbor.py`; `domain/connector.py`'s two types.
   - **`priced_as(`**: 11 lines in 8 files at `3261b58bc`. The two defs and nine calls are `free_tier.py`,
     `admission.py`, `sample_measurement.py` ×2, `backend.py` ×2, `tests/edges/dspy_child.py` ×2 and
     `tests/edges/test_connector_cells.py`. Every one is in § File set.
   - **Holders with no hunk, read:** `n8n.py`, `termnorm.py`, `inner/spawn.py` and `tests/factories.py`, each with
     `sent_spend_bound=None`.
   - **The whole sweep**, to recount at your base:
     `git grep -lE '\b(enter_home|entered_home|host_catalogue|catalogue_sig|catalogue|model_row|snapshot_path|resolve_model_capabilities|unlisted_model|context_window|sent_llm_bound|resolve_menu|resolve_schema_menu|ensure_model_capabilities|refresh_model_capabilities|cache_path|refresh_rates|load_rates|lookup_rate|priced_pair|compute_usd|rate_ceiling|route_ceiling|route_priced|remembered_priced|refresh_route_answers|listed_price|default_routes|hold_ceiling|priced_as|node_spend_bound|cells_paid_by|BackendClient|schema_as_run|configured|ParamLayers|refuse_below_reasoning_floor|resolve_origin_opt_search_point|billing_ledger)\(' -- promptpotter tests scripts`.
     - At `3261b58bc` it lists 53 files.
     - The ones outside § File set:
       - false hits: `health.py`, which calls `probe.configured()`, and `oidc.py`, which defines `configured`;
       - `wallet.py`'s own `cells_paid_by`;
       - the `cells_paid_by` callers `line.py` and `turns.py`;
       - the holdout's `offline_world.py`.
     - `test_telemetry.py` and `run_handles.py` are in § File set but name no moved call.
   - **Holdout:** `offline_world.py:290` and `:1084`, by the patch.
   - **Tests:** the rewires in § File set. A fact passes `fact_root().home`; a child process passes the home its
     entry read.
3. **Every place a `Root`'s home differs from the home the process entered.** Each is where link 1 could move
   something; before → after:
   - `maintenance/landing.py::_proof`, at `dataclasses.replace(root, home=clone)`.
     - Before: the clone's optimizer shadows are judged against the live home's install files, through
       `plan_landing` → `_shadow_why` → `check_treatment`.
     - After: against the clone's own, which are hard links of the same bytes, so nothing moves today. A step that
       rewrites the host catalogue would now be read as the clone holds it.
   - The journey's landing process, `tests/journeys/test_landing.py::_PLANNED`, enters no home.
     - Before: it raises at r21c's link 4.
     - After: it reads each leg root's own files.
   - `scripts/offline_run.py::_stores_at`. The parent process, entered at the gate's home, reads each leg's derived
     values off the leg's root.
     - Expected to move nothing. `derived_files` (`:3426`) reads the cycle files a leg wrote and no install file. If
       `equals-main` moves anyway, link 1's stop-if applies.
     - Each leg's child process enters its own root (`run_child_leg`).
   - `tests/world.py::Shared.reading` re-enters the shared run's home through `workspace()` → `fact_root()`, and
     leaves it entered after its block. After D3, nothing is entered, so this goes with no hunk there.
   - `tests/edges/test_step_homes.py:35`, `replace(Root.from_env(), home=copy)`: after, the walk reads the copy's
     files.
   - `store/stores.py::inner_tree` keeps `root=stores.root`, so an inner run reads its outer's install files, as
     before.
4. **The domain doors** (D1): `CellConnector.priced_as` (`connector.py:180`), `SentSpendBound` (`:146`),
   `AccountHandle` (`run_handles.py:22`).
5. **Links 2–3: r21c's census 6.**
   - `select_optimizer(` and the judge's reach: every process's entry, the listing, every `Resolution.optimizer`
     read, admission, and head-to-head evidence.
   - `model_row(` readers: `_effort_floors`, `preflight.py:225`, `capabilities.py:95`.
   - The clamp's readers: `bench/llm_call.py::_merged_config`, `node_context.py:500`, `evidence/head_to_head.py`.

   Recount them at your base.

## File set, by link (every def changed and every holder; any other file is a cut)
**Link 1:**
- census 2's leaves and callers;
- D3's three files;
- D2's pieces:
  - `run_handles.py`;
  - the `home` held by `BackendClient.__init__` and `OpenAICompatibleClient.__init__`;
  - `get_llm_client(provider, key, root)` and `keyed_client`'s call;
  - `hold_ceiling`'s parameter;
  - the four scope reads: `openai_compat.py::request_bound`, `dspy_module.py`, `harbor.py`, `telemetry.py`;
- D4's `connector.py`, `protocol.py` and three connectors;
- D7's four calls (`open_cycle.py`, `inner/tasks.py`, `spend_book.py`) and the alias deleted in `telemetry.py`;
- `periodic.py::_PRICES` and `periodic_sweep`;
- `scripts/smoke_wheel.py`: the deleted `cache_path` import and assert;
- `pipeline_resolve.py`'s import lines: `from pathlib import Path` (absent at `:1-5`) here, and link 3's
  `stated_range_breaches`;
- the test rewires;
- the owned-file nit at `tests/conftest.py:82`, which names `pricing.refresh_rates(force=True)` in prose: re-word it
  to the new call.

**Link 2** (r21c's link 4, `d9dfc1b92`):
- `model_catalogue.py`: `StatedRange`, `Accepts.ranges`, `_rows`' refusal, `stated_range_breaches(home, model,
  call)`.
- `assets/model_catalogue.yaml`: its header comment.
- `domain/pipeline_params.py`: `_Roster.SAMPLING`, `SAMPLING_KEYS`.
- `optimizer_manifest.py`: `_chosen`'s judge, `_refuse_stated_range_breaches(home, schema, clamped_temperature)`,
  `steered_selection`.
- `domain/campaign.py::DeterminismClamp.temperature`.
- `infrastructure/llm/CLAUDE.md:12`: one clause.
- `maintenance/steps.py::STEPS`: one tail step.

**Link 3** (r21c's link 5, `0fccc6a92`):
- `bench/children.py`: `overlay_failures` and `admission_failures` gain `home`.
- `bench/node_context.py`: their two calls (`:570`, `:619`).
- `pipeline_resolve.py::Resolution.refuse_unrunnable`, off `self.root.home`.

**Read, never edited:**
- `runner/round.py`, `bench/cycle.py`, `bench/llm_call.py`, `run_stop.py`, `domain/phases.py`;
- `infrastructure/llm/reuse_cache.py`, `wallet.py` beyond `keyed_client`;
- `commands/launching.py`, `bench/line.py`, `scoring/turns.py`;
- `store/stores.py`, `store/root.py`, `run_scope.py`;
- `evidence/head_to_head.py`, `inner/spawn.py`.

## Symptoms at `3261b58bc` (each fixed in the link named)
1. `tests/journeys/test_landing.py::test_a_landing_plans_every_file_each_leg_wrote_and_drops_none` raises once a
   selection reads the catalogue for every node (r21c's report). Its process plans each leg root and enters none.
   Link 1.
2. `landing.py::_proof` judges a clone's optimizer shadows against the live home's install files, not the clone's
   (census 3). Link 1.
3. `tests/rules/test_search_point.py` and `tests/rules/test_telemetry.py` fail run alone, on
   `paths.py::entered_home`'s `RuntimeError` (the planner's trial). They pass in the suite only after another fact
   enters a home, so the moved-tests pick of `gate.py --changed` can go red on order alone. Link 1.
4. `tests/world.py::Shared.reading` leaves the shared run's home entered past its block, so a later read in the same
   fact reads that run's install files. Link 1 (D3).
5. `paths.py::enter_home`'s docstring says "one per process", but `landing.py::_proof` and
   `offline_run.py::_stores_at` each hold a second home in one process. Link 1.
6. `telemetry.py::billing_ledger` is a one-line alias of `bound_ledger` (§ Nits). Link 1 (D7).
   - `periodic.py::_PRICES` is a tuple of untyped lambdas that only `reaper.py::recorded`'s swallowed fault reaches.
     Link 1 types it.
   - `smoke_wheel.py`'s `cache_path` assert would go vacuous. Link 1 deletes it.
7. `optimizer_manifest.py::steered_selection` returns `_chosen` untyped (r21c's Symptom 7). Link 2.
8. `domain/campaign.py::DeterminismClamp.temperature`'s `le=2.0` is a cap guessed for every model (r21c's
   Symptom 8). Link 2.
9. A target node's call keys meet no stated range (r21c's Symptom 12). Link 3.

## Link 1 [no key]. The install's files are read by their caller's home; `entered_home` is gone (row 1)

**The decision:** D1–D7.
- The leaves take `home` first.
- Every caller with a root passes its home, and so do the builders of `BackendClient` and `OpenAICompatibleClient`.
  The scope is read only where no argument reaches, and only under a binder that binds the account wherever a book,
  a price or a replay is (D2's invariant).
- The domain doors carry `home` (D4), and so does the fold (D5).
- `paths.py`, `entry_root` and `fact_root` lose the global (D3).
- No fallback: a leaf never defaults its `home`, and no reader reads both a parameter and the scope.

**Owns:** census 2's leaves and every holder in census 2; `RootHandle` and `AccountHandle.root`; the two domain types;
`ParamLayers.home`; `BackendClient`'s `home`; `hold_ceiling`'s `home`; `_PRICES`' typing; D3's deletions; D7.

**Probes (before → after):**
- `git grep -cE "enter(ed)?_home" -- promptpotter tests scripts`: 15 / 6 files → nothing.
- `git grep -c "def billing_ledger" -- promptpotter`: 1 → nothing.
- `git grep -cE "bound_account\(" -- promptpotter/infrastructure/llm/base.py promptpotter/infrastructure/backend.py promptpotter/infrastructure/llm/telemetry.py promptpotter/connectors/harbor.py promptpotter/infrastructure/llm/openai_compat.py promptpotter/connectors/dspy_module.py`:
  nothing → base and backend none; telemetry 1, harbor 1, openai_compat 1, dspy_module 1.
- Every leaf takes `home` first. A wrapped signature defeats a grep, so ask the interpreter:
  `python -c "import inspect; from promptpotter.infrastructure.llm import model_catalogue as m, capabilities as c, pricing as p, registry as r, base as b; fs = [m.host_catalogue, m.catalogue, m.model_row, c.snapshot_path, c.resolve_menu, c.resolve_schema_menu, c.context_window, c.sent_llm_bound, p.cache_path, p.load_rates, p.lookup_rate, p.priced_pair, p.compute_usd, p.rate_ceiling, p.listed_price, r.default_routes, b.hold_ceiling]; print([f.__name__ for f in fs if next(iter(inspect.signature(f).parameters), None) != 'home'])"`.
  It prints all 17 names → `[]`.
- `python -X utf8 -m pytest tests/rules/test_search_point.py -q`, and then `tests/rules/test_telemetry.py`, each
  alone: red at base → green.

**Proof.**
1. **The throwaway:** run the journey's `_PLANNED` body in a fresh process that enters no home, over a home holding an
   optimizer shadow. Copy a leg root that has one from a stored leg (`gate.py --only offline-run` leaves them), or lay
   one at `Root.shadow`'s path.
   - Print that it plans, and that `check_treatment` was reached.
   - In that same process, print `model_row(home, <the world optimizer model>)` read from two homes: one with a host
     `model_catalogue.yaml` row and one without. Each answers its own.

   **1b. The planning throwaway** (D2's check; no fact can make it, since `tests/conftest.py::own_home` binds an
   account in every fact). Run it as a script, never under pytest.
   - Plan one head-to-head with `initialization/mint.py::arm_plans`, in a process where no `RunScope.account` is
     bound.
   - The plan must reach `hold_ceiling`. Use the offline world's served `LLM_ONLY_NODE`
     (`scripts/offline_world.py:312-341`): it lays `provider: groq` beside its `model` under an `llm` `spend_bound`, so
     `_attempt_bound` reaches `hold_ceiling`.
   - Two connectors do not fit:
     - `tests/edges/test_send_bound.py:59` is the real harbor connector. It needs the harbor extra, and `_session`
       claims the docker machine for it (`wiring.py:153-154`).
     - `fake_connector` has `sent_spend_bound=None`. With `holds_own_sends=True`, `node_figures` returns `None`
       before either reader runs.
   - Print that it planned and what `cell_bound` returned. **Pass:** the printed `cell_bound` names the node's model
     and provider. `None`, or an `unpriced` of "no provider", means no reader ran, and the proof proves nothing.
   - Under the first D2 draft, which put `hold_ceiling` and `node_spend_bound` on the scope, this path raises "no
     account is bound". That comes from the critic's reading of the code; neither the critic nor the planner ran it.
     With D2 as written, it plans.
2. `python scripts/gate.py --changed` and the journeys green.
3. `python scripts/build_specs.py` and `python scripts/build_ts_types.py` rewrite nothing: L and the served contract
   are unmoved.

**Stop-if.**
- A scope read raises "no account is bound" at any entry: a CLI verb, a command's plan, a paid call, or a pass
  outside a run. Stop and name the caller and the entry. Never default the home there, and never move it onto the
  scope where an argument reaches.
- A caller in census 2 holds no root, runs outside a bound account, and its frame offers no session, store or
  resolution: stop and name it. Never call `Root.from_env()` inside the package to fill it.
- An import cycle, or a raise of `layering`, `ladder_edges` or `piece_edges`: stop and print the edge.
- `equals-main` moves any leg's derived values: stop and print the first moved entry. If it traces to an install
  read through `_stores_at` (census 3), say so: that is the holdout's question, never the chain's.
- A test needs more than a setup rewire (an assertion moves): stop.

## Link 2 [L, served contract]. A call key meets the range its model states, at the selection; the clamp guesses no cap (row 2)

**The decision:** r21c's link 4, whole, as § Link 4 of
`git show origin/brief/wave-5:briefs/r21c-a-seat-judges-its-arm-once-as-its-author-and-a-call-key-meets-its-models-range.md`
states it:
- D2, D3 and D4 there;
- the one judge def;
- the steer through the typed door;
- the clamp without `le=2.0`;
- the reach, accepted and named;
- one `translate=None` step.

Its code is `d9dfc1b92` on `origin/wip/r21c`. r21c's one in-run decision is kept: the judge is handed the clamp's
temperature, not `DeterminismClamp`, so `piece_edges` takes no raise. Link 1's key changes two things only:
- `stated_range_breaches(home: Path, model: str, call: Mapping[str, Any])` reads `model_row(home, model)`;
- `_refuse_stated_range_breaches(home, schema, clamped_temperature)` is called in `_chosen` with `root.home`.

**The re-application:**
1. `git cherry-pick -n d9dfc1b92`. Expect conflicts:
   - `model_catalogue.py`: its import line and `model_row`'s tail, both keyed by link 1;
   - `optimizer_manifest.py`: `_chosen`'s `_effort_floors` line alone (its import hunk applies clean);
   - the generated files, `BASELINE`, and `steps.py`'s tail.
     - evd's landing makes the tail conflict.
     - Where a hunk applies clean, it still carries r21c's values.
2. Resolve each source conflict to link 1's shape, and add the key as above.
3. Take every generated file and `BASELINE` from `HEAD` (`git checkout HEAD -- <path>`), even one that applied clean
   (`data-root.generated.json` does). Regenerate with `python scripts/build_specs.py` and
   `python scripts/build_ts_types.py`, then rebaseline (house rule 10).
4. **The step.** Rewrite all three of its fields; never keep r21c's:
   - its from-key is the to-key of `STEPS`' tail at your base, which is evd's step. Print it.
   - its to-key is the key `build_specs.py` writes;
   - its text: "r21d link 2: a catalogue row states a sampling key's range, and the run-wide clamp guesses no cap;
     nothing re-filed: every stored catalogue and filed command payload reads as written."

**Owns:** `Accepts.ranges`, `StatedRange`, `_Roster.SAMPLING`, `SAMPLING_KEYS`, `stated_range_breaches`, `_chosen`'s
judge, `steered_selection`, `DeterminismClamp.temperature`'s bound, the step.

**Probes (before → after):**
- `git grep -c "ranges" -- promptpotter/infrastructure/llm/model_catalogue.py`: nothing → a count.
- `git grep -c "ranges:" -- promptpotter/assets/model_catalogue.yaml`: nothing → nothing.
- `git grep -c "SAMPLING" -- promptpotter/domain/pipeline_params.py`: nothing → a count.
- `git grep -c "return _chosen(" -- promptpotter/application/optimizer_manifest.py`: 2 → 1.
- `git grep -c "determinism" -- promptpotter/application/optimizer_manifest.py`: nothing → a count.
- `git grep -c "le=2.0" -- promptpotter/domain/campaign.py`: 1 → nothing.
- `git grep -c "def stated_range_breaches(home: Path" -- promptpotter/infrastructure/llm/model_catalogue.py`:
  nothing → 1.

**Proof:** r21c's § Link 4 Proof 1–6, whole, on one throwaway home.
- **The home:** its host catalogue restates the world optimizer model's shipped `accepts` beside
  `ranges: {temperature: {low: 0, high: 2}}`, since a host section replaces the shipped one whole
  (`model_catalogue.py::_laid`).
- **What you print**, as r21c's report (Appendix B) printed each:
  1. the steer `1e300` raises `OptimizerOutputError optimizer_overlay`, which `run_end` maps to
     `optimizer_output_refused`;
  2. `1.5` passes, and with no row `1e300` passes;
  3. an operator overlay at `5.0` raises `OperatorInputError`;
  4. a clamp at `5.0` raises `OperatorInputError` under both `select_optimizer` and `steered_selection`;
  5. a clamp of `0.5` over a node at `5.0` is admitted;
  6. a `max_tokens` range, or `low>high`, refuses at the parse, naming the file;
  7. a row with `high: 0.2` refuses `land_at_entry`;
  8. `land-data --dry-run` on a home at the old key lands, counting nothing.
- **One proof r21c could not reach, the filed row's re-test:** `python -X utf8 -m pytest tests/journeys -q` is green,
  and `test_landing.py::test_a_landing_plans_every_file_each_leg_wrote_and_drops_none` is among the passed.

**The keys:**
- The landing key moves by four parts and no other: `kinds/model catalogue`, `commands/mint-campaign`,
  `commands/head-to-head` and `commands/resolve-origin`. Print yours, old → new, part by part, against the parts you
  printed at base. Any other part moving is a stop; name it.
- **The reference values, with no evd:** r21c's run, from base L `32e6e59479390a39` and contract `8a857057c18b0b79`.
  - L moved to `7773c4e420f3b89e`, and the contract to `0e20a983d62de6af`.
  - The parts moved:
    - `model catalogue`: `402b99b2814f24e2` → `5ace2d6b0e1a9776`;
    - `mint-campaign`: `1dc3718b11966bd1` → `529477bfd99aaed3`;
    - `head-to-head`: `25cca65dd22bae99` → `ffcda4d4febc35ba`;
    - `resolve-origin`: `a7f474fc718a440b` → `9139d47cca8793a8`.
  - Your base holds evd, which moves the same three command parts and six more. So:
    - the three command parts' values differ from these, but only those four parts move;
    - `model catalogue`'s from-value `402b99b2814f24e2` should stand, since evd moves no catalogue. If it does not
      stand, print why.
- The served contract loses `DeterminismClamp.temperature`'s `maximum` (`openapi.generated.json`) and no other line.
  `SERVED_CONTRACT` moves in `served_contract.py` and `types.generated.ts`.

**`capo/interrupted` (r21c's second red, unexplained).** At `0fccc6a92`, `equals-main` moved
`capo/interrupted(/new)`'s derived files alone: cache hits 3→4, `bought` 17→16. Decisions, requests and raw did not
move, and the leg did not move at `8298a13b2`. Discriminate before any verdict:
1. Run `python scripts/gate.py --against <BASE>` at link 1's commit. Print `capo/interrupted`'s line.
2. Run it at link 2's commit. If the leg moves there, run it again at that same commit.

Verdicts:
- **It moves at link 1:** stop link 1. Print the first moved entry and its cause (census 3).
- **It moves at link 2, identically on both runs:** stop link 2. Print the first moved entry, and `bought` and the
  cache hits from both runs. A leg that states no range moved what it bought, so a decision moved.
- **It moves at link 2 on one run only, or the two runs differ:** the interrupted leg flakes. Report both runs'
  output under "Rows to file" for the lead to place, and continue.
- **It does not move:** say so.

**Stop-if.**
- A proof would need a shipped catalogue row to state a range: never add one. Stop and name the proof.
- `_select`'s cache key must change for the judge: stop.
- A refused steer ends as anything but `optimizer_output_refused` (`crashed`, a banked row, a heal): stop and print
  it.
- Any of these: stop and print it.
  - A landing-key part outside those four moves.
  - The served contract moves past the clamp's `maximum`.
  - `ModelCapability` (served) would need the range.
- A leg's decision, request or behaviour key moves: stop, by the verdicts above. No leg states a range, and every
  leg's clamp is `seed` alone (`scripts/offline_run.py:648,1963`).

## Link 3 [no key]. A target node's call keys meet the same judge at their two doors (Symptom 9)

**The decision:** r21c's link 5, whole (§ Link 5 of r21c's brief), code `0fccc6a92`. Link 1's key changes three
things only:
- `overlay_failures(pipeline_overlay, pipeline_schema, *, running, home)`, and `admission_failures(…, home)`, which
  hands it on (its one caller);
- `node_context.py`'s `child` and `edit` hand `self._cycle.session.store.root.home`;
- `Resolution.refuse_unrunnable` reads `self.root.home`.

Re-apply with `git cherry-pick -n 0fccc6a92`, add the key, take `BASELINE` from `HEAD`, and rebaseline (house
rule 10).

**Owns:** the two judge calls, and `home`'s path to `overlay_failures`.

**Probes (before → after):**
- `git grep -c "stated_range_breaches" -- promptpotter/application/bench/children.py promptpotter/application/pipeline_resolve.py`:
  nothing → 2 each (the import and the call, as r21c's report counted).

**Proof:** r21c's § Link 5 Proof, on link 2's throwaway home:
1. an L1 child writing `temperature: 5` on a target node yields `not_accepted_by_model` with `allowed ["0..2"]`, and
   an arm-gate edit is judged the same;
2. a dataset overlay at `5` makes `unrunnable_refusal` return `OperatorInputError` `pipeline_config_invalid`;
3. with no host row, nothing is refused;
4. `gate.py --changed` and the journeys are green.

**Stop-if.**
- A key moves, or a leg's decision or request moves: stop.
- A door the target params reach before a cell is sent bypasses both judges: stop and name it.

## Keys (the ledger's letters; the served contract named apart)
- **L (the landing key):** moves at link 2 alone, by one step at `STEPS`' tail (`translate=None`).
  - The parts that move: `kinds/model catalogue` (`Accepts.ranges`), and `commands/mint-campaign`,
    `commands/head-to-head` and `commands/resolve-origin` (the clamp's bound). Print old → new, and each part that
    moved.
  - Links 1 and 3 move no key. The home is no filed field, and `RootHandle`, `AccountHandle`, `ParamLayers`,
    `CellConnector` and `SentSpendBound` are never filed.
  - A move at another link is a stop.
- **The served contract** (`served_contract.py::SERVED_CONTRACT`): moves at link 2 alone, by the clamp's `maximum`.
  Its value depends on the base, so print it old → new; § Link 2 gives the no-evd reference.
- **P (potter's behaviour key) and B (every built-in's): none.** No member package's code changes, and no leg states
  a range. Print `--digests` at base and tip; they are line-equal.
- **T (treatment digests, cell addresses, bank cuts): none.** Under `--against <BASE>`, every leg is UNMOVED, except
  `capo/interrupted`, which link 2's verdicts settle.
- **What moves beside, named for the operator:**
  1. A process reads the model catalogue, the rate list, the capabilities snapshot and the route answers of the data
     root it is handed, never those of the one it started in. A landing proves its steps against its clone's copies,
     and a tool planning several roots reads each one's own. On a box running one root, nothing differs.
  2. A model whose host catalogue row states a range has every setting outside that range refused before any call:
     - the operator's settings at launch;
     - the optimizer's, mid-run, as a stop (a fork before the round goes on);
     - a child's at the arms gate.

     A row that a shipped default breaches refuses every process at entry. A range stated after a campaign launched
     refuses that campaign's reads until the row or the config moves.
  3. The run-wide temperature clamp no longer refuses values above 2 for every model: a loosening, until a range is
     stated.

  **With no stated range, items 2 and 3 change nothing: no shipped row states one.** They are r21c's items 3 and 4,
  unchanged.

## Lander's checks
1. `git diff --stat <BASE> arc/r21d` names only § File set.
   - `git diff --stat <BASE> arc/r21d -- tests scripts` shows only these: the rewires § File set names,
     `scripts/smoke_wheel.py` (deletions only), and `scripts/complexity_ledger.py`.
   - Nothing changes under `tests/journeys`, `scripts/offline_run.py`, `scripts/offline_world.py`,
     `scripts/gatehouse` or `scripts/gate.py`.
2. **`briefs/r21d-holdout.patch` is applied in the same landing commit** (`scripts/offline_world.py`, +3 / −2). The
   full gate runs on the two together, never on `arc/r21d` alone.
3. The step sits at the tail of `STEPS`, and its from-key is evd's to-key. If anything else landed a step after
   `<BASE>`, re-chain it: from-key = that step's to-key, and the to-key and generated files regenerated, never
   merged. `land-data --dry-run` on the desk lands, counting nothing.
4. If `pipeline_resolve.py` moved after `<BASE>`, rebase over it at the defs § ALREADY LANDED names.
5. The ledger:
   - § R21's two rows are deleted, and R21 reads DONE, in the sequence table and the section head;
   - § Nits: the `def billing_ledger` line is struck.
6. `CHANGELOG.md` takes the report's lines.
7. `infrastructure/llm/CLAUDE.md` § LLM client reads true at the tip (link 2's catalogue clause).

## Report (`report.md` on `out/r21d-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; the census (five classes, counts, new hits);
- link 1: its probes; the throwaway's two homes in one process; the head-to-head planned with no account bound
  (Proof 1b); the two rules run alone; any scope read's raise;
- link 2: its probes; the steer and the overlay, refused and admitted; the clamp, refused, admitted and unsent; the
  entry and read refusals; the stop's reason; the journeys; `capo/interrupted`'s verdict;
- link 3: its probes; the child failure and the operator refusal;
- the tip: `--against` (legs UNMOVED, count); `--digests` at base and tip; the landing key old → new with its parts;
  the served contract's lines; the tip's diff.

**Then:**
- each commit, with +added / −deleted under `promptpotter/` and in test code;
- `test_lines` and `test_facts` before → after (unchanged but the rewires);
- `package_lines`, and each `BASELINE` raise with its reason;
- what was decided in-run.

**Appendices:**
- **CHANGELOG lines** (a user's view):
  - Link 1: "A check of a data root (the upgrade's dry run, or a tool handed a data root) now reads that root's own
    model catalogue and price lists, never those of the one its process started in."
  - Links 2–3, r21c's two lines, verbatim:
    - "A model's entry in your model catalogue can now state the range a sampling setting takes (`temperature`,
      `top_p`). Where it does, a value outside it is refused before any call, naming the model and the range: your
      own settings when you launch, an optimizer's mid-run change by stopping the run (fork before that round to go
      on), a candidate's at the arms gate. If a range you state is broken by a shipped optimizer's defaults, the
      server refuses to start and says which; a campaign launched before you stated it refuses its reads until the
      entry or the campaign's settings change. No shipped model states a range, so nothing changes until you add
      one."
    - "The run-wide temperature setting no longer refuses values above 2 for every model; a range your catalogue
      states bounds it."
- **Rows closed** (bold titles): **The model catalogue is read off the process's home, never the selection's**;
  **L2's `temperature` steer is bounded by nothing its model declares**. Nit struck: `def billing_ledger`.
- **Rows to file:** each cut, verbatim, and `capo/interrupted` if it flaked.
- **Symptoms demand:** every smell you read in the files you own (its def, what is wrong, and which link fixes it),
  and every one elsewhere (`file:line`, its root `Rnn`, an owner chain id).
