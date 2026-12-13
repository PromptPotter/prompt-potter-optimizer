# r20b-read-once-at-the-edge: the install's dataset tiers are read once, at the process door, and every reader of a definition or of the bench defaults reads them off the `Root` it holds

**Model: Sonnet.** **BASE: `7125a58db`** (release/next tip; every `file:line` below was read at `20b1bdf9a`; `7125a58db` adds r15a and touches none of this chain's files but the ledger, whose R20 section is at `:579` and § Nits line at `:783-784` there: recount the rest at your base).
Not landed: `git log --oneline --grep "r20b" origin/release/next` prints nothing. **FRESH BUILD:** `git fetch origin &&
git checkout -B arc/r20b-read-once-at-the-edge <BASE>`; if `origin/wip/r20b-read-once-at-the-edge` exists, continue from it.
`briefs/common.md` binds you; where it differs, this brief wins.

**r15a has landed** (your base holds it). `tests/factories.py` and `scripts/offline_run.py` take only the hunks of § The judge-side and factory hunks. `scripts/offline_run.py` is the judge (`tests/CLAUDE.md` § The holdout): only how it reaches the code moves, and your commit body names each such hunk, with every hunk in `tests/journeys/`, `scripts/gatehouse/` (the lander checks `git diff --stat <base> <arc> -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py`). Chain h15b runs beside you and adds leg rows and a `capping` knob to `offline_run.py`: keep your hunks at the call sites named there and touch nothing else in it. r31d runs after you and edits `cli/main.py`, `worker.py`, `embedded_run.py`: keep your edits there to the root-opening lines plus the `land_at_entry(root, ...)` signature.

## ROOT IT CLOSES
**R20 · The environment, the home and the install's public host are read once, at the edge** (`code-debt-cleanup.md` § R20).
**Rows it dissolves:** **A relocated dataset tier still reads the wheel's `defaults.yaml`**, whole, plus the probe's counted
lines the section files with no row of their own: "a `Root` built past its door (`Root.at`, the default pacing book)", the
worker's second `Root.from_env()`, and § Nits' `cli/main.py` `entry_root()` line (`code-debt-cleanup.md:789-790`).
**File set (every file you may edit):** `promptpotter/infrastructure/store/{root,stores,dataset_access}.py`;
`promptpotter/application/{worker,embedded_run,cycle_reads,exhibit,config_map,pipeline_responses,optimizer_manifest,pipeline_resolve,session,health}.py`;
`promptpotter/application/datasets/{authored,startability}.py`; `promptpotter/application/evidence/head_to_head.py`;
`promptpotter/application/commands/launching.py`; `promptpotter/application/initialization/mint.py`;
`promptpotter/application/maintenance/{landing,migration,steps}.py`; `promptpotter/application/jobs/launcher/admission.py`;
`promptpotter/main.py`; `promptpotter/presentation/{admin_bot,teleprompter}.py`; `promptpotter/presentation/cli/main.py`;
`promptpotter/presentation/cli/commands/writes.py`; `promptpotter/application/{head_to_head_price,pipeline_resolve,commands/launching}.py` (their `ConfigLayers.of`/`effective_config` calls), `scripts/{smoke_wheel,build_ts_types,offline_world}.py`, `scripts/gatehouse/definitions_open.py`;
tests that pin a def you change (§ Owns, counted); `docs/concepts/dispatch-hub.md`, `docs/developer/stable-api.md`, `docs/specs/code-debt-cleanup.md`.
**Never edit:** `application/runner/loop.py`, `bench/{held_out,line,node_context}.py`, `scoring/turns.py`, `domain/pass_kinds.py`,
`jobs/registry.py`, the optimizer members (r15a's); beyond § The judge-side and factory hunks, `tests/factories.py`, `scripts/offline_run.py`,
`tests/journeys/served_leg.py` and any assertion of a journey.
**Probe (run it first; at `20b1bdf9a` it printed `11 lines / 6 files`; the row's re-test printed 5 lines, `authored.py:89,304`,
`dataset_access.py:92,178,236`).** After the chain the probe's last token, `landing\.entry_root\(\)`, would count each door's one call (`cli/main.py`, `embedded_run.py`), which IS the edge, so the ledger edit drops that token from the section's probe: the probe you run at the tip is the one below without `|landing\.entry_root\(\)`, and it must print 0. Base probe:
`git grep -cE 'install_datasets_root\(\)|research_datasets_root\(\)|[^.A-Za-z_]Root\([a-z]|Root\.from_env\(\)|os\.environ\.get\(|allowed_hosts=\[urlsplit|landing\.entry_root\(\)' -- promptpotter ':!promptpotter/config' ':!promptpotter/infrastructure/store/root.py' ':!promptpotter/application/maintenance/landing.py'`.
Its `os.environ.get(`, `allowed_hosts=[urlsplit` and `Root(<lowercase>` tokens already read 0 (the public-host half closed at `e8feb5f63`).

## Symptoms (at `20b1bdf9a`)
1. The wheel's tier is read by name in six places, never off the `Stores`/`Root` the caller holds:
   `authored.py:89` `campaign_defaults(), path=install_datasets_root() / DEFAULTS_FILE`; `authored.py:304`
   `defaults = install_datasets_root() / DEFAULTS_FILE`; `startability.py:172` `root = install_datasets_root()`;
   `dataset_access.py:92` `return [install_datasets_root(), *(d for d in between ...), leaf]`; `:178`
   `_read_layer(install_datasets_root() / DEFAULTS_FILE)`; `:236` `for root in filter(None, (install_datasets_root(), research_datasets_root()))`.
   So `Stores.install_datasets_root` relocates the family and not `defaults.yaml` (`tests/world.py:180` asserts the tier differs).
2. The tiers' default lives in the constructor of every `Stores`: `stores.py:142` `install_datasets_root=install_datasets_root or paths.install_datasets_root()`;
   `:143-145` `paths.research_datasets_root() if research_datasets_root == "checkout" else research_datasets_root` (an `or`, and a sentinel string).
   `inner_tree` (`:188-189`) and `exhibit.py:35-36` carry both across a `build_stores` just to keep them.
3. The worker opens its root twice: `worker.py:41` `root = Root.from_env()` in `work()`, after `__main__` (`:66-69`) already
   called `land_at_entry(every_treatment=False)` and dropped the `Root` it returned.
4. The CLI opens its root twice on the no-verb path: `cli/main.py:852` `landing.entry_root()` for the welcome check, then `:876`
   `landing.land_at_entry(...)` (which calls `entry_root()` at `landing.py:806`) after the re-parse to `resume`.
5. A `Root` is built past its door: `root.py:44` `pacings: SendPacings = field(default_factory=lambda: SendPacings({}) ...)` and
   `Root.at` (`root.py:55`), whose only package caller is `landing.py:728` `cloned = Root.at(clone)`.
6. Not in the probe, the same defect: `check_shipped_framings()` (`dataset_access.py:233`) is called with no root at IMPORT
   (`landing.py:146`, inside `complete_registries`, run at `landing.py:821`); `steps.py:1127` `tenant_dataset(path.parent.name, path.parent)`
   builds a definition with no install tier; `campaign_defaults()` has 9 holders and `defaults_config()` 4 that hold a `Root` or
   `Stores` and read the wheel instead (§ Owns).

## Decisions (read before any link)
- **The tiers live on `Root`, nowhere else.** `Root` is "the home an install lives in ... read from the environment once, at a
  process door (`from_env`), and handed down" (`root.py:42`). Its `from_env` is the one edge that asks `paths.install_datasets_root()`
  and `paths.research_datasets_root()`; every `Stores` has a `Root` (`Stores.root`), so every reader of a tier holds one. The
  `Stores` fields and `build_stores`' parameters are DELETED (no `x or paths.y()`, no `"checkout"` sentinel, no second holder).
  `stores.py:142/144` therefore do not move: they are deleted, and the default moves to `Root.from_env()`, the single edge every
  process door (`entry_root`) opens once.
- **Root's fields:** `Root(home, pacings, install_datasets_root: Path, research_datasets_root: Path | None)`, all required, no defaults.
  `Root.from_env()` is its only constructor in `promptpotter/`; `Root.at` is deleted. A clone's root (`landing.py::_proof`) is
  `dataclasses.replace(root, home=clone)`: the SOURCE's tiers (what a landing's proof needs: a step reads the install's definitions; nothing reads a clone's tier expecting its own, and a clone holds no dataset tier), the source's pacing book (the proof sends nothing), and `__post_init__` opens the clone's home as `Root.at` did. `_proven_on_clone` passes `root` (not `root.home`) to `_proof`; `Root.at`'s `long_form`/`resolve()` is not needed: `clone` is `root.home / LANDING_PROOF_DIR`, already long form.
- **A resolved dataset names the tier it reads defaults from**: `ResolvedDataset` gains `install_root: Path` (required), set where it
  is resolved, so no reader re-decides it ("resolved ONCE to the tier that holds it", `dataset_access.py:55`).
- **A test relocates the tier by building its `Root` relocated** (`workspace()`, `offline_run.py:1045`; `fact_root()` stays the wheel's), and the relocated tier is laid as a wheel's is: its
  `defaults.yaml` beside its family. Nothing in `promptpotter/` reads `paths.install_datasets_root()` but `Root.from_env()`.
- **Keys: none moved.** `defaults.yaml` read off the wheel's tier is the same bytes; `bench_defaults_pin`, every digest, `landing_key.json`
  and `SERVED_CONTRACT` are unmoved. Prove: `python scripts/build_specs.py` then `git diff <BASE> -- promptpotter/infrastructure/landing_key.json`
  is empty. No step in `STEPS`. Any diff there stops you.

## Owns (def, every holder at `20b1bdf9a`; recount with `git grep -nw`)
- `Root` (`root.py:40`) fields, `Root.at` (holders: `landing.py:728`, `tests/edges/test_step_homes.py:33`, `tests/journeys/test_landing.py:20`),
  `Root(...)` positional (`scripts/offline_run.py:2119`, a judge-side hunk): the only `Root(` constructor outside `root.py` in `promptpotter/`, `tests/`, `scripts/` besides `Root.from_env()` itself and `Root.at`'s three holders; `Root.from_env` (promptpotter: `landing.py:796`, `worker.py:41`; tests: `tests/factories.py:241` (`fact_root`), `tests/journeys/conftest.py:109`, unchanged: they get the wheel's tiers, as before).
- `Stores.install_datasets_root` / `.research_datasets_root` and `build_stores`' two parameters: `stores.py:42,44,121,122,142-145,188,189`;
  `cycle_reads.py:321`; `exhibit.py:35,36`; `admission.py:85`; `dataset_access.py:236,273,276,358,416,417,419`; `scripts/smoke_wheel.py:68,109,110,111`;
  tests `tests/world.py:180,181,347`, `tests/edges/factories.py:280`, `tests/edges/test_search_point.py:75,77,112,125` (`:121-126`'s `build_stores` drops the `install_datasets_root=` argument: its `root=built_stores.root` already carries the tier); factory/judge hunks: `tests/factories.py:252,356`, `scripts/offline_run.py:1045`. Reads of the two functions `paths.install_datasets_root()`/`research_datasets_root()` that stay (a test or script is an edge): `tests/edges/factories.py:286,292`, `tests/factories.py:357`, `tests/world.py:180` (the "differs from the wheel" side), `scripts/offline_run.py:468,1037`, `scripts/smoke_wheel.py:68`. `scripts/gatehouse/definitions_open.py:31` reads both from `stores.root` (it holds `stores`).
- `ResolvedDataset`, `tenant_dataset`, `install_dataset`: `dataset_access.py:55-74,275,276,279,414,419`; `authored.py:326,375`;
  `startability.py:173`; `landing.py:478`; `steps.py:1127`; `scripts/gatehouse/definitions_open.py:34`; `scripts/offline_run.py:468` (no hunk: `install_dataset(root, name)` keeps its signature).
- `definition_chain` (`dataset_access.py:85`; holders `:103,229,263`, via `definition_files` `:141,379`), `parse_definition` (`authored.py:289`; `:280,378`).
- `campaign_defaults` (9): `config_map.py:83`, `authored.py:89,178`, `optimizer_manifest.py:1069`, `pipeline_responses.py:338`, `dataset_access.py:176`, `tests/rules/identity_values.py:28`.
  `defaults_config` (4): `authored.py:98,117`, `head_to_head.py:195`, `tests/rules/test_paired_reading.py:387`.
  `bench_defaults_pin()` (`config_map.py:80`; `mint.py:188`). `declare_run` (`authored.py:96`; `mint.py:184`, `tests/rules/test_layer_fold.py:21,31`).
  `_effective_fold`/`effective_config`/`default_laid` (`authored.py:116,133,138`; `launching.py:514`, `mint.py:203`, `session.py:176`, `pipeline_resolve.py:387,658` (`_declared(stores, campaign)`: `stores.root`), tests `edges/test_command_log.py:137`, `edges/test_mint.py:91,99`, `edges/test_open_cycle.py:30`, `edges/test_wiring.py:76` (each passes the `Root` its stores hold, else `fact_root()`), `rules/test_layer_fold.py:20,31`).
  `ConfigLayers.of`/`.over_defaults`/`.stating` (`authored.py:163-178`; `of`: `launching.py:476,548,558`, `head_to_head_price.py:146`, `tests/edges/identity_world.py:109`, `tests/world.py:275`, `scripts/gatehouse/definitions_open.py:22`; `over_defaults`: `pipeline_resolve.py:277,285`, `tests/rules/test_layer_fold.py:22,30`, `tests/factories.py:363`; `stating`: `of`'s own call, `teleprompter.py:41`, `tests/world.py:327`).
  `bench_choice` (`optimizer_manifest.py:1066`; `landing.py:152`, `pipeline_responses.py:341`, `scripts/{offline_world.py:721,smoke_wheel.py:99}`, `tests/edges/test_inner_tasks.py:57,58`, `test_landing_steps.py:330,431`, `tests/rules/{test_election.py:30,test_spawn.py:19}`; factory/judge hunks `tests/factories.py:77,373,381`, `scripts/offline_run.py:478,2327,2429,2601`).
  `pair_guard` (`head_to_head.py:191`; `:452,532`, `tests/rules/test_paired_reading.py:418`) and its private `_guard` (`:448`; `:370,392,457,563`), whose holders `_agree` (`:455`; `:368`) and `_contrasts` (`:557`; `:404`) take the root on the way down.
  `optimizer_roster(root)` (`pipeline_responses.py:337`) already holds a `Root`.
- `check_shipped_framings` (`dataset_access.py:233`; `landing.py:83,146`; doc `docs/concepts/dispatch-hub.md:152`).
- `_offer`, `offer_extras`, `offer_connectors`, `offer_faults` (`startability.py:169-197`; `health.py:196`, `main.py:87`, `cli/commands/writes.py:189`).
- `land_at_entry` (`landing.py:801`; `embedded_run.py:60`, `main.py:73`, `admin_bot.py:237`, `worker.py:69`, `cli/main.py:876`, `tests/edges/test_api_perimeter.py:80`), `entry_root` (`landing.py:792`; callers `cli/main.py:852,876`, `teleprompter.py:41`, scripts untouched).
- `work` (`worker.py:37`; `__main__` `:70`, `tests/edges/test_job_worker.py:77,79,82`, `tests/edges/test_queued_grants.py:106`: each passes the `Root` its stores hold).
- `StepTree` (`migration.py:30`; `landing.py:633`; 29 test sites `StepTree(`: 27 in `tests/edges/test_landing_steps.py`, 2 in `tests/edges/test_fork_mint_step.py:107,160`). Each is a setup rewire (the added argument), none edits an assertion of a journey or of a fact: if one would, stop and report.
- Docs naming a def you move: `grep -rn` `install_datasets_root\|research_datasets_root\|Root.at\|campaign_defaults\|check_shipped_framings` over `docs/`, `*/CLAUDE.md`: re-point each in the commit of its code.

## Link 1 · The tiers ride the `Root`; the `Stores` fields and the constructor's defaults go
**Wrong:** Symptoms 2 and 5. **Decision:** `root.py`: add `install_datasets_root: Path` and `research_datasets_root: Path | None` to `Root`,
drop `pacings`' `default_factory`, delete `Root.at`; `from_env` returns `cls(paths.home_from_env(), SendPacings(settings.RATE_LIMITS),
paths.install_datasets_root(), paths.research_datasets_root())` (the two calls the probe excludes `root.py` for). `stores.py`: delete the two `Stores` fields and
`build_stores`' two parameters and their body lines (`:42,44,121,122,142-145`), and `inner_tree`'s two keyword arguments (`:188-189`); the
docstring's "a fresh build asks the checkout's research root" goes with them. `exhibit.py:35-36` drops its two keyword arguments.
Re-point every holder of a field to `<stores>.root.install_datasets_root` / `.research_datasets_root`: `cycle_reads.py:321`, `admission.py:85`,
`dataset_access.py:273,276,358,416,417,419`, `smoke_wheel.py:68,109-111`, and the tests above. `landing.py::_proof` takes the
`Root` (`_proof(root, clone, walk, reset=...)` at `:711`, its call in `_proven_on_clone` `:719` passes `root`) and builds `cloned = dataclasses.replace(root, home=clone)`. Tests `test_step_homes.py:33`,
`test_landing.py:20` (a journey: the hunk is how it reaches the code, named in the commit body) build `dataclasses.replace(Root.from_env(), home=...)` (the wheel's tiers, as `Root.at`'s callers read them).
**`world.py:180` after:** `assert self.stores.root.install_datasets_root != install_datasets_root(), "the wheel's tier"`: it still asserts the world's tier is not the wheel's, now on the `Root` its `Stores` hold, which `workspace()` relocates (§ factory hunks). `:181` and `:347` read `self.stores.root.install_datasets_root`.
**Holders / Probes:** `git grep -n "Root\.at\|default_factory=lambda: SendPacings" -- promptpotter tests scripts` 4 (`landing.py:728`, `root.py:44`, `test_step_homes.py:33`, `test_landing.py:20`; `root.py:55`'s `def at(` is not matched) → 0;
`git grep -nE "paths\.(install|research)_datasets_root\(\)" -- promptpotter` 2 (`stores.py:142,144`) → 2 (`root.py::from_env`);
`git grep -nE "(install|research)_datasets_root=" -- promptpotter` 6 (`stores.py:142,143,188,189`, `exhibit.py:35,36`) → 0 (`from_env` passes them positionally);
`git grep -nE "(stores|store)\.(install|research)_datasets_root" -- promptpotter tests scripts` 24 → 0 (every reader goes through `.root.`).
**Parity:** every entry point's `Stores` is built over the `Root` its door opened (§ Link 2), so each already carries the tiers; none passes a tier.
**Keys:** none. **Ledger:** struck with the row ("the default pacing book").

## Link 2 · A process door opens its `Root` once with `entry_root()` and hands it to `land_at_entry`
**Wrong:** Symptoms 3, 4, and 6's import-time framing check. **Decision:**
- `landing.py::land_at_entry(root: Root, *, every_treatment: bool) -> None` takes the `Root` its caller entered; its body drops `root = entry_root()`
  and the `return root`s. `entry_root()` gains one line after `enter_home(root.home)`: `check_shipped_framings(root)`; `complete_registries()` loses its call (`:146`) and
  its docstring drops "each shipped framing is in budget". `dataset_access.py::check_shipped_framings(root: Root)` reads
  `filter(None, (root.install_datasets_root, root.research_datasets_root))`, and checks each tier ONCE per process: the
  per-tier body is `@functools.cache`d on the tier's `Path` (a tier's shipped files do not change under a running
  process; L4's inner runs enter in-process, and each `enter` must not re-read every `task.md`). Proof: two `enter`s in
  one process read each tier's framings once (a counter in a scratch script, not committed).
- Each door, once: **CLI** `cli/main.py::main()`: `root = landing.entry_root()` is the first statement after `landing` is imported, with `runner = asyncio.Runner()` and the `try:`
  moved above it (so a refusal of the open is said as a verb's is; only the `try`'s start line moves up and the welcome block is re-indented, no logic edit);
  `:852` reads `holds_active_pointer(root, ...)`; `:876` becomes `if args.command in _LANDS_AT_ENTRY: landing.land_at_entry(root, every_treatment=False)`; `:879` unchanged. `/potter-run` drives this same CLI.
  **Embedded** `embedded_run.py::enter` (`:60`): both calls are file work and stay off the loop: `root = await asyncio.to_thread(landing.entry_root)` then `await asyncio.to_thread(landing.land_at_entry, root, every_treatment=False)`; the `build_stores(registered_or_default_identity(root), root=root)` line below is unchanged. `enter` runs once per host call, and `check_shipped_framings` reads each tier once per process (the cache above), so a second `enter` re-reads no `task.md`: report the number of `task.md` files the first call reads in this checkout.
  **REST API + webapp** (the webapp is served by the API; no edge of its own): `main.py::_open_server`: `root = entry_root()` then `land_at_entry(root, every_treatment=True)`; the `Root` goes to `app.state.root` (`:103`) and `deps.py::served_root` hands it to each request's `build_stores` (`deps.py:89`), unchanged.
  **Worker** `worker.py`: `__main__` is `root = entry_root(); land_at_entry(root, every_treatment=False); asyncio.run(work(sys.argv[1], root))`; `work(job_id: str, root: Root)` loses `root = Root.from_env()` (`:41`) and its `Root` import if unused; `tests/edges/test_job_worker.py:77,79,82` and `test_queued_grants.py:106` pass the `Root` their stores hold (`stores.root`). Keep your edit to those three lines: r31d edits `worker.py:66-69` after you and rebases onto yours.
  **Admin bot** `admin_bot.py:237`: `root = entry_root(); land_at_entry(root, every_treatment=False)`.
  **The teleprompter** (`presentation/teleprompter.py:41`, the DSPy library door's first call) keeps its own `entry_root()`: it IS a process door, and the probe misses it only because the call is unqualified. `compile_loop` becomes `root = entry_root()` then `ConfigLayers.stating(root, CampaignLayer(optimization=loop)).config(root)`: one open per call, and it runs `check_shipped_framings` through `entry_root()` as every door does.
- **The framing check's reach.** Every door that relied on import-time `check_shipped_framings` now has it through `entry_root()`: CLI, embedded, REST, worker, admin bot, teleprompter, and the scripts that call `entry_root()` (`smoke_wheel.py:61`, `build_ts_types.py:356`, `gatehouse/definitions_open.py:20`, `offline_run.py:2854,2935`, `offline_world.py:1328,1388`). A process that only imports `landing` and never opens a root (the test session, `complexity_ledger.py`, `build_optimizer_schemas.py`) no longer runs it: the gate's `smoke_wheel`/`build_ts_types`/`definitions_open` steps are its CI reach. Prove it: in a scratch (never committed), lengthen one shipped `task.md` past its budget and show `python scripts/smoke_wheel.py` (or `build_ts_types.py`) refuses, naming the file; print it. `docs/concepts/dispatch-hub.md:152` reads "a shipped one at `landing.py::entry_root`" (and `stable-api.md:67` names `Root.install_datasets_root` beside `config/paths.py::install_datasets_root`).
- `tests/edges/test_api_perimeter.py:80` sets `PROMPTPOTTER_HOME` per root in a loop and relies on the landing's `hold_private`, so it becomes `land_at_entry(entry_root(), every_treatment=False)` (import `entry_root` beside `land_at_entry`); its assertions stand.
**Holders / Probes:** `git grep -n "Root.from_env()" -- promptpotter` 2 (`landing.py:796`, `worker.py:41`) → 1 (`landing.py::entry_root`);
`git grep -nE "(^|[^.A-Za-z_])entry_root\(\)" -- promptpotter` after: one per door (cli, embedded, main, admin_bot, worker, teleprompter) + landing's def; `cli/main.py` 2 → 1. The section's probe, its last token dropped, 11 → 0 (§ Probe above).
**Keys:** none. **Ledger:** strikes § Nits `cli/main.py` (`:783-784` at your base) and the worker half of the row.

## Link 3 · A definition reads its defaults off the install tier it resolved on
**Wrong:** Symptom 1 (`authored.py:304`, `dataset_access.py:92`), `startability.py:172`, `steps.py:1127`. **Decision:**
- `dataset_access.py`: `ResolvedDataset(name, directory, tier, tier_root, install_root)`; `tenant_dataset(name, directory, install_root)`; `install_dataset(install_root, name)` keeps its signature (its `install_root` is both `tier_root` and `install_root`);
  `_holders`' research tier is `ResolvedDataset(name, research / name, "research", research, stores.root.install_datasets_root)`. `definition_chain` returns `[dataset.install_root, *(...), leaf]` (`:92`).
  `scripts/gatehouse/definitions_open.py:34` (judge-side; commit body names it) builds `ResolvedDataset(name, root / name, tier, root, stores.root.install_datasets_root)`, and `:31` reads both tiers off `stores.root`.
- `authored.py:304` reads `dataset.install_root / DEFAULTS_FILE`. `authored.py:375` and `landing.py:478` pass `stores.root.install_datasets_root` / `root.install_datasets_root`.
- `startability.py`: `_offer(root: Root)` reads `root.install_datasets_root`; `offer_extras(root)`, `offer_connectors(root)`, `offer_faults(root)` take it; callers `health.py:196` (holds `root`), `main.py:87` (holds `root`), `cli/commands/writes.py:189` (`args.stores.root`).
- `steps.py:1127` has only a `StepTree`: `StepTree.__init__(self, home: Path, install_datasets_root: Path)`; `landing.py:633` passes `root.install_datasets_root`; the 29 test sites (§ Owns) pass `install_datasets_root()` from `config.paths` (a test is an edge; a setup rewire, not an assertion edit). The step calls `tenant_dataset(path.parent.name, path.parent, tree.install_datasets_root)`.
**Probes:** `git grep -n "install_datasets_root()" -- promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py` 5 → 0 (the row's re-test).
**Parity:** every dataset resolution is `_holders(stores, ...)` or a door above; all five doors reach it through `stores.root`.
**Keys:** none (a `ResolvedDataset` is never filed). **Ledger:** strikes the row.

## Link 4 · The bench defaults are read off the `Root` the caller holds
**Wrong:** Symptom 6's holders. **Decision:** `campaign_defaults(root: Root)` reads `root.install_datasets_root / DEFAULTS_FILE` (`:178`); `defaults_config(root)` reads `root.install_datasets_root / DEFAULTS_FILE` for its error path (`authored.py:89`);
`bench_defaults_pin(root)`; `declare_run(config, *, root, ...)` (only its `defaults_config` and `mint.py:184` caller change; `mint.py:188` passes `session.store.root`); `_effective_fold(declaration, root)`, `effective_config(declaration, root)`, `default_laid(declaration, root)`
(callers hold `stores`: `launching.py:514` `stores.root`, `mint.py:203`/`session.py:176`/`pipeline_resolve.py:387` `store.root`); `ConfigLayers.over_defaults(root, edit)`, `.stating(root, stated)` and `.of(root, dataset, stated)` (the last passes `root` to `stating` for a non-`None` `stated`; holders `launching.py:476,548,558`, `head_to_head_price.py:146`, `identity_world.py:109`, `tests/world.py:275`, `definitions_open.py:22` each pass the `stores.root` they hold; `pipeline_resolve.py:277,285` pass `self.root`, which `DraftSource` already holds; `teleprompter.py:41` its entered root); `.config(root)` keeps its parameter (it selects the optimizer under the same root; every caller passes ONE root to both);
`bench_choice(root, optimizer)` (every caller above already holds the `Root` it passes to `select_optimizer`); `optimizer_roster` passes its `root` to `campaign_defaults`;
`pair_guard(members, record, *, origins, root)`, `_guard(graded, record, origins, root)`, `_agree(a, b, origins, root)` and `_contrasts(graded, record, scorer, origins, root)`: `head_to_head()` (non-empty past `:360`) passes `entries[0].stores.root` to all three, the member builder (`:532`) its `stores.root`.
**Holders / Probes:** `git grep -nE "campaign_defaults\(\)|defaults_config\(\)|bench_defaults_pin\(\)|bench_choice\(\"|bench_choice\([a-z]+\)" -- promptpotter tests scripts` 0 (the judge-side and factory hunks included); `git grep -nE "effective_config\([a-z_.]+\)|default_laid\([a-z_.]+\)|ConfigLayers\.(of|stating|over_defaults)\((dataset|session|stated|edit|dict|\{|CampaignLayer)" -- promptpotter tests scripts` 0. `mypy`/the gate's type check is the proof that no holder is missed. No wrapper beside the new signatures; no keyword default.
**Parity:** each caller takes `root` from the `Stores`/`Root` its entry opened (§ Link 2): no door reads the wheel.
**Keys:** none (`stable_hash(campaign_defaults(root))` over the wheel's tier is the same bytes). **Ledger:** strikes the row; the section goes `DONE`.

## The judge-side and factory hunks (edit only these; r15a has landed)
- `tests/factories.py` (a factory, not the judge): **`fact_root()` (`:238`) stays `Root.from_env()` after `enter_home`**, so every test that builds stores or a served app on it (`tests/edges/conftest.py:247`, `test_sign_in.py:138`, `test_visits.py:28`, `test_mint.py:46`, `test_bearer_tokens.py`) reads the wheel's tiers exactly as at base: relocating it would empty the tier for them. `workspace()` (`:245-253`) alone relocates, as at base: `root = dataclasses.replace(fact_root(), install_datasets_root=home.parent / "datasets")`, lays the wheel's `defaults.yaml` there (`shutil.copyfile` where absent, so the tier is laid as a wheel's is), and is `build_stores(identity, root=root)` (drops its `install_datasets_root=` argument); `installed_family` (`:352-357`) copies into `stores.root.install_datasets_root`; delete `BENCH_TARGET` (`:77`) and make `tests/edges/test_optimizer_manifest.py:61` read `bench_choice(fact_root(), "potter").call_target`; `:363,373,381` pass `fact_root()`/the root they hold.
- `scripts/offline_run.py` (the JUDGE; each hunk below is a changed call or constructor, named in the commit body, nothing else in the file moves: no `Leg` row, knob, assertion or helper): `:478` and `:2429` bind `root = Root.from_env()` on the line above and call `bench_choice(root, ...)`/`select_optimizer(..., root)`; `:2327`, `:2601` `bench_choice(root, ...)`; `:1037-1045` the copied tier also gets `defaults.yaml` (the same `shutil.copyfile`), and `build_stores(..., root=replace(Root.from_env(), install_datasets_root=tier.parent))`; `:2119` `Root(cycle.parents[5])` becomes `replace(Root.from_env(), home=cycle.parents[5])`. h15b adds legs and a `capping` knob beside these: stay at these lines and rebase over its additions.
- Other judge-side hunks, each a changed call, named in the commit body: `scripts/gatehouse/definitions_open.py:22,31,34`; `tests/journeys/test_landing.py:20`; `scripts/offline_world.py:721` (`bench_choice(root, name)`).
If any of these files moved on your base in a way these hunks no longer read as written, stop and say which.

## Proof
- **Probe** 11 → 0 lines (the § Probe regex with its last token dropped; print it, and print the original regex's count too: 2 lines, `cli/main.py` and `embedded_run.py`, the doors' own call); the row's re-test 5 → 0; the Link 1-4 probes above.
- **Owed-proof checklist (the report's first line answers each: done / not run and why):** (a) probe 0; (b) re-test 0; (c) keys diff empty; (d) full gate and `--against` UNMOVED; (e) one-off tier falsifier printed; (f) `task.md` over-budget refusal printed; (g) `entry_root()` wall and `task.md` count printed; (h) `git diff --stat 7125a58db HEAD -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py` printed, every hunk named in the commit body.
- **Keys:** `python scripts/build_specs.py`, then `git diff 7125a58db -- promptpotter/infrastructure/landing_key.json promptpotter/presentation/api/served_contract.py` empty.
- **Offline legs, no paid call:** `python scripts/gate.py --changed` per link; at the tip the full gate, then `python scripts/gate.py --against <BASE>`: every leg's decisions and requests UNMOVED, every behaviour key, built-in fingerprint, estimator, `WORLD` and treatment digest UNMOVED. A leg that cannot lay its tier (a missing `defaults.yaml` in a relocated tier) is the loud failure this chain's `workspace()` hunk prevents: every world leg now reads its defaults off the relocated tier, which `tests/world.py:180` (`stores.root.install_datasets_root != install_datasets_root()`) asserts differs from the wheel's. At base no leg could tell (the defaults came from the wheel); after, a path still reading the wheel is caught by this one-off, never committed: in a scratch `python -c`, build a `workspace()`-style relocated `Root`, edit its tier's `defaults.yaml` `degradation_threshold`, and assert `campaign_defaults(root)["optimization"]["degradation_threshold"]` and `defaults_config(root)` show it and `install_dataset`'s `definition_chain(...)[0]` is the tier. Print the result in the report.
- **Tests:** none added. The scenario legs and the gate's module checks are the test (`tests/CLAUDE.md` § When a test exists). You delete none beyond `BENCH_TARGET`'s use; you edit the existing ones that call a def you re-sign (counts in § Owns).

## Not in this chain
- `scripts/*` `Root.from_env()` (about 25 in `offline_run.py`, `offline_world.py:719`): each script is its own process door; `offline_run.py`'s are the judge's: only the hunks named above.
- `config/paths.py`'s `home_from_env`/`enter_home` (the first half's door, `e8feb5f63`): unchanged.
- `Stores` itself (R06) and `Root.pacings`' content (the pacing book is built by `from_env` alone now; its uses in `llm/registry.py` unchanged).
- `application/maintenance/steps.py`'s other steps: they read no tier.

## Shared with running chains
Filled by the orchestrator.

## Report
First line: any owed proof not run, and why. Then: BASE sha and `git log -1 --format=%cd origin/main`; the probe before and after (`git grep -cE '<probe>'`) and the re-test's counts; the link count and each link's `gate.py --changed` result; the tip's full gate and `gate.py --against <BASE>` verdict per leg; `landing_key.json` and `SERVED_CONTRACT` diff (empty); the one-off tier falsifier's printed result; every `Root(`/`Stores(`/`StepTree(` site you re-signed (count); the ledger hunks (R20's table row `D 1 | R20 ... DONE | edge reads 0 · 0 rows`, the section's status and probe, the § Nits line struck; the heading stays because `docs/operations/gate-readings.md:49` cites "(R20)"); lines as +added / −deleted.
