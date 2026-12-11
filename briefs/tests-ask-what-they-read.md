# tests-ask-what-they-read: a fact asks for what it reads, under a name that says it; the suite's wall is measured by holder

**BASE:** `32ca67513` (origin/release/next). Every file:line and count was read at BASE; recount first. `common.md`
binds you; where it differs, this brief wins. Rows (§ 14, `docs/specs/code-debt-cleanup.md`): `:1321–1324`,
`:1325–1327`, `:1328–1330`, `:1331–1332`; read, never closed: `:1269–1273`, `:1292–1298`.
**Keys:** none may move. `git diff --shortstat <BASE> HEAD -- promptpotter scripts` is EMPTY (report the `tests/`
+added/−deleted instead). At BASE: landing key `302cc7149db54116`; potter `e843554d9d68b483`, capo
`b28bfb4ad5688889`, capo-pobb `e1cd3ed1d93ef0a7`, gepa `4dd4920690d2fdbd`, levi `39d9729c161ad457`, estimator
`3f9308d1ccaa0e83`, `WORLD` `5`. No product behaviour changes. A link that needs a production def exposed stops and
names the def (none is known to be needed).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**THE GOAL (operator, standing):** CI + pytest + gate get CHEAPER overall. Pytest is the changed gate's wall (row
`:1269`: 361 s alone on the desk, 753–1008 s beside the other checks). **Decided, never proposed:** no xdist, no WSL
gate. **No test is deleted without naming the fact that still covers its claim** (file::function, in the report).

## Why
- 17 `tests/edges` files carry `pytestmark = pytest.mark.usefixtures("offline", "optimizing_memory")` (the row says
  16). They hold 133 facts (static `def test_` count); 31 ask `offline` or `world` in their own parameters, so up
  to 102 are handed a network and a run's memory they never said they read. `edges/conftest.py::edge` (:85, autouse)
  already refuses an unasked send by name: the mark switches that proof off for every fact under it.
- `edges/conftest.py::{decl :259, held :269, outer :283}` are suite-wide fixtures named for nothing; `held` beside
  `held_cycle` (:367) reads as its twin and is not.
- Five sites find the checkout by where a test file sits: `rules/test_l4_proxies.py:111`,
  `edges/test_inner_tasks.py:52`, `edges/test_send_hold.py:401` (`parents[2]`), and a child's `PYTHONPATH`, built
  twice from `Path(__file__).parent` (`conftest.py:34, :136–144`; `world.py:322–329`).
- Nobody has pytest's wall by holder at this tree. The ledger has one attribution inside `tests/`: seven facts
  wait on eight children's cold engine import (row `:1292`: 14 s idle on 4-core Linux, ~1.2 s a child).

## Where the plan is wrong
- **This chain makes pytest no cheaper: say so in the report.** `offline` is a few `setattr`s and one swap of the
  send doors, `optimizing_memory` one contextvar scope; neither opens a file, and on the desk the wall is file
  opens (`.scratch/…/perf-critic-A.md`: 125–219 opens a test, 0.52 cpu/wall). Expected wall change of links 1–4:
  inside the spread of three runs. What they buy is reading cost and soundness: a fact's signature says what it
  reads, and a fact that sends unasked goes red. Link 0 is the chain's answer to the goal: the measurement that
  says which cut to build next (§ Next pass), with its number.
- **No wall cut is a link, because none found is root-level inside the fence.** The children (below, Next pass 1)
  were the best candidate. A warm child compensates for the engine's cold import, which is `promptpotter/`'s; each
  child takes its fact's `PROMPTPOTTER_HOME`, `BOX_KEY_FILE` and env file at spawn (`world.py:327–332`), so one
  imported earlier holds the wrong ones; `stdio_host`'s stdin is its protocol and the outage child is a
  `subprocess.run`, so one door fits `vanished` alone. Measure it; do not build it.
- **"13 of 17, four fenced" is stale.** Five commits landed since the plan's base (`aea1aa00c..32ca67513`; 23
  `tests/` files, +398/−101) and origin holds no `arc/` or `wip/` branch but `checkpoint-frames-bounded`'s (2,
  read 12-11). Sixteen files are free. The seventeenth, `tests/edges/test_read_model.py`, is that chain's only
  `tests/` file: never opened for write, so the probes end at 1, not 0, and each leftover is named.
- **"Two doors mint" passes its re-test at BASE.** `security_world.py::_mint` (:170–172) is one line over
  `World.minted` (`world.py:351`). What stands is a second word: 25 calls in 10 files beside 10 bare
  `World(stores, net, scratch)` sites in 8. Link 4 is an alias deletion, no new helper.
- **`parents\[` → 0 is unreachable:** `test_read_model.py:136` walks the package from `read_model.__file__`, not
  the repo, in the fenced file (its chain's tip has a second, `ledger.parents[…]`, a path walk). 4 → 1 here.
- **The 361 s predates the Defender exclusion** (verdict 12-10 05:3x; exclusion 13:xx, night-log :547). Your runner
  is 4-core Linux (`checkpoint-frames-bounded` read 130.3 → 121.2 s there): the runner's numbers are reported as
  the runner's, never as the desk's.

## Links (one commit each; link 0 commits nothing)
### 0. Measure first, on your runner at BASE (the "before" of every number below)
- `pytest --collect-only -q | tail -1` (static count at BASE: 973 = rules 251 + edges 722; journeys 34 run apart).
- `pytest -p no:cacheprovider --durations=0 --durations-min=0.05`, three runs: wall each; setup, call and teardown
  summed by file; the 40 slowest phases; cpu/wall. Keep the files for the tip.
- The children (`world.vanished` ×6 in five facts: `test_command_log.py:469`, `test_cycle_holds.py:254`,
  `test_exhibit.py:180`, `test_reaper.py:43, :104 + :106`; `conftest.py::stdio_host`; `test_send_hold.py:400`): each
  fact's wall, and each child's time from spawn to its first line (the import the fact idles on).
- Opens per fact, a machine-free proxy for the desk: `sys.addaudithook` counting `open` in a scratch plugin (never
  committed), summed by phase and by fixture for `tests/edges/test_rewind.py` and the 17 marked files.
- Per fact of the 133, whether the `Router` answered a send (`net.llm.sent`, the backend's cells) and whether a
  memory read ran: the set link 1 must give `offline` or `optimizing_memory` back to, red or not.

### 1. A fact asks for the network and the memory it reads [row :1321]
- **Wrong:** a module mark answers for every fact under it, so no fact under it is proven to send nothing.
- **The decision:** the mark leaves the 16 files; each need is asked at its reader. A FIXTURE whose setup sends or
  reads memory asks in its own parameters (`test_campaign_config.py::ask` and `test_wiring.py::moved` already do;
  candidates `decl`, `held`, `launch`, `tiered`, `packs`, `knobbed_upload`, `steered`, `l4_outer`), else the fact:
  by parameter where it uses the value, by the decorator the tier already uses (91 `optimizing_memory`, 25
  `offline`) where it does not. Never a mark moved to a class or a conftest.
- **Green is not the test:** `offline` also seats the provider keys (`world.py:558–559`), so a stripped fact can
  stay green on a different refusal (a missing key). Link 0's set decides who asks; a red only adds to it.
- **Planted break (nothing committed):** in one stripped fact that sends nothing, add a send: red at teardown,
  `a fact sent without asking for offline`, the target named; at BASE the same edit is green (the lie).
- **Holders:** the `pytestmark` line of `test_{campaign_config :29, checkin_draft :61, dataset_access :63,
  dataset_loaders :10, draft_campaign :52, embedded_run :26, fork_steer :44, inner_tasks :49, mint :47,
  node_context :36, offline_run :17, open_cycle :51, optimizer_manifest :32, search_point :53, tabular_ingest :13,
  wiring :51}.py`.
- **Probe:** `git grep -c 'usefixtures("offline", "optimizing_memory")' -- tests` 17 files → 1
  (`test_read_model.py:26`); of the 133 facts, asking `offline`/`world` 31 → measured, `optimizing_memory` →
  measured, neither → measured (the number that says what the mark hid). Cut the row to its one file.

### 2. A shared fixture's name says what it holds [row :1325]
- **The decision:** `decl` → `declared_launch` (a `Launch` on the account's declared dataset), `held` →
  `minted_root` (that launch's campaign minted, its root session bound). `outer` is read by one file: it moves into
  `test_inner_tasks.py` as `outer_panel` (§ Shape). All three names: 0 hits in `tests promptpotter scripts` at
  BASE. A better name that passes the same grep is yours to choose; report it.
- **Holders (parameters, by AST):** `decl` 15 (`conftest.py` 1, `test_mint` 3, `test_open_cycle` 5,
  `test_search_point` 1, `test_wiring` 5); `held` 12 (`test_open_cycle` 6, `test_wiring` 6); `outer` 4
  (`test_inner_tasks`). `held` is also a local in ~60 files (the fenced file among them: locals only, no
  parameter): rename by parameter and its body, never by `sed`.
- **Probe:** fixtures named `decl|held|outer` in `edges/conftest.py` 3 → 0; `tests/CLAUDE.md` names none (0 → 0).

### 3. The checkout has one name in the suite, and a child's path is built once [row :1328]
- **The decision:** the row's root: `scripts/processes.py::REPO` (read, never edited), which
  `edges/test_gate.py:22` and `journeys/test_landing.py:7` already read. The three `parents[2]` sites read it;
  `conftest.py::_start` and `World.vanished` build their child's `PYTHONPATH` through ONE def in `tests/`;
  `test_send_hold.py:400` takes its `cwd` from it. `processes.py` imports the stdlib alone (:3–15): prove a rule
  importing it costs nothing (probe). No narrowing changes at BASE: a `scripts/` edit already runs the whole suite
  (`python_tools.py::moved_tests` :79). If `gate-hubs`' narrowing by import has landed when you start, STOP on
  `conftest.py` and name it: a hub in a conftest's imports would be the whole suite again.
- **Probe:** `git grep -c 'parents\[' -- tests` 4 → 1; `git grep -c 'Path(__file__)' -- tests`, summed, 5 → 0 or
  each left named; the `PYTHONPATH` join spelled 2 → 1; `pytest tests/rules` wall BASE → tip, not slower.

### 4. One word mints [row :1331]
- **The decision:** `security_world.py::_mint` goes; its 25 callers in 10 files (`test_admission_races` 3,
  `test_command_log` 2, `test_exhibit` 3, `test_feed_versions` 1, `test_host_tasks` 5, `test_landing` 2,
  `test_queued_grants` 1, `test_reaper` 2, `test_refusal` 1, `test_sign_in` 5) call `World(…).minted()`, or take
  `world` where the stores are the fact's own. If the 25 sites read worse than the alias did, say so and stop at
  the row's deletion (its re-test passes at BASE): readability outranks the count.
- **Probe:** `git grep -c "def _mint\b" -- tests` 1 → 0; `git grep -cE "\b_mint\(" -- tests`, summed, 26 → 0.

## Owns
The 16 `pytestmark` lines and those files' facts' parameters and decorators; `edges/conftest.py::{decl, held,
outer}` and their 31 parameter holders; `edges/identity_world.py::{_Declared, _Held, _Outer}`;
`security_world.py::_mint` and its 25 calls; the five checkout sites and the two `PYTHONPATH` joins;
`tests/CLAUDE.md` where a link makes it stale; the four rows.
**Shared files:** `docs/specs/code-debt-cleanup.md` by row (the sibling edits its own). `tests/world.py`,
`tests/conftest.py`, `tests/factories.py`: no chain running now names them; edit only the defs above.
**Never touch:** `tests/edges/test_read_model.py`, `promptpotter/infrastructure/store/{io,read_model}.py`
(`checkpoint-frames-bounded`); every other `promptpotter/**` and `scripts/**` path, `scripts/complexity_ledger.py`
BASELINE (`test_files` 140: no file is added or removed, so it holds), `behaviour_keys.json`, `landing_key.json`,
every generated file, `tests/journeys/**`, `pyproject.toml`, `.github/`, `.githooks/`.

## Proof
- **Required, same machine, three runs a side:** pytest's wall and its collected count, BASE and tip, with the
  command. Collected at the tip ≥ BASE; any drop is listed test by test with the fact that still covers it.
- **Per link:** its probe; link 1's planted break (edit, command, BASE verdict, tip verdict); `gate.py --changed` once.
- **The honest line, verbatim in the report:** "this chain moved pytest's wall by X s; the three runs spread Y s",
  then link 0's table: the suite's wall by setup, call and teardown, the children's wait, opens per fact by fixture.
- **At the tip:** full gate green; `gate.py --against 32ca67513`: every key, `WORLD` and each leg UNMOVED (no
  `promptpotter/` or `scripts/` line moved, so a move is a failed proof). `surface-ledger` not raised.
- **Windows, owed to the lander:** nothing platform-bound is added (no symlink, no rename of a held file, no mtime
  read). The desk's wall and peak are the lander's reading.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- 30 `tests/edges` files carry `pytestmark = usefixtures("served_home")`: the same shape, owned by no row.
- `optimizing_memory` is asked by decorator 91 times: a run's memory bound by hand where a door of the world binds it.
- `edges/test_tabular_ingest.py`'s 3 facts ask for no fixture: if link 0 reads them sending nothing, rules filed as edges.
- `own_home` builds `workspace()` for all 722 edges; 168 facts build it again through `built_stores`, 174 calls more inline.
- `world.py:27` imports `offline_world.child` as `child_line`: a second word.
- 16 basenames exist in both `rules/` and `edges/` (`test_run_stop.py`, `test_election.py`, …); no function name repeats.

## Next pass (by def; each needs link 0's number to be built)
1. **A child's cold import** [engine's]: the eight children's wait, summed; a cut if it passes 5% of the suite's
   wall, and then at the import (`promptpotter/`), or by `vanished`'s dead-run facts (`test_reaper.py:104, :106`,
   `test_exhibit.py:180` leave their block at once) reading one shared dead run through `world.adopt`: prove a
   copied home still reads RUNNING with no holder.
2. **An edge's fixed toll** [none]: `edge` → `own_home` → `workspace()` and `tmp_path`'s teardown; a cut if setup +
   teardown pass a third of the edges' wall or of their opens.
3. **A fact proven at two tiers** [none]: the 16 shared basenames, each edge read against its rule; a cut names the
   surviving fact and the edge's `--durations` line.
4. **`served_home` asked by its reader** [none]: the fixture that opens the client asks; 30 marks → 0.
5. **`test_read_model.py`'s mark and `parents[`** [none], after `checkpoint-frames-bounded` lands; **pytest beside
   the stack** [row :1269], on the desk after the exclusion: the lander's reading.

**Push:** `arc/tests-ask-what-they-read`. **Report** (`out/tests-ask-what-they-read-report`, ≤400 words): per link
the commit and `tests/` +added/−deleted; each probe before → after; **wall ×3 and collected count, BASE → tip**; of
133 facts how many ask what; the honest line; the planted break; names chosen; keys unmoved; gate. Appendices (no
limit): link 0's tables, Rows closed, Rows to file, Symptoms.
