# l4w: an L4 outer row is a panel task, named once, and its key holds no label

**ROOT** (new; this chain's report files it as the ledger's next root in `docs/specs/code-debt-cleanup.md`): **L4
(self-optimization: an outer run optimizes potter on inner runs) has no noun of its own for a thing the product names.
An outer row is a task of its dataset's panel: declared, filed and keyed in the panel's words, and a key holds what a
task is, never a label.**

**Rows it dissolves** (none is in the ledger; the report files each under the root as closed):
1. **A label sits in every key.** `domain/l4/cells.py::Seat.kind: Literal["seat"]` has one value, tells nothing apart,
   and is in every pin, so in every L4 row's `Sample.key`, its bank's `dataset_hash` and every inner campaign id. Its
   own comment says why it stands: "dropping it re-keys them all".
2. **One row, four names.** seat (`Seat`; 99 hits in `application/inner/` and `domain/l4/`), task (the panel's
   `tasks:`, `InnerTasks`), cell (`PinnedCell.cell: Seat`, `InnerCells.cells`, "panel cell") and row. "Seat" also names
   a launch of the row's campaign (`seated_by`, `_open_seat`, `seat_asker`), and `SpawnedBy.task` holds a row's query.
3. **Two defs are named `cell_key`**: `domain/l4/cells.py::cell_key` (a task's instrument; the pin files it as
   `instrument`) and `infrastructure/store/measurement_archive.py`'s (the product's cell address).
4. **The L4 panel's model is `InnerTasks`** beside `HarborPanel` and `DbllmbenchPanel`; `InnerCells` and `InnerCell` hold
   the panel and one dataset as laid, no cell; the default dataset is `inner_benchmark` where a task's is `inner_dataset`.

**Two links [1: L, the row keys below · 2: L, SC, B by print].** Model: Opus. Chain id `l4w`. Push only `wip/l4w` (a
`wip:` commit about every 20 minutes), `arc/l4w`, `out/l4w-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Lines, counts and keys were read at
`0af103161` and checked by a critic at `f19fb7f59` (i2 landed; cmp1 landing, which adds `inner/spawn.py::_keyed_plan`
and deletes `InnerSpawnContext.purpose`): **cite defs, and recount at your base.**

**NOT LANDED:** `git grep -c 'kind: Literal\["seat"\]' origin/release/next -- promptpotter/domain/l4/cells.py` prints 1.

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which; run `\|` as `|`). Every mover of a task's
instrument lands first; this chain is then the last key mover into the L4 files before the kept rows are bought.

| Guard | Check | Must print |
|---|---|---|
| b2 landed (a judge is a part that sends; its link 3 moves every judge-graded task's instrument and its step counts rows by the label) | its own NOT LANDED probe, from its brief | landed |
| lv1 landed (what L4 varies is a declared lever; its step counts by the label; it owns `InnerCells.{pipeline, own, owners}`) | `git grep -c "exclude_defaults" <BASE> -- promptpotter/application/optimizer_manifest.py` | 1 |
| i2 landed (the treatment reads no world label) | `git grep -c '"world": keys.world' <BASE> -- promptpotter/application/optimizer_manifest.py` | nothing |
| e2 landed (potter's crown reads named parts; it edits `family.yaml`) | `git cat-file -e <BASE>:promptpotter/domain/crowning_bar.py` | an error |
| cmp1 landed (a task mints as keyed) | `git grep -c "ctx.purpose" <BASE> -- promptpotter` | nothing |
| **no kept L4 row is bought** | the lead's word at dispatch, and § Lander's checks 1 | none bought |
| the label's holders | `git grep -cE 'kind: seat\|"kind": "seat"\|kind="seat"' <BASE> -- promptpotter scripts tests research ':!tests/edges/step_homes'` | `inner/tasks.py` 1, `steps.py` 1, `scripts/offline_run.py` 2, `tests/edges/{factories 1, test_mint 1, test_search_point 2}.py`, `tests/rules/{test_bench 1, test_spawn 1}.py`, `tests/factories.py` 1, eleven `research/datasets/promptpotter-self/*/dataset.yaml` (105) |
| a bank ranks without the pin | `git grep -c "source_pin=None" <BASE> -- promptpotter/domain/bench.py` | 1 |
| a level every row shares leads no draw | `git grep -c "1 < len(keys) < len(ranked)" <BASE> -- promptpotter/application/intelligence/adaptive_queue_mechanism.py` | 1 |
| the new names are free | `git grep -cE "\b(InnerTask\|PinnedInnerTask\|pinned_inner_task\|InnerPanel\|LaidPanel\|LaidDataset\|inner_task_instrument\|inner_task_layer\|_open_inner_task\|_laid_inner_task\|_dataset_rows\|measured_for)\b" <BASE> -- promptpotter scripts tests webapp` | nothing (so at `f19fb7f59`) |
| the judge words apply | `git apply --check briefs/l4w-holdout.patch` at `<BASE>` | clean; else name the hunk |
| the tail is current | the last `Step`'s to-key equals `landing_key.json`'s `key` | true |

cmp2 (a comparison is one campaign that declares several roots) may land either side, before the purchase only; it
deletes `ArmSeat` and the head-to-head's `seat`, never yours. **Where the landed tree contradicts a decision below, stop
on the green prefix and name the def; never redesign it.**

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function, no designed red.** Proof is the probes, the printed throwaways (never committed),
   `gate.py --changed` per link, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`,
   at base too. A red at base stops you, named. A test that asserts only the label is deleted.
2. **The judge words land with the rename, as the lead's `briefs/l4w-holdout.patch`** (words only, cut at dispatch:
   `scripts/offline_run.py` 39 lines, its derived line's `seat` and its `cell_key` import among them,
   `tests/journeys/served_leg.py` 6, `scripts/offline_world.py` 4). Apply it at link 2 and stage no hunk of your own in
   a judge file, but one at link 1: `scripts/offline_run.py`'s two panel dicts lose `"kind": "seat"`. It ships with
   the dispatch, not with this brief: the planner wrote one file.
3. **No lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and the ledger's lines ride your report.
4. **Entry-point parity:** a panel is declared in a dataset file and read at one door
   (`application/datasets/authored.py::dataset_experiment` → the `promptpotter` connector); the CLI, `/potter-run`, the
   embedded run, the API and the webapp reach it there, and none reads the label. No adapter changes.
5. **Data migrates** by one pure tail `Step` per link; no reader takes two shapes; a step already in `STEPS` is frozen
   (`_SEAT`, `_b1b_seats`, r13g's `seated_by` step, b2's and lv1's: read them, edit no line).
6. `--against <BASE>` builds the base's legs itself; base reads run in a scratch worktree, removed at the end. The
   co-author line names the model you run as.
7. **A moved choice is a stop; a print, a name or an id § What moves lists is not.** A choice: an arm elected or cut,
   an order, a draw, an ending, a fork, a score, a count, which call or cell is sent. Read both sides' `trace.json`,
   `requests/` and derived files out of the leg store and compare; never judge by `equals-main`'s colour.
8. **"Task" is never bare in L4 code.** The word also names a campaign's subject (`task.md`), a host command
   (`HostTask`), an asyncio task, a query (`SpawnedBy.task`) and a model route (`task_routes`). Every type, helper,
   field, parameter and local this chain writes says `inner_task` or `InnerTask`; prose says "panel task".

## Symptoms
- A family file spells the label 105 times; no other value parses.
- `Seat.pin()` of a seed-0 task on the panel's dataset is `{"kind": "seat"}`: the key holds the label and nothing else.
- `l4.md` calls one thing a sample, a seat, a cell and a task within its first sixty lines.
- `panel_rows` computes `cell_key(...)` and files it under `instrument`; the archive has its own `cell_key`.
- `_resolve_inner_cell` files a fault detail `"seat": seat.id` that no def reads.
- `InnerTasks.query_of`'s docstring and `_cells_are_distinct` each spell the five fields that tell two tasks apart.
- `_b1b_seats` prints "cost unknown" for every task on the panel's default dataset (its pin files no `inner_dataset`,
  so the glob starts `__`) and sums a dataset's every campaign into each seed's line.
- `seat_layer` lays `inner_provider` only beside `inner_model`, yet the pin and the query read it alone.

## Read at base: each L4 noun, and what it is a value of
| Noun | What it is | Verdict |
|---|---|---|
| **seat** | one entry of the outer dataset's `panel.tasks`, which `panel_rows` turns into one bank row (`Sample`). From there it runs the product's whole row path: bank, `partition_bank`, the archive, the bench. | **Folded: a panel task, banked as a row.** No mechanism is left to delete; L4's own are the word and the label. |
| **panel** | the connector protocol's word ("the dataset's `panel` OWNS its rows"); harbor (`HarborPanel.tasks`) and dbllmbench declare one too. | **Kept: the product's.** Only the model's name strays. |
| **cell** | the product's measured unit (`Connector.measured_unit`: `"cell"` for harbor and L4): one arm on one row. | **Kept** for an arm on a task (`CellOptimizer`, `_InnerCell`, `InnerCellReport`). **Folded** where it names the task, the panel or a dataset. |
| **`held_out`** | `Sample.held_out`, out of the key; `datasets/loaders.py`'s bench tail sets it and `partition_bank` reads it and `dataset_split` on every dataset. | **Kept apart, because** a declared held-out row is the product's own; a split would pick the held-out tasks by seed, which the family declares by hand. |
| **task fields** (`inner_dataset`, `inner_model`, `inner_provider`, `inner_route_order`, `run_seed`) | in the pin by name. | **Kept:** renaming one moves every key for a word. |
| **`axes:`** | a balanced grid of tasks; no file, test, doc or skill declares one. | **Kept**; it stops writing the label. |
| **authored round** | `optimization.arm_gate: author`, a product knob walked by the one roster. | **Not L4's noun; not folded before the purchase** (the lead's ruling). |

**Where the label reaches** (read, not run). `Seat.pin()` → `source_pin` → `Sample.key` → the bank's `dataset_hash`, the
archive's cell address, the outer's origin hash and root cycle id (`mint.py::root_cycle_id_of`); `inner_campaign_id`
hashes `Seat.pin()`. **It does not reach** the instrument (`cell_key` reads the INNER plan alone), an inner root cycle
id, a treatment digest, a behaviour key, the estimator, the bank's order (`partition_bank` ranks with
`source_pin=None`) or the sampler's cover (`covered_prefix`). **Two readers of the row key decide:**
- **the ruler's membership.** `ruler.jsonl` files `Sample.key` (`ruler.py::RulerRow`) under a scope link 1 does not
  move, so a new outer would open on a warm ruler carrying none of its cells: `theta_caveat` says `NO_CARRIED_CELL` and
  `difficulty.py::JudgingRuler.frontier` returns `UnreadAbility`, where a cold ruler gives a θ. `rasch.py::
  {most_informative, theta_on_ruler}` and `held_out.py::pick_fresh` read the same membership. § The data steps drops them.
- **the fit's order and folds.** `rasch.py` and `race.py::field_p_best` sort by `o.key` (a solver's index order: last
  float digits); `rasch.py::_fold_of` hashes it, read only in `_cv_loglik` (20 observations or more, once
  `graduate_ruler_model`'s BIC gain clears its bar). Every instrument move does both already. Link 1 prints, never stops.

## Link 1: the pin holds what the task is, and no label [L; the row keys]
**Owns:** `domain/l4/cells.py::Seat` (`kind` and its comment); `application/inner/tasks.py::InnerTasks._expand_axes`
(the literal it writes); the eleven `research/datasets/promptpotter-self/*/dataset.yaml`; the panel dicts and `Seat(…)`
calls of `tests/edges/{factories, test_mint, test_search_point}.py`, `tests/factories.py`,
`tests/rules/{test_bench, test_spawn}.py`; `scripts/offline_run.py` (house rule 2); `application/maintenance/steps.py`
(one tail `Step` and its count def); `research/datasets/promptpotter-self/README.md` and `docs/concepts/l4.md` where
they show the label.
**The change:** the field goes; `Seat.pin()`, `PinnedCell.from_pin` and `query_of` are otherwise as they are. **The
label is in two yaml shapes, and both are edited:**
- **it opens the list item** (eight files; `dev/dataset.yaml`: `- kind: seat` then `  id: …`): the line goes and the
  item's next key takes the dash, its comments kept where they sit;
- **it is a flow entry** (`multistep-gen`, `multistep-wide`, `trec`; 40 of the 105): `{kind: seat, id: …}` loses the
  entry and its comma.
**Probes:** the label's holders (the guard's grep) → `steps.py` alone · `git grep -c "re-keys them all" -- promptpotter`
→ 0 · every family file loads, each task's `query` byte-equal to base's (the throwaway).
**Print, per L4 leg, never a stop:** whether `rasch.py::_cv_loglik` was entered at base and at the tip, and which model
`graduate_ruler_model` chose. Entered and flipped: file both fits (θ, δ, each observation's fold) in the report, name
the leg for the lander, go on.
**Stop-if:**
- a task's instrument, or one of its four inputs, differs from base's; an inner root cycle id, a treatment digest, a
  behaviour key, the estimator or a `--digests` line moves;
- a row's `query`, a bank's order or a sampler's draw differs on an L4 leg: name the def that read the label;
- a choice moved on an L4 leg where `_cv_loglik` was not entered: the cause is another. Name it;
- a second value of `kind`, or a third yaml shape, stands in a filed roster or a definition. Name it;
- a request's bytes move on any leg but as § What moves says.

## Link 2: the row has one name, the panel's [L, SC; B by print]
**Decided** (the lead's ruling: the word is "task"). Declared, it is a **panel task**; banked, a **row**; an arm on it,
a **cell**; a launch of its campaign, an **inner run**. "Seat" leaves L4.

| Today | After |
|---|---|
| `Seat` · `PinnedCell` (`.cell`) · `panel_cell()` | `InnerTask` · `PinnedInnerTask` (`.inner_task`) · `pinned_inner_task()` |
| `InnerTasks` · `InnerCells` (`.cells`) · `InnerCell` | `InnerPanel` · `LaidPanel` (`.inner_tasks`) · `LaidDataset` |
| a parameter or local `cell: Seat`, `seat`, `task` holding one | `inner_task` |
| `domain/l4/cells.py::cell_key` | `inner_task_instrument` (the archive's `cell_key` keeps its name) |
| `_open_seat`, `_laid_seat`, `seat_layer`, `Layer("seat", …)` | `_open_inner_task`, `_laid_inner_task`, `inner_task_layer`, `Layer("inner_task", …)` (`connectors/harbor.py::_laid_task` is another thing and stays) |
| `_seat_rows` (it returns the inner dataset's whole bank) | `_dataset_rows` |
| `run_inner_cycle`'s local `inner_task = asyncio.create_task(…)` | `running` |
| `Spawner.task`; the `task: str` of `_run_inner_campaign` and `enter_inner_cell` | `query`: it is the row's `Sample.query` |
| `SpawnedBy.task` (filed) | kept; its description says "the row's query", never "panel cell" or "seat's id" |
| `RunWiringRecord.seated_by`, `Spawner.seated_by`, `CycleState._seats`, `hierarchy_listing.py::seat_asker` | `measured_for` on all four (filed: the step); "no launch of it names a seat" → "… names what it measures" |
| `InnerTasks.inner_benchmark` | `inner_dataset`: the panel's, which a task's own overrides (filed: the step) |
| the fault detail `"seat": seat.id` (`_resolve_inner_cell`) | deleted: no def reads it, and the cell it is banked on is the task's row |
| the five identity fields, spelled in `query_of` and in `_cells_are_distinct` | one def both read; every `query` byte-equal |
| a task naming `inner_provider` and no `inner_model` | refused at `InnerTask`, by field (no family task does: probe) |

**Kept by name:** `CellOptimizer`, `_InnerCell`, `enter_inner_cell`, `InnerCellReport`, `inner_cell_*`, the file names,
the `tasks:` and `panel:` keys, every task field.
**Never yours** (another thing under the same word): `OPERATOR_SEAT`, `OperatorSeat`, `WalkedMembers.seated`,
`SliceMap.seat`, `scoring/turns.py`'s `seat`, "seated" in `optimizers/race.py`, `row_policy.py`, `bench/cycle.py`,
`views/readout.py`; `ArmSeat` and every head-to-head `seat` (cmp2's).
**Owns:** `domain/l4/cells.py`, `application/inner/{spawn,tasks}.py` (names and words; no body lv1, cmp1, i2 or b2
wrote changes meaning; `_keyed_plan`'s words too); every holder of a renamed def or of L4's "seat", by grep at your
base and by sense, never by the word alone. At `f19fb7f59`: `datasets/authored.py`, `session.py`,
`initialization/wiring.py`, `hierarchy_{listing, subtree}.py`, `runner/entry.py`, `pipeline_resolve.py`, `preflight.py`,
`scoring/sample_measurement.py`, `scoring/formula/{compiler, matchers}.py`, `domain/{run_handles, cycle_state, campaign,
campaign_config, pipeline_schema}.py`, `domain/records/{run_wiring, lineage, box}.py`, `infrastructure/run_scope.py`,
`scripts/build_specs.py`; the tests that import one or spell `inner_benchmark` (`tests/edges/{identity_world,
test_inner_tasks}.py` among them); the family's `family.yaml` and `dataset.yaml` comments and its one `inner_benchmark`
key; `maintenance/steps.py` (one tail `Step`); docs: `docs/concepts/l4.md` and every other file under `docs/` but
`docs/research/` and `docs/specs/` where the sense is L4's; `research/datasets/promptpotter-self/{README.md,
smoke/README.md}`, `research/datasets/{CLAUDE.md, trec-coarse-8b/README.md}`, `promptpotter/application/CLAUDE.md`,
`tests/CLAUDE.md`, `.claude/skills/potter-self/SKILL.md` (the "search seat's inner run" line; the operator's seat stays).
**Never in this link:** a file under `application/optimizers/` or `application/intelligence/`;
`research/datasets/promptpotter-self/task.md` (a prompt; the lead's ruling); `docs/research/benchmarks.md` (a record in
the words of its day); a judge file past the patch.
**Probes:** `git grep -cE "\b[Ss]eat" -- promptpotter/application/inner promptpotter/domain/l4` → 0 ·
`git grep -ciE "seat_asker|L4 seat|inner seat|panel cell" -- promptpotter scripts tests docs ':!docs/research' ':!docs/specs' ':!tests/edges/step_homes'`
→ `steps.py` alone ·
`git grep -cE "\bSeat\b|PinnedCell|InnerTasks|\bInnerCells?\b|seated_by|inner_benchmark" -- promptpotter scripts tests research docs .claude ':!tests/edges/step_homes' ':!docs/research' ':!docs/specs'`
→ `steps.py` alone · `git grep -c "def cell_key" -- promptpotter` → `measurement_archive.py` 1 ·
`git grep -cE "\btask\b *[:=]|\btask\)" -- promptpotter/application/inner promptpotter/domain/l4` → 0, or each hit named as the filed `SpawnedBy.task`'s.
**Stop-if:**
- any printed value of the throwaway differs from link 1's tip;
- a comment-only edit of a family file moves an id or a key: name the hash that reads the file's bytes, revert that
  file's comments, report it;
- the patch leaves a judge file importing a name this link removed: name it, add no hunk.
**Behaviour keys:** print r19d's un-run material for every built-in at link 1's tip and at link 2's. No line moved:
say so; the link then moves no key. A line moved (an engine binding a member reads, reworded or renamed): name each
def. It is accepted, once, and is why this link lands before the kept rows and never after.

## Printed throwaways (never committed; offline, the test world; base, link 1's tip, link 2's tip)
(a) On `promptpotter-self/smoke` and `/pin`: per task its pin, its row's `query` and `Sample.key`, its instrument with
the four inputs (root cycle id, rounds, `Treatment` field by field, part ids) and its unarmed `inner_campaign_id`; the
bank's `dataset_hash`; `partition_bank`'s order by `query`; the outer plan's root cycle id. (b) The step on each step
home that holds an L4 outer (`2a9d18bc048cc5b8`, `88d7a519e9b05eae`) and on the base-built home of one L4 leg
(`potter/l4-*`: it holds an L4 bank, a ruler and inner ledgers, so it proves the count and the drop): the `did`
lines, a second walk counting nothing, and a resume of the standing outer. (c) A scratch home whose tenant tier holds a
copy of `dev/dataset.yaml` and of `trec/dataset.yaml`: the step's edit of each, diffed, and a third shape refused.

| Printed | Link 1's tip against base | Link 2's tip against link 1's |
|---|---|---|
| each pin | loses `kind` alone | equal |
| each `query`, instrument and its four inputs, the bank's order | **equal** | equal |
| each `Sample.key`, the `dataset_hash`, each inner campaign id, the outer root cycle id | moved | equal |
| a standing L4 outer's resume | `ConfigDriftError` (origin moved) | the same |

## The data steps (each one `Step` at `STEPS`' tail; `why` starts "l4w:")
**Why nothing is re-keyed.** Old key to new key is a pure map off a bank row, so a live L4 row would have to migrate:
banks, archive addresses, the ruler, inner campaign directories, outer root ids and the ledgers that name them. None is
live: every mover of the instrument landed after any row now banked was bought (§ WAITS-ON), and no row has been bought
since. That guard, and nothing else, squares this step with "data migrates"; § Lander's checks 1 holds it.
**Link 1's.** From the tail's to-key at your base to link 1's tip's.
- Each filed roster of the `promptpotter` connector (a `resolved_run` line's `experiment.inner_panel.tasks[*]`, and any
  other line your base files a roster on) loses `kind`, counted. Another value there: `StepRefusedError`, the file named.
- A tenant-tier dataset definition on that connector loses the label in either shape of link 1, by line, comments
  kept (never `_b1b_authored`'s `yaml_text`, which keeps none), counted; any other shape: `StepRefusedError`, named.
- **A new def, `_l4_rows_voided`,** never `_b1b_seats`: each bank row whose pin holds an `instrument` is named in a
  `did` line with that instrument; one bill per `measured_dataset`, the sum of its inner campaigns' `sample_scored`
  costs, "cost unknown" only where a line filed none or the campaigns are gone. A later step calls this def: it
  recognises an L4 row with or without the label.
- **Each `ruler.jsonl` row whose key is such a bank row's is dropped, counted by scope:** no bank draws it again, and
  left in place it turns a cold ruler into a warm one that carries no cell.
- **Each standing L4 outer is named in a `did` line as "resumes no more: its rows were re-keyed":** its resume answers
  `mint.py::ConfigDriftError`. Accepted, not translated: its cells are among the void rows above.
**Link 2's.** From link 1's tip's key to link 2's: every `run_wiring` line's `seated_by` becomes `measured_for`; every
filed roster's and tenant definition's `inner_panel.inner_benchmark` becomes `inner_dataset`; each counted. A filed
fault keeps the detail it was filed with (a free map; no reader).
**Stop-if:** a `ruler.jsonl` row cannot be matched to a bank row by `Sample.key` at your base (name `RulerRow`'s
field, leave the ruler, count it); a second walk counts.

## What moves
- **Link 1.** L: the roster's task shape. Row keys: every L4 row's `Sample.key`, each L4 bank's `dataset_hash`, each
  inner campaign id (so its directory), each L4 outer's origin hash and root cycle id. On the L4 legs, named by leg:
  those ids wherever a file or a derived line spells one; the outer's requests that carry a cell's transcript, by the
  id in its first line (`inner/transcript.py`: `inner run <id>: …`); last float digits of a ruler fit. **T, B, P for
  every other request, the estimator, every instrument, `--digests`: none.**
- **Link 2.** L: `run_wiring` (`seated_by`), the roster (`inner_benchmark`). SC: the served descriptions and record
  schemas, regenerated. B: by the print. Derived lines that printed `seat` (the patch). A fault filed from here on
  holds no `seat` detail. No id, no row key, no request (read, not run: throwaway (a) is the proof).
- **What an optimizer decides: nothing,** but a ruler model flipped by a fold (link 1's print).
- **What it costs the kept purchase: nothing.** The instrument stands; the row keys move once more, before any is kept.

## Place in the order
- **After b2, lv1, i2, e2, cmp1; before the kept rows are bought.** After the purchase the label is in every kept
  row's key, and taking it out is a re-buy of every outer cell or the six-store migration above. Link 1 can land alone.
- **Shared, each landed under you; edit only what is named.** b2: the steps tail, `landing_key.json`,
  `behaviour_keys.json`, `scripts/offline_run.py`. lv1: `cells.py` (`CellOptimizer`, `InnerCells.{pipeline, own,
  owners}`), `tasks.py::{cell_optimizer, _lever, measured_values}`, `l4.md` § Invariants. cmp1: `spawn.py::{panel_rows,
  _open_seat, _keyed_plan}`, `session.py::inner_spawn_of`, `l4.md`'s key bullet. i2: `tasks.py`'s estimator line. e2:
  `family.yaml`. e1: `run_wiring.py`, `cycle_state.py`, `wiring.py`. r24g (a cycle named by its address): both
  hierarchy files. p1 (the world mints call ids): `offline_run.py`'s canon; it stops on another arc's hunk there.
- **Never in one slot with** cmp2 (`l4.md` § What a panel may claim, `potter-self/SKILL.md`, `application/CLAUDE.md`,
  both hierarchy files), r24g, p1 or e1; whichever lands second re-greps its words.

## For the lead
Ruled and written in: the word is "task"; the authored round is not folded before the purchase; `task.md` keeps its
wording. Decided by the planner, say no if wrong:
1. **Nothing is re-keyed, and a standing L4 outer stops resuming**: right only while no kept row is bought.
2. **The step drops L4 ruler rows.** It is the one place this chain changes what a later run reads: a cold ruler
   instead of a warm one carrying none of its cells.
3. **The patch is yours to cut** (house rule 2). Without it link 2 leaves 49 judge lines saying seat: then hold link 2.
4. **Every other rename of a measured knob a task's config names** (`origin_gate`, `panel_gate`, `sp_budget_origin`,
   `arm_gate`; read, not run) or of a manifest row or knob is before the purchase or a re-buy. None is in this chain.
5. The hunt's cost line was wrong twice: the instrument and treatment do not move (the row keys do), and "or never" is
   "or a six-store migration". Smallest set that must precede the purchase: link 1.

## Lander's checks
1. **Before the landing, on every home that will take it:** the dry run's `did` lines name each banked row's
   instrument. One that equals a current instrument of throwaway (a) is a live row: the landing stops.
2. `gate.py --against <BASE>`: § What moves and no other. Regenerate `landing_key.json`, `behaviour_keys.json`,
   `docs/specs/{data-root, openapi}.generated.json`, `webapp/lib/api/types.generated.ts`, the served contract.
3. The freeze check before the purchase prints each task's instrument: throwaway (a) is that print.
4. The resume note's key rule gains this chain. Its line: "kept rows are bought once, after every key-moving link:
   E1, E2, r19d, the L2 fix, r24g, the money chains, b2, lv1, **l4w**".

## Report
As `common.md` says, and: each guard's print; both links' probes; the three throwaways; the steps' `did` lines; link
1's fold print by leg, with both fits where one flipped; r19d's print at both tips; moved ids by leg; lines by file
(+added / −deleted).
- **Rows closed:** 1 to 4 under the new root; re-test, link 2's probes.
- **Rows to file, each with its chain:** `ruler.jsonl` is keyed with the pin, so every re-key strands its rows and
  moves a fold (root R19; its own chain, a fold and a ruler keyed by content as `partition_bank` ranks; it moves
  behaviour keys); `roadmap.md`'s and the ledger's words (the lander's, with this landing).
- **Symptoms, never fixed here:** a cell's transcript opens with a content id (`inner/transcript.py`), so an identity
  move changes an outer request's bytes and tells the proposer nothing; `ConfigDriftError` says "revert the edit" to an
  operator who made none; `served_dashboard.py` and `runner/measure.py` each call a local `seat` that is another thing.
- CHANGELOG, a user's view: "A self-optimization dataset lists its inner runs under `panel.tasks` with no `kind:`
  line, and the panel's default dataset is `inner_dataset`. A self-optimization campaign started before this version
  does not resume: start a fresh one. Reports and records say task where they said seat."
