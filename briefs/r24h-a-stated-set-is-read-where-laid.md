# r24h: a narrowing states only what differs from the layer it is laid over; the server words what heads a figure

## House rules
**Model: Opus** (two links; link 1 moves the landing key and the served contract). **BASE: `<BASE>`** = the sha
`git rev-parse origin/release/next` prints after a fresh fetch at claim (WAITS-ON below). At writing it was
`aa01e6694` (r14b), on `50807c6ac` (r02c), on r24f-2's landing `398f4b024`, on `cabc247b2` (r10e). Record it and use
the sha everywhere. Cites: link 1's files were read at `cabc247b2`; `git diff --stat cabc247b2 aa01e6694` names none
of them. Link 2's were read at `398f4b024`, every line hint recounted at `50807c6ac`, and `aa01e6694` touches none
of them. Recount each at `<BASE>`; defs are the cite, lines a hint. `briefs/common.md` binds you; where this brief
differs, this brief wins. **It differs:**
1. **No new test, no judge hunk, no frozen leg first (lead, 2026-12-17).** The proof is the probes, the step's walk
   over the home you build (link 1, part 4), `gate.py --changed` and the tip's `--against`.
2. **One fenced directory is lifted for you:** `tests/edges/step_homes/<the landing key BASE holds>/`, link 1's step
   home. A scratch edit of a judge file builds it and is never committed (link 1, part 4).
3. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): their lines ride your report, verbatim. `doc-claims` may read red where the ledger cites
   a def you delete (`NodeConfigParam.permitted_stated`, `FACET_LABEL`, `RATE_PRICED_LABEL`): expected, named for the
   lander.
4. **`--against <BASE>` builds the base's legs itself**: no `/tmp/base` + `/tmp/hb` pair for equals-main. You still
   add a worktree of `<BASE>` for link 1's probes 3 and 4.
5. Every generated file and `complexity_ledger.py::BASELINE` you regenerate by its script, never by hand; the lander
   regenerates each after the cherry-pick. The co-author line names the model you run as.

**NOT LANDED:** `git grep -c "permitted_stated" <BASE> -- promptpotter/domain/pipeline_schema.py` prints 3, and
`git grep -c "const FACET_LABEL" <BASE> -- webapp/components/node-surface/SnippetLibrary.tsx` prints 1. Either prints
nothing: stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24h <BASE>`; if `origin/wip/r24h` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r24h`, `arc/r24h`,
`out/r24h-report`. Commit as soon as your first edit compiles, push `wip/r24h` after every commit, a `wip:` commit at
least every ~20 minutes. No xdist, no WSL gate, no paid call. **Each link ends:** its probes read,
`python scripts/gate.py --changed` green but house rule 3's `doc-claims`, one commit `type(scope): title` whose body
names `r24h link N` (link 1: the step, L and P old → new), `git push origin HEAD:refs/heads/wip/r24h`.

**WAITS-ON (content checks at `<BASE>`; any false: stop, build nothing):**
- r24f-2 landed (link 2 reads its spend sentence): `git grep -c "def billed_beside_incurred_text" <BASE> --
  promptpotter/domain/money_text.py` prints 1.
- r10e landed (it edits `pipeline_schema.py`'s `ParamFacts`, `NodeParam` and `param_row`): `git grep -c "def _lever"
  <BASE> -- promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py` prints nothing.
- **r24g is not a wait (lead, 2026-12-17; the ledger row's WAITS-ON r24g is dropped).** At `cabc247b2` it had not
  landed (`git grep -c "descend" -- promptpotter/domain/command_payloads.py` printed 3,
  `git grep -c "pathOfAddress" -- webapp/lib/ids.ts` printed 1). Your file set shares no source file with it: its
  link 2 owns `launching.py` and `bench/fork.py`, and you open neither. You share only the `STEPS` tail. Print both
  counts in the report.

**ORDER (lead, 2026-12-17).** r24f-2, r02c and r14b have landed (r14b at `aa01e6694`, moving L to
`fe2f576b680ec132`).
- **r16c and r14c share no hand-edited file with you.** r16c's file set: `money_fold.py`, `spend_rollup.py::metered`,
  `records/money.py`, `telemetry.py`, `spend_book.py`, `run_handles.py`, `reuse_cache.py`, `openai_compat.py`,
  `sample_measurement.py`, `walk.py`, `turns.py`, `bench/llm_call.py`, `judges/call.py`, `base.py`, `harbor.py`,
  `domain/scoring.py`, `row_diagnostics.py`, `backend.py`, `domain/spend.py`. It runs `build_ts_types.py` and never
  edits it.
- **r21b shares ONE file, `domain/pipeline_schema.py`.** Its def there is `ParamLayer` (one member and its comment).
  Yours are `_narrowing_stated`, `NodeConfigParam.permitted_stated`, `narrowing_of` and `node_config_schema`'s
  `stated` lines. Neither touches the other's lines. r21b also moves L and P; the lander regenerates both and
  re-chains the `from` key.
- **r16g starts only on a base holding your landing** (the lead edits r16g's brief). It edits
  `answers.py::install_spend` at `:202`/`:221`, beside your `:203`/`:222`, and `money_text.py`.
- r16c, r21b and r14c each append a step or a home. The `STEPS` tail and every generated file are the lander's, who
  re-chains your step's `from`. A hunk of yours outside § The file set is a stop, named.

## ROOT IT CLOSES

**R24 · One wire model per subject; a surface words nothing; a served field has a reader**
(`docs/specs/code-debt-cleanup.md` § R24). Two clauses, one link each. R24's standing rule (operator, 2026-12-11):
show the acted-on fields, drop the rest; a surface words nothing, the server serves the word.

**Decided (operator, 2026-12-17; build it, never reopen it):** of the `permitted_stated` row's two roots, the second.
`permitted_stated` leaves the served and the recorded shape, and `narrowing_of` reads the stated set where it is
laid. Data: "its fine if any data is gone. we want a clean beautiful codebase". One step; what does not translate is
dropped.

**Decided (planner, then lead, 2026-12-17): a narrowing states what differs from the rows of the layer it is laid
over.** `narrowing_of` writes an axis's ticks where they differ, as a set, from the row's `permitted`, and nowhere
else. Each door hands it the rows of the layer its output lands on:
- **A fork** reads the rows its parent serves (`launching.py::cut_read`). Its output is folded key by key over the
  parent's line (`campaign_config.py::LaidSpan._narrowed` → `optimizer_narrowing`, `param_allowed_values` folds
  `Lay.KEYS`). Already so, no edit.
- **A draft** reads the declaration's rows: `was.declared.node_config_schema(steer_bound=False, laid=Folded())`, the
  chain before any narrowing, so a row's `permitted` is the declaration's. Its output replaces the node's block whole,
  as today. Lead, 2026-12-17, the critique's option (a).
  - An axis whose ticks equal the declaration writes nothing, so a restore clears its key.
  - An untouched narrowed or widened axis restates the block, which differs from the declaration, so it stays.
  - Once the declaration grows, a cleared axis follows it.
  - `Resolution.schema` is `running_only(self.declared, …).narrow(config.optimizer_narrowing)`, so the declared rows
    hold every param the draft's rows hold.
- **The fork press** (`launching.py::_narrows`) compares two outputs on the same rows. Its `own`
  (`allowed=row.options`) is the values-mode editor's untouched ask, so it stays as is: **never edit it.**

On the same rows, the new test writes a subset of what BASE's wrote. Where BASE did not read stated,
`permitted == options` (`_narrowing_stated`), so the two tests agree; where both write, they write the same ticks.
Every entry dropped is one whose ticks equal what the row permits.

Rejected:
- **Laying a draft's edit over its own block key by key.** No edit could then clear an axis: the draft's own rows
  already hold its block, so a restore writes nothing over it. A restored axis would pin the old declaration, and
  restoring a no-list model would write the catalogue again.
- **Passing the laid narrowing into `narrowing_of`.** Three callers would gain an argument.
- **A row-only test** (`permitted != options`). A widened enum serves `permitted == options`, because `options`
  folds the laid set into the menu.

**Facts the rule stands on** (recount; any false is a stop):
- **Knob rows never reach `narrowing_of`.**
  - A member knob's row serves its words as `permitted` over the laid set: `node_config_schema` spreads `**row.knob`
    after `"permitted"`.
  - But `knob_schema` is set only by `optimizer_manifest.py::_carrying_knobs`, on the optimizer's own schema.
  - Every caller's rows are the target's (`Resolution.declared` / `cut_read`).
  - The inner pipeline an L4 outer targets is a declaration dict (`domain/l4/cells.py::InnerCells.pipeline`).
- **No identity reads a fork's laid narrowing.**
  - `domain/treatment.py::Treatment` holds prompts, manifest and behaviour.
  - `initialization/mint.py::resolve_resume` checks drift on the root cycle alone.
  - The babysit stamp is filed at the mint (`bench/fork.py::cut_fork` → `CycleMintedRecord(babysat=…)`), never
    re-derived.
  - A fork's own verdict reads the parent's resolved schema (`pipeline_resolve.py::permitted_narrowing`). A later fork
    of it reads its laid narrowing, so Move 2 reaches stored forks' children; their own filed `babysat` stamps stand.

Rows, each in or out:
- **`permitted_stated` is served and no surface reads it** (r10c, 12-16): **IN, link 1, closed whole.** Re-test:
  `python scripts/complexity_ledger.py` lists no `permitted_stated` under `p_served`, 8 → 7.
- **A figure is headed by a browser word beside a served label** (r24f-2's landing, 12-17; owner r24h): **IN, link 2,
  closed whole.** Re-test (the row's own regex misses OpenedCell's `<dt>Billed</dt>`):
  `git grep -nE '"(Billed|Incurred)"|>(Billed|Incurred)<' -- webapp/components` prints nothing.
- **Candidates keep words for served sets** (`SnippetLibrary.tsx`'s `FACET_LABEL`): **IN, link 2, closed whole.**
  Re-test: `git grep -n "const FACET_LABEL" -- webapp/components` prints nothing. Its "rides with NODEUI" is the
  facet derivation (`valuesOf`), which stays in the browser and is not this row.
- The other seven `p_served` survivors: **OUT.**
  - `SpendRollup.total_incurred_usd`, `SpendRollup.total_tokens_used`, `SpendBucket.incurred_unpriced_tokens` and
    `SpendBucket.incurred_unpriced_parts` belong to r16f.
  - `BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets` are read by a decision and have no owner.
- **OUT, r24i:** `MeteredSpend.replay_line` / `StopSpend.meter_lines` wording, and `answers.py::install_spend`'s hand
  "billed +" (`:202`, `:221`).

**The census** (recount at `<BASE>`; a holder outside § The file set is a cut, one line in the report's ledger
lines):
1. `git grep -n "permitted_stated" -- promptpotter webapp scripts tests ':!*.generated.*'` prints 3 lines, all in
   `domain/pipeline_schema.py`: the field (`NodeConfigParam`, `:804`), its write in `node_config_schema` (`:1314`) and
   its read in `narrowing_of` (`:1060`). Generated: `openapi.generated.json`, `types.generated.ts`,
   `served-values.generated.ts`, one each.
2. `git grep -n "_narrowing_stated" -- promptpotter` prints the def (`:136`) and two calls in `node_config_schema`
   (model branch `:1283-1287`, enum branch `:1295`), plus `stated = False` (`:1269`).
3. Callers of `narrowing_of`: `datasets/draft_patch.py::patched_draft` (`:105`; its rows `node_rows(stores, was)`,
   `:102`, the module's only `node_rows` read), `commands/launching.py::_narrows` (`:208`, twice),
   `domain/campaign_config.py::LaidSpan.narrowing` (`:541`, read only by `_narrowed`).
4. Where a `NodeConfigParam` is recorded (each moves L):
   - `records/lineage.py::CutRead.rows`, on a `cycle_minted` line's `cut`;
   - the kept answer of a `resolve-origin` command (`commands/campaign_acts.py::ResolveOriginResponse` at
     `draft.pipeline.node_config_schema` and `draft.pipeline.optimizer_setup.node_config_schema`), on a
     `command_ack` line's `answer`.
   Every dumped row carries the key (`strict_model.py::filed_dump` keeps defaults).
5. Committed step homes holding either: `git grep -c "permitted_stated" -- tests/edges/step_homes` prints nothing. No
   leg forks with a node narrowing or resolves an origin (`git grep -nE "node_narrowing|resolve.origin|ResolveOrigin"
   -- scripts tests/journeys` prints nothing).
6. Tests pinning either rule: `git grep -n "narrowing_of\|permitted_stated\|_narrowing_stated" -- tests webapp/lib`
   prints nothing. `tests/rules/test_pipeline_overlay.py` builds a `NodeConfigParam` without the field and stays.
7. Link 2: `git grep -n "RATE_PRICED_LABEL" -- promptpotter scripts webapp ':!*.generated.*'` prints:
   - the def (`money_text.py:8`), `CEILING_METER_LABELS` (`:11`) and `rate_priced_text` (`:27`);
   - `answers.py:38, 203, 222` and `build_ts_types.py:34, 478-479` (`_emit_served_words`);
   - `OpenedCell.tsx:7, 87` and `SpendBuckets.tsx:6, 42`.
   Hand spellings: `money_text.py::billed_beside_incurred_text` (`:83`, `:85`), `OpenedCell.tsx:83`,
   `SpendBuckets.tsx:39, 49`. `FACET_LABEL` and `type Facet` are only in `SnippetLibrary.tsx` (`:19, :40, :175`).

**The file set (every file this chain may edit; any other is a cut):**
- **Link 1:**
  - `promptpotter/domain/pipeline_schema.py`: `NodeConfigParam`'s field; `_narrowing_stated`, deleted;
    `PipelineSchema.node_config_schema`'s `stated` lines alone; `narrowing_of`'s test and docstring.
  - `promptpotter/application/datasets/draft_patch.py`: `patched_draft`'s `node_narrowing` block, its
    `pipeline_schema` imports, and the `node_rows` import it leaves unread.
  - `promptpotter/application/maintenance/steps.py`: one translator, one `Step` at the tail.
  - `tests/edges/step_homes/<BASE's landing key>/`.
- **Link 2:**
  - `promptpotter/domain/money_text.py`;
  - `promptpotter/application/views/render/answers.py`: its two `RATE_PRICED_LABEL` reads and the import;
  - `scripts/build_ts_types.py::_emit_served_words` and its `RATE_PRICED_LABEL` import;
  - `promptpotter/application/library.py`;
  - `webapp/components/measurements/OpenedCell.tsx`, `webapp/components/shell/SpendBuckets.tsx`,
    `webapp/components/node-surface/SnippetLibrary.tsx`.
- **By their scripts only:**
  - `promptpotter/infrastructure/landing_key.json` and `docs/specs/*.generated.json` (`build_specs.py`);
  - `webapp/lib/api/types.generated.ts` and `promptpotter/presentation/api/served_contract.py` (`build_ts_types.py`);
  - `webapp/lib/served-values.generated.ts` (the gate's `served-values` check);
  - `scripts/complexity_ledger.py::BASELINE`.
- **Read, never edited:** `commands/launching.py`, `domain/campaign_config.py`, `domain/records/lineage.py`,
  `application/pipeline_responses.py`, `application/pipeline_resolve.py`, `application/bench/fork.py`, every other
  `webapp/` file.

## Symptoms (read at `cabc247b2` and `398f4b024`)
In your files, each fixed by the link named:
1. **(link 1) `narrowing_of` tests the wrong set.** It tests ticks against the menu (`options`), not against the set
   the row lays (`permitted`), so it needs a served flag to know a set was stated. The flag is the root's patch.
2. **(link 1) List order alone reads as stated.** `_narrowing_stated` compares `permitted != options` as lists.
   - Trialled on potter's offline leg: `llm_only`'s `model` row serves `permitted` `[gpt-oss-20b:nitro, gpt-oss-20b]`
     and `options` `[gpt-oss-20b, gpt-oss-20b:nitro]`, the same two models ordered otherwise, and reads
     `permitted_stated: true`.
   - The menu is `selectable_models()`, which sorts, so this holds for every catalogue not declared sorted.
3. **(link 1) `node_config_schema` computes `stated` per row.** Its model branch reads `declared.model_options(
   declared_node)` for that alone (`:1283-1287`).
4. **(link 1) A model row whose served menu differs as a list from what it permits reads stated with nothing laid.**
   An untouched edit then writes that list as a narrowing. Where the node declares no model, the list is the
   catalogue, which `narrow` reads as `narrowed`. The new test writes nothing.
   - This closes at the draft door, where search-space mode sends `permitted`.
   - The steer fork's values mode sends the menu (`node-config.ts::configRows`). Both trees write it where it
     differs from `permitted`. That is out of your files and filed (§ Elsewhere).
5. **(link 1) `patched_draft` reads its edit against the draft's own rows, which hold its block.** Only the flag let
   a restore clear, one edit late. Part 2 reads the declaration's rows.
6. **(link 1) `narrowing_of`'s docstring** ("written where it DIFFERS from the menu") states the old test.
7. **(link 2) The word heading a spend figure is spelled three times:** `RATE_PRICED_LABEL` served as a loose
   constant, "billed"/"incurred" by hand in `billed_beside_incurred_text`, and "Billed"/"Incurred" by hand in the
   browser.
8. **(link 2) The browser declares the facet set** (`type Facet`) and words it (`FACET_LABEL`).

Elsewhere (rows the lander files under R24, each with its owner; all are more than one edit):
- **(r24i) `pipeline_schema.py::_axis`.** `AxisValue.user_added` is false for an enum value only the operator
  stated, because the enum `options` folds the laid set into the declaration's menu (`node_config_schema`,
  `options = [*menu, *permitted]`).
  - `_axis` reads only the served row, so no edit inside it can see the declaration's menu.
  - Unfolding `options` would drop the added value from values mode, which offers `p.options`
    (`webapp/lib/derivations/node-config.ts:94`).
  - Root: the row serves the declaration's menu apart from the laid set.
- **(r24i) "The steer fork sends the whole menu as untouched ticks".**
  - The steer fork's untouched axis ticks are the menu (`node-config.ts::configRows`, values mode). Under the new
    test that is a stated difference wherever the menu differs from what the row permits.
  - A fork that changes one row of a node narrows that node's model to a price-filtered menu and widens a
    line-narrowed enum to its declared menu (both trees). `launching.py::_narrows`' `own` cuts only an all-untouched
    node.
  - Root: an editor's untouched axis states nothing. Values mode ticks `permitted`, and the press's `own` reads
    `allowed=row.permitted`. `LaidSpan.narrowing`'s self-check is re-read for a steered value outside the ticks.
- **(r24i) "The model row serves the catalogue as `permitted` while the verdict permits nothing".**
  - On a node with no model list the row's `permitted` is the catalogue (`model_options` fallback). The editor
    offers that as clean picks to a steer-bound reader (`NodeConfigEditor.tsx`).
  - `permitted_models_from_narrowing` permits none there. The preview then babysits or refuses the pick the editor
    offered.
  - Root: one served reading of what a steer may pick; the search's draw stays `model_options`.
  - **Open decision for the operator when r24i is briefed:** on a node with no model list, a steer may pick nothing
    until a list is stated (lead's recommendation), or the whole catalogue.
- **(r24i)** `OpenedCell.tsx`'s other `<dt>` words (`Input tokens`, `Output tokens`, `Provider cache`) and
  `SpendBuckets.tsx`'s `By bucket` / `Line total`: hand words with no served table.

## What the planner and the critic trialled (scratch, nothing committed)
- **Keys at `50807c6ac`** (the planner, then the critic on the same tree):
  - L `9943b7c03b521b20` → `78b943345e551684`. Rows moved: cycle ledger, draft ledger and workspace ledger
    (`kinds`), record (`tables`), resolve-origin (`commands`).
  - P `127a734f975a85e4` → `2d8ff080208cad06`.
  - `p_served` 8 → 7.
  - **The L values no longer hold:** r14b moved L to `fe2f576b680ec132` (the same four `kinds`/`tables` rows).
    Re-measure both keys at `<BASE>`.
  - P is unmoved at `aa01e6694` (`127a734f975a85e4`), so `2d8ff080208cad06` stands unless a later landing moves P.
  - Link 2 moves no key: `SERVED_CONTRACT` hashes OpenAPI `paths` and `components` alone
    (`build_ts_types.py::_served_contract`).
- **The fork door's rule table** on a hand-built node. It is equal at BASE and tip in what the node permits but for
  Move 2. That trial read `model_options`, which hid "the catalogue written" behind "no list". The critic's
  justlogic-shaped node shows Move 2 directly: BASE writes `{'model': [nitro, plain]}` and reads `narrowed=['model']`
  with a sorted menu, filtered or not, and writes nothing with a menu in catalogue order. The tip writes nothing in
  all three.
- **The draft door under part 2's rule** (the critic's throwaway, option (a), on the scratch tip; not through
  `patched_draft`). The enum is declared `[low, medium]` and the model has no list (`[nitro, plain]`):
  - Steps: 1 untouched, 2 effort `[low]`, 3 effort back `[low, medium]`, 4 untouched, 5 model `[plain]`, 6 model back
    to the catalogue, 7 untouched, 8 the declaration grows (effort `+high`, catalogue `+new`).
  - Result: step 3 `block={}`; step 6 `block={}`; at step 8 the node allows `reasoning_effort ['low', 'medium',
    'high']` and reads `narrowed=[]`.
  - BASE ends the same but for Move 2: it keeps the catalogue it wrote by order.
- **The step home's door** (the planner, at `cabc247b2`). `run_forked_drifted`'s steer carried a `node_narrowing` on
  `llm_only` built from its served rows, `model` narrowed to its one run model.
  - The fork's `cycle_minted` held 16 `cut.rows`, each with `permitted_stated`.
  - The campaign directory was 21 files, 413 KB untrimmed.
  - Run the legs through `offline_run.py`: a bare child fails after the run in `file_derived`.
- **Not trialled:**
  - part 4's own ask;
  - part 2 through `patched_draft`, including its interplay with `_narrowing_follows_schema` (which reads
    `param_keys` alone) and a prompt-field padlock;
  - the step, the trim, link 2.

## Link 1 [L, P]: a narrowing states only what differs from the layer it is laid over
1. **`pipeline_schema.py`.**
   - Delete `NodeConfigParam.permitted_stated`, `_narrowing_stated`, and `node_config_schema`'s `stated` init, its
     two assignments and its keyword. `absent` stays: the enum `menu` reads it.
   - In `narrowing_of`, an axis's ticks are written iff `intent.allowed` is non-empty and
     `set(intent.allowed) != set(param.permitted)`.
   - Its docstring says so: a value space is written where the ticks differ from what the row permits, the rows of
     the layer it is laid over; never "is a subset", since axes may widen.
2. **`draft_patch.py::patched_draft`.**
   - It reads `narrowing_of(declared_rows.get(node, []), intents)`, where
     `declared_rows = was.declared.node_config_schema(steer_bound=False, laid=Folded())`.
   - It replaces the node's block with that output whole, as today.
   - `node_rows` leaves the module's imports. Add no lay-over expression and no argument to `narrowing_of`.
3. **`steps.py`.** One translator, appended at the `STEPS` tail from the key `<BASE>` holds.
   - On every ledger line of record type `cycle_minted` or `command_ack`, it pops `permitted_stated` from every dict
     under the line (`_dicts(line)`). Only `NodeConfigParam` declares the name.
   - Its `did` counts the rows dropped, and a second walk counts none.
   - Walk every ledger kind whose landing-key row moved (census 4). Use the existing `_mend_lines` / `_dicts`; add no
     helper.
4. **The step home** (house rule 2; r10e run 2's recipe).
   - **The scratch edit.** At `<BASE>`, scratch-edit `scripts/offline_run.py::run_forked_drifted` so its steer's
     `CycleStart` also carries a `node_narrowing` on `llm_only`. Build it from the rows
     `resolve_pipeline_for_campaign(...).node_config_schema["llm_only"]` serves at the origin.
   - **The ask.** Each row is asked as served (`open=bool(row.movable_by)`, `allowed=row.permitted` on an axis), with
     `max_tokens`'s padlock closed (`open=False`). The narrowing then states one change beside the restatement. The
     fork door files the ask whole: `fork_cycle` → `fork_laid`; only `fork_preview` presses.
   - **The run.** Run the potter legs into a scratch home (`python scripts/offline_run.py --optimizer potter`) and
     take `potter/forked-drifted`'s data root.
   - **Probe 4 comes first.** Run it on this untrimmed root (BASE code) and on a copy walked by your step (tip code);
     only then trim.
   - **The trim.** Cut the home to the smallest tree on which your step bites and `land-data`'s plan proves. Keep
     `campaign.json` beside every ledger the step reads, and drop every cycle and file it neither reads nor needs.
   - **The commit.** Revert the scratch edit (`git diff -- scripts` prints nothing at commit). Name the home's file
     count and bytes in the commit body. The step's `command_ack` half bites on no home: say so.
5. Regenerate the generated files and `BASELINE` by their scripts.

**Probes** (before → after):
1. **No holder outside the step and the home.**
   `git grep -c "permitted_stated\|_narrowing_stated" -- promptpotter webapp scripts tests ':!*.generated.*'
   ':!promptpotter/application/maintenance/steps.py' ':!tests/edges/step_homes'` → nothing.
   `git grep -n "permitted_stated" -- promptpotter/application/maintenance/steps.py` → the step's lines alone.
2. **`p_served` 8 → 7** (`python scripts/complexity_ledger.py`). List the seven by name with a throwaway that copies
   `_served_unread`'s comprehension as a list (never committed): no `permitted_stated`.
3. **Both doors, on a worktree of `<BASE>` and on your tip** (throwaways, never committed). Print the node's
   `param_allowed_values` and `param_values_narrowed` raw, never `model_options`.
   - **The fork door** (`narrowing_of` on the parent's rows, folded key by key):
     - the § trialled rule table, plus a menu-order cell and a filtered-menu cell;
     - a fork naming a walked candidate that ran `nitro`, with model ticks as served;
     - on a line that narrowed the enum to `[low]`, a fork that restates its ticks and steers `medium`.
     - Expected: every cell equal but these. The menu-order and filtered-menu cells differ in `model` (BASE written
       and narrowed, tip absent): Move 2. The named candidate reads BASE `model [nitro, plain]`, tip `model [nitro]`:
       Move 2. The enum steer reads BASE 400, tip a clean fork with the steered value at the head: Move 1.
   - **The draft door, through `patched_draft`,** on a scratch draft whose `llm_only` is justlogic-shaped: the enum
     declared `[low, medium]`, the model with no list. Run § trialled's eight steps.
     - Expected at tip: step 2 `{reasoning_effort: [low]}`, step 3 `{}`, step 5 `{model: [plain]}`, step 6 `{}`;
       at step 8 the node allows `reasoning_effort [low, medium, high]` and reads `narrowed=[]`.
     - BASE equals it but for Move 2 (BASE writes the catalogue on untouched steps) and Move 3 (BASE restates a
       restore once and clears it at the next edit).
4. **The home**, before the trim (part 4): at `<BASE>` (unwalked) and at your tip (a copy walked by `land-data`),
   print (a) the fork's `cycle_config(...).config.optimizer_narrowing`, (b) `pipeline_resolve.py::permitted_narrowing`
   at the fork, (c) `steers_disallowed_model(permitted_narrowing(...), {"llm_only": {"model": "openai/gpt-oss-20b"}})`.
   - Expected: (a) equal but `llm_only.param_allowed_values.model` (BASE `["openai/gpt-oss-20b:nitro",
     "openai/gpt-oss-20b"]`, tip absent).
   - (b) equal but `llm_only`'s `model` list (the same values at BASE, absent at tip).
   - (c) BASE `False`, tip `True`.
   - All three are Move 2 on the home. Any other difference stops.
5. **`tests/edges/test_step_homes.py` green,** with your step counted on your home, and the step's `did` printed.

**Moves you name** (expected; none is reachable from a leg; Moves 1 and 2 accepted by the lead, 2026-12-17):
- **Move 1: a fork that restates its ticks and steers outside them is not refused by its own narrowing.**
  - An ask that leaves a node's ticks as the row permits writes no value space for them. Before,
    `LaidSpan.narrowing` refused a steer outside them as "outside its own node_narrowing" (400).
  - **Model steer:** only a holder of `campaign.babysit` moves, from the 400 to a babysat fork (decisions.md § 0005).
    `fork_lay`'s `steer_verdict` refuses every other asker first, before and after.
  - **Enum steer** (`pickable` `"any"`): any asker moves from the 400 to a clean fork. Its enum space is the steered
    value at the head of the line's set (`LaidSpan._narrowed`), which is the fork a start sending no ticks gets today.
  - Why this is right: the ticks state nothing the line does not already permit, so the ask is a fork that narrows
    nothing. A steer outside what the line permits is outside it whether or not the ask repeated the ticks.
  - Both are reachable only from a hand REST or embedded ask. The CLI narrows no node (`cli/main.py`), and the steer
    fork's values mode sends the menu, which holds every pick.
- **Move 2: a node that declares no model list no longer has the catalogue written when an edit leaves its model
  ticks as served.**
  - **Before.** BASE read the row as stated wherever the served menu differed as a list from `available_models`. The
    menu is `pipeline_responses.py::_admitted_menu`, built on `PipelineSchema.selectable_models`, which sorts.
  - **The reach.** That covers every catalogue not declared in sorted order: every CSV upload's `llm_only`
    (`connectors/termnorm.py` `UploadDefaults.available_models`) and the justlogic family. A price or free-tier
    filter, or another node's model in the menu, did the same.
  - **The old grant.** Any edit of such a node wrote the whole catalogue as its model list, and a later model steer
    there read clean.
  - **Now.** Nothing is written, and a model steer there is the babysit act: for an owner, the fork is stamped and its
    answers graded at most B (decisions.md § 0005); a delegate or token without `campaign.babysit` is refused. That is
    the access a node no edit touched already has.
  - **Why this is right.** The old grant came from list order, the price cache and the editing account's tier, never
    from anyone's choice. Both datasets it reaches call `model` a measurement premise (`justlogic/family.yaml`,
    `email-tagging/dataset.yaml`).
  - **A fork that runs a model on such a node.** If it names a walked candidate or steers a model, and its ticks
    restated the catalogue, it now lists only the model it runs (`LaidSpan._narrowed`), as a fork that sent no ticks
    does. Where the model axis is open, it searches that model alone.
  - **Saved data.** Stored forks re-read the same way (`LaidSpan.narrowing` evaluates the filed intents against the
    filed rows), and their filed `babysat` stamps stand. A draft saved before keeps a catalogue BASE wrote until that
    node is next edited, which clears it as a restore. A campaign keeps it.
- **Move 3: a draft edit that restores an axis to its declaration clears it at that edit.** BASE restated the restore
  once and cleared it at the next edit. Every other draft cell is BASE's.
- **Move 4: a stored fork replays with fewer redundant entries,** and `CycleConfig.start_laid` stamps fewer paths: the
  served "set by" of a restated axis reads its lower layer.

**Stop-if (report, never patch):**
- a probe-3 cell differs other than as § Moves you name lists;
- probe 4 differs other than by `llm_only`'s `model` list;
- T or B moves;
- a leg's raw home, decision, request or trace moves;
- a derived file moves other than by a dumped param row losing `permitted_stated` (each named);
- the home cannot be built without committing a judge hunk;
- a fourth `narrowing_of` caller exists;
- a target schema's node carries `knob_schema`;
- the declared rows lack a param the draft's rows hold;
- `p_served` falls by other than one, or `p_unread_fields` rises.

## Link 2 [none]: the word that heads a figure is served beside it
1. **`money_text.py`.**
   - `MeteredFigure` (billed, rate-priced, incurred) and `METERED_FIGURE_WORDS: Worded[MeteredFigure, str]` hold
     `"billed"`, `"priced at our rate"` and `"incurred"`, the strings the CLI prints today. Neither name has a holder
     at writing; `SpendFigure` reads as `hierarchy_listing.py::_spend_figure`.
   - `RATE_PRICED_LABEL` is deleted.
   - `rate_priced_text`, `CEILING_METER_LABELS` and `billed_beside_incurred_text` read the table's rows, so each word
     is spelled once in `money_text.py`.
2. **`answers.py`** reads the row where it read `RATE_PRICED_LABEL`. **`build_ts_types.py::_emit_served_words`** drops
   the `RATE_PRICED_LABEL` lines and import; the table exports itself as every `Worded` binding does.
3. **`OpenedCell.tsx` and `SpendBuckets.tsx`** head each spend figure with the table's word, as served: "Billed" reads
   "billed" and "Incurred" reads "incurred", as the rate-priced column already reads lowercase. Lead, 2026-12-17: yes;
   the lander takes the screenshots. No casing in code.
4. **`library.py`** declares `SnippetFacet` (`source`, `method`, `pack`, `tag`) and
   `SNIPPET_FACET_WORDS: Worded[SnippetFacet, str]` (`Source`, `Method`, `Pack`, `Tags`, today's words).
   **`SnippetLibrary.tsx`** deletes `type Facet` and `FACET_LABEL`, types its facets by the generated table's keys and
   reads its words. `valuesOf` stays.
5. Regenerate `types.generated.ts` by its script.

**Probes:**
- `git grep -n "RATE_PRICED_LABEL" -- promptpotter scripts webapp` → nothing.
- The two re-tests (§ Rows, each in or out) → nothing.
- `git grep -nE "Billed|Incurred" -- webapp tests` names no word this link moves (the `Billed` there is
  `spend_book.py`'s class).
- The generated file exports both tables and no `RATE_PRICED_LABEL`.
- `python scripts/build_ts_types.py` leaves `SERVED_CONTRACT` unmoved.
- `npm run build` in `webapp/` is green.

**Stop-if:** any CLI or readout string moves (`--against`: a leg's trace or derived file moves); P moves; a holder
outside census 7.

## Keys
- **Link 1, L moves:** one step, from the key `<BASE>` holds. Print the key at `<BASE>` and at tip, and every row
  old → new. Expected rows: the three ledgers, the record table, `resolve-origin`. Re-measure them: the values in
  § trialled were taken before r14b moved L.
- **Link 1, P moves:** expected `127a734f975a85e4` → `2d8ff080208cad06` (`NodeConfigParam` loses one property). Print
  what `<BASE>` holds.
- **Link 2 moves none.**
- **T unmoved:** `python scripts/offline_run.py --digests` is line-equal at `<BASE>` and tip. **B unmoved.** Any
  unexpected mover stops the link, named.
- **At the tip, once:** `python scripts/gate.py --against <BASE>`.
  - Every leg reads `UNMOVED`; raw homes are byte-equal, since no leg's `cut.rows` holds a row.
  - `equals-main` and the derived files move only where a dumped param row loses the key, each named.
  - `served-values.generated.ts`'s `NodeConfigParam` value loses `permitted_stated`.

## Lander's checks (on the desk; never the runner's)
- Link 1's probes 1 (as written, with its two exclusions), 2 and 5 at the cherry-pick.
- The step re-chained onto the tail; `land-data --dry-run` over the box's copy.
- The home directory is the only hunk under `tests/`; `git diff <BASE> -- scripts tests/journeys` prints nothing.
- **Sibling homes.** r16c, r21b and r14c may leave the same key. A sibling's home may then land in the same
  `step_homes/<key>/` directory: keep each tree whole, or re-home one, and walk `test_step_homes.py` after the last
  landing.
- Screenshots of the spend-by-bucket table, an opened cell's facts and the snippet library (link 2's visible words).

## Report (`report.md` on `out/r24h-report`, at most 400 words, then appendices)
- `common.md`'s report, opening with this brief's checklist, each item `TAKEN` or `NOT RUN: <why>`; the r24g counts.
- Each commit, with:
  - +added/−deleted under `promptpotter/`, `webapp/` and in test code;
  - `test_lines`/`test_facts` before → after;
  - the home's file count and bytes. Growth is the step's substance; say so.
- Keys old → new; probes before → after; probe 3's tables and probe 4's prints, verbatim.
- **CHANGELOG** (plain):
  - `### Changed` A node's search-space edit records only the value lists that differ from what the dataset
    declares. Setting a list back to the declared one clears it.
  - `### Changed` A fork that repeats a node's value lists exactly as its line has them changes none. If it also
    steers a model outside them, it is the babysit act instead of an error. If it steers another listed setting
    outside them, it runs with that value added.
  - `### Changed` Editing a node that declares no model list (every uploaded dataset's, for example) no longer saves
    the whole model catalogue as its list. Steering that node to another model later is the babysit act: the fork is
    marked babysat and its answers are graded at most B. An account without the babysit permission is refused. That
    was already so on a node you never edited. Forks saved before this update are read the same way. A draft saved
    before keeps its list until you next edit that node; a campaign keeps it.
  - `### Changed` The spend tables head their columns with the words the terminal prints ("billed", "priced at our
    rate", "incurred").
  - `### Removed` The pipeline read's param rows no longer carry `permitted_stated`; no screen read it.
- **Operator line** (plain, verbatim, for the lead's message to the operator):
  > "Editing a node that declares no model list, as every uploaded dataset's does, no longer saves the whole model
  > catalogue as its list. It only ever did so because two lists were ordered differently, never because anyone
  > chose it. Steering such a node's model now counts as babysat, as it already did on a node you never edited: the
  > fork is marked and its answers are graded at most B, and an account without the babysit permission is refused.
  > Forks saved before read the same way. A fork that only repeats a node's value lists counts as changing nothing.
  > Setting a draft's list back to the declared one clears it."
- **Ledger lines for the lander, verbatim:**
  - R24: delete the rows "**`permitted_stated` is served and no surface reads it**", "**A figure is headed by a
    browser word beside a served label**" and "**Candidates keep words for served sets**".
  - R24's header:
    - `p_served` 8 → 7;
    - drop `NodeConfigParam.permitted_stated` r24h from its survivors;
    - re-point `SpendRollup.total_incurred_usd` to r16f;
    - mark `BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets` "no owner; a decision reads it".
  - File under R24 for chain r24i, each as § Symptoms "Elsewhere" words it:
    - "`_axis` `user_added`";
    - "The steer fork sends the whole menu as untouched ticks" (never edit `_narrows`' `own=row.options` until then);
    - "The model row serves the catalogue as `permitted` while the verdict permits nothing", with its open decision;
    - OpenedCell's and SpendBuckets' other hand words;
    - `answers.py::install_spend`'s hand "billed +".
  - r24g's brief lists `narration.py`'s arm id, `LeafKind`, the draft wire and the pair's config diff under "r24h
    (served shapes)". None is this chain's; the lander re-points them.
