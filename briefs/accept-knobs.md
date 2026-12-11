# accept-knobs: the acceptance gate declares its bar (#94); a bar nobody wrote is refused at selection

**BASE:** `8a8925e17` (origin/release/next: `4b0b7c78a` + window-c and knobs-model link 4). Every file:line and count
was read there; recount at BASE. `common.md` binds you; where it differs, this brief wins. **It differs on data:** a
reshape ships ONE step in `application/maintenance/steps.py::STEPS`, never a wipe (operator, 12-04), and
`gate.py --against` takes a revision.
**Keys** at BASE (`assets/behaviour_keys.json`, world `5`): potter `8a4054bdd07e414c`, capo `a8a298a7d73a54ab`,
capo-pobb `c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`; landing
key `973c27ee2973b68d`. Both links edit `optimizers/race.py`, a toolkit file `offline_run.py::unrun` (:2135) keys by
AST for every importer: **potter, capo, capo-pobb and gepa move, by the unrun AST alone. No leg's requests or
decisions move; one that does is a bug, never a regeneration.** UNMOVED: levi (imports no `race`), `WORLD`. The
estimator hashes `inner_half()` and no AST (`offline_run.py:2102`), but no commit yet moved potter and kept it:
name it, moved or not, with its cause. `treatment:` digests follow their fingerprints, and gepa's also its manifest
(link 1 writes two values into it). Link 1 is expected to move `landing_key.json` (a new record kind): proven first.
**SHIPPED DEFAULTS UNCHANGED.** A default that buys more cells is a spend increase and is the operator's (one-budget).
**One merged landing** with `kind-row`, `node-document`, `replayed-cell-reads-its-run`, `fork-ask`, `opening-exit`:
the merge regenerates keys and generated files; you regenerate for your own proof and say so.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `race.py::BeatsBarTest` (:395) is the one acceptance gate and it declares no knob (`Test.knobs` is the bare
  `StrictModel`, :113; `gepa/pipeline.yaml:54–56` `config: {}`): its bar is the parent's, its stage the first block,
  both in code. #95 and #96 each need another bar; without a knob each ships a second gate class. The end shape:
  an optimizer's knobs are its nodes' `config`, declared (`architecture.md:46–47`); a race is a shared node kind
  and the peers are configurations of it (`backbone-v2.md:68–70`).
- Both prerequisites are in BASE: `optimizers/rewrite.py::Rewrite` (`GepaReflect`, `gepa/members.py:134`) and
  couplings on the knob model (`couplings: ClassVar`, 4 lines in 3 files; `config_map.py::coupling_decls` :139).
- A workspace folder is an optimizer at BASE (`MANIFEST_ENTRY_POINT_GROUP|ManifestDir`: 0) and a member is found by
  node name, so a folder naming `minibatch_gate` beside a proposer that banks no bar selects, then raises `KeyError`
  inside its first paid round (`race.py:415–419`): a state selection can enter and not report.

## Where the plan is wrong (#94, window-c § Next pass 1 and 3)
- **"Rows: minibatch / first k" is already true and is the sampler's.** The gate reads `panel.block_size`
  (`race.py:123, 413`), which the roster's sampler sets (`gepa/members.py:131`, `minibatch.size`). A rows knob on the
  gate would be a second holder of that fact: none is added.
- **"Add a validation split to `DatasetSplit`" is a detour, dropped.** The decision of record is
  `design-root-moves.md:100`: a draw from unseen, never a third count. `dataset_split` is `Knob(SELECTION)`
  (`campaign_config.py:354`) inside what `config_map.py::measured_address` (:103) dumps, so a field there re-addresses
  every root, and no member would read it. The unseen-first draw exists (`potter/members.py:145, 166`;
  `optimizer_contract.py:792`). In gepa the gate's block IS the block the reflection read (`gepa/members.py:162`),
  so a validation gate needs a second draw, which is its preset's sampler: § Next pass 1.
- **"Potter's advance can then read cells the crown didn't choose"** is true at BASE (the unseen draw).
  `roadmap.md:400–403` still words it as owed: report it, the roadmap is the orchestrator's.
- **"Done when: the cascade and the validation gate each have an offline leg."** A leg is a built-in's run
  (`offline_run.py:2421`) and no roster selects a cascade before #96. `stops_on: e_process` shipped on a rule fact
  alone (`tests/rules/test_race.py:217`; `offline_run.py` names `stops_on` once, :949, `off`). So: a rule fact per
  knob, no leg (the gate gets no slower). #96's straight run is the cascade's leg.
- **"Its bar is written by a Proposer, which rewrite-kind re-cut"** (window-c): the kind took the reply and the
  landing; `GepaReflect` still banks the bar itself (:173–174), rightly, since it bought the parent's rows. The
  cited lines moved: `MinibatchBars` is `race.py:369, 402`, its writer `gepa/members.py:143, 174`.
- **"Staged" under the parent's bar is not offered.** `MinibatchBar.objectives` holds the first block's cells only
  (`gepa/members.py:162, 173`), so a later stage reads the same shared cells. A wider parent read buys cells: the
  operator's.
- **`crown-stop` ("one crown ends the round") is no link: it is a mechanism, not a switch.** Read at BASE:
  (a) a lock is not a crown: `bound_stop` clears at `among=len(racing)`, the walks still live (`race.py:695, 759`),
  on the cells every racer shares, while the election clears at `m = len(subjects)` on each arm's own pairing
  (`crowning_bar.py:81`, `potter/election.py:98`); once an arm is cut the lock's bar is the lower one;
  (b) a sibling stopped because another arm locked is none of `WalkStop`'s three (`validators.py:21`): `eliminated`
  would file a cut no evidence made (§0), and a fourth value moves `ArmEnd` (`arms.py:34`), a filed shape;
  (c) it needs `stops_on: e_process` AND `crown: e_process`, two models in two packages, both off the default;
  (d) the planner's 12-09 replay crowned 0 of 71 under `e_process` (not re-measured here), so no banked round shows
  a saving. Filed under § Next pass 2 with the measurement that would justify it.

## Links (one commit each)
**Doors:** a knob is a field on its member's knob model, so the walk every door already reads carries it
(`config_map.py::knob_decls` :46, `node_decls` :72 → `pipeline_responses.py::_knob_rows` :652 for REST and the webapp;
`optimization.nodes.minibatch_gate.config` for CLI `--set`, `/potter-run`, `embedded_run.py`). No route, no new
channel. A refusal is `optimizer_manifest.py::_refuse_couplings`'s (:670), which every door's selection runs.
Regenerate `gepa/resolved_schemas.json`, types and served values by their scripts; say what moved.

### 1. The gate declares its bar: `bar` and `thresholds` [potter, capo, capo-pobb, gepa keys; step, key-only]
- **Wrong:** the bar (strict gain over the parent's mean, `minibatch_improves` :375) and the stage (tested once,
  `len(arm_rows) > self.block_size: continue`, :413) are code. SIFT's fixed gate and OpenEvolve's cascade are the
  same test on another bar, and have nowhere to be declared.
- **The decision:** `BeatsBarTest.knobs` is a knob model beside `PairedTKnobs` and `PoBBKnobs` (grep the name first;
  `BeatsBarKnobs|ThresholdTested|threshold_gate`: 0), two fields, both `Knob(Estimand.STOPPING)`:
  - `bar`: `parent` | `fixed`. `parent` is today's path, untouched to the byte (`MinibatchTested`, its
    `Elimination` context and reason included).
  - `thresholds`: a list of floats (a list knob is served today: `levi/members.py:491`). Under `fixed`, stage i
    reads the arm's mean objective (`descriptors.py::cell_objectives`, the parent path's) over its first i blocks
    against `thresholds[i-1]`; a walk past the last stage passed. One value is the fixed gate, several the cascade.
    Pass at-or-above or strictly above: cite OpenEvolve's own rule in the field's description (not checked here).
    A stage with no graded cell is cut, as the parent's bar cuts on no shared cell. The column is the row's
    `objective` grade (`ROW_GRADES["objective"]`, `descriptors.py:18`), formula-relative (repo `CLAUDE.md`: name
    the column), so the description says a threshold is stated on the campaign's formula, never across two.
  - Its decision is a NEW `Replayed` kind (the stage, the threshold, the cells read, the mean), replayed off the
    arm's rescored rows. `MinibatchTested` gains no field: a field there moves gepa's decisions.
  - Couplings, on that model: `thresholds` set off the manifest's value under `bar: parent` is `inert`;
    `bar: fixed` with no threshold is `refused` (a gate that tests nothing).
  - `gepa/pipeline.yaml`: `minibatch_gate.config` states `bar: parent` and an empty `thresholds`; `main:` unmoved.
- **Spend, said in the knob's description:** a looser bar sends more children onto the rest of the panel (gepa: 50
  cells each). The shipped value buys what BASE buys.
- **Step:** one `Step("973c27ee2973b68d", <new>, …)`. First prove what moves: the new record kind moves the key
  (`build_specs.py::derived_landing_key` :85 hashes every record kind), and an install's gepa shadow still at
  `config: {}` may refuse (`landing.py::_shadow_why` :464). `land-data --dry-run` on a copied BASE home holding such
  a shadow: if it refuses, the step writes the two shipped values into it; if not, the step is key-only. Say which.
- **Holders:** `race.py:360–452`; `gepa/pipeline.yaml:53–56`; `gepa/members.py:271`; the gate's names, 22 lines in 4
  files (`race.py` 11, `gepa/members.py` 5, `tests/edges/test_optimizer_members.py` 4,
  `tests/rules/test_row_policy.py` 2, whose replay table :323 takes the new kind's row);
  `docs/methods/candidate-elimination.md:239`.
- **Probe:** `git grep -c "knobs: ClassVar" -- promptpotter/application/optimizers/race.py` 3 → 4;
  `git grep -c "(Replayed, kind=" --` the same file 4 → 5; `git grep -c "couplings: ClassVar" -- 'promptpotter/*.py'`
  4 lines in 3 files → 5 in 3; `git grep -cE "^      (bar|thresholds):" -- promptpotter/assets/optimizers/gepa/
  pipeline.yaml` 0 → 2. **A rule fact per knob** (beside `tests/rules/test_race.py:217`): (`bar`) one arm below its
  parent and above the threshold is cut under `parent` and walks on under `fixed`, and the mirror arm the reverse;
  (`thresholds`) an arm clearing stage 1 and short of stage 2 walks on under one value and is cut at block 2 under
  two; each new record replays to its recorded outcome. A knob whose fact cannot be written is not added: say so.

### 2. A parent's bar that no member writes is refused at selection [same four keys; no step]
- **Wrong (PLAUSIBLE):** `BeatsBarTest.__init__` recalls `MinibatchBars` whatever the roster (:402) and `cut` raises
  `KeyError` for an arm with no bar (:415–419), inside a paid round. Nothing at selection asks who writes the kind.
- **First, prove the premise:** a fact that selects a workspace folder of gepa's nodes whose reflect is swapped for
  a proposer banking no bar. Red if it selects (say where its first round then fails: the recall or the
  `KeyError`). If selection already refuses it, the link is void: say so and skip it.
- **The decision:** a `refused` coupling on link 1's model: `bar: parent` on a roster where no member writes
  `MinibatchBars`, asked in `race.py` of `f.selection.member_nodes` and `NODE_MEMBERS` (`optimizer_contract.py:1075`,
  which `race.py` already imports from): no new fact on `CouplingFacts`, no edit of `optimizer_manifest.py`. The
  recall moves under the parent's branch, so a roster with no bar writer runs `bar: fixed`. The `KeyError` stays
  as the per-arm guard only if a fact can still reach it; else it goes.
- **Holders:** `race.py:399–419`; read-only: `optimizer_manifest.py:670–676`, `config_map.py:178–181`;
  `tests/rules/test_optimizer_members.py`.
- **Probe:** `git grep -c 'severity="refused"' -- 'promptpotter/*.py'` 2 → 4 (links 1 and 2, one each); a rule fact:
  a folder of gepa's nodes with its reflect swapped for a proposer that banks no bar is refused at selection under
  `bar: parent`, named, and selects under `bar: fixed`; gepa itself selects under both.

## Owns
`race.py:360–452` (`MinibatchBar`, `MinibatchBars`, `minibatch_improves`, `MinibatchTested`, `BeatsBarTest`) and the
new knob model and record beside them; the facts above. **Shared files** (edit only your defs):
- `optimizers/race.py`: nothing of `Race`, `Test`, `PairedT*`, `PoBB*`, `BoundStop*`, `EliminationCut`, `PBestTest`.
- `gepa/pipeline.yaml`: `minibatch_gate.config` alone; `kind-row` may add a kind to every node row.
- `maintenance/steps.py::STEPS`: your one `Step`, appended; the lander orders the chains' steps.
- Generated, regenerated by the merge: `behaviour_keys.json`, `estimator_corpus.json`, `landing_key.json`,
  `types.generated.ts`, `openapi.generated.json`, `served-values.generated.ts`, each `resolved_schemas.json`.
**Never touch:** `kind-row`'s `domain/pipeline_manifest.py::ManifestNode`, `capo/members.py`; `node-document`'s
`domain/pipeline_schema.py::PipelineNode`, `potter/dispatch/bundle.py`, `catalogues.py`, `l1_wire_schema.py`,
`l4/cells.py`; `inner/spawn.py::_cell_transcript`; `CycleMintedRecord`, `escalation.py::rebase_request`;
`jobs/launcher/opening.py`; `domain/bench.py::DatasetSplit`; `CampaignConfig`'s fields; `WalkStop`, `ArmEnd`;
`potter/**`, `levi/`; `optimizer_manifest.py`; `config_map.py`'s walk; `docs/specs/roadmap.md`.

## Proof
- **Per link:** its probe, its facts and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger,
  none raised (a raise edits the baseline with its reason).
- **At the tip:** the full gate, then `gate.py --against 8a8925e17`. MUST move, old → new, by the unrun AST alone:
  potter, capo, capo-pobb, gepa. Every leg's requests and decisions EQUAL BASE; if a gepa decision line carries its
  node's resolved config, that line is named and nothing else moves. UNMOVED: levi, `WORLD`. The estimator: named,
  moved or not, with its cause. `--digests` on both: each `treatment:` old → new with its cause (gepa: fingerprint
  and manifest).
- **Step:** `land-data --dry-run` on a copied BASE home walks `973c27ee2973b68d` → the tip's key, refusing nothing.
- **Doors:** the `config-map` answer of a gepa campaign lists both knobs and their couplings; `select_optimizer`
  under an overlay of `minibatch_gate` (the pattern at `tests/edges/test_optimizer_members.py:105–113`) with
  `bar: fixed` and no threshold is refused, named. No paid call, no minted cycle.
- **Docs, same commit:** `candidate-elimination.md` § GEPA mapping (:239) and its departures; `gepa/pipeline.yaml`'s
  comment (:53). Report what `roadmap.md:71–72, 400–403` should say.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `BeatsBarTest.reads` is a class fact (`race.py:396`, copied at :87) while under `bar: fixed` it reads nothing.
- `MinibatchBars`, `minibatch_gate` and `minibatch_improves` name GEPA's block for a gate any sampler's first block
  feeds; the kinds are filed, so a rename is a step.
- `Pareto.round_facts` words every gate outcome "Minibatch: accepted · rejected" (`gepa/members.py:228`).
- A node's name IS its member, so a roster holds one gate (`kind-row`'s).

## Next pass (left out on purpose)
1. **The validation gate** [with #95]: its preset's sampler draws the gate's block from rows the line never read,
   apart from the block its proposer read; `unseen_prefix` moves to the toolkit with its second user. No
   `DatasetSplit` field.
2. **`crown-stop`** [potter; a filed arm end, a step]: first make the lock the crown (one multiplicity, one cell
   set, through `CrowningBar.clears`), then the sibling's arm end. Justified by a $0 replay over banked rounds run
   under `crown: e_process`: the rounds where an arm crosses m/alpha before its last block, and the sibling cells
   bought after the crossing. On the 12-09 bank that is 0 of 71 (the planner's replay, not re-measured here).
3. **The cascade's roster** [#96]: OpenEvolve's preset declares `bar: fixed` with its `config.yaml` thresholds; its
   straight run is the leg #94 asked for. The gate's `reads` follows its knob there, if its roster needs it.

**Push:** `arc/accept-knobs`. **Report** (`out/accept-knobs-report`, ≤400 words): links +added/−deleted; probes
before → after; each knob's rule fact, or why the knob was not added; every key and digest old → new or unmoved,
with its cause; the landing key and the step (key-only or shadow-filling); gate; Rows; Symptoms.
