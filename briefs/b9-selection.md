# b9-selection: a door selects once, and the selection is carried; the install's readers take the root (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `94820ce74e6b`. It holds batch 8: `Root` and `Stores.root` (b8-home link 1), b8-holds,
b8-doors-2 and b8-resolved-2.

**Why.** This is `briefs/b8-home.md`'s link 2, the fork its run stopped at (`origin/out/b8-home-report:report.md`
§ Link 2), decided here. Critique 6 names it the one root of what stands: `select_optimizer(config.optimization)`
has no carrier, so 26 package call lines re-select from a config, and under each one the install's shadow is read
off the environment. The §07 row "A selection has no carrier, so readers re-select…" is this chain's.

**Decided.**
- `select_optimizer` reads four fields of its choice: `optimizer`, `nodes`, `arm_gate` and `call_target`. It never
  reads the budget, so a config that differs from another only in `optimization.budget` selects the same thing.
- `select_optimizer(choice, root)` takes the root as a second argument. Its shadow reads are
  `optimizer_manifest.py::_located` and `::_stamps`, reached through `_select`. Each door passes its `Stores.root`.
  The check-in's shadows, `checkin_manifest()` and `checkin_template()`, take the root the same way at their callers.
- **The partition, read at BASE** (re-check each with `git grep -n "select_optimizer(" -- promptpotter`):
  - **Readers. Each takes the selection its caller holds and stops selecting:**
    - `bench/cycle.py::Cycle.start` (`:137`) takes `session.bound_resolution.optimizer`.
    - `Cycle.optimizer` (`:193`) is seeded from the same selection.
    - `config_map.py::check_couplings` takes a `ManifestSelection`; `declared_couplings` already does.
    - `evidence/ab_replay.py::ab_replay_cycle` takes the session's.
    - `head_to_head_price.py::_arm_price` takes the selection `price_head_to_head` made at `:177`, kept by config.
    - `initialization/wiring.py::declare_run_wiring` takes `session.bound_resolution.optimizer`. `onto_fork`'s
      config differs by budget only.
    - `steered_selection`'s base (`:1094`) is taken from its caller's `cycle.optimizer`.
    - `origin.py::checkin_plan` uses `cycle.optimizer.plan`.
  - **Mixed. The reader path takes a parameter; the door path keeps its select:**
    - `bench/held_out.py::verify_candidate`: `verify_on_saturation` holds the session; `commands/measuring.py:59`
      is the door.
    - `preflight.py::check_cap_funds_round`: `_arm_price` and `run_preflight_checks` hold one.
    - `runner/entry.py::close_cycle`: `:348` holds the `cycle`; `:222` and `:385` pass `cycle=None`.
  - **Doors. They stay, and they read the root:**
    - `commands/launching.py::parse_cycle_start`, where the fork's span is laid on the config.
    - `commands/measuring.py::_grade`, which may take its opened session's resolution.
    - `datasets/authored.py::selected_config`.
    - `evidence/head_to_head.py::_read`, which reads each campaign's own config.
    - `free_tier.py::outside_free_tier` and `preflight.py::unpriced_routes`. Both are called from
      `route_refusal`, which selects once and hands both.
    - `head_to_head_price.py::price_head_to_head` (`:177`).
    - `inner/tasks.py` `:166` and `:181`, which run on the inner seat's config.
    - `jobs/holds.py::sends_on`.
    - `maintenance/landing.py::check_treatment` and `pipeline_responses.py::optimizer_roster`, which run on
      `bench_choice(name)`.
    - `steered_selection`'s steered select (`:1098`).
    - `pipeline_resolve.py::Resolution.optimizer`, the cache the readers take.
    - `preflight.py::run_preflight_checks`. Check whether a resolution is bound before it; if one is, it becomes a
      reader.
- The report's first section restates this partition as you found it, one line a call, and names any line that
  moved kind.

**Links.** Each link is one commit.
1. **The selection is carried.**
   - The readers and the reader paths take the selection; `route_refusal` selects once.
   - Done when every remaining call line is a door from the partition.
2. **The install readers take the root.**
   - `select_optimizer` and the check-in pair take `root`. Every door passes its `Stores.root`.
   - These readers take the root their door hands them:
     - `free_tier.py:29`;
     - the nine `home_from_env()` lines in `identity/grants.py:70`, `llm/capabilities.py:81`,
       `llm/model_catalogue.py:64`, `llm/pricing.py:134,375,398`, `outbound.py:82,87` and
       `store/visit_records.py:71`;
     - `scripts/offline_run.py:459,471`, `scripts/smoke_wheel.py:80,82,86` and `tests/world.py:440,452`.
   - `config/paths.py:124`'s shadow is `Root.shadow`.
   - Fix `home_from_env`'s docstring to name its remaining callers.

**Done when:**
- `git grep -nE "\b(user_data_root|default_projects_root|block_packs_root|free_tier_path|optimizer_manifest_path|checkin_manifest_path|env_file_path)\(" -- promptpotter scripts tests ':!promptpotter/config/paths.py'`
  reads 2, both in `settings.py`.
- `git grep -n "home_from_env(" -- promptpotter ':!promptpotter/infrastructure/store'` reads 2: its def and
  `env_file_path`.
- The §07 row closes.
- `promptpotter/` nets negative over the chain, the full gate is green, every leg reads UNMOVED, and the digests are
  equal at base and tip.

**Owns:**
- `application/optimizer_manifest.py`, `free_tier.py`, `pipeline_resolve.py`, `initialization/wiring.py`,
  `config_map.py`, `preflight.py`, `head_to_head_price.py`, `evidence/head_to_head.py` and `bench/cycle.py`.
- The select line and its def in `jobs/holds.py`, `maintenance/landing.py:142,152,509`, `inner/tasks.py`, `origin.py`,
  `bench/held_out.py`, `bench/task_context.py`, `commands/launching.py`, `commands/measuring.py`,
  `evidence/ab_replay.py`, `pipeline_responses.py`, `datasets/authored.py` and `runner/entry.py:132`.
- The six install readers above.
- `config/paths.py:124`.
- `scripts/offline_run.py:459–471`, `scripts/smoke_wheel.py` and `tests/world.py:440,452`.
- The `select_optimizer(` lines in scripts and tests.

**Not yours:** `infrastructure/store/{io,read_model,root,stores}.py`, `producer_lock.py`,
`maintenance/landing_key.py`, `offline_run.py::traced`, and every other line of `config/paths.py`, `offline_run.py`
and `landing.py`. These are b9-placer's, which runs beside you.

**Data.** No SURVIVOR shape changes, and nothing is wiped.
