# tests — Charter

**The default is no test.** The code runs without one; every test is lines and seconds each landing pays, so a
test exists only where nothing cheaper holds a loss. This charter binds every test in the repo: pytest and vitest
([`webapp/CLAUDE.md`](../webapp/CLAUDE.md) § Testing posture).

## When a test exists

1. **Its failure would be SILENT and UNRECOVERABLE.** There is no error and no visible symptom in normal use.
   - **Measurement:** paid measurement is lost, or a wrong number enters a decision or a filed record.
   - **Money:** money is misspent, under-held or misbilled on the filed bill. An over-hold refuses visibly, so it is
     not this loss.
   - **Trust:**
     - a leak across a tenant, past auth or past a prompt fence;
     - a privacy loss: a retention keeping what it must delete;
     - an audit line lost.
   - **Data:** data is dropped or corrupted at a landing step, an archive write or a crash right after a write.
   - **A wrong payload is sent:** a UI write sending a command body other than the one shown.
   - **A state the system can enter but no surface reports.** Its fix is the report first; a fact only if nothing
     can report it.
   - **Found in use and fixed there, so no test:**
     - a 500, a dead button, a wrong word, a moved shape;
     - a stale read, a destructive act behind a confirm;
     - anything a re-run fixes.
2. **Nothing cheaper holds it.** Try each rung in order. The first that holds the loss is the guard, and no test is
   written:
   1. **The type refuses the wrong state:** a model, a `Literal`, a parse at the door, or `tsc` over the generated
      served contract.
   2. **The server serves it.** A number, word or command body the webapp would derive is served by its one Python
      owner and read through the generated contract. The client derives nothing a fact would have to pin.
   3. **The owning module checks itself** at import or at its one choke point
      ([`application/CLAUDE.md`](../promptpotter/application/CLAUDE.md) § Registries complete at import). The guard
      of an admitted loss is pinned by ONE fact, never one per case. Without it, deleting the guard is green.
   4. **A gate check reads it:** `doc-claims`, `layering`, `definitions-open`, `optimizer-plugin`, `refusal-words`,
      `handler-tables`, `ts-types`, `served-values`, the behaviour keys and treatment digests, or `equals-main`
      (`gate.py --against`).
      - A new check is admitted where it replaces a class of facts, for example a lint.
      - `equals-main` names a decision that moved, never one that was wrong when it landed, so a pure decision whose
        wrong answer is silent stays a rules row.
   5. **A leg carries it.** `scripts/offline_run.py` runs every optimizer through its leg kinds, and the journeys
      hold their invariants (`journeys/served_leg.py::INVARIANTS`: what is served equals what is filed).
      - Only a leg that exists today counts. A missing scenario becomes a leg knob, never a pytest walk, and the fact
        it would replace stays until the knob lands.
      - An invariant cannot judge the function it calls. So an oracle the invariants call, and a statistical function
        the loop decides on, each keep one known-answer table.
3. **Then it gets one fact, at the lowest tier that can state it:** a row in a table that already exists, or one
   edge fact per door per loss. A rule is stated at one tier, never two. A case is a row, never a function.

**Never a reason for a test:**
- reverting the fix fails it;
- it was red at base;
- a review asked for it;
- it covers a branch;
- it pins a wording or a shape;
- it is cheap.

A fix holds its finding by the code's shape first: the wrong state made unrepresentable, the check at its choke
point.

**A change that replaces a mechanism deletes the facts that pinned it, in the same commit**, and a fact whose loss
a rung above now holds goes when found. Test lines and facts are counted beside the package's
(`scripts/complexity_ledger.py` rows `test_lines` and `test_facts`). A raise names its admitted loss in its commit
body.

## The holdout: the change's author never writes its judge

The judge of every change is a holdout (operator, 2026-12-12: "we really want these things to be unbiased"). The
journeys (`tests/journeys/`, `served_leg.py::INVARIANTS`), the scenarios `scripts/offline_run.py` runs (its `Leg`
rows and their knobs) and `equals-main` make it up. A change to the code never edits what they assert or which
scenario they run.

- **A code change that breaks the judge stops and reports.** It never edits the judge to pass.
- **Only how the judge reaches the code moves with it:** an import or a renamed call. The commit body names each
  such hunk.
- **A new or changed scenario or invariant is its own change**, briefed, written and reviewed apart from the code
  it judges, so the code meets a judge it did not write.
  - It lands first where it holds on the code as it stands.
  - Where it needs the code (a knob the code adds, an invariant red at base), it is written first and frozen on its
    own branch. The code chain is based on that branch, and the lander checks the chain left it byte-for-byte.
- **A suite cut is a holdout change too**, run on its own and never inside a code chain. Since the cut of 2026-12-12,
  every surviving fact is admitted, so a chain deletes only the facts its brief's census lists, never one it meets.
- **The lander checks it:** `git diff --stat <base> <arc> -- tests/journeys scripts/offline_run.py scripts/gatehouse
  scripts/gate.py` shows only the named hunks.

- **Coupling in the assertion → delete; coupling in the setup → rewire** onto the tier below. A renamed or restructured contract gets a fresh test; never port assertions.
- **"This change moves no decision" is not a test**: prove it with the offline run ([`offline-run.md`](../docs/developer/offline-run.md)).

## Three tiers: an admitted fact lives in one

| tier | the fact | where | its shape |
|---|---|---|---|
| **Rules** | a decision whose wrong answer is silent and which no leg reaches | `tests/rules/test_<path>.py` | a table: rows of input → expected, one function per rule; no fixture at all: no home, no network, no event loop |
| **Journeys** | the loop's invariants over the REAL optimizers | `tests/journeys/test_<subject>.py` over the legs `scripts/offline_run.py` builds (the gate's `offline-run`), run by its `journeys` | a fact per invariant over a stored leg's dir (`journeys/conftest.py::legs`): press 1 against `PRESS`, straight against paused-and-resumed, interrupted, unhealed, healed, served against filed; a fact reading a sibling names it |
| **Edges** | a loss at a door or on disk: landing steps, the archive's writes, money at admission, auth and tenancy, OS locks across processes | `tests/edges/test_<path>.py` on the `world` fixture | through the production door, one fact per door per loss |

- **A tier is selected by its directory**: `pytest tests/rules` runs every rule in about 3 s. An edge takes its network and its home from `edges/conftest.py::edge`; a rule asks for nothing, so one that needs a home or a send is an edge.
- **An admitted fact whose rule is reachable only through a walk exposes that rule** in production as its own function, never a test seam. `optimizers/row_policy.py::send_rows` is the model: pure, so its facts are a table.
- **A journey is never replayed by hand in pytest.** No fake race, no hand-driven `run_walks`, no hand-seated cycle: an invariant of the walk is a leg, every optimizer at once. A fact a leg cannot carry yet is a leg added (`scripts/offline_run.py::Knobs`), never a pytest stand-in.
- **An edge reads what the world ran.** A cycle a fact walks opens through run init's door, `edges/factories.py::opened_round`, the backend answering what the fact declares (`FakeBackend.answers`) on the graph it declares (`FakeBackend.nodes`), an L4 outer's on its inner campaigns (`edges/factories.py::l4_panel`); no fact seats a cycle by hand; `factories.py` keeps only builders of values no door produces.

## The world (`tests/world.py`)

- `world` (fixture): `World(stores, net, scratch)` — the fact's stores at its own data root (`own_home`, which binds its account, so a fact that never sends asks for no `offline`), the network answered by `scripts/offline_world.py` (`offline`).
- `await world.campaign(optimizer="potter", rounds=1, rows=40, step_rounds=None, knobs=None, budget=None) -> Ran`: a fresh campaign minted and run through `embedded_run.py::run_campaign` on the offline run's script (`ByCallIdentity`, `FakeBackend`, `synthetic_rows`); `step_rounds` pauses at that boundary, `budget` cuts it.
- `await world.resume(hop, step_rounds=None) -> Ran`: the same entry, resuming.
- `await world.fork(hop, round, **ForkCyclePayload) -> Ran`: a fork through the `fork_cycle` command door, run inline.
- `await world.minted(rows=40, config=None) -> CycleHop`: a potter campaign minted as `run_campaign` mints it (`initialization/mint.py::mint`), no round run, no job admitted (~50 ms): for a fact reading what a mint writes. A fact needing the origin measured takes `campaign(rounds=0)` (~0.3 s).
- `async with world.vanished() as hop`: a run walked in a child process, its hop yielded while the child holds it parked, killed on leaving. The kill's exit is the hold's release everywhere but Windows, which releases a killed process's token late: only there (`sys.platform`) does `vanished` wait on the hold, and elsewhere a hold outliving the exit fails at once.
- `async with world.opened(rows=40, connector=None) as session`: the real opening (`init_services` → `laid_session` → `mint` → `arm_diagnostic_scoring`), for a fact measuring one cell outside a run; `connector` enters `served_by`.
- `with world.served_by(connector)`: the dataset served as a plugin's is, for a `campaign`, `resume` or `opened` inside it (`world.py::serving` lays it in the connector table, the family names it; a graph other than the family's lays its nodes on the family's model and ships no origin); an in-process one declares the world's graph (`pipeline_declaration=world.net.backend.declared`).
- `with world.family() as held`: the world's dataset family, edited as an operator edits a definition (an observation mapping, a node).
- **A run several facts read is run once**: a module-scoped fixture (session-scoped in `edges/conftest.py` where several files read it) returns `world.py::shared_run(tmp_path_factory, act)` (a `Shared`), and a fact that writes takes `world.adopt(shared)`, its own copy of that home (~25 ms) whose script the network answers, so it may rewind, fork or resume it; a fact or fixture that only reads takes `with shared.reading() as stores`, in place (no copy), never a re-pointed `PROMPTPOTTER_HOME`: a read that wrote fails at its exit (each file's size and write time, before and after). **Its fixture's line states the run's cost per module** (`~1.5 s once, ~25 ms a fact`). The process's cold start (its first imports and its landing) is `conftest.py::cold_start`'s, a session fixture measuring an origin through the entry that lands, beside the children: no fact or shared run pays it.
- **One run per shape, the fewest rows and rounds its facts need**, built `on=` the run it extends; a world no fact reads beside another is a run of its own:

  | run | where | shape | once | facts |
  |---|---|---|---|---|
  | `line` | `edges/conftest.py` | potter, 2 rounds, 32 rows (28 starve the index refresh, 24 its elections) | ~1.7 s | 6, 7 through the run on it |
  | `displaced` | `edges/conftest.py` | on `line`: a rewind fork at 2 that walks rounds 2 and 3 | ~1.3 s | 1 |
  | `refused_mid_walk` | `edges/test_closed_rounds.py` | CAPO on 32 rows paused after its origin, pressed 4 cells abreast, resumed and refused for credit with calls out | ~1.0 s | 1 |
  | `l4_outer` | `edges/test_inner_tasks.py` | an L4 outer over a potter and a CAPO seat (`l4_panel`) opened through `opened_round`, making its origin cells' transcripts as the cycle that bought them reads them | ~1.8 s | 1 |
- `Ran.session`, `Ran.result`, `Ran.hop`; `world.ledger(hop)`, `world.records(hop)`; `world.net` is the `Router` (`net.backend.faults`, `net.llm.sent`, `net.rates`).
- Its teardown is the fixtures': `offline` restores the network and asserts nothing went unrouted, `own_home`'s tree goes with `tmp_path`.

## Budget per test

- **≤ 60 lines**, a table included; a file's helpers count against its tests.
- **≤ 2 s** wall (the step-homes walk aside, § Step homes), a world campaign included (one round on 40 rows runs in ~3 s: share it through a fixture, never re-run it per fact).
- **≤ 2 MB** left in the process after it: nothing it imports or caches outlives it.
- **An extra (dspy, …) is never imported into the suite's process**: it is tested where it runs, in an offline leg or a child process. A child-process test runs early, or the parent is small when it does.
- **A child that sends is spawned by `scripts/offline_world.py::child`**: its code runs in the world (`world`, its `Router`), and a send no route answered fails the child at its exit.

## Shape

- **`python scripts/gate.py --only pytest`** runs the suite; under `--changed`, a move confined to the suite's own files runs only the test files reading one (`scripts/gatehouse/python_tools.py::moved_tests`): each moved test, every test importing a moved file by name, and every test under each `conftest.py` that imports it (a moved conftest included), never the step-homes walk (§ Step homes). A helper nothing imports by name runs the whole suite, as any production move does. A fact lands in its tier's directory, in the file named for the production path it proves (`edges/test_reaper.py` serves `application/jobs/reaper.py`), its docstring naming that path; no file is filed by area. A subject that grows into one of its own becomes its own file. **A file stays under ~800 lines.**
- **One helper per idea across files**: a helper several files of one area share lives in that tier's `<area>_world.py` (edges) or `<area>_values.py` (rules), a fixture several edge files read in `edges/conftest.py` (session-scoped where it runs a world); a builder several areas' edges share in `edges/factories.py`, one both tiers use in `factories.py`; a builder one test file calls lives in that file.
- **One function per independent fact**, named as the fact; a table of values is a `for` inside it. <!-- probe: git grep -cE "parametrize" -- tests/*.py == 0 -->
- **A journey stays one function only where each step's state is the next step's input**, and one line above it names that dependency.
- **Setup two facts share is a fixture or a `_helper` in the module**, never a frozen file (a step home, below, is the one exception). A fact never leans on state another fact left: it builds that state itself.

## Step homes

**A landing step is proven on a home the code at the key it leaves wrote**: `edges/step_homes/<key>/`, filed by that landing key and carrying the stamp a landing writes at it (`jobs/.landed-schema`; a home with none fails by name), landed by `edges/test_step_homes.py` through the defs `land-data` runs (`landing.py::pending_steps`, `walked_and_read`): it loads, and a second walk counts nothing and moves no byte. The walk runs as the gate's own `step-homes` check, keyed on what it reads (`scripts/gatehouse/python_tools.py::STEP_HOMES_READS`), out of the suite's key, run and budget: its wall is [`gate-readings.md`](../docs/operations/gate-readings.md)'s, not the 2 s a test. A step reshaping a key the archive's cold tier holds bites on the home holding a cold file. Every step with a translator from the oldest home's key on must count something over some home, so every later L-chain owes one where none bites: check out the commit at the key its step leaves, run the world there, and commit the smallest tree the step reads, bytes untouched after. A home may stand at the key the code is at, before any step leaves it: it walks no step and loads, and the next L-chain's step then bites on a home its author did not write. A step's own facts keep only what it translates TO.

## Structural invariants live in production, not tests

**A wiring or shape guarantee becomes a check in the module owning the registry** (the accessor that completes it, a model's class definition, or import time for a table built there: [`application/CLAUDE.md`](../promptpotter/application/CLAUDE.md) § Registries complete at import), never a repo-wide scan or a pinned test. `OptimizerResponseModel` refuses an id list opening before its fields; `select_optimizer` refuses a reply layout out of its schema's order. A guard at one choke point is tested once.

## Mocks, fixtures, builders

- No pytest-mock: `monkeypatch`, stdlib `unittest.mock` when needed. <!-- probe: git grep -cE "mocker" -- tests/*.py == 0 -->
- **Every network edge is answered by `scripts/offline_world.py`** (the `offline` fixture); never a stub client or a patched `get_llm_client`. <!-- probe: git grep -cE "setattr\(.*get_llm_client" -- tests/*.py == 0 -->
- **Never fake a strict model** with a `SimpleNamespace` (it survives a field rename with every gate green); build the real model via `factories.py`, adding a parameter, never a builder an existing one can express.
- **A spy on a process global (`os`, `shutil`, `time`) stands for the act it measures alone** (`with monkeypatch.context()`) and passes the real signature through (`*args, **kwargs`): the fixture's `monkeypatch` is undone after pytest's `tmp_path` cleanup, whose POSIX walk opens by `dir_fd`. <!-- probe: git grep -cE "monkeypatch\.setattr\((os|shutil|time)," -- tests/*.py == 0 -->
- **No test waits on the wall clock** (`edges/factories.py::on_jumping_clock`); bound a thread race by an event the writer sets. <!-- probe: git grep -cE "time\.sleep\(" -- tests/*.py == 0 -->
- **`measurement` stamps an `objective` that DIVERGES from `fitness`, deliberately**: pass `objective=fitness` where a test means them equal. No frozen cycle fixtures, on either side ([`webapp/CLAUDE.md`](../webapp/CLAUDE.md) § Testing posture).
