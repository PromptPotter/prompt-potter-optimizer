# r20-edge-reads-once: the environment, the home, the tiers and the public host are read once, at a process door (R20, whole)

**BASE:** the tip of `origin/release/next` once it holds r04's, r23's and r29's landings (see WAITS ON). Every
file:line and count below was read at **`d1526bc71`** with `git grep` / `git show`; nothing was run on the
planner's tree. Those three chains move holders: recount ALL of them in your census and say which moved. `common.md` binds you; where it differs, this brief wins. **It differs
three ways:** (1) data: NO wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS` (none is
expected here); (2) "rows to file" and "three cuts stop the chain" do not apply inside this root: a holder of the
root outside Owns is added to Owns and named in the report; (3) no "Next pass": a link too big is split into more
links here. `gate.py --against` takes a revision, no `/tmp/hb` home.
**Keys at BASE:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654`.
**Keys that move:** NONE expected, and none may. `Settings` is no `KINDS` row and no member model
(`scripts/build_specs.py::derived_landing_key` :100–105 hashes rows and member models alone); no optimizer
package is opened. The keys above are `d1526bc71`'s: read `landing_key.json` and `behaviour_keys.json` at your
base. If `build_specs.py` moves the landing key or `--against <base>` moves a leg, name the row
or field that did it and stop the link: this root has no step.
**ROOT (the invariant):** a process reads its environment, its home, its dataset tiers and its public host
ONCE, at its door (`config/` and `store/root.py::Root.from_env`, entered by `landing.py::entry_root`), and hands
them down. Past the door nothing reads `os.environ`, re-derives a tier path, builds a `Root` by hand, or lets
one setting stand in for another fact. (One named exception stands, settled under link 2: the install-level
price files read the home the door ENTERED, `paths.py::entered_home`, a once-read that is not handed down.)
**PROBE (none existed; this is it; amended by the critique of 12-11, which found the first draft blind to a
second `Root.from_env()`):**
`git grep -cE 'install_datasets_root\(\)|research_datasets_root\(\)|[^.A-Za-z_]Root\([a-z]|Root\.from_env\(\)|os\.environ\.get\(|allowed_hosts=\[urlsplit|landing\.entry_root\(\)' -- promptpotter ':!promptpotter/config' ':!promptpotter/infrastructure/store/root.py' ':!promptpotter/application/maintenance/landing.py'`
**15 lines / 9 files at BASE → 1 line / 1 file** (`presentation/cli/main.py`'s single entry; the fifteenth is
`application/worker.py:29`, and `landing.py` holds none of the fourteen, so its exclusion drops only the door's own
`from_env`). Put it in R20's heading in link 1 and delete the heading with the last row.
**The probe counts spellings, so a rename games it. Three counts close that, all in the report:**
`git grep -c "enter_home(" -- promptpotter` 2 lines / 2 files → the same (the def and `entry_root`'s one call:
NO new module-level entered state, for a tier, a host or anything else; a fact rides `Root` or `settings`) ·
`git grep -c "entered_home()" -- promptpotter` 6 lines / 4 files (the def, five readers) → may only fall · every def of `config/paths.py` that reads
`os.environ` or the wheel's layout is called from `config/`, `store/root.py` and `landing.py::entry_root` alone
(list each def's callers before → after; `scripts/` and `tests/` callers are named, not counted).
**ROWS IT CLOSES (3 of 3, and 1 nit; ledger titles):** **The MCP door's host guard reads the CORS origins** ·
**A process's `Root` is built by hand past its door** · **A relocated dataset tier still reads the wheel's
`defaults.yaml`** · § Nits `presentation/cli/main.py` `entry_root()` 2 → 1.
**WHAT STAYS OPEN OF THIS ROOT:** nothing in the tree. Two things are not the tree's and are named, not filed:
the live box's `.env` value (an operator box step: you write the pasteable line in the report) and § Elsewhere's
**The MCP door's claude.ai connector is unproven on the box** (the `/potter-box` checklist's; it stays there).
**WAITS ON r04, r23 AND r29 (critique, 12-11: "RUNS NOW" did not hold).** Start only on a base where
`git grep -c "class LaunchRequest" <base> -- promptpotter` is 0 (r04) and the two shas the DISPATCHER stamps
here are ancestors of `origin/release/next` (r23's landing: `________`; r29's: `________`; a brief dispatched
with either blank does not start), else stop and report. Measured at `d1526bc71`:
- link 1 edits `application/worker.py:29, :73–74` (the worker's second `Root.from_env()`), a file r04 owns whole
  (its holders `worker.py:25–66`);
- link 3 changes the signature of defs called at `initialization/stages.py:378` and `mint.py:189, :193, :209`
  (r04), `pipeline_resolve.py:251, :259, :356, :574` and `maintenance/landing.py:164` (r23, which owns
  `pipeline_resolve.py` whole), `scripts/offline_run.py:439, :967, :2058, :2142, :2314`,
  `scripts/offline_world.py:705`, `tests/world.py:197–198`, `tests/factories.py:93, :296, :407–425`,
  `tests/edges/factories.py:287–299, :350` (r29), and about 95 call lines in 22 more test files (`test_mint.py`
  13, `test_open_cycle.py` 5, `test_optimizer_manifest.py` 3 + 8: r04's and r23's own facts among them).
  Abreast, each is a hand merge and every call a running chain ADDS is a break no merge shows. After them it
  is one sweep on settled files.
Its own files are `config/`, `store/root.py`, `stores.py`, `dataset_access.py`, `datasets/authored.py`,
`health.py`, `mcp/server.py`, `cli/main.py`, `identity/sealing.py`, `deploy-linux/`. Beside r13, r30 and
`r25-served-value-is-its-aggregate`: yes, by the named defs under Shared files.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH**
`HEAD:refs/heads/wip/r20-edge-reads-once` after EVERY link and every ~30 minutes inside one (a model limit killed
four chains on 12-11 with nothing pushed). **THE BAR:** readability first. **Model:** Fable (link 3's
signature per def is a shape decision; the sweep after it may go to a sub-agent, in the foreground).

## Why
- `backbone-v2.md` § The spine: "Ports are the only I/O ... The environment is read once, at the edge", and wave
  5: "the home and the install read once, at the edge". `e8feb5f63` entered the home once (`paths.py::enter_home`);
  these are the reads it left.
- Each row is the same break: a fact of the INSTALL read again below the door. `health.py::_box` builds a second
  `Root` with an uncapped pacing book; `build_stores` and five defs re-derive the wheel's tier though `Stores`
  already names one (a seat's relocated tier then reads the wrong `defaults.yaml`); the MCP guard reads a CORS
  list as if it were the host, and the box's two values differ (`.dev` vs `.com`).
- Root `CLAUDE.md`: "a global standing in for a keyed subject". The default operating context is the box.

## Census first (no commit)
- Each row's Re-test at BASE, run as written. The ledger's line numbers are stale; the holders below are BASE's.
- The probe above, per alternative, so the report shows which term each link zeroes.
- **Read first, unverified by the planner:**
  - whether the SDK's `TransportSecuritySettings.allowed_hosts` matches a netloc with its port (`testserver`,
    `localhost:8001`) or the bare host: it decides the form `PUBLIC_ORIGIN`'s host takes in the guard;
  - every stores-less caller of the defaults readers (link 3's list is from one grep: recount with
    `git grep -nE "\b(campaign_defaults|defaults_config|bench_defaults_pin|bench_choice|effective_config|over_defaults|declare_run|definition_chain)\(" -- promptpotter scripts tests`);
  - whether any fact asserts `Root.at(...)`'s empty pacing book.

## Links (one commit each, in this order)
**Doors:** every process enters through `landing.py::entry_root` (`land_at_entry` :822 calls it :827): the API
(`main.py:65`), the worker (`worker.py:73`), the embedded run (`embedded_run.py:61`), the admin bot
(`admin_bot.py:237`), the CLI (`cli/main.py:845, :869`), and `/potter-run` rides the CLI's. Each link lands
below that door once; no adapter gains a read. **Two doors do not hand down what they entered (critique,
12-11; both are link 1's):** `worker.py:73` drops the `Root` `land_at_entry` returns and `work` (:29) reads the
environment again into a second `Root` with a second pacing book; `presentation/teleprompter.py:41` calls
`entry_root()` inside an expression (say whether that module is a process door; if it is not, it takes a root).

### 1. A `Root` is made at a door and rides down [no key]
- **Wrong:** `store/root.py:43` gives `pacings` a default (`SendPacings({})`, an uncapped book), so
  `application/health.py::_box` (:278–281) builds `Root(projects_root.parent)` from a path and opens the box's
  stores under it. Its callers pass a path because of it: `standing` (:284), `_recorded` (:328, `_box` at :335),
  `check` (:347–350), `poll_answered` (:358–364; caller `notices.py:105`), `briefing` (:382–384),
  `sign_in_refused` (:296). `Root.at` (:54–55) builds a second home with the same empty book
  (`landing.py:749`, ten test sites). `presentation/cli/main.py` enters twice (:845 and :869).
- **The decision:** `pacings` has no default. `health.py` takes the `Root` its caller entered, everywhere it took
  `projects_root`; `_box(root)` opens the box's stores on it. `Root.at` becomes a method of an entered root
  (`root.at(home)`: the same install's caps on another home), so `landing.py:749` reads `root.at(clone)` and a
  fact that needs a bare home says which caps it runs under. `cli/main.py` enters once: the welcome branch reads
  the root the one entry returned (the nit: `land_at_entry` takes no second `entry_root()`). `worker.py::work`
  takes the `Root` its `__main__` entered (`work(job_id, root)`; its callers: `worker.py:74` and whatever r04
  left, recounted). `health.check` and `briefing` already take a `Root` and unwrap it (:347–350, :382–384):
  the unwrap goes with `_box`'s path parameter.
- **Holders:** `store/root.py:43, :50–55`; `health.py:278–296, :328–335, :347–364, :382–384`; `notices.py:105`;
  `landing.py:749`; `cli/main.py:845, :869`; `worker.py:29, :73–74`; `teleprompter.py:41`;
  `scripts/offline_run.py:1848` (the one hand-built `Root` outside the package) and its 19 `Root.from_env()`
  lines (r29's file at BASE; read what r29 left: a leg enters once and hands its root down, or name the lines
  for R29's row); tests: `tests/edges/test_docker_host.py:68, :98`,
  `test_optimizer_manifest.py:41`, `test_rates_refresh.py:167, :177`, `test_sign_in.py:255, :374`,
  `test_sign_up.py:66`, `test_store_stamps.py:104`, `tests/journeys/test_landing.py:20`; `tests/factories.py::fact_root` (:282).
- **Probe:** `git grep -nE "\bRoot\(" -- promptpotter | grep -v "Root()"` 1 hit outside `root.py` → 0 ·
  `git grep -c "entry_root()" -- promptpotter/presentation/cli/main.py` 2 → 1 ·
  `git grep -c "default_factory" -- promptpotter/infrastructure/store/root.py` 1 → 0 · a fact, red first:
  the health check's box stores pace under the install's `RATE_LIMITS`, never an empty book.

### 2. The OS's own directories are read in `config/` [no key]
- **Wrong:** `infrastructure/identity/sealing.py::_desk_key` (:48–55) reads `APPDATA` and `XDG_CONFIG_HOME`
  itself, a second spelling of `config/paths.py::_os_app_data_dir` (:31–41, `LOCALAPPDATA`, `XDG_DATA_HOME`).
  No row names it; it is this root's (the probe's `os\.environ\.get\(` term: 2 lines → 0).
- **The decision:** one def in `config/paths.py` answers the OS's per-user directory by purpose (data, config),
  and `sealing.py` asks it. `Settings.BOX_KEY_FILE` (:167) stays the override, read where it is.
- **`paths.py::entered_home` STANDS (settled by the critique, 12-11; say so in the report's first lines so the
  operator can overturn it).** What it is: a module global the door sets once (`paths.py:72–86`,
  `landing.py:818`), read by five path defs in `infrastructure/llm/{pricing,capabilities,model_catalogue}.py`.
  It satisfies this root's invariant as the ledger words it (the home is READ once, at the edge: the
  environment is never asked again). It is NOT a hand-down, so this brief's ROOT sentence does not claim it:
  the install-level files (rates, capabilities, catalogue, route answers) are read by free defs on the send
  and billing path (`lookup_rate`, `compute_usd`, `load_rates`; 19 importing files) that no `Root` reaches.
  Making them ride `Root` as `pacings` does is a redesign of `infrastructure/llm/**`, not a read left over.
  The cost of leaving it, stated once in `Root.at`'s docstring and the report: where two `Root`s live in one
  process (`root.at(clone)` at `landing.py:749`, ten facts) the price list is the ENTERED home's, never the
  other's. Guard: the two counts in PROBE; link 3 may NOT route a tier through a second such global. The
  writes at `connectors/harbor.py:99, :993–994`, `promptpotter/__init__.py:5` and
  the child-process forwards (`health.py:201`, `docker_host.py:71`) set or pass the environment, they do not
  read a setting from it. The 39 files importing `config.settings.settings` read the frozen install block, built
  once at import: that is the once-read.

### 3. A tier is the one `Stores` names [no key]
- **Wrong:** `infrastructure/store/stores.py::build_stores` (:142–145) re-derives both tiers from
  `paths.install_datasets_root()` / `paths.research_datasets_root()` on every account opened, and five defs
  ignore the tier the `Stores` holds: `dataset_access.py::definition_chain` (:90), `campaign_defaults` (:176),
  `check_shipped_framings` (:234), `datasets/authored.py::defaults_config` (:80), `parse_definition` (:274),
  `datasets/startability.py::_offer` (:162). `tests/world.py:176` relocates the tier and the defaults still come
  from the wheel.
- **The decision (redrawn by the critique, 12-11: the first draft kept the tier on `Root` AND on `Stores`, two
  holders of one fact, and listed a tenth of the callers):** a tier is ONE fact with ONE holder, the `Root`
  (two fields, read at `from_env`). `Stores.install_datasets_root` and `.research_datasets_root`
  (`stores.py:42, :44`) and `build_stores`' two override parameters with the `"checkout"` sentinel
  (:121–122, :142–145, :188–189) GO: a `Stores` reads `stores.root`'s. A relocated tier is a `Root` made with
  another tier, at the ONE place a root is made for a seat or a fact (`root.at(...)`'s sibling: name it once;
  at BASE the override's only passers are facts and the offline world: `tests/factories.py:296`,
  `tests/edges/test_dataset_access.py:201, :380`, `test_feed_versions.py:43, :139`, `test_search_point.py:281`,
  `scripts/offline_run.py:967`; production never relocates). So every def that reads a tier takes the `root`
  nearly every caller already holds (`select_optimizer(bench_choice(name), root)`, `.config(root)`), and
  `definition_chain` / `parse_definition` read it off the `ResolvedDataset` resolved under it.
  `check_shipped_framings` and `_offer` take the `Root` (install-level: boot and deploy).
- **Before you sweep, decide the shape so the sweep is not the fix at N sites `<root-fix>` warns of.** Census:
  for each of `campaign_defaults`, `defaults_config`, `bench_defaults_pin`, `bench_choice`, `declare_run`,
  `effective_config`, `ConfigLayers.over_defaults`, how many callers hold a `Root` or `Stores` on the same line
  and how many hold neither (`effective_config(spec)` has about 30 that hold neither). A def whose callers
  mostly hold neither is asked for the wrong thing: it takes the DEFAULTS (read once per root, by the caller's
  door or fixture), not a root to read them from. State the chosen signature per def and its count before
  the first edit.
- **Callers, measured at `d1526bc71` (the first draft named ten; recount at your base, name each in the
  report):** in the package `config_map.py:83`, `optimizer_manifest.py:1073`, `pipeline_responses.py:338, :341`,
  `evidence/head_to_head.py:183`, `authored.py:80, :89, :109, :143, :148, :250, :274, :348`,
  `initialization/mint.py:189, :193, :209`, `initialization/stages.py:378`, `pipeline_resolve.py:251, :259,
  :356, :574`, `maintenance/landing.py:158, :164`, `startability.py:162–187`, `teleprompter.py:41`,
  `dataset_access.py:83–101, :174–176, :227–261, :271–274, :356, :414–417`, `exhibit.py:35–36`,
  `jobs/launcher/admission.py:85`; outside it `scripts/offline_run.py:429, :439, :959–967, :2058, :2142,
  :2314`, `scripts/offline_world.py:705`, `scripts/smoke_wheel.py:68, :98, :108–110`,
  `scripts/gatehouse/definitions_open.py:32`, `tests/factories.py`, `tests/world.py:197–198, :510`,
  `tests/edges/factories.py`, `tests/rules/identity_values.py:29`, `test_pipeline_params.py:29` and 19 fact
  files (`git grep -cE "\b(campaign_defaults|defaults_config|bench_defaults_pin|bench_choice|effective_config|over_defaults|declare_run)\(" -- tests scripts`:
  25 files, about 110 lines).
- **Probe:** the root probe's first two terms 8 lines / 4 files → 0 · the row's own:
  `git grep -n "install_datasets_root()" -- promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py`
  5 → 0 · `git grep -c "datasets_root" -- promptpotter/infrastructure/store/stores.py` 9 → 0 (the second
  holder is gone, so the row cannot be closed by threading an argument beside it) ·
  `git grep -c '"checkout"' -- promptpotter/infrastructure/store/stores.py` 2 → 0 · a fact, red first, that
  exercises EVERY def the row names, not one: on a root whose tier's `defaults.yaml` differs from the wheel's,
  `defaults_config`, `bench_choice`, `bench_defaults_pin`, a `declare_run` → `effective_config` round trip and
  `parse_definition` each read ITS defaults (one parametrized fact; a def left on the wheel's tier fails it).

### 4. The install's public origin is one declared fact [no key; a new `.env` key]
- **Wrong:** `presentation/mcp/server.py::_manager` (:382–385) builds `TransportSecuritySettings.allowed_hosts`
  from the netlocs of `settings.allowed_origins_list` (`config/settings.py:141–153`), whose other reader is CORS
  (`main.py:430`). `deploy-linux/bootstrap.sh:19, :148` writes `ALLOWED_ORIGINS` from its own variable while
  `PUBLIC_HOSTNAME` (`deploy.config.example:72`) names the host; `README.md:67–70` says sign-in waits on it,
  which is stale (the webapp is same-origin; sign-in reads `oidc.json`'s `redirect_uri`).
- **The decision:** `Settings.PUBLIC_ORIGIN` (one exact origin, validated by the rule `_exact_origins` already
  spells). The MCP guard admits its host and its origin; CORS answers it plus `ALLOWED_ORIGINS`, which now means
  only OTHER origins and may be empty. An install naming no `PUBLIC_ORIGIN` serves the MCP door to no one (421),
  as an empty `ALLOWED_ORIGINS` does today: no fallback from one key to the other. `deploy.config`'s
  `PUBLIC_HOSTNAME` is the deploy's one source: `PUBLIC_ORIGIN=https://$PUBLIC_HOSTNAME` is written by the
  env fan-out `bootstrap.sh` (:28) and `update.sh` (:35) share (`brand-env.sh`, which already derives
  `VITE_BRAND_URL` from it at :63), so an existing box takes the key at its next `update.sh` from its own
  config, with no hand-edited `.env` line to forget; `bootstrap.sh:19, :148` stop writing `ALLOWED_ORIGINS`
  from a default; `deploy.config.example:77–78` drops the duplicate.
- **Holders the first draft missed (critique, 12-11):** `deploy-linux/update.sh`, `brand-env.sh`,
  `README.md:146–147` (the variable table), `:259–266` (the preview unit sets both by hand),
  `.env.example:12–13`, `docs/operations/access-model.md:47, :54`, `README.md` § Tier 2 (:67–70).
- **Parity:** the API and the MCP door read it; the CLI, embedded run and `/potter-run` open no HTTP door and
  read nothing new: say so in one line of the report.
- **Probe:** `git grep -c "allowed_hosts=\[urlsplit" -- promptpotter` 1 → 0 · `tests/edges/test_mcp_door.py`
  (:53, :109 set `ALLOWED_ORIGINS`) sets `PUBLIC_ORIGIN`; two facts, red first: a host that is only a CORS
  origin is refused 421; an `initialize` at the public host answers 200 (the row's re-test, in-process).
- **The operator's step (you do NOT touch or read the box):** print in the report, pasteable, what the box's
  `deploy.config` must say (`PUBLIC_HOSTNAME="app.promptpotter.com"`, the ledger row's open question: `.com`,
  or why `.dev` stays), the `update.sh` run that then writes `PUBLIC_ORIGIN`, what `ALLOWED_ORIGINS` may then
  hold, and the sentence "from this landing until that run the MCP door answers 421"; and the desk's line (`PUBLIC_ORIGIN=http://localhost:8001`
  in the checkout's `.env`), since the local `:8001` MCP door answers 421 without it.

## Owns
`promptpotter/config/{paths,settings}.py`, `infrastructure/store/root.py`, `infrastructure/store/stores.py`
(`build_stores`' tier arguments), `infrastructure/store/dataset_access.py` (`definition_chain`,
`campaign_defaults`, `check_shipped_framings`, `ResolvedDataset`'s tier field and its makers),
`application/datasets/authored.py` (`defaults_config`, `declare_run`, `effective_config`,
`ConfigLayers.over_defaults`, `parse_definition`), `application/datasets/startability.py::_offer` and its three
callers, `application/health.py`, `application/notices.py:105`, `application/config_map.py::bench_defaults_pin`,
`infrastructure/identity/sealing.py::_desk_key`, `presentation/mcp/server.py::_manager`,
`presentation/cli/main.py` (the entry), `presentation/teleprompter.py:41`, `main.py:430`,
`deploy-linux/{bootstrap.sh,deploy.config.example,README.md}`, `.env.example`,
`docs/operations/access-model.md`, your facts, R20's three rows and its nit.
Added by the critique: `application/worker.py:29, :73–74`, `infrastructure/store/stores.py::Stores`' two tier
fields, `application/exhibit.py:35–36`, `jobs/launcher/admission.py:85`, `deploy-linux/{update.sh,brand-env.sh}`,
and every caller link 3 lists.
**Shared files (edit only the named line or def; r04, r23 and r29 have LANDED in your base, so their lines
below are plain call sites now: recount them):**
- `application/initialization/mint.py:189` (r04): the `declare_run(` call's one argument.
- `scripts/offline_run.py` (r29): `bench_choice(` at :439, :2142 and `Root(cycle.parents[5])` at :1848 (the one
  hand-built `Root` outside the package: it takes the leg's entered root). `scripts/smoke_wheel.py:68`,
  `scripts/gatehouse/definitions_open.py:32` (r30): a call's argument, if its callee's signature moved.
- `application/optimizer_manifest.py::bench_choice` (R10's file; r23 holds `_select`, `_stamps`): its one read.
- `application/pipeline_responses.py::optimizer_roster` :338, `evidence/head_to_head.py::pair_guard` :183 (r13
  works in that file's `_read_apart`, `_read_alike`, `_read`): one read each.
- `application/maintenance/landing.py`: `entry_root`, `:158`, `:749`. The rest is R18's.
- `tests/**` (r29 owns the fixtures and `tests/world.py`): the `Root.at(` call sites above and
  `tests/factories.py::fact_root`'s one construction; add facts in new files or the file named for the path they
  prove.
- `application/datasets/startability.py`: `_offer` and its callers only (R17 and R28 work elsewhere in it).
- `application/health.py`: `r25-served-value-is-its-aggregate`, abreast, adds ONE probe def and one line to the
  roster `probes` builds; `infrastructure/store/dataset_access.py::definition_version` is read by it. Leave both.
- `docs/specs/code-debt-cleanup.md`: § R20 and its nit line.
**Never touch (past the one call argument link 3 lists in a file, where it lists one):**
`initialization/stages.py`, `open_cycle.py`, `jobs/launcher/**`, `runner/entry.py`, `command_*`,
`application/commands/`, `jobs/registry.py`, `jobs/interlock.py`; `domain/records/**`,
`domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`, `run_stop.py` (r13,
abreast: no line at all); `pipeline_resolve.py`, `preflight.py`, `initialization/wiring.py`;
`scripts/offline_world.py`, `tests/world.py`, `tests/edges/` fixtures; `scripts/gatehouse/**`, `processes.py`,
`complexity_ledger.py` BASELINE (r30); `application/optimizers/**`, the toolkit, `variation/`;
`steps.py::STEPS`, `landing_key.json`; `infrastructure/llm/**`; `.promptpotter/identity/oidc.json`'s shape; the
live box.

## Proof
- Per link: its probes, its facts red before and green after, `gate.py --changed`. The surface ledger: no row
  raised (this chain is expected net negative in `promptpotter/`; report +added/−deleted per link).
- **The gate gets no slower.** This chain adds four facts (one per link) and no gate leg: each is in-process,
  spawns no run and no server, and together they add under 2 s to `gate.py --py` (paste `pytest --durations=10`
  for the files you add; a fact over 0.5 s is rebuilt on a cheaper door). The ten `Root.at(` facts are edited,
  none added.
- At the tip: the root probe at 1 line / 1 file; the full gate; `gate.py --against <base> --derived`: every
  behaviour key, `WORLD`, every leg's decisions, requests and derived files UNMOVED; `landing_key.json` and
  `behaviour_keys.json` byte-equal to BASE; `python scripts/build_specs.py` and `build_ts_types.py` are
  fixpoints (no served shape moves: if OpenAPI moves, name the field).
- `land-data --dry-run` on a copy of a BASE offline leg's home: names nothing to translate (this chain ships no
  step; the run proves it). Paste the output.
- A fact you add holds on Windows (`common.md`): no symlink, no rename under an open handle, no mtime as version.
- Docs, same commit as the code they describe.

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `health.py` threads `projects_root: Path` through six defs to rebuild what its caller held: link 1.
- `stores.py::build_stores` takes `research_datasets_root: Path | None | Literal["checkout"]` (:122): a sentinel
  string keeps "ask the checkout" apart from "none"; link 3 removes the reason for it.
- `settings.py::Settings` holds `ALLOWED_ORIGINS` as a comma string beside a parsed property (:141–153); the same
  for `DATASET_OFFER` (:176–181). One shape per setting if link 4 opens it.
- `startability.py::_offer` is recomputed by three callers per call (:175, :180, :187): name what should hold it.
- `deploy-linux/README.md:67–70` documents a failure the code no longer has.

## Push / Report
**Push:** `arc/r20-edge-reads-once`; `wip/r20-edge-reads-once` after every link.
**Report** (`out/r20-edge-reads-once-report`, ≤400 words): first line, "R20 closed, nothing open" or what
stands and why; per link the commit and +added/−deleted; the root probe per term before → after; every key
UNMOVED (or the row that moved it); the box's pasteable `.env` line; the dry-run output; gate and `--against`;
each shared line you edited or left for the lander. Appendices: Rows closed (bold titles), Symptoms (fixed or
rooted), holders added to Owns.
