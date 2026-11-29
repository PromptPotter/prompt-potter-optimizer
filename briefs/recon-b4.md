# recon-b4: census for batch 4, read at `700a462b9` (`wt-base-w2`)

Spans are ast line counts at the rev. Paths are under `promptpotter/` unless they start with `scripts/`,
`tests/` or `webapp/`. "debt:N" is a line of `docs/specs/code-debt-cleanup.md`. The worktree is untouched.

## 0. Findings that change the plan
- **Two of batch 3's four "filed" rows are in no debt doc.** `msg-wr3-chain.txt` says "Filed: the readout feeds
  its own copy of the state, a fork's fold snapshot is keyed off its own file alone"; its patch adds one row
  (the restated dashboard row) and neither title is in the worktree's doc nor the desk's dirty copy. Both
  defects stand in code (§ 7). Owed: two rows, or the chain that closes them files and deletes them.
- **`complexity_ledger.py --edges` prints the 11 ladder edges, not the type cycles.** The 10 cycles below come
  from `_type_cycles`'s own walk, run read-only with `-B`.
- **Six map rows are closed**: 24, 49, 64 by wr2-resolve (`3516f8f66`); 112, 113, 114 by wv-judge (`2ee0de0b9`).
  64 left a successor, "A node's param stamp admits a knob stamp" (debt:503).
- **Narrowed or answered from code**: 34 is half done (§ 1); 116 and 45 are half answered (§ 6, § 2); 50 is
  62's second link (§ 1); the fitness-terms row's site was not found, and the snapshot row has no trigger (§ 6, § 7).

## 1. N9r rest (map 24, 34, 49, 50, 61, 62, 64, 66)
Closed by wr2-resolve: 24 "A launch's config is carried twice", 49 "Preflight is handed a selection beside
the config", 64 "A stamp per knob path is three hand-kept maps" (successor debt:503 stands). Standing: 34
"A connector's two-valued term reaches no scorer" (debt:272, narrowed), 50 "A check-in's cycle plan selects
beside its landing's refusal" (debt:374, Held), 61 "Params are not one fold" (debt:478), 62 "A resolved
dataset is resolved again past the seam" (debt:488), 66 "The node document is typed two ways and the L2
steer is a side memory" (debt:513; its steer half waits on R0). Old code by def:
- **61**: `domain/pipeline_overlay.py:90 fold_output_contract` (31) and its 3 callers:
  `application/pipeline_resolve.py:379 resolved_output_schemas` (15, call :383),
  `application/preflight.py:243 refuse_off_contract` (15, call :247),
  `domain/opt_search_point.py:178 OptSearchPoint.configured` (7, call :183);
  `application/initialization/wiring.py:359 _starting_prompts` (14), laid after the fold inside
  `wiring.py:375 bind_resolution` (39, the post-fold at :393-397). Re-test count is 4, as the row says.
- **62**: `application/datasets/loaders.py:293 definition_source` (3) with 5 re-reads at :315, :324, :331, :346,
  :369 and a sixth in `initialization/mint.py:1148`; `loaders.py:343 fetch_bank` (16), `:361 held_bank` (14),
  `:377 resolve_bank` (3); `pipeline_resolve.py:326 basis_source` (12, the `CONNECTORS.get(name)` at :331);
  `domain/checkin_draft.py:17 UploadBasis` (10, `connector: str`). The carrier to widen:
  `infrastructure/store/dataset_access.py:58 ResolvedDataset` (11; four fields, no definition).
- **34**: `pipeline_resolve.py:450 graded_scorer` (11) compiles from `Grading` and judges only
  (`two_valued_terms(grading.judges)` :458) though `Resolution.connector` sits at :475;
  `scoring/formula/matchers.py:499 fitness_scale_of` (7); `scoring/formula/compiler.py:330-393` takes
  `two_valued_terms`. `Scorer.two_valued` exists (compiler.py:366, :393). What is missing is a `CellTerm`
  that declares two-valued and reaches the compile.
- **50** (open; answered): no. `wiring.py:190 init_services` (21) takes a dataset **name** and calls
  `resolve_dataset(stores, dataset_name)` at :206; `mint.py:1176 open_checkin` lands first
  (`_land_draft`, `mint.py:1120`, 46, off the loop at :1191) only so that name resolves on disk.
  `wiring.py:153 session_bank` (35) and `datasets/authored.py:365 dataset_experiment` (11) read the landed
  definition too. A `Session` can bind a draft-held dataset only once `ResolvedDataset` carries its read
  definition: **50 is row 62's second link**, not a separate move. `mint.py:280 resolve_cycle_plan` (19)
  is the second selection.
- **66**: the bags: `domain/pipeline_params.py:84 NodeCall` (56), `domain/search_point.py:22 NodeConfig` (19),
  `domain/pipeline_schema.py:1072 node_config_schema` (127), `domain/pipeline_manifest.py:54 ManifestNode` (8),
  `application/datasets/prompts.py:14 pipeline_node_overlay` (10), `domain/pipeline_parsing.py:260 _registered` (7).
- **debt:503**: `pipeline_schema.py:611 ParamSource` (admits `KnobLayer`); `pipeline_responses.py:468
  optimizer_setup` (28, `stamps` :472); `domain/records/run_wiring.py:102 MintLaid` (9, `stamps` :110).
Owns: `pipeline_resolve.py`, `wiring.py`, `preflight.py`, `datasets/loaders.py`, `pipeline_overlay.py`,
`opt_search_point.py`, `origin.py`, `bench/node_context.py` (61's `configured` caller), `scoring/formula/*`,
`domain/cell_terms.py`, `dataset_access.py::ResolvedDataset`, `checkin_draft.py`, `mint.py:1120-1195`; for 66
the six `domain/pipeline_*` and `search_point.py` modules.
Collisions: N6r at `dataset_access.py` (its `Stores` typing, :39-40 and ten signatures :282-424, against
`ResolvedDataset` :58-69); the readout row at `views/readout.py:215` (`session.bound_resolution`);
N10r row 21 at `open_cycle.py` (no shared region); R0 at the member face for 63 and 66's steer.

## 2. N10r rest (map 21, 44, 45)
- **21** A resume's divergence check and its cut are one off-loop function (debt:195): standing. The site is
  `initialization/open_cycle.py:367` (the map's :396 is stale; the row's re-test grep no longer matches the
  spelling, so it passes falsely). Old code: `bench/resume.py:174 resume_with_divergence_check` (32); the
  decision is :187-198, the writes `rewind_to_round` / `act` are :199-203, the cut is `_branch` at :205.
- **44** A provider hold is filed twice under a nested run (debt:352): standing.
  `infrastructure/llm/send_pacing.py:330 Backpressure._announce` (21): the root lookup :337-338 and the
  two-ledger loop :339; `_heard` is keyed by ledger only for it.
- **45** An outer run's overshoot may read its own ledger alone (debt:358; open, half answered): the stop's
  `StopSpend.spent` reads `LEDGER_SPEND` over the run's own ledger (`runner/entry.py:100`; the result's at
  :181), though the enclosing lines exist (`domain/cycle_state.py:1262 LINE_SPEND`, `:1264 CYCLE_SPEND`), and
  `domain/money_fold.py:316-317` keys `overshot` by `call.ledger`. The cap counts go through
  `jobs/holds.py:523 spend_counts` (charges by hold), not traced through an inner hold: the L4 leg decides.
Owns: `bench/resume.py`, `open_cycle.py:355-372`, `send_pacing.py:330-350`, `runner/entry.py:92-104, :181`.
Collisions: E5 owns `send_pacing.py` whole (region `_announce` must be named); the dashboard row at
`open_cycle.py:176-209`; the spawner's-book row at `spend_book.py` and `holds.py`.

## 3. N6r rest: the 10 type cycles
| # | Typed import | Knot | Closed by |
|---|---|---|---|
| 1 | `infrastructure/store/account_trail.py:30` → `stores.Stores` (used :117) | store hub | N6r |
| 2 | `infrastructure/store/dataset_access.py:40` → `stores.Stores` (10 signatures) | store hub | N6r |
| 3 | `infrastructure/store/session_pointer.py:20` → `campaign_store.CampaignStore` (used :67) | store hub | N6r |
| 4 | `infrastructure/llm/spend_book.py:64` → `campaign_store.CampaignStore` (field :204) | store hub | N6r |
| 5 | `domain/pipeline_params.py:26` → `pipeline_schema` | node document | N9r row 66 |
| 6 | `domain/search_point.py:15` → `pipeline_schema` | node document | N9r row 66 |
| 7 | `domain/stop.py:17` → `fork.RebaseRequest` | the close's `panel_precision` | the row at debt:26 |
| 8 | `application/datasets/origin_readiness.py:20` → `pipeline_resolve.Resolution` | unnamed | no move names it |
| 9, 10 | `optimizers/potter/dispatch/bundle.py` → `facade.py`; `compose.py` → `bundle.py` | potter dispatch | no move names it |

**N6r closes 4 (10 → 6).** "The layering is fictional at runtime" (debt:38) stays open after it, and its text
is stale: `account_spend`, `archive_queries`, `run_scope` and "bench ↔ the plugin contract" hold no cycle now.
Owns: the four files above plus a protocol module (wr3-scope's `domain/run_handles.py` is the pattern).
Collisions: N9r row 62 at `dataset_access.py`; the spawner's-book row and row 44 at `spend_book.py`.

## 4. N12r (map 60, 111)
- **60** `shared/errors.py::NextAct.kind` is a hand Literal of seven kind strings (debt:463): standing.
  `shared/errors.py:104 NextAct` (32; the Literal is :115-124); `domain/command_kinds.py:1430 takes_act` (15),
  the import-time check that exists because of it; `command_kinds.py:1276` `OpenDatasetDraftPayload.dataset_name:
  str` where :1212 and :1228 take `DatasetName`.
- **111** A read verb is still written beside its row (debt:893): standing. `presentation/cli/main.py:274
  _read_verb` (4) and its 8 rows from :623 to :826 (about 210 lines of help and `Arg` tuples).
Owns: `shared/errors.py:104-135`, `command_kinds.py` (the read table lands here or beside `ReadKind`),
`cli/main.py`. Collisions: none inside this list. E1 meets it later at `shared/errors.py`.

## 5. E3 (map 86, 87, 88): all three standing; its dependencies (wr3-subtree, wr3-chain) are landed
- **86** Head-to-head re-reads every pair's bench per GET (debt:709): `evidence/head_to_head.py:498 _read_apart`
  (7), the `pair_on_bench` call :544, the `standing_rounds` re-fold :580 and the spend read :600.
- **88** The lineage subtree sorts every candidate per candidate (debt:721): `application/hierarchy_subtree.py:165
  earlier_measured` (9), the `lru_cache` `SequenceMatcher` at :253-256, `:274 _descent` (58), called per
  candidate at :521. The row's `242-318` is stale.
- **87** The live reads re-serve history per poll (debt:715): `infrastructure/projections/event_stream.py:37
  snapshot_frame` (15); `application/served_dashboard.py:830-937` hashes the closed series for `series_held`.
Owns: `head_to_head.py`, `hierarchy_subtree.py`, `served_dashboard.py`, `event_stream.py`, a record kind under
`domain/records/` and its fold in `domain/cycle_state.py`. **Data: a new record kind re-keys run data.**
Collisions: `cycle_state.py` with nobody else in this list (the readout and snapshot rows edit
`readout.py` and `read_model.py`); "A cold dashboard read races its facts' first write" (debt:213) sits in
`served_dashboard.py` and rides it.

## 6. E7 rest (map 112, 113, 114, 116, 132, 135, plus § 14's new row)
Closed by wv-judge: 112, 113, 114. Standing: 116 "Two wounded legs move under load" (debt:928), 132 "capo's
skip twin moved once on the Windows desk" (debt:1036; no root, five desk runs), 135 "Nothing checks that an
offline run reproduces the keys it wrote" (debt:1059), "A readout's fitness terms print in arrival order"
(debt:918), and a fifth in the same file, "A controlled arm's derived files are read from the wrong
workspace" (debt:1067).
- **116, the type half is yes; the path is untraced.** `infrastructure/store/io.py:873 _holding` (8) raises
  `TimeoutError` at :875; `infrastructure/store/read_model.py:551 LedgerIndex.shielded` (21) catches `OSError`
  at :558, which `TimeoutError` is, and appends a `derived_file_stale` warning (:564-571): the moved
  `round_warnings`. Not shown: that a projection's write (`readout.py:244 append_line`,
  `live_dashboard.py:44 write_json`) reaches `io.py:908 write_lock`. If it does, the fix is engine code.
- **135**: `scripts/offline_run.py:1542 _CAMPAIGN_ID`, substituted at :1573; the gate's check is
  `scripts/gate.py:2066-2076`. No fixpoint check exists.
- **debt:1067**: `scripts/offline_run.py:900 BehaviourTrace.derived` (7).
- **debt:918**: `domain/arm_reading.py:80 fitness_terms_text` (3) prints mapping order;
  `domain/cell_fold.py:35-43` builds `term_means` from the `fitness_terms` list, which
  `domain/fitness_fold.py:347` has sorted since `f73c3cb84` (two days before the row was filed). **Site not
  located**: it is on the `potter/l4` outer's path, or the row is stale. Its root is a fold's, not the judge's.
Owns: `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/gate.py:2066-2076` for 135 and 1067.
Collisions: 116 with E5 (`io.py` lock helpers) and the snapshot row (`read_model.py`); debt:918 with the
readout row (domain fold, `views/render/phase.py:178`); E2's fixtures at `scripts/offline_world.py`.

## 7. Batch 3's new rows
- **The dashboard is written twice a launch beside its closes** (debt:129): standing.
  `initialization/open_cycle.py:176 enter_cycle` (34): the checkout built at :185 and drained at :188. The
  wiring refusal at :186-187 reads the checkout's state, so it re-homes when the drain goes. Other writers:
  `commands/measuring.py:112-114`, `infrastructure/store/campaign_store.py:295`; the checkout is
  `infrastructure/projections/live_dashboard.py:17` (28).
- **The readout feeds its own copy of the state**: in code, not in the doc. `application/views/readout.py:147
  ReadoutProjection` (529): `self._cycle = CycleState()` :205, replaced by `chain_state(cycle_dir)` :227 (a
  `deepcopy`, `read_model.py:781`), then fed per record at :257. Beside it stands "A launch's readout grades
  under the unlocked criterion" (debt:208): `readout.py:215` and the fold at :391 with `self._res.scorer`.
- **A fork's fold snapshot is keyed off its own file alone**: in code, not in the doc.
  `read_model.py:708` keys the pickle by `own path | own file sig | _fold_code()`, while a fork's state starts
  from its parent's at the cut (`read_model.py:645`, `:757 _parent_state`, `CycleState.forked` at
  `domain/cycle_state.py:525`). A parent rewritten in place or replaced leaves the child's snapshot valid by
  key and stale by content. No trigger was found: a rewind is an append (`campaign_store.py:598`) and no
  `write_jsonl(` caller rewrites a ledger. Restore and stash: :688-697, `:792 _restored`, `:805 _stash`.
- **The spawner's book rides `InstrumentMode` only to reach a hold** (debt:324): standing, 2 hits:
  `application/jobs/holds.py:378` (in `:338 admit_money`, 59) and `:465` (in `:461 hold_job`, 7); also
  `infrastructure/llm/spend_book.py:360 SpendBook.nest` (3) and `infrastructure/run_scope.py:38 InstrumentMode` (10).
Collisions: `open_cycle.py` (dashboard :176-209 against row 21 :355-372; `drain_cycle` :212-220 calls
`rescope(book=book.enclosing)`, the spawner's-book concept); `read_model.py` (snapshot :640-810 against
row 116 :551-571); `spend_book.py` and `holds.py` (spawner's book against rows 44, 45 and N6r's cycle 4).

## 8. E2, browser-only links
- **Generated fixtures** (A hand-kept mirror of the served shapes, debt:812): standing.
  `webapp/lib/test-fixtures.ts` is 663 lines, 33 exports, imported by 29 files; the generator to extend is
  `scripts/build_ts_types.py` (671); values come from `scripts/offline_world.py` (1,213), which E7 owns.
- **Words with no served-field dependency**: "The node surface re-words what `domain/` serves" (debt:756),
  first half only: `webapp/components/node-surface/MeasurementRun.tsx:125, :220, :223` write "rejected" though
  the file imports the generated `ARM_END_INFO` (:4). "The TS row union borrows the Python deep-read union's
  name" (debt:770): `webapp/lib/api/types.ts:32-34`. "Candidates and node-surface keep words and fallbacks"
  (debt:883): `SnippetLibrary.tsx:40 FACET_LABEL` needs a `Worded` table through the generator.
- **Not browser-only**: `NodeSurface.tsx:240` (the server must close the schema) and
  `FitnessRankSummary.tsx:37` (needs served labels).
Owns: `webapp/lib/test-fixtures.ts`, the 29 importers' import lines, `scripts/build_ts_types.py`, the three
`.tsx` sites. Collisions: E7 at `scripts/offline_world.py` only (one new export function).

## 9. `wr4-wake` (E5): staleness and collisions
- Every named symbol stands: `send_pacing.py:265 Backpressure._hold`, `scoring/turns.py:595 _ScoringPhase.until`,
  `infrastructure/backend.py:138 MachineSlots._wait` and `:168 _SENDING`, `host_surface.py:479 _task_result`,
  `commands/dispatcher.py:442 _settled`, `store/io.py:749 _poll_lock`, `tests/test_security.py:4766`.
- **Done-when misses a constant**: `io.py`'s `_LOCK_POLL_S` (:762, :847). It binds `briefs/wr4-shared.md`,
  which is not in `tmp/w` yet. The map puts E5 after N8r at `turns.py`; N8r's rest there (debt:246) stands.
- **Collisions**: row 44 at `send_pacing.py:330-350` (wake's Owns take the file whole); row 116 at
  `io.py:872` and `read_model.py:551` (a blocking lock handoff changes when the timeout fires, so 116 belongs
  in this chain); "A child's ran-lines differ between two runs" (debt:1026) names `turns.py`, so wake reports
  traced ran-lines for its 3 named children.

## 10. Batch 4: seven chains, backbone and net deletion first
| # | Id | End-state shape (one collapse) | Rows | Owns (shared regions named) |
|---|---|---|---|---|
| 1 | **wr4-views** | Every derived view reads the chain's fold: the readout holds no fed copy, a launch's first dashboard write is its first close, and a fork's snapshot is keyed by its chain. | dashboard twice (debt:129); readout's own copy; fork snapshot key. By file, not root: readout grades unlocked (debt:208); fitness terms order (debt:918) once its site is located | `views/readout.py`, `live_dashboard.py`, `read_model.py:640-810`, `open_cycle.py:176-209`, `commands/measuring.py:105-115` |
| 2 | **wr4-params** | Params are final once folded and the scorer compiles with the run's connector: no post-fold, one compile. | 61; 34 by file, not root | `pipeline_resolve.py:379-393, :450-500`, `pipeline_overlay.py`, `wiring.py:359-413`, `preflight.py:243-257`, `opt_search_point.py`, `origin.py`, `bench/node_context.py`, `scoring/formula/*` |
| 3 | **wr4-money** | A nested run's money has one filing and one book: a hold is filed on its sender, the outer's stop reads the enclosing spend, and admission takes the spawner's book as an argument. | 44, 45, spawner's book (debt:324); 21 as a second link | `jobs/holds.py`, `spend_book.py:355-365, :500-510`, `run_scope.py:38-47`, `runner/entry.py:92-104, :181`, `send_pacing.py:330-350`, `bench/resume.py`, `open_cycle.py:210-222, :355-372` |
| 4 | **wr4-hub** | Each store part types the protocol it reads; none imports the hub back. `type_cycles` 10 → 6. | narrows debt:38 (cycles 1-4) | `account_trail.py`, `session_pointer.py`, `dataset_access.py:39-40, :282-424`, `spend_book.py:63-64, :204`, one protocol module |
| 5 | **wr4-verbs** | An act and a read name their kind by a domain row: no kind string in `shared/`, a read verb derived whole. | 60, 111 | `shared/errors.py:104-135`, `command_kinds.py`, `cli/main.py` |
| 6 | **wr4-wake** | No wait reads a clock; a waiter is woken by the write it waits on. | 31, 52; 116 if its path is confirmed | as drafted, minus `send_pacing.py:330-350`, plus `read_model.py:551-571`; fix the done-when (`_LOCK_POLL_S`) |
| 7 | **wr4-lineage** | A lineage fact (descent, "read alike", a closed series) is banked once on the ledger and served. | 86, 87, 88; cold dashboard read (debt:213) rides | `head_to_head.py`, `hierarchy_subtree.py`, `served_dashboard.py`, `event_stream.py`, a record kind, `cycle_state.py` |

Shared files, by region: `open_cycle.py` (views :176-209, money :210-222 and :355-372); `spend_book.py`
(money :355-365 and :500-510, hub :63-64 and :204); `send_pacing.py` (money `_announce`, wake the rest);
`read_model.py` (views :640-810, wake :551-571). Row 21 rides wr4-money by file, not by root: make it a
one-file fix if the chain should stay pure. `wr4-lineage` alone adds lines and re-keys run data, so it is last.

**Ready, outside the seven (disjoint, start when a slot frees):**
- **wr4-judge** (the judge proves its own keys: 135's fixpoint check and debt:1067's workspace), scripts only.
- **wr4-fixtures** (served-shape fixtures are generated, the hand builders go; the three browser-only word
  sites ride): `webapp/lib/test-fixtures.ts` (−663), `scripts/build_ts_types.py`; shares
  `scripts/offline_world.py` with wr4-judge, one new function.

**Not ready, and why:**
- **R0**, row 63 and row 66's steer half: the operator's round-0 decision.
- **Row 66's typed-bag half and debt:503** (one typed node document; closes cycles 5-6): ready by dependency,
  but it edits `pipeline_overlay.py` and `pipeline_resolve.py` under wr4-params. Chain it behind wr4-params.
- **Rows 62 then 50** (a resolved dataset carries its read definition, then a check-in plans off the draft):
  one chain of two links; it meets wr4-hub at `dataset_access.py` and wr4-params at `wiring.py`. Next batch.
- **Rows 132 and 18**: no root; desk runs first. 116's load re-test needs the desk too, after wake.
- **E2's served links, E1, E4, N13, E6**: unlanded dependencies (E1 after wr4-verbs and wr4-money; E4 after
  wr4-hub). **debt:38 to zero** also needs the node document, debt:26 and an owner for cycles 8-10.
