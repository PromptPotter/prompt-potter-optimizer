# r23e-resolution-rows: R23's last row. An L4 panel resolves its cells with no row read; the gate opens it whole; the backend's half stands, named

## What stands (measured at `f57e41520`, 2026-12-12; the ledger's table is stale)
The table row (`docs/specs/code-debt-cleanup.md:43`) says OPEN, 9 rows, "decision: a cycleless log's scorer", keys
"B unv.". The section under it (`:387–396`) says 1 row, and the tree agrees. Each of the nine Re-tests, run:

| Row (as filed at `6de8d68f0`) | Re-test, run at `f57e41520` | Verdict |
|---|---|---|
| A run's routes are assembled twice… | `optimizer_manifest.py::_stamps` (`:803–806`) stamps manifest files alone; `preflight.py::unpriced_routes`, `_unlisted_refusal` both read `Resolution.routes` | CLOSED |
| A scorer's proof is a property read's side effect | `git grep -c "noqa: B018" -- promptpotter` prints nothing | CLOSED |
| A log's scope is said twice | no `assert hop is not None` in `views/measurement_log.py` | CLOSED |
| A readout's stop digest reads the pre-lock resolution | `views/readout.py::_stop_digest` (`:299`) reads `cycle_config(stores, at)` | CLOSED |
| The origin proof reads no served graph | `tests/edges/test_landing_steps.py::test_an_origin_is_proven_on_the_graph_its_dataset_last_resolved_on` green | CLOSED |
| The free fence asks for every provider… | `tests/edges/test_host_coupon.py::test_a_task_keying_its_own_sends_is_fenced_by_the_providers_its_nodes_name` green | CLOSED |
| A resume's defaults drift warns by part, not leaf | `tests/edges/test_wiring.py::test_a_resume_over_moved_defaults_names_each_laid_leaf_that_moved_and_reads_an_unfiled_mint_unknown` green | CLOSED |
| mint pays the decomposition itself… | `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` prints nothing | CLOSED |
| **A shipped definition whose graph is not its own opens only to its config** | the check's probe, run directly (below): 21 `short` lines | **STANDS** |

**The decision the table still asks is built** (`2c70a3f1c`, r23b B1 + r23c; `views/measurement_log.py::_campaign_made`,
`_dataset_makers`; `tests/edges/test_measurement_log.py`, 5 facts green): a log with no cycle grades each
measurement under the criterion of the campaign that bought it; one no campaign claims, or whose campaign's
ledger is unreadable, is served UNGRADED, counted and named; campaigns locked on two criteria refuse
(`log_criteria_differ`). Reason: a criterion nobody resolved for a measurement is unknown, never the definition's
by default. Dropped: grading the whole log under the definition's scorer (a default over the unobserved). You
rebuild none of it; your ledger hunk drops the cell.

## House rules
**BASE:** `origin/release/next`. Every file:line, count and key below was read at tree `f57e41520` (2026-12-12):
recount every one in your census at your base. `briefs/common.md` binds you; where it differs, this brief wins.
**It differs on data:** no wipe and no step: this chain reshapes no file on disk.
**WAITS-ON (content checks on your base, never a sha: history may be regrouped; each false one stops you):**
- `git grep -c "opened_bank" -- promptpotter/application/inner/tasks.py` prints 3 (import, the call in
  `resolve_cells`, `_overrun_split`'s docstring). 0 means half (a) landed: say so, build link 2 alone.
- `git grep -q "partition: BankPartition" -- promptpotter/application/initialization/mint.py` (the plan holds its cut).
- `git grep -c "short " -- scripts/gatehouse/definitions_open.py` prints 2.
- `git ls-files research/datasets/bbh-dyck promptpotter/assets/datasets/bbh-dyck | wc -l` prints 0 (no shipped
  tier holds `bbh-dyck`). Non-zero: `dyck/` stays, link 2 deletes nothing, say so.
**Keys that move: NONE.** No behaviour key (`assets/behaviour_keys.json`: world `5`; potter `15cec4a9a346ea1c`,
capo `d60494beb5ef3af1`, capo-pobb `d1ee8a76e7548dac`, gepa `7388a61ecd16a781`, levi `9a14d5c1888471d6`; estimator
`5e25d915b12090a7`), no `WORLD`, no treatment digest, cell address, bank cut, decision or request, and not the
landing key (`03f23c97cd1c9e0c`). **A moved one is a bug, never a regeneration.** Why none, checked, not assumed:
- the fingerprints hash member packages' code and their traces (`optimizer_contract.py:659–672`); no file under
  `optimizers/**`, the toolkit or `variation/` is yours;
- `domain/bench.py::partition_bank` changes the TYPE of its three raises alone (link 1): no rank, no side of
  the split, no row moves, and a leg that cut its bank at base cuts the same one at the tip;
- `cell_key` (`spawn.py:224`) reads the plan's cycle id, rounds, treatment digest and scoring revisions: untouched;
- the L4 leg seats its banks before it runs (`scripts/offline_run.py::stand_in_fetch :416–421` records each
  benchmark's cut; `run_l4 :1230`), so `resolve_cells`' `opened_bank` reads a held cut there and sends nothing:
  removing that read moves no request and no write in a leg;
- the table's "B unv." was `optimizer_manifest.py::_select`'s, which the landed chains closed with every key
  standing (`2c70a3f1c`'s body) and which you do not open.
**ROOT (R23, the ledger's heading):** One `Resolution` reads a run: its scorer's proof, its route roster, its
served graph, its laid leaves.
**ROWS IT DISSOLVES (one row, cut to its open half; text and Re-test at your base, ledger § R23):**
- **A shipped definition whose graph is not its own opens only to its config**, half (a), the 12 L4 definitions:
  CLOSED by links 1 + 2.
**WHAT STAYS OPEN, said in the ledger in your last commit:**
- R23, the same row cut to half (b): the 9 definitions on a serving connector (all `termnorm`) open to their
  config. It **cannot close in this tree** (§ The backend's half): the graph is the backend's, in another repo,
  and unknown offline. It stays under R23, same title, with that reason (as `r23-one-resolution` decided: "build
  (a), leave (b) standing under this root"). R23 is PARTLY, 1 row, after you. Not re-homed, not re-filed.
- R02's six rows are not yours (none lies in a def you own; `store/io.py::stamp`, `storage_report.py`,
  `money_fold.py`, `cycle_reads.py`, `evidence/read.py` are untouched): its "rides the first link that opens
  `inner/`" (`:34`, `:163`) is left exactly as it reads, and your report says you opened two defs of `inner/`
  and were not that link, and that the sentence was already false at base (`6053a7887`, `9a8d263e0`,
  `3570eedec` each touched `inner/`). Why they do not ride: their key is L (a filed owner is a step) and this
  chain moves none.
**You file NO new ledger row and no new fork:** what you cannot close stops the chain on a pushed green prefix
and is said in the report, under R23.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call, no hub fetch.**
**THE BAR:** readability first. **Model:** Opus. Every design decision is made below; where the tree contradicts
one, stop on the green prefix and say which, never redesign. **A chain that cannot make a link's fact green stops there.**

**The first chain is both links, in order.** Link 1 lands green alone (the check still prints its 21 `short`
lines: it never asks for the panel). Link 2 needs link 1.

## The probe (the row's Re-test, run the only way that measures it)
`gate.py --only definitions-open` answers "unchanged since green" from the leg store and prints no line, so it
cannot say the row stands. Run the check's own probe in an empty home (run as written at `f57e41520`: 4 `opened`,
21 `short`):
```bash
H=$(mktemp -d); PROMPTPOTTER_HOME=$H PROMPTPOTTER_ENV_FILE=$H/.env python -X utf8 -c \
 "import sys; sys.path.insert(0,'scripts'); from gatehouse.definitions_open import _PROBE; exec(compile(_PROBE,'<probe>','exec'),{'__name__':'__main__'})"
```
| line | at `f57e41520` | target |
|---|---|---|
| `opened` | 4 (`nemo-gym-reasoning-gym/*`, harbor) | 15 (the 4, and 11 `promptpotter-self/*`) |
| `short … its graph derives from its panel` | 12 (`promptpotter-self/*`) | 0, and the line's text is gone from the file |
| `short … its graph is its backend's` | 9 (all `connector: termnorm`) | 9, unchanged |
| `refused` | 0 | 0 |
| lines | 25 | 24 (`dyck` deleted) |
**Measured for the target, on the desk, with the bank read stubbed out of `resolve_cells`** (`tasks.opened_bank`
and `tasks._overrun_split` patched in a scratch copy of the probe, `experiment_outside_run` handed to
`served_pipeline`): 11 of the 12 open whole, less their bank (5 nodes each); `promptpotter-self/dyck` refuses
(`seat(s) bbh-dyck/seed-0 … measure 'bbh-dyck', which no tier this account reads holds`); `datasets` not
imported, 978 modules, 0 files written in the home, 0.5 s. The 4 harbor definitions open the same through
`experiment_outside_run` (their panel resolve dials nothing). That is your target; reproduce it, do not trust it.

## Link 1 [no key]. A panel's cells resolve with no row read; the overrun is the seat's plan's
- **Wrong:** `inner/tasks.py::InnerTasks.resolve_cells` (`:107–142`) resolves what an L4 outer's graph and
  identity derive from (each seat dataset's definition, its laid config, its selected optimizer: no row among
  them) and, in the same loop, CUTS each seat's bank (`:134`, `opened_bank(stores, dataset)`: a hub fetch and a
  recorded cut) only so `_overrun_split` (`:237–255`) can size the search split with a second `partition_bank`
  of its own ("a bank not cut yet is cut here, as the seat's own init would", `:240`). So every reader of the
  panel pays a row read and inherits a bank's refusal: the gate's check, a draft's `source_served`
  (`pipeline_resolve.py:306–309`), the nested preflight (`preflight.py:333`), a listing's `held_bank`
  (`loaders.py:293`). Two facts are tangled: *what the cells are* (declared) and *whether a seat's draws fit its
  bank* (measured, on rows).
- **The decision:**
  - `resolve_cells` reads no row. It keeps the name resolution, `_laid`, `select_optimizer`, the outer-dataset
    refusal and `_unreadable_geometry` (`:226–234`: rounds, `dataset_split.bench`, `bench_trigger`, all declared).
    Line `:134`'s `_overrun_split(...)` half goes, with the imports nothing else reads (`:11` `opened_bank`,
    `:21` `partition_bank`, `Bank` of `:20`).
  - **The overrun is asked where the seat's plan is resolved over its rows, off the cut the plan already made:**
    `inner/spawn.py::panel_rows` (`:211–226`), which opens each seat dataset's session, reads its rows and calls
    `resolve_cycle_plan` per seat ("a refusal any seat owes refuses before the outer mints", its docstring).
    `_overrun_split` stays in `inner/tasks.py` (`l4.md`, `optimizer_contract.py:807`, `family.yaml`, a test
    comment and seven definitions cite it there). Its signature is
    `_overrun_split(laid: CampaignConfig, selected: ManifestSelection, search: int) -> str | None`;
    `panel_rows` calls it with `plan.cycle.config`, `plan.session.optimizer` and `len(plan.partition.search)`.
    It cuts nothing. `panel_rows` raises the same `OperatorInputError` (`pipeline_config_invalid`), its
    sentence verbatim as today's: ``f"the panel's `inner_campaign` over {name!r} {refused}"``. Ask it on every
    seat, in the loop that plans it (no first-seat state; `seat_layer` lays none of `sp_budget_origin`, rounds
    or the split, so the seats of one dataset answer alike).
  - **The "opens on a bank its split cannot cut" arm goes** (`:245–248`) with the second cut, **and the cut
    types its own refusal.** That arm relabelled `partition_bank`'s `ValueError` only for a seat whose sampler
    reads unseen rows and lays rounds; every other seat (a capo seat today) meets that `ValueError` bare, from
    its own plan in `panel_rows` (`mint.py::runnable_partition :105`), and nothing types it at a launch door:
    `wiring.py::session_bank :108` catches `KeyError, TypeError, AttributeError, IndexError` alone (its comment
    at `:109` is false for a launch), a job's untyped end is filed `internal_error`
    (`jobs/registry.py:364`), a command's keeps no refusal (`commands/dispatcher.py:255`), REST serves a 500
    (`main.py:236`); `datasets/startability.py:117` and `views/measurement_log.py:196` guard `held_bank` in a
    read, never the cut. So without a type the tip would serve `internal_error` where base served
    `pipeline_config_invalid` (`tasks.py:247`). The root, built in this link:
    `domain/bench.py::partition_bank`'s three raises (`:88, :95, :102`) raise
    `OperatorInputError(<the same sentence>, code="pipeline_config_invalid")` (domain already raises it:
    `campaign_config.py:509`). Every caller then serves it typed with no edit of its own: `mint.py:105`,
    `head_to_head_price.py:161`, `ingest.py:97`, `pipeline_responses.py:375`. Write no wrapper at any of them
    and none in `panel_rows`. `tests/rules/test_bench.py:83` asserts the type and its code. Report the code an
    L4 launch on an uncuttable seat bank is served at base (`pipeline_config_invalid`, `tasks.py:247`) and at
    the tip (the same, from the cut).
  - **Why this, not a declared count** (dropped, one line): a `rows:` on a definition's `source:` would let the
    geometry be checked offline, but it is a second copy of a fact the bank measures, and a search split sized
    from a number nobody cut is a default over the unobserved; `DatasetSplit` (`domain/bench.py:31`) declares
    `bench` and `demo`, never a total.
- **What moves, decided, said in the commit body:** the overrun refusal leaves the three reads that open no
  session (a draft's `source_served`, the nested preflight, a listing's `held_bank`), which no longer cut a bank.
  So a draft or a listing of an L4 definition whose seat overruns says nothing of it until Start refuses.
  Reason: whether a seat's draws fit is unknown until its rows are read, and a read that opens no session reads
  none. It stands on every session open, before any mint: `wiring.py::_session` (`:144–167`) reads the panel
  and builds the bank through `session_bank` → `extract_experiment` = `panel_rows` in one call, at a fresh
  launch, a resume and `head_to_head_price.py:142–145` alike. That is below all five entry points; no adapter changes.
  Start refuses before any paid call: the session opens inside `open_source`, before `framing_paid`
  (`launching.py:300–311`).
- **Three orderings move, said in the commit body:**
  1. a check-in Start of an overrunning L4 draft is accepted and its job ends refused (was the command's own
     refusal: `launching.py:597` → `_checkin_served :583` → `source_served`);
  2. a `new` refuses after `admit_alone` (`launching.py:509`), its hold released (was before it, in
     `refuse_unreachable :508`);
  3. `campaign_acts.py:186–192`'s pre-check ("no turn is bought on what run init refuses") no longer sees an
     overrun.
  **In your census say whether a `DatasetBasis` draft on an `owns_panel` definition can owe a paid check-in
  turn** (`ingest.py:101` mints the basis; `startability.py::checkin_bank`, `DraftFile.resolver_owed`). If it
  can, a turn could be bought on a draft Start refuses: stop before committing link 1 (push `wip/` only) and
  say so. If it cannot, say which refusal stops it, with its file:line, and build on.
- **Holders by def (recount):** `inner/tasks.py`: `resolve_cells :107–142`, `_overrun_split :237–255`, imports
  `:11, :20, :21`; `inner/spawn.py::panel_rows :211–226` (its import of `tasks`, `:20`);
  `domain/bench.py::partition_bank :77–111` (its three raises; the file's other five `raise ValueError` are not
  yours) and its import of `OperatorInputError`. Read, not edited unless
  a docstring you made stale: `ResolvedInnerPanel.read :198–203`, `.resolved :205–209`, `spawn.py::_inner_cells
  :371–377`, `session.py::inner_spawn_of :282`, `authored.py::dataset_experiment :409–417`, `loaders.py::held_bank
  :288–302` (its "raises as it would at that build" stays true of an unreadable panel; re-read it),
  `optimizer_contract.py:807` (cites `_overrun_split` by path: stays). **Direct callers in tests, each of which
  may have leaned on the resolve having cut and recorded a seat's bank; run each at base and after:**
  `tests/edges/test_mint.py:221, :241, :275, :336`; `tests/edges/test_inner_tasks.py:102, :238`;
  `tests/edges/test_search_point.py:257`; `tests/rules/test_inner_tasks.py:41, :52, :64`;
  `tests/rules/test_optimizer_members.py:26, :60–70`; `tests/rules/identity_values.py:18` (a comment: stays).
  One that moves is re-seated on the door that now cuts the bank (the seat's session), never patched to cut it
  by hand. `tests/rules/test_inner_tasks.py` is `r29c`'s: read and run, never edited; if one of its three moves,
  stop and say which. The one test that expects the cut's `ValueError` is `tests/rules/test_bench.py:83`
  (recount: no `except ValueError` in `promptpotter/` guards a call of `partition_bank`, and no other test
  matches the cut's sentences); another you find is fixed by its one line and named in the report.
  Docs, each re-read against the code and edited only where false: `docs/concepts/l4.md:29–30`
  ("resolve refuses a seat whose origin and rounds draw past its search split": true of the seat's plan
  resolve; name `spawn.py::panel_rows` if the sentence now misleads), `:114–115` (untouched: the depth refusal
  stays in `resolve_cells`); `research/datasets/promptpotter-self/family.yaml:133–134` (a comment; "on the bank
  the seat opens on" stays true). The `REFUSED by resolve` descriptions are not edited.
- **Facts (tests/CLAUDE.md: three tiers; each red at base, green at the tip, or said why it cannot be red):**
  - Rule: `tests/rules/test_optimizer_members.py::test_an_l4_seat_whose_draws_overrun_its_search_split_is_refused`
    keeps its three cases on the new signature (search 150 of a 250-row bank less 100): potter 4 rounds fits,
    5 refuses, capo 5 fits. The rule is pure; it builds no bank.
  - Rule: `tests/rules/test_bench.py:83` reads `pytest.raises(OperatorInputError)` and asserts its code
    `pipeline_config_invalid` (red at base: a bare `ValueError`). That one line; the fact around it stands.
  - Edge, one fact, in `tests/edges/test_inner_tasks.py`, with the doors that exist:
    `edges/factories.py::l4_panel` (`:287`, read, never edited) installs the mixed panel and `opened_round(..., dataset=<the L4 panel>, bank=…)` opens it through run init. The potter seat
    draws 4 + 2 × 3 rows (`identity_values.py:18`), so a bank whose search split holds fewer than 10 rows and
    at least one round's panel overruns without tripping `search_split_below_round` first. The fact: that init
    refuses `pipeline_config_invalid` naming the seat's dataset, with no outer cycle and no inner campaign
    minted. It is green at base too, through the old site (the refusal had no door fact, only the rule): say
    so. If the existing doors cannot size that bank, write no fact and no world door (`tests/world.py` is
    R29's): say plainly that the new call site is covered by the rule and by the `pin` leg passing through it.
- **Probe:** `git grep -c "opened_bank\|partition_bank" -- promptpotter/application/inner/` 5 (all in
  `tasks.py`) → 0; `partition_bank`'s body holds no `raise ValueError` (3 → 0, read in the def: the file's
  count goes 8 → 5); the probe table above unchanged by this link (25 lines, 21 `short`); `gate.py --changed`.

## Link 2 [no key]. The gate opens every definition whose graph this tree holds
- **Wrong:** `scripts/gatehouse/definitions_open.py::_PROBE`'s `opened` (`:21–31`) stops an `owns_panel`
  connector with a `pipeline_declaration` at its config (`:26–27`) and hands `experiment=None` to
  `served_pipeline` (`:28`), because the panel resolve read rows. After link 1 it reads none.
- **The decision (this def is inside R30's directory; the row's Re-test cannot move without it; you edit this
  one file, nothing else under `scripts/gatehouse/`):**
  - `:26–27` go. `:28` hands `experiment_outside_run(stores, definition)` (add it to `:15`'s import, which
    holds `merge_outside_run, served_pipeline` alone at base) to
    `served_pipeline`, for every connector that serves no pipeline: the L4 12 and the harbor 4 take one path.
  - `:24–25` stay, byte-equal: a `serves_pipeline` connector's graph is its backend's, **unknown offline, never
    a stand-in**. The check prints the depth it reached and never calls it opened.
  - The stop line is still the first row read. `:10`'s comment loses "no panel resolve (`dataset_experiment`)"
    (the resolve is inside the line now); the module docstring (`:1–3`) is re-read. The `datasets` guard
    (`refused (the check): it imported datasets`) is the proof no row was read: it must stay silent.
  - **`research/datasets/promptpotter-self/dyck/` is deleted** (its one file, 40 lines; decided by the
    operator: its seats name a dataset no shipped tier holds). **What a home holding a campaign minted from it
    reads after you:** `startability.py::campaign_dataset :63` raises `DatasetAccessError`, a typed 404, at its
    start, fork and resume (`launching.py:363, :385, :410, :643`; `scoring_scope.py:86`). No file changes
    shape, the landing reads tenant-tier definitions alone (`landing.py::_start_why :497–513`), so no step is
    needed and no landing refuses: build none. **`CHANGELOG.md` § [Unreleased] › Changed gains one line, this
    commit**, in a user's plain words: the research definition `promptpotter-self/dyck` is removed (its seats
    named `bbh-dyck`, which no shipped tier holds); a campaign already minted from it answers "dataset not
    found" at start, fork and resume, and its filed cycles are untouched. Its seats measure
    `bbh-dyck`, which no shipped tier holds at base (`git ls-files` above; `git log --diff-filter=AD --
    '*bbh-dyck/*'` is empty), and its own description says so ("REFUSED by resolve…: no tier holds a `bbh-dyck`
    definition"). It printed `short` only because the check stopped before its seats; opened as far as the
    others it prints `refused`, which is the check doing its job, and it fails the gate. Its holders:
    `research/datasets/CLAUDE.md:14` (the clause "`dyck/` the positive control on `bbh-dyck`,") and
    `research/datasets/promptpotter-self/README.md:11–12` (the `dyck/` sentence). Not edited:
    `docs/research/benchmarks.md` and `docs/specs/roadmap.md` (they cite the banked `bbh-dyck` runs, which
    stand as history), the "dyck dead-seed-0" comments in `sort/` and `multistep/`. Dropped: shipping a
    `research/datasets/bbh-dyck/` (no tree holds the cut its banked cells measured; a re-invented one is another
    instrument under the same name).
  - **The seven other `REFUSED by resolve` definitions stay, untouched** (`dev`, `multistep`, `multistep-wide`,
    `run`, `sort`, `sort-wide`, `wide`): each opens whole, less its bank; its refusal is its bank's (700 rows a
    seat against 250 or 600 held) and fires at the bank's build, which the check does not reach by design.
    Their fate is not this root's and nothing is filed for it.
- **Docs, this commit:** `research/datasets/CLAUDE.md:9–10` ("an L4 one to its config only" → the truth: an L4
  one whole, less its seats' banks; a served backend's to its config); `research/datasets/CLAUDE.md:14`'s
  "every member above them is refused by resolve there" → "refused at run init there" (link 1 made it false:
  the panel resolve no longer refuses an overrun; the seven descriptions stay as they read);
  `docs/operations/datasets.md:73` re-read.
- **Ledger, this commit (two hunks, each named in the body):**
  1. § R23 (`:387–396`). The header line reads: `Lane C, first · **PARTLY** · probe: the check's probe, run
     directly in an empty home, prints 9 `short` lines (all `termnorm`); 1 row stands · keys: none (moved none) ·
     files: `connectors/protocol.py::serves_pipeline`, `pipeline_resolve.py::served_pipeline`,
     `scripts/gatehouse/definitions_open.py`.` The row, same title, cut to its open half:
     `- **A shipped definition whose graph is not its own opens only to its config** (#100 desk proof, 12-09; its
     L4 half closed by r23e): the gate's `definitions-open` opens a `serves_pipeline` connector's definition to
     its config alone (9, all `termnorm`): its graph is its backend's, read live from `GET /pipeline`, unknown
     offline, never a stand-in or a recording kept here. Root: a serving connector ships the schema it serves;
     the schema lives in the backend's repo, so this tree cannot close it alone. **Re-test:** the check's probe
     (`definitions_open.py::_PROBE`, run directly in an empty home: `gate.py --only` answers from the leg store
     and prints nothing) prints no `short` line.`
  2. The table row (`:43`): `| C 1 | R23 | one `Resolution` reads a run | PARTLY | probe's `short` lines
     21 → 9 · 1 row | none (moved none) | its last row waits on the backend's repo shipping its schema |`.
     R21's "Lane C, after R23" (`:400`) stands: its order does not wait on this row.
- **Probe:** the table in § The probe at its targets (15 / 0 / 9 / 0 / 24); `gate.py --only definitions-open`
  green AFTER the edit re-keys it (it must run, not answer from the store: say its wall); `gate.py --only
  doc-claims` green.

## The backend's half (why it cannot close here; build nothing for it)
`Connector.serves_pipeline` (`connectors/protocol.py:336–337`) is `remote_http` with no `pipeline_declaration`:
TermNorm alone. Its graph is `GET /pipeline`'s answer (`pipeline_resolve.py::served_pipeline :249–252`), read
live and stored on no draft. No file of this tree holds that graph and the backend is no package this tree
installs; `connectors/termnorm.py::node_templates` (`:140–147`) holds only what `/pipeline` does not serve.
Honest traces: what the backend serves is unobserved offline, so it is unknown. A copy of another repo's graph,
a recording, or opening on the definition's own `nodes:` as if they were the backend's are each a stand-in, and
none is built. The nine `short` lines are the check telling the truth.

## Owns
**Shared (the named defs alone):** `promptpotter/application/inner/tasks.py::{resolve_cells, _overrun_split}` and
its imports; `promptpotter/application/inner/spawn.py::panel_rows` and its `:20` import;
`promptpotter/domain/bench.py::partition_bank` (its three raises and the import they need);
`scripts/gatehouse/definitions_open.py`
(the one file of R30's directory this row needs; said plainly: the row cannot close without it);
`tests/rules/test_optimizer_members.py:26, :60–70`; `tests/rules/test_bench.py:83`; one new fact in
`tests/edges/test_inner_tasks.py`, and any direct caller above that moved (never
`tests/rules/test_inner_tasks.py`); `research/datasets/promptpotter-self/dyck/`
(deleted), `research/datasets/CLAUDE.md:9–10, :14`, `research/datasets/promptpotter-self/README.md:11–12`;
`CHANGELOG.md` (the one § [Unreleased] line); `docs/concepts/l4.md:29–30`; `docs/operations/datasets.md:73`;
`docs/specs/code-debt-cleanup.md:43, :387–396`; `scripts/complexity_ledger.py::BASELINE` only if a row moves
(it should fall), by `--rebaseline` in your last commit, never a hand edit (the lander re-runs it on the
merged tree).
**Chains abreast, and the order: you land FIRST, before `r29c-world-rows`, `r30c-gate-row` and
`r13c-facts-close`; each rebases over you.** What they meet from you, and nothing more in their files:
`inner/spawn.py::panel_rows` and `:20` (`r29c` owns that file's one new def and the loop at `:327–349`: you
touch neither); `tests/edges/test_inner_tasks.py`, one fact appended (`r30c` owns the file, `r13c` adds one fact
to it); `tests/rules/test_bench.py:83` and `tests/rules/test_optimizer_members.py:26, :60–70` (`r30c`'s files);
a direct caller in `tests/edges/test_mint.py` or `test_search_point.py` only if it moved (`r30c`'s, named in
your report by line);
`tests/edges/factories.py` and `tests/rules/test_inner_tasks.py` are read, never edited.
**Never touch:** `application/jobs/`, `domain/records/box.py`, `deploy-linux/`, `application/maintenance/`
(R18); `application/commands/`, `command_*`, `phases.py` (R01); the rest of `domain/records/`,
`domain/cycle_state.py` (R13); `scripts/gatehouse/` beyond `definitions_open.py`, `tests/world.py`,
`scripts/offline_*` (R29, R30); the rest of `inner/` (R02's rows; `r29c`'s def and loop in `spawn.py`); the
rest of `domain/bench.py`; `initialization/mint.py`, `head_to_head_price.py`, `datasets/ingest.py`,
`pipeline_responses.py` (the cut's other callers: typed by the cut, never wrapped), `wiring.py`,
`pipeline_resolve.py`, `datasets/loaders.py`, `datasets/authored.py`, `preflight.py` (read, not edited: if a
link seems to need one, stop and say why); `connectors/**`; `optimizer_manifest.py`; `optimizers/**`,
`variation/`, every `pipeline.yaml`, every other `dataset.yaml` and `family.yaml`; `docs/specs/roadmap.md`;
the ledger's § Elsewhere; `assets/behaviour_keys.json`, `assets/estimator_corpus.json`,
`application/maintenance/landing_key.json` (a diff in one is the bug above; the landing key is derived from
stored shapes, `landing.py:113–115`, so a raise's type cannot move it).

## Proof
- **Each link:** its probes and `gate.py --changed`; link 1 lands green alone.
- **At the tip:** the full gate, then `gate.py --against <your base>`: every behaviour key, fingerprint,
  estimator, `WORLD`, treatment digest and each leg's decisions and requests UNMOVED, `potter/l4` (the `pin`
  leg, whose seats pass the overrun at its new site) among the lines; the landing key unmoved;
  `scripts/complexity_ledger.py` shows no row raised (package lines fall: report +added / −deleted).
- **Parity (`refactor-arcs.md` five-door row):** the refusal is raised under `wiring.py::_session`, which CLI,
  `/potter-run`, `embedded_run`, REST and the webapp all enter, before any paid call at each; a draft's read of
  an L4 definition no longer cuts a bank at any door. No door loses the refusal; WHEN it is said moves at
  three places (link 1, "Three orderings move"), each in the five-door row: a check-in Start is accepted and
  its job ends refused, a `new` refuses after its hold is admitted and released, the check-in turn's pre-check
  no longer sees it. An uncuttable bank is served `pipeline_config_invalid` at every door of every caller of
  the cut (was `internal_error` at all but an L4 potter seat's resolve).
- **Docs, same commit as the code they describe.** No paid call, no hub fetch (the probe must import no `datasets`).

## Symptoms (a smell one edit closes in an owned file is fixed in the link; list every one you meet)
- `resolve_cells` cut and recorded a bank inside a read (`opened_bank` → `fetch_bank` → `record_cut`): a read
  that writes, at a draft, a listing and a preflight (dissolves in link 1).
- `_overrun_split` partitioned the bank a second time beside the plan's own cut, and relabelled an uncuttable
  bank for some seats only (dissolves in link 1).
- `gate.py --only <check>` on an unchanged tree prints nothing a row's Re-test can read: a Re-test worded as a
  gate invocation is vacuous when the leg store answers (not yours to fix: `scripts/gatehouse/` is R30's; say it).
- Eight definitions state "REFUSED by resolve" in prose no code reads (seven after link 2): not yours.
- `partition_bank` refused with a bare `ValueError` no launch door typed, at five callers (dissolves in link
  1); `wiring.py:109`'s comment says every guard above catches `ValueError` (not yours to edit: say it).

**Push:** `arc/r23e-resolution-rows` (and `wip/…` after every commit). **Report**
(`out/r23e-resolution-rows-report`, `report.md`, ≤400 words): +added/−deleted per link; the probe table
base → tip; the eight closed rows' Re-tests as you re-ran them; where the overrun is raised and each path that
opens a session without reaching it (expected: none); the three orderings that moved; whether a `DatasetBasis`
draft on an `owns_panel` definition can owe a paid turn, with its file:line; the code served for an uncuttable
seat bank, base and tip; the edge fact's name, or that none was expressible; each test caller that moved; every
key unmoved, by value; the gate and `--against`; `dyck/` deleted or kept and why, and the CHANGELOG line; the
two ledger hunks; R23 PARTLY with its backend half standing; that you opened two defs of `inner/`, R02's rows
stand, and `:34` / `:163`'s "first link opening `inner/`" was already false at base; Symptoms.
