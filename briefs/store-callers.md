# store-callers: a store method with one caller lives in its caller; the supersede edge has one reader

**BASE:** `529c5856a` (origin/release/next). Every file:line was read there. `common.md` binds you; where it differs,
this brief wins. **It differs on data:** no wipe. A reshape of a filed form ships one step in
`application/maintenance/steps.py::STEPS` (operator, 2026-12-04; root `CLAUDE.md` § Non-negotiables). This chain
expects none: a link that needs one stops and is named.
**Keys:** NO behaviour key and NO landing key moves. No link edits `optimizers/**` or `variation/`
(`scripts/offline_run.py::unrun` keys those alone). At BASE (`assets/behaviour_keys.json`): potter
`31851c5d539fdc6d`, capo `d867633c066c3a33`, capo-pobb `67560c03becb8fac`, gepa `641bf5a3db13e478`, levi
`384153aa1f7aba2d`, estimator `9938073f025fe11e` (keyed on the L4 leg's inner half and requests,
`offline_run.py:2097`; links 1 and 2 edit `scoring/` and `bench/` and change no request), `WORLD` `5`. Landing key `b8dc6f35352bd8bf`
(`application/maintenance/landing_key.json`, not `assets/`): it hashes each `data_root.py::KINDS` row's wordless
schema (`scripts/build_specs.py::derived_landing_key` :85–88). Link 3 lands on `CycleMintedRecord`, a filed record:
a plain property only, never a field or a computed field. Link 4 renames a constant; its value `.inner` stays. A
move of any key is a failed proof, never a regeneration.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- Four `CampaignStore` / `MeasurementArchive` methods forward one statement to one caller each. They stayed in the
  store only because their caller once sat outside the store chain (rows `code-debt-cleanup.md:137, 141, 169`).
- The supersede edge (`CycleFacts.superseded_by`, `cycle_state.py:126`) is read by a store helper per hop
  (`read_model.py::successor_of` :1259), off the index by the listing and the tree (`hierarchy_listing.py:283`,
  `hierarchy_subtree.py:350`), and walked backward by hand in `CampaignStore.line_to` (:500–508). Row :948.
- "Was this cycle cut from another tree" is written twice, `sibling_cycle_id(parent) is None`, in two layers. Row :130.
- `store/io.py` still says "sandbox" for the inner tree, and one comment states a shape that is gone. Row :169.
- **End shape checked.** `backbone-v2.md:87` reopens "the stores bag dissolved": `Stores` becomes the opened account
  handing out typed stores (`design-root-moves.md` move 4; `\bStores\b` is 489 lines in 77 `promptpotter/*.py`
  files, measured). This chain builds nothing that move deletes: it adds no `Stores` parameter and no store method
  and deletes four. Each fold reads a port that move keeps: `CampaignStore.read` (the keyed line read),
  `list_campaign_ids`, and `MeasurementArchive.cell_path` (the archive path is still built by the gateway).
  `architecture.md` §0 agrees (:159 run state is derived; :171 a served GET resolves in `application/`); §0.5 unread.

## Where the plan is wrong
- **Five rows are four facts.** Rows :141 and :169 both name `files_signature`: link 1 closes :141 whole and :169's
  second clause; link 4 closes the rest of :169.
- **Row :948's count is 2, and the row names one.** `successor_of(` in `campaign_store.py` is `line_to` (:505) and
  `run_state`'s `runs_on` (:162). 0 needs both.
- **"One supersede walk" covers two relations.** The latest-successor chain is walked forward
  (`read_model.py::supersede_line` :1266, behind `CampaignStore.line` and `live_cycle`, 10 package callers, and the
  `SUPERSEDE_LINE` scope :1287) and backward (`line_to`). The tree walks another: EVERY supersede fork of a parent
  (`hierarchy_subtree.py::superseded_through` :79–87; its docstring says so; `CycleFacts.taken_forks` :127–128 is
  that set). Link 2 gives the first relation one edge reader and does not merge the tree's walk.
- **`line_to` is a fourth single-caller delegator** (`bench/line.py:220`), and its caller loads each index again
  (:221). `live_cycle` is none: leave it.
- **Row :169's re-test counts `io.py` alone.** `layout.py` holds the name three more times (:25, :121, :125).
- **No test names `line_to`, `arm_acts`, `dataset_names` or `files_signature`** (0 hits in `tests`, `scripts`,
  `docs` outside the ledger), and `tests/edges/test_bench_line.py:257` feeds `line_round_budget` hand-built spans:
  no fact pins the back walk today. Link 2 writes it first.

## Links (one commit each)
**Doors:** every link lands below the five doors. No route, no served field and no command moves; `RunState.runs_on`
serves the same value. Regenerate nothing by hand; expect no generated diff, and say what moved.

### 1. Three delegators fold into their one caller
- **Wrong:** `CampaignStore.dataset_names` (:350–354), `CampaignStore.arm_acts` (:468–470) and
  `MeasurementArchive.files_signature` (:444–445) are each one statement with one caller.
- **The decision:** each caller says it. `head_to_head.py:509` reads `stores.campaigns.read(hop, ARM_ACTS)`: `read`
  (:219–224) already routes a campaign-scoped line to the campaign root (`ARM_ACTS` is over `CAMPAIGN`,
  `cycle_state.py:897–902`). `hierarchy_listing.py::store_version` (:498) maps `layout.py::dataset_of_campaign_id`
  over the ids it stamps. `closed_rounds.py:41` builds the signature from `read_model.py::file_sig` (its module
  already imports `read_model`, :18) and `MeasurementArchive.cell_path`. No helper beside the caller.
- **Faithful means:** the same order and dedup (`sorted(set(...))` in both set-builders); `dataset_names(None)` read
  every campaign id, so `store_version(stores, None)` still does.
- **Holders:** the three defs; `campaign_store.py:18, 70` (imports left unused); the three call sites.
- **Probe:** `git grep -cE "def (arm_acts|dataset_names|files_signature)\b" -- promptpotter/infrastructure/store`
  3 (2 + 1) → 0; `git grep -cE "\.(arm_acts|dataset_names|files_signature)\(" -- 'promptpotter/*.py'` 3 → 0.

### 2. The supersede edge has one reader; the line ending at a cycle is read off the listed indexes
- **Wrong:** as § Why. `run_state` patches `runs_on` onto what `derive_run_state` returned (:162) with a second
  fold read; `line_to` re-walks parents with `load` and `successor_of` per hop; `line_spans` loads each again.
- **First, write the fact** (`tests/edges/test_supersede.py`, read `tests/CLAUDE.md` first): a line superseded twice
  reads three spans, oldest first, each with its `cut_round`; a parent whose line was taken back (a launch clears
  `superseded_by`, `cycle_state.py:187`) cuts the line at its fork. Green at BASE, green at the tip.
- **The decision:** `runs_on` is read through the keyed read (`self.read(hop, CYCLE_FACTS).superseded_by`; PLAUSIBLE
  equal to `successor_of` at the head, which reads the same fold's `facts` :1263: prove it on the fact above).
  `successor_of` then has one caller and folds into `supersede_line`, THE forward walk, which stays where the
  `SUPERSEDE_LINE` scope needs it. `line_to` goes: the line ending at a cycle is one pure function over a campaign's
  listed indexes (`CampaignStore.campaign_cycles`, read once), beside `CycleIndex` in `domain/cycle_index.py`
  (`bench/` is rank A5 and cannot import `hierarchy_subtree.py`, A8). `line_spans` calls it and takes `cut_round`
  off the same listing. Grep the new name first.
- **Faithful means:** `line_to` loaded ancestors only; the listing folds every cycle of the campaign, and
  `line_spans` runs at run entry (`runner/entry.py:84`). Prove an unreadable SIBLING ledger refuses no run it let
  through at BASE, or read the ancestors alone and say so.
- **Then, prove or leave the tree:** if `_superseding`'s pairs (:346–353) can be built from that function's edge
  with `tests/rules/test_line_hierarchy.py:153–176` byte-equal, they are; if the relations differ (two supersede
  forks off one parent), the tree's walk stays, and the row is cut to that open half, named.
- **Holders:** `campaign_store.py:84, 159–162, 500–508`; `read_model.py:1259–1271`; `bench/line.py:217–224`;
  `domain/cycle_index.py`; `hierarchy_subtree.py:344–354` (only if proven); the fact.
- **Probe:** `git grep -c "successor_of(" -- promptpotter/infrastructure/store/campaign_store.py` 2 → 0 (the row's);
  `git grep -cE "successor_of\b" -- 'promptpotter/*.py'` 5 (3 + 2) → 0; `git grep -c "def line_to" --
  promptpotter/infrastructure/store/campaign_store.py` 1 → 0.

### 3. The mint says whether its cycle was cut from another tree
- **Wrong:** `cycle_state.py::CycleState.record_rounds` (:711–713) and `read_model.py::_own_record` (:1275–1277)
  each unpack `minted.parent` and ask `sibling_cycle_id(parent) is None`. One picks rounds, one picks ledgers.
- **The decision:** `records/lineage.py::CycleMintedRecord` (:102) answers it as a plain property, beside
  `parent_cycle_dir` (:124); both readers ask the record. `CycleIndex.parent_cycle_id` (`cycle_index.py:74–76`)
  is the same rule's other face and stays. No field: the ledger's schema and the landing key do not move.
- **Holders:** `lineage.py:102–126`; `cycle_state.py:35, 708–714`; `read_model.py:40, 1274–1278`.
- **Probe:** `git grep -c "sibling_cycle_id(parent) is None" -- promptpotter` 2 (1 + 1) → 0 (the row's);
  `git grep -c sibling_cycle_id -- promptpotter/domain/cycle_state.py promptpotter/infrastructure/store/read_model.py`
  4 (2 + 2) → 0; `landing_key.json` unmoved.

### 4. `io.py` names the inner tree
- **Wrong:** `INNER_SANDBOXES_DIR` (`io.py:478`) and two comments (:477, :483). :477 also says "off-registry and
  hash-keyed": the tree is a flat registry named by its owner's path (`layout.py:128–131`).
- **The decision:** `INNER_TREES_DIR` (0 hits at BASE; `layout.py::inner_trees_dir` is its function), and the
  comments say what `layout.py` says. The value stays `.inner`: no path, no `KINDS` pattern, no step.
- **Holders:** `io.py:477–493` (the name on four lines, two comments); `layout.py:25, 121, 125`;
  `docs/research/benchmarks.md:110` ("inner runs (sandbox …": read it, fix the word if it means the tree). Not
  yours: a code sandbox (`README.md:170`, `connectors/CLAUDE.md:21`, `roadmap.md:596, 601`, `stable-api.md:18`),
  history (`CHANGELOG.md:537`) and the operator's `paper/notes/model-per-method.md:21` (report it).
- **Probe:** `git grep -ci sandbox -- promptpotter/infrastructure/store/io.py` 6 → 0 (the row's);
  `git grep -ci sandbox -- 'promptpotter/*.py'` 9 (6 + 3) → 0; `git grep -c INNER_SANDBOXES_DIR -- .` 8 lines
  (4 + 3 + the ledger row) → 0.

## Owns
The defs and holders above, and these ledger rows by title, deleted by the link that closes them: **Single-caller
store delegators…** (:137), **A one-statement archive wrapper…** (:141), **The inner tree still says "sandbox"…**
(:169), **A line's supersede chain is walked twice** (:948), **A chain-lifting mint is told apart in two places**
(:130). No other row of that section is yours: not :126, :133, :145–163, :174 on.
**Shared files** (seven chains run beside you; edit only your defs):
- `campaign_store.py`: yours `run_state`, `dataset_names`, `arm_acts`, `line_to` and imports :18, :70, :84.
  `window-c` has `lift_levels` (:436–444). `append`'s annotation (:226) is the left-out row's (:164): never.
- `hierarchy_listing.py`: yours `store_version` (:490–498); `window-c` has `_cycle_climb` (:139–143).
- `store/io.py`: yours the directory-name block (:474–494). `logs-on-log` has `append_jsonl` (:1309), `Appended`
  (:1297) and `append_line` (:1239).
- `store/read_model.py`: yours `successor_of`, `supersede_line`, `_own_record`, the two `_SCOPES` rows (:1287–1288)
  and import :40. `logs-on-log` has `Log` (:730–757), `ledger_log` and whatever its folded lines read through
  (`line_view` :1367, `_CheckpointedTail`).
- `bench/line.py`: yours `line_spans` (:217–224); the launch-carriers chain has `line_outlay` (:646).
- `domain/cycle_index.py`: yours one new function; `window-c` has `stood_below` (:79–83).
- `hierarchy_subtree.py` (link 2, only if proven): yours `_superseding`; `window-c` has :171.
- `docs/specs/code-debt-cleanup.md`: shared by row with every chain; yours the five rows above, nothing else.
**Never touch:** `inner/tasks.py`, `telemetry.py::billing_ledger`, `spend_book.py` (the `billing_ledger` row is
`window-c`'s); `ruler_store.py`, `tenant_dataset_store.py`, `user_store.py` (`logs-on-log`); `registry.py`,
`worker.py`, the launch carriers; `scripts/gatehouse/*`, `scripts/gate.py` (`gate-probes`); `webapp/**` and the
generated door (`browser-door`); `maintenance/steps.py`; `stores.py`;
`optimizers/**`; `knobs-model`'s and `rewrite-kind`'s files (their briefs, this folder).

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger, none raised.
- **At the tip:** the full gate, then `gate.py --against 529c5856a`: every fingerprint, the estimator, every
  optimizer's decisions and requests, and `WORLD` UNMOVED. `landing_key.json` unmoved; `land-data --dry-run` on a
  copied BASE home names nothing. `git grep -cE "\bStores\b" -- 'promptpotter/*.py'`: 489 in 77 files, not raised.
- **LEAN:** `git diff --shortstat 529c5856a HEAD -- promptpotter` per link; this chain is deletions and folds, so a
  net-positive link is hunted, never accepted by count.
- **Docs, same commit:** the five ledger rows; `store/CLAUDE.md` and `infrastructure/CLAUDE.md` cite no moved def
  (0 hits at BASE): re-grep at the tip. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `run_state` sets `inner` and `runs_on` on a `RunState` after `run_state.py::derive_run_state` built it (:162):
  the caller completes what the callee owns.
- `_superseding` re-derives "every fork that superseded this parent" from child indexes while
  `CycleFacts.taken_forks` holds it and `CycleIndex` does not carry it.
- `superseded_through`, `Reach` and `retired_by` (`hierarchy_subtree.py:79–104`) are pure generics in a rank-A8
  module that only it and one test import.
- `MeasurementArchive.signature` (:436–442) returns `None` for no files; the folded signature returned `()`.

## Next pass (by def)
1. **The tree reads the line off the fold** [a `CycleIndex` field; whether `index.json`'s row moves the landing key is unread: check `KINDS` first]: `CycleIndex`
   carries `taken_forks`, and `_superseding` goes. After link 2's proof says which relation the tree needs.
2. **`derive_run_state` returns a whole `RunState`** [none]: `inner` and `runs_on` set where the state is derived.
3. **`CampaignStore.append` and `billing_ledger`** (row :164): after `window-c` lands `inner/tasks.py`.
4. **`Stores` is the opened account** (move 4): its own chain; this one only keeps its count from rising.

**Push:** `arc/store-callers`. **Report** (`out/store-callers-report`, ≤400 words): links +added/−deleted; probes
before → after; link 2's two proofs (the `runs_on` premise, the tree's relation); every key unmoved, or named with
its cause; the landing key; the `Stores` count; gate; Rows; Symptoms.
