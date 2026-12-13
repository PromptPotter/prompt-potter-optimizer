# r19-identity-names-what-was-measured: a stratum is drawn under the seed and its key, a cut and a panel are keyed by the code they run (prose stripped, by def), their source and their template bytes, and the webapp's build stamp covers the bundle's inputs only

**Owed-proof checklist (the report's FIRST line answers each, yes or "owed: why"):** (a) link 1 probe two lists differ;
(b) link 2 three-edit probe (comment equal / called def differs / uncalled def equal), and the reached-set print;
(c) link 3 re-lay probe (equal stamp leaves `tasks/` alone, a template byte re-lays); (d) link 4 three-output probe;
(e) link 5 evidence re-read; (f) `landing_key.json` byte-equal; (g) `--digests` base vs tip; (h) full gate + equals-main;
(i) `cut_identity` equal at the end of link 2 and at the tip. **The chain spends nothing and re-buys nothing.**

## House rules
**Model: Sonnet.** **BASE: <BASE>**, the release/next tip. Every `file:line` and count below was read at `d34d53dd2`
(release/next at `7f99a0a37` differs from it by one ledger line only): recount each at your base, and cite ledger rows by
their bold title. `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO
ledger row and no "rows to file": what you cannot close stops that link on a pushed green prefix and is said in the
report, under R19; (2) you delete only the facts a link's census lists, never one you meet; (3) `gate.py --against` takes
a REVISION, your base; (4) no xdist, no WSL gate; the co-author line names the model you run as; (5) you never edit
`docs/specs/roadmap.md` (the strata fork's text there is the lander's), and in the ledger only what common.md allows.
**Not landed:** `git log --oneline --grep "r19" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r19-identity-names-what-was-measured <BASE>`; if
`origin/wip/r19-identity-names-what-was-measured` exists, continue from it instead (common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you, saying which):**
`git grep -c "def recipe_code" -- promptpotter/application/datasets/loaders.py` prints 1;
`git grep -c "random.Random(seed).shuffle(indices)" -- promptpotter/domain/dataset_source.py` prints 1;
`git grep -c "def webappTree" -- webapp/vite.config.ts` prints 1;
`git grep -c "build_panel(stores, dataset)" -- promptpotter/application/initialization/wiring.py` prints 1.

**ROOT (R19):** an identity names what was measured or decided, never bytes, mtimes, a control or a monitor.
**ROWS IT CLOSES** (ledger § R19, `code-debt-cleanup.md:457–481`, table row `:46`; "6 rows" there counts the five
bullets plus the strata fork, which `roadmap.md:56–60` still holds as an open fork though the ledger table says it is
decided 12-11):
1. **A cut's identity reads module bytes and mtimes** (link 2).
2. **A materialized panel is never re-laid** (link 3).
3. **`origin_panel_cells` sizes a monitor yet keys every measured address**: CLOSED AT BASE (link 5 reports it, builds nothing).
4. **`arm_gate=author` re-keys the cycle, so the origin's C0 does not replay**: its mechanism is refuted at base (link 5: one
   docstring, and the report states the evidence).
5. **A test edit stales the build stamp** (link 4).
6. The roadmap fork **R19 — equal-size strata draw one permutation** (link 1; decided: each stratum's draw is seeded by
   the seed and its key).
**FILE SET (every file the chain may edit):** `promptpotter/domain/dataset_source.py`,
`promptpotter/application/datasets/loaders.py`, `promptpotter/application/initialization/wiring.py`,
`promptpotter/application/initialization/mint.py` (a docstring), `promptpotter/connectors/protocol.py`,
`promptpotter/connectors/harbor.py`, `promptpotter/infrastructure/store/dataset_access.py`,
`promptpotter/shared/hashing.py` (one def deleted, one added), `promptpotter/application/webapp_bundle.py`, `webapp/vite.config.ts`,
new `webapp/build-excludes.json`, `promptpotter/assets/datasets/CLAUDE.md`, and the ledger bullets this chain closes
whole. A holder outside this list is cut (one line in the report); three cuts stop the chain.
**THE BAR:** readability first. Every design decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign. **No paid call. The chain spends no money.**

## Decisions the operator owes (recommendation first; each is decided below as recommended)
1. **SETTLED (orchestrator): a cut's identity is DERIVED from exactly the code the cut runs, never a hand-bumped
   constant** (a constant someone forgets to bump serves a stale identity silently). Link 2 narrows the existing
   prose-stripping digest (`normalized_tree`, which already drops docstrings, comments and import order) from whole
   modules to the top-level defs the cut's call closure reaches. A comment edit moves nothing; an edit to a def the cut
   calls moves it; an edit to a def it never calls moves nothing. Price: a class is one def, so an edit inside a reached
   class (`Source`, `Sample`) re-cuts; a rename of an unreached def does not.
2. **`arm_gate` stays in the root cycle id** (link 5). Recommend yes: the id names a directory (`search_point.py:44`:
   "no measurement is filed under it"), the archive replays by content (`measurement_archive.py:568`), and the 12-10 miss
   has a likely cause the row did not name, unproven until the operator compares the two `instrument` digests (§ Link 5). Moving `arm_gate` out of the address would add an `Estimand`
   member for a cosmetic change.
3. **A first run after the landing re-lays every materialized panel once** (link 3): a panel laid before the stamp has
   no stamp, so it differs. Recommend yes (the alternative is a panel the stamp cannot vouch for). **This is a cache
   miss, not a migration hidden in a read path (decided from the code):** a materialized panel is a DERIVED copy of
   (definition `source:`, template bytes, the code that lays it); `panel.yaml` keeps its shape and bytes (it is not
   translated), a new sibling file `panel.stamp` is added, and "no stamp" reads as "not vouched for" through the one
   rule "stamp differs, lay again": no second shape is read. It is the same kind of miss as a bank cut under a new
   identity (§ The keys). A landing step is for a filed shape that moves (`KINDS` row, `STEPS`); none does here.
4. **The desk's banked trec seat answers are voided and a `resume` of those three campaigns refuses with origin drift:
   ACCEPTED** (operator, 12-11: every stratified bank moves). Link 1 moves them; no link here buys or re-buys anything.

## Proof, tests and the holdout
- **No link adds a test function.** The probes, `gate.py --changed`, the legs and equals-main are the proof
  (`tests/CLAUDE.md` § When a test exists). `tests/rules/test_dataset_source.py` stays as it is (it asserts the held cut
  is disjoint from the train cut and equal sets otherwise: both hold under any per-stratum seed).
- **The holdout is not yours:** you edit no journey, `served_leg.py`, `Leg` row, `scripts/offline_run.py`,
  `scripts/gatehouse/` or `scripts/gate.py`. `scripts/offline_run.py:431` and `tests/edges/test_mint.py:84` call
  `cut_identity(src)`, whose signature does not change.
- **Digests:** run `python scripts/offline_run.py --digests` at your base and keep the numbers. Expected at the tip: every
  behaviour key, built-in fingerprint, estimator, `WORLD`, treatment digest, the landing key and every leg's decisions
  and requests UNMOVED (the offline world stands a synthetic bank in under `cut_identity(src)`, `offline_run.py:431`,
  which is read back through the same function, and it never reaches `stratified`). A move is named, never explained away.
- **At the tip:** the full gate and equals-main once (common.md § Proof), then the probes below.

## Order and the landing window
Links 1 and 2 move the same key (a bank cut and its address) and land in ONE window: never land link 1 alone, or the
desk re-cuts twice. Link 3 follows link 2 (it edits `loaders.py` and reads the new `cut_identity`). Links 4 and 5 are
independent of 1 to 3 and of each other. Order: 1, 2, 3, 4, 5. Push `wip/<id>` after each.

## The keys (T; no step)
**Landing key `L`: UNMOVED.** No filed record's schema changes, and no shape in `data_root.py::KINDS` changes
(`panel.stamp` lands under `materialized/**`, row `data_root.py:318`, `_TREE`). Prove it: after the last link,
`python scripts/build_specs.py` leaves `promptpotter/infrastructure/landing_key.json` byte-equal to base. No `Step` is
added to `STEPS`.

**Why a cache miss and not a migration (and why it is honest).** A bank is filed by its own rows' hash
(`tenant_dataset_store.py::put_bank` refuses other rows under a hash); an archive row by `[laid_chain(node_configs),
sample_key]` (`measurement_archive.py:568`), the sample key being the row's content; a cut by its identity
(`record_cut(source, bank)`, `:103`). Nothing stored is rewritten wrongly, and nothing a landing could translate exists:
a new identity is another instrument, and an old entry under the old identity stays true of what it measured. The next
`new` finds no cut under the new identity, fetches (hub, no LLM spend: `loaders.py::fetch_bank`), records it, and moves
the label (`datasets/CLAUDE.md`: "A re-cut is a new `dataset_hash` and needs no new name"). A translator would have to
re-draw rows from a hub it cannot reach in a landing.

**What moves, by link.**
- **Link 1 (the draw).** Every stratified bank's rows and their ORDER: `Bank.dataset_hash` (`hashing.py::dataset_hash`,
  in order), so each bank's file under `banks/`. Shipped: `justlogic/d234`, `justlogic/d234-held`
  (`assets/datasets/justlogic/family.yaml:15`); installed research definitions: `trec-coarse-8b`
  (`research/datasets/trec-coarse-8b/dataset.yaml:13`), `nemo-gym-reasoning-gym/train` and its `held`
  (`harbor_tasks`, `harbor.py:1414`: its tasks' `digest` and so `_task_pin`). Downstream, by what each hashes: the
  origin hash (`mint.py:144`: the search rows' `content_hash`) moves, so the root cycle id (`mint.py:95`) moves, so
  **`cell_key(root_cycle_id, rounds, treatment, revisions)` (`domain/l4/cells.py:65`) moves for every seat whose inner
  dataset is stratified** (`spawn.py:245`), so the seat's pin `instrument` (`inner/tasks.py:215`), so the outer
  `Sample.key` of every banked cell on that panel. UNMOVED by this link: `treatment` (it hashes the optimizer selection,
  `mint.py:160–163`), `rounds`, `revisions`, every behaviour key.
- **Link 2 (the identity).** Every `source:` bank's `cut_identity` (`columns`, `rows`, `table`), stratified or not: the
  `bank cuts` line's `source` (`cuts.jsonl`). An unstratified bank re-cuts to the SAME rows, so its `dataset_hash` and
  everything under it is unmoved: only the cut lookup misses once. From then on the identity moves only with an edit to
  a def the cut's closure reaches (so links 3 to 5, which edit none, move it no further: § Link 2 probe (i)).
- **Link 3 (the panel).** A `panel.stamp` file appears beside `panel.yaml`; a panel without one is laid again. Re-laid from
  unedited inputs, an UNSTRATIFIED panel's task `digest` (`harbor.py:1433`) is equal, so its sample key is unmoved; a
  stratified panel's tasks move by link 1's draw, never by this link. No key moves.
- **Link 4 (the stamp).** `webapp/out/build-source.json`'s `webapp_tree` under the narrower definition differs from every
  existing build: `/health` reads "This page is out of date" until `npm run build` (a rebuild after the ff, as ever).
  Nothing in the data root.

**What this voids on the desk** (`prompt-potter-optimizer/.promptpotter/projects/default`, read-only at planning):
- Outer L4 on `promptpotter-self/trec` (seats on `trec-coarse-8b`, stratified): campaigns `promptpotter-self.trec__783c6e`
  (`cycle_856697b458b4`, two authored rounds, billed $1.86 / incurred $2.14 per its `readout.log`), `__8c37cf`
  (`cycle_389add433cd3`), `__b4bcf5` (`cycle_149672fa6329`); four outer banks of 13 seat rows (`d5a16f9c…`, `bddf487e…`,
  `69c21d16…`, `9efc794c…`); nine config files under `measurements/cells/` holding 112 seat answers
  (`grep -c "trec-coarse-8b/seed"` over `measurements/cells`: 12–13 per file). Every one of those 112 stops replaying free:
  the seat keys are another measurand. They stay on disk (nothing deletes; `compact-archive` is not run). The first `new`
  on trec after the landing re-buys the 13 seats' origins: a cost to the operator, not this chain's.
- A `resume` of those three campaigns refuses with the existing origin-drift error (`mint.py:306–312`: the origin hash the
  new draw gives differs from `root_content_hash`); reads of their filed banks by hash are expected unaffected.
- Inner measured rows on `trec-coarse-8b`: archive rows by sample key, so a row the new draw shares with the old one
  replays; the rest are unread, not lost.
- **Unmoved:** `promptpotter-self.multistep-gen__ff31dd` (its inner dataset `bigbench-multistep-arithmetic-two/8b` has no
  `stratum`); the desk's four JustLogic banks (`4619eb0c…`, `90eec339…`, `dc00b300…`, `f04c0b46…`) belong to no campaign
  there, and `cuts.jsonl` holds one line (`d53b9046…` → `80c2c50a…`, the only cut, size consistent with
  `trec-coarse-8b`'s 1,083 rows, not verified): link 2 makes it miss once.
Name these (or what you can recount from the fixtures, since the cloud has no desk) in the report as the lander's
reading, not yours.

## Census (run before any build; write the numbers in the report)
**Re-tests at `d34d53dd2`, what each printed:**
- Row 1, "a comment edit in `dataset_source.py` moves no cut identity": **prints equal (already true)**, because
  `hashing.py::normalized_tree` drops prose, comments and import order. The row's defect stands: renaming `held_cut` (a def
  the cut never draws with) printed **different**, and `recipe_modules("rows")` is `loaders.py` alone, so any edit of
  `loaders.py` re-cuts the `rows` and `table` banks too; `recipe_modules("columns")` is `loaders.py`, `dataset_source.py`,
  `infrastructure/dataset_hub.py`. The mtime half: `os.stat(...).st_mtime_ns` is `_recipe_digest`'s `lru_cache` key
  (`loaders.py:220`), a memo, never in the digest. Target (recounted at base: 9 lines, and 4 for the second):
  `git grep -nwE "recipe_code|recipe_modules|_recipe_digest|module_source_digest" -- promptpotter scripts tests` 9 → 0;
  `git grep -c "st_mtime_ns" -- promptpotter/application/datasets/loaders.py` 1 → 0; `_reached` is KEPT and reshaped
  (link 2), so it is not counted to 0 (`campaign_store.py:150,269,286,294` hold an unrelated `_reached` method: never touch it).
- Row 2, "after a template byte edit, the next `new` re-lays": **stands** (`wiring.py:144–146` builds only on `panel is None`;
  `authored.py:397–406` returns a held `panel.yaml` first).
- Row 3: **closed**, commit `9308002ca`: `KNOBS[("origin_panel_cells",)].knob.estimands` is `(Estimand.DISPLAY,)` and
  `_measured({"origin_panel_cells": 5, "sp_budget_origin": 20}, ())` prints `{'sp_budget_origin': 20}`
  (`config_map.py:86,95`); the field's description says "no part of a cycle's measured address"
  (`campaign_config.py:292–299`). Re-run both at your base and print them.
- Row 4: its runnable half printed: `arm_gate` is `Knob(Estimand.GATE)` (`campaign_config.py:178`), GATE is not in
  `_UNMEASURED`, so it IS in the address and in `root_cycle_id_of` (`mint.py:95–97`). Its stated re-test ("an authored
  `new` replays round 0 at $0") mints a cycle: not run. The cause is refuted below.
- Row 5: **stands**: `webapp/vite.config.ts:93–108` runs `git add -A -- .` then `write-tree --prefix=webapp/`; of 369
  tracked `webapp/` files, 11 are tests (all under `__tests__/`), 7 are `.md`.
- Row 6: **stands**: `dataset_source.py:142` is `random.Random(seed).shuffle(indices)` for every stratum.
  Probe (prints two equal lists at base, two different at the tip; run it before and after link 1):
  `python -c "from promptpotter.domain.dataset_source import Source, stratified; h=dict.fromkeys(('agent','environment','template','fields','task_prefix'),'x'); s=Source.of({'recipe':'harbor_tasks',**h,'stratum':'f','per_stratum':8}); r=[{'id':n,'f':'ab'[n//8]} for n in range(16)]; o=stratified(r,s,held=False,seed=42); print([x['id'] for x in o if x['f']=='a'],[x['id']-8 for x in o if x['f']=='b'])"`

## Symptoms (at `d34d53dd2`)
1. `dataset_source.py:142`: `random.Random(seed).shuffle(indices)` inside `for key in sorted(by_stratum):` takes the same
   `seed` for each key, so strata of one size take the same index order (`:141` `indices = list(range(len(group)))`); where rows
   align across strata a bank of N strata is N views of the same problems, and the held tail (`indices[take:end]`) shares
   them with the search pool.
2. `loaders.py:167–171`: `cut_identity` hashes `[recipe_code(src.recipe), src.recipe, ...]`; `recipe_code` (`:217–221`)
   digests every module `recipe_modules` (`:211–214`) reaches through `_reached` (`:187–207`), a 21-line walk of globals
   and closures, whole modules at a time. An edit to a def that draws nothing re-cuts every bank. `BANK_RECIPES["rows"]`
   (`:160`) is a module-level lambda, which has no top-level name to digest.
3. `wiring.py:144–146`: `panel = dataset_experiment(...)`; `if panel is None and connector.owns_panel and build_panel(stores, dataset): panel = dataset_experiment(...)`.
   A held panel is never read for what laid it; `loaders.py:257–266` `build_panel` runs only then. `harbor.py:1409`
   (`rmtree_robust(tasks_root)`, "Rebuilt whole") is never reached on an edit to `source:` or a template layer.
4. `webapp/vite.config.ts:90–108` and `webapp_bundle.py:46–66` stamp all of `webapp/`: a test, a `CLAUDE.md`, `vitest.config.ts`
   or `eslint.config.mjs` edit reads "This page is out of date".
5. `mint.py:96`: `"""Declarations differing only in spend or display are one run, and pool their origin scores."""` is false:
   nothing is filed under a cycle id (`search_point.py:44`), and `measured_address` has one reader (`mint.py:97`).

## Owns (every def the chain edits, with EVERY holder; recount each at your base)
- `dataset_source.py::stratified` (`:126`): holders `loaders.py:139,143`, `harbor.py:1414`, `tests/rules/test_dataset_source.py:25,26`
  (4 call sites; signature unchanged). `BANK_SEED` (`:101`): `loaders.py:80,139,143`, `harbor.py:1414`.
- `loaders.py::cut_identity` (`:167`): `loaders.py:284,304`, `scripts/offline_run.py:123,431`, `tests/edges/test_mint.py:84` (signature
  unchanged). Deleted: `recipe_code`, `recipe_modules`, `_recipe_digest` (the mtime memo), `_PACKAGE`, and whatever imports
  become unused (ruff names them). **Kept and reshaped: `_reached`** (`:187`, no holder but `recipe_modules`): it returns
  the top-level bindings reached, `set[tuple[str, str]]` of `(module name, top-level name)`, no longer modules.
  `hashing.py::module_source_digest` (`:54`): its one holder was `_recipe_digest`; deleted with it, and
  `normalized_defs` added beside `normalized_module` (link 2). `normalized_module` and `normalized_tree` stay
  (`optimizer_manifest.py:90,1117`, `import_walk.py:9,113`). `git grep -nw normalized_defs` prints nothing at base.
  The census of every holder of the five names: `git grep -nwE "recipe_code|recipe_modules|_recipe_digest|module_source_digest|_PACKAGE" -- promptpotter scripts tests` prints only `loaders.py` lines plus `hashing.py:54` and two UNRELATED `_PACKAGE` (`import_walk.py:11`, `scripts/complexity_ledger.py:114`): leave those.
  No test, doc or script names any of the deleted defs (the ledger line `code-debt-cleanup.md:464` is the lander's).
- `loaders.py::build_panel` (`:257`): one holder, `wiring.py:13,145`; `PANEL_RECIPES` (`:182`; holders `loaders.py:254,261`);
  `_repo_file` (`:174`, one holder `:182`); `harbor.py::_harbor_tasks` (`:1397`, one holder `:1459`); `PanelRecipe`
  (`protocol.py:67`, field `:207`; holders `loaders.py:15,182`, `harbor.py:1459`). Counts: `git grep -nE "PanelRecipe|build_panel" -- promptpotter` is 8 lines at base.
- `loaders.py::fetch_bank` (`:272`), whose `except OSError` block (`:279–283`) link 3 shares; holders `loaders.py:310`,
  `startability.py:19,132`; signature unchanged.
- `wiring.py::_session` (`:131–145`), one function.
- `webapp/vite.config.ts::webappTree` (`:90`), holders: `webapp_bundle.py:46` (comment), `:58`, `:62–66`.
- `mint.py::root_cycle_id_of` docstring only.

## Link 1 [KEY: T, bank cut]. Each stratum is drawn under the seed and its key
- **Wrong (at base):** Symptom 1.
- **The decision:** in `stratified`, replace `random.Random(seed).shuffle(indices)` by
  `random.Random(stable_hash([seed, key])).shuffle(indices)` (`from promptpotter.shared.hashing import stable_hash`; the
  domain already imports `shared`). `stable_hash` returns a hex string; a `str` seed to `random.Random` is deterministic
  across processes (it is hashed with SHA-512, never `hash()`). The held cut stays `indices[take:end]` of the SAME
  per-stratum permutation, so the train and held cuts never share a row (`test_dataset_source.py` keeps passing). Edit the
  docstring: "each stratum drawn apart under *seed* and its own key". Edit `BANK_SEED`'s comment (`:100`) to "The one seed every cut and bank shuffle takes; changing it re-cuts each bank
  (`loaders.py::_source_identity` hashes it, beside the code a cut runs)." No new parameter, no flag. `harbor.py:1414` and `loaders.py:139,143` call it as they do.
- **Holders:** § Owns. **Probes:** § Census row 6 (equal lists → different lists); `git grep -c "random.Random(seed).shuffle" -- promptpotter/domain/dataset_source.py` 1 → 0.
- **Parity:** one function in `domain/`; every door's cut reaches it through `loaders.py::_columns` and `harbor.py::_harbor_tasks`.
- **Keys:** T (§ The keys, link 1); no step. **Ledger:** the strata fork is `roadmap.md`'s, the lander's; report it closed.

## Link 2 [KEY: T, cut address]. A cut's identity digests the defs the cut calls, prose stripped
- **Wrong (at base):** Symptom 2.
- **The decision (no constant; the identity is derived from the code the cut runs).** The existing digest already strips
  prose (`hashing.py::normalized_tree`); it over-keys only by taking whole modules. Narrow it to the cut's call closure:
  1. `hashing.py`: delete `module_source_digest` (`:54`); add beside `normalized_module` a memoized
     `@functools.cache def normalized_defs(text: str) -> dict[str, str]`: each TOP-LEVEL `def`, `async def`, `class` and
     assignment (`Assign` / `AnnAssign` target names) of a module's text, by the name it binds, to `normalized_tree` of
     that node alone (prose, comments and nested docstrings stripped by it). Memoized on the text, never the module
     (an edit on disk is never answered by an older read), so the mtime memo goes with no replacement.
  2. `loaders.py::_reached(value, seen) -> set[tuple[str, str]]` (kept, reshaped): the `(module name, top-level name)` of
     every def the code reaches. A function or class whose `__module__` does not start with `promptpotter.` returns empty
     (stdlib and third parties are not the cut's code). Otherwise it adds `(value.__module__, value.__qualname__.partition(".")[0])`
     and descends as the base does (globals named by the code and its nested code objects, closure cells, the values of a
     class's `vars`), now for a class of ANY package module, with three additions that make the closure sound where the
     base's whole-module digest was: (a) a reached class's `property` / `staticmethod` / `classmethod` members are
     unwrapped (`fget`, `__func__`) and descended; (b) each reached function's parameter and return annotations that are
     classes (`inspect.get_annotations(fn)`) are reached, since the cut calls methods on an instance it only receives
     (`stratified(rows, src: Source, ...)` reaches `Source`, whose `__getitem__` and `get` it calls); (c) a name the code
     reads that is a top-level ASSIGNMENT of the code's own module (`normalized_defs(text)` holds it, and it is not a def)
     is reached too (`tabular_ingest.py::MAX_SAMPLES`, `_DELIMITERS`). A top-level name absent from `normalized_defs`
     is skipped when it starts with `__` (a dataclass's or pydantic's generated `__create_fn__`, `__annotate__`; the
     class's own def is digested) and RAISES `ValueError` otherwise (a module-level lambda has no name to digest: that is
     a hole in the identity, loud, never silent).
  3. `BANK_RECIPES["rows"]` (`:160`) becomes a named def `_rows(src: Source) -> BankLoader` (the lambda's body, verbatim) so
     it has a top-level name; the dict reads `"rows": _rows`.
  4. `loaders.py`: ONE function over any recipe, used by cuts and panels (link 3):
     `_source_identity(recipe: Callable[..., object], src: Source) -> str` is
     `stable_hash([code, BANK_SEED, src.recipe, src.kind.value, src.repo, src.rev, dict(src.params)], length=ADDRESS_HEX)`
     where `code` is `stable_hash(sorted((m, n, normalized_defs(Path(sys.modules[m].__file__).read_text("utf-8"))[n]) for m, n in _reached(recipe, set())))`.
     `cut_identity(src)` is `_source_identity(BANK_RECIPES[src.recipe], src)`, its docstring "A new `rev`, a cut parameter,
     the seed or an edit to a def the recipe calls cuts a bank of its own." `BANK_SEED` is named in the hash because it
     is a cross-module datum (`loaders.py` imports it; its home `dataset_source.py::BANK_SEED` is not a top-level
     binding of `loaders.py`, so (c) cannot see it). Delete the `BANK_RECIPES` docstring's "code half" clause (`:162–164`)
     and the `rows` module-level lambda. Print, before building, `sorted(_reached(BANK_RECIPES["columns"], set()))` for each
     of the three recipes and put them in the report; a cross-module non-def datum named by reached code other than
     `BANK_SEED`, `Row`/`Drawn`/`JsonValue` (annotation aliases) or `settings` (runtime config) stops the link on the green
     prefix, naming it (the base's census found none).
  5. Add one sentence to `promptpotter/assets/datasets/CLAUDE.md` line 11: a cut's identity digests the code the cut
     calls, prose stripped; a comment edit or an edit to a def it never calls re-cuts no bank, and an edit inside a def or
     class it calls (the class whole) re-cuts every bank it cuts.
  *Dropped:* any hand-held rules constant (operator: a bump someone forgets serves a stale identity silently).
- **The walk's boundary is the recipe's own top-level package, never a hard-coded `promptpotter.` prefix** (orchestrator,
  settled): a built-in recipe walks `promptpotter`'s modules; a connector plugin's panel recipe
  (`Connector.panel_recipes`, loaded through `shared/plugin_registry.py`) walks its own package's modules the same way,
  so an edit to a plugin's recipe code re-cuts and re-stamps, exactly as a built-in's does. Third-party and stdlib
  modules outside the recipe's package stay unwalked (a dependency's version is the install's, not the recipe's).
  Probe: a scratch connector package in a temp dir on `sys.path` exposing one panel recipe; edit its called def and
  show the stamp moves, edit its comment and show it does not; delete the scratch package after.
- **Known limit (state in the report):** the walk follows names a def mentions, an over-approximation of what it runs,
  never an under-one for a function, class, property, or annotated instance.
- **Holders:** § Owns. **Probes (run each; print the three outputs):** § Census row 1's two counts, then after the link's
  commit print `loaders.cut_identity(src)` for one `columns` source built inline (`Source.of({...})` as the Census row 6
  probe does) and for a `rows` source and a `table` source, and:
  (a) COMMENT: add `# edit` inside `stratified` and rewrite its docstring: equal; (b) CALLED DEF: change `row_value`'s
  `[:200]` to `[:201]` (`row_value` is called by `stratified`, reached by `columns`): DIFFERENT for `columns`, and for `rows` and `table` EQUAL
  exactly when the printed reached-set of that recipe omits `row_value` (the print decides; report which); (c) UNCALLED DEF: change a string in `held_cut`'s message (`columns` never
  calls it; `harbor.py` does): equal. Restore each with `git checkout -- <file>`. (i) After the last link, the same three
  identities equal their values at the end of this link.
- **Parity:** `cut_identity` is the one door (`fetch_bank`, `held_bank`, the offline stand-in); no adapter spells it; the
  panel stamp (link 3) reads the same `_source_identity`.
- **Keys:** T, one window with link 1 (§ The keys); no step. **Ledger:** delete the bullet **A cut's identity reads module
  bytes and mtimes** whole in this commit; name the hunk in the body.

## Link 3 [no key]. A materialized panel is stamped by what laid it, and a panel whose stamp differs is unbuilt
- **Wrong (at base):** Symptom 3.
- **The decision:**
  - `protocol.py`: `PanelRecipe` becomes a frozen dataclass (its type alias is deleted) with `lay: Callable[[Source, Path], None]`
    (the count the two recipes return is read by nobody: delete both `return`s and their `-> int`) and
    `reads: Callable[[Source], object]`, "what the recipe reads beside the `source:` section, as data": `harbor.py`
    passes `lambda src: _template(list(src["template"]))` (the template layers' bytes, `harbor.py:1345`), `loaders.py`'s
    `repo_file` passes `lambda _src: None`.
  - `dataset_access.py`, beside `MATERIALIZED_PANEL_FILE` (`:45`): `PANEL_STAMP_FILE = "panel.stamp"`.
  - `loaders.py::build_panel(stores, dataset) -> None`: for a recipe found as today, `stamp = stable_hash([_source_identity(recipe.lay, src),
    recipe.reads(src)])` (NOT `cut_identity`: it looks `src.recipe` up in `BANK_RECIPES`, which a panel recipe is not in; the
    one `_source_identity` of link 2 digests the code `lay` reaches, so a change to how a panel is laid or drawn re-lays it
    too); if the file `materialized_panel_dir(name)/PANEL_STAMP_FILE` reads equal, return; else delete the stamp
    file (`io.py::unlink_robust`), `recipe.lay(src, dir)`, then `write_bytes` the stamp last (a lay that crashes leaves
    no stamp, so the next run lays again). A dataset with no panel recipe returns as today. The lay's `OSError` (the hub
    unreachable) raises `unstartable(dataset.name, StartBlock.SOURCE_UNREACHABLE, source=...)` exactly as `fetch_bank`
    does, through ONE shared helper `_source_unreachable(dataset, src, fault)` that both `except` blocks call (`fetch_bank`'s
    is `:279–283`): a re-lay on a box that cannot reach the hub must refuse by name, never raise a bare `OSError` out of a
    `resume`.
  - `harbor.py::_harbor_tasks`: read the rows (`source_rows(src)`, and `stratified` where it applies) BEFORE
    `rmtree_robust(tasks_root)`, so a hub failure leaves the panel it re-lays standing (a re-lay now deletes a GOOD panel;
    a first lay had nothing to lose). The comment "Rebuilt whole rather than merged into" stays on the rmtree.
  - The offline world is unaffected: `scripts/offline_run.py::mixed_panel` (`:1439`) writes `panel.yaml` beside a
    dataset with no `source:` recipe, for which `build_panel` returns before any stamp (confirm with the `--digests` run).
  - `wiring.py::_session`: `if connector.owns_panel: build_panel(stores, dataset)` then ONE
    `panel = dataset_experiment(stores, dataset, connector)`, replacing `:144–146`'s two reads and the `and build_panel(...)`
    guard.
  *Dropped:* the stamp inside `panel.yaml` (a `repo_file` panel is their bytes, "byte-for-byte"; the harbor model is strict);
  a stamp-named directory (it would move `KINDS`' `materialized/*/panel.yaml` glob, an `L` move).
- **Not a migration:** § Decisions 3. No `Step`, no `KINDS` row, no second reader: a panel with no `panel.stamp` is the
  ordinary miss of the one rule. Prove `panel.stamp` is accepted by the data root: `data_root.py:318`'s `materialized/**`
  `_TREE` row holds it, and `build_specs.py` leaves `landing_key.json` byte-equal.
- **Holders:** § Owns. **Probes:** `git grep -nE "PanelRecipe|build_panel" -- promptpotter` 8 lines → recount, no
  `and build_panel(` guard left (`git grep -c "and build_panel" -- promptpotter` 1 → 0). Proof of the re-lay, no test: in a
  scratch tenant home with the hub fetch stood in (as `offline_run.py::stand_in_fetch` does for a bank) or an inline
  `harbor_tasks` source over local rows, call `build_panel` twice (the second leaves `tasks/` untouched: compare mtimes),
  edit one byte of a template layer under `assets/panels/`, call again: `tasks/` is re-laid and `panel.stamp` moved. State the
  command and its output in the report; if a hub-free source cannot be built, say which part is owed to the desk.
- **Parity:** `_session` opens every door's launch (CLI, `/potter-run`, `embedded_run.py`, REST, webapp), so one call reaches all five.
- **Keys:** none (§ The keys, link 3). **Ledger:** delete the bullet **A materialized panel is never re-laid** whole.

## Link 4 [no key]. The build stamp covers the bundle's inputs only
- **Wrong (at base):** Symptom 4.
- **The decision:** new `webapp/build-excludes.json`: `{"exclude": ["**/__tests__/**", "**/*.md", "lib/test-utils/**", "vitest.config.ts", "eslint.config.mjs"]}`
  (what a bundle never reads: at base the 11 files under `__tests__/` are the only tests, the 7 `.md` are docs, and
  `lib/test-utils/` holds two files imported only by tests (`SteerForkPanel.test.tsx:10`, `vitest.config.ts` `setupFiles`);
  an unlisted new kind of file stales the stamp, the safe direction; re-verify the three counts at your base). **It is the one
  source both stampers read, not a duplicate:** vite has no notion of a stamp's inputs (nothing in `vite.config.ts` or
  `package.json` lists them), and the two stampers today carry the same unwritten rule twice (`vite.config.ts:90`,
  `webapp_bundle.py:35`); the file turns the twice-spelled rule into one datum. Both stampers read it:
  `vite.config.ts::webappTree` (`readFileSync` beside it, `WEBAPP`-relative) and `webapp_bundle.py::webapp_bundle` (read
  from `checkout/"webapp"/"build-excludes.json"` as UTF-8 JSON; add `ValueError` to its `except (OSError, subprocess.SubprocessError)`
  so a malformed file reads `unverified`, never a 500), each, after `git add -A -- <webapp>` in its scratch
  index, runs `git rm -r -q -f --cached --ignore-unmatch -- ':(glob)<each exclude>'` with the working directory `webapp/`
  (so the globs mean the same in both; the Python side passes `cwd=checkout / "webapp"` for this one call only), then
  `write-tree --prefix=webapp/`. A test already STAGED in the checkout's own index is removed from the scratch index too,
  which is why `git rm --cached` and not only a pathspec on `add`; `-f` because the scratch entry may differ from `HEAD`.
  The file itself lies inside `webapp/`, so editing it stales the stamp (right: it changes what is stamped). The `read`
  stat list in `webapp_bundle.py:58–61` stays as it is (a stat that moves only re-runs git; an excluded file's stat moving
  re-runs git once and reads `held`).
- **Holders:** `vite.config.ts:90`, `webapp_bundle.py:35`, `BUILD_SOURCE` (`vite.config.ts:89`, `webapp_bundle.py:18`).
- **Probes:** after `npm run build` in `webapp/`: `python -c "from promptpotter.application.webapp_bundle import webapp_bundle; print(webapp_bundle())"`
  prints a `held` reading; append a line to a `__tests__` file and to a `.md`: still `held`; append a line to a component:
  `broken`; restore each (`git checkout --`). Print the three outputs in the report. **Also prove the two stampers agree:**
  after `npm run build`, `webapp/out/build-source.json`'s `webapp_tree` equals the tree the Python side computes (`held` is
  exactly that); if `npm run build` cannot run in the cloud, the first line of the report says the probe is owed, and the
  Python half (excluded edits `held`, a component edit `broken` against a hand-written `build-source.json` holding the tree
  from `git write-tree` over the same scratch recipe) is still printed.
- **Parity:** the page and `/health` (`health.py:147`, `main.py:259`) read one stamp; no five-door channel. **Keys:** none.
- **Ledger:** delete the bullet **A test edit stales the build stamp** whole. Run `npm run lint` and the web lane of the gate.

## Link 5 [no key]. Two rows the base already answers
- **Row 3 (`origin_panel_cells`): nothing to build.** Report it closed, citing `9308002ca` and the two printed values.
- **Row 4 (`arm_gate`): the mechanism is refuted; one docstring.** Evidence (verify each at your base and say so): (1) `measured_address`'s one
  reader is `root_cycle_id_of` (`git grep -n "measured_address" -- promptpotter` is the import, the def and `mint.py:97`);
  (2) "no measurement is filed under" a cycle id (`search_point.py:44`); (3) the archive replays by
  `[laid_chain(node_configs), sample_key]` (`measurement_archive.py:568`), and an L4 seat's declaration pins
  `arm_gate: off` (`inner/tasks.py:148`), so no seat's `cell_key` reads the outer's gate; (4) on the desk the three `trec`
  outer banks differ only in each seat's `instrument` digest (`f005abb9…`, `11573b96…`, `a471b003…` for `seed-1`), a key move
  between launches that is the likely cause of round 0 re-buying the origin on 12-10 (UNPROVEN: it is the desk's reading,
  not recounted here; the report says "likely", never "measured"). What the row named, `arm_gate` reaching the CELL
  address, is refuted by (1) to (3): the gate reaches the root CYCLE id alone, which names a directory. Edit the false docstring at `mint.py:96` to
  "The root cycle's id: its origin and measured knobs. It names the cycle's directory; nothing is filed under it." Report
  the row closed as a refuted cause and ask the operator to confirm it by comparing the `instrument` of the bank each of
  `cycle_389add433cd3` and `cycle_856697b458b4` ran. No code else.
- **Ledger:** none edited here; both bullets are reported under "Rows closed" for the lander.

## Not in this chain
- **`webapp-v2`, R26, and any change to `Estimand`** (decision 2): not needed.
- **A hand-held rules constant for a cut's identity, or a gate check pinning the recipe's code:** the identity is derived
  (decision 1); a second mechanism beside it is a deletion.
- **A `reads` declared by a plugin panel recipe:** a plugin's recipe keys on its own code (link 2's walk boundary) and
  its `src`; a plugin that reads files beyond its `src` declares them itself, in its own repo.
- **A live run's panel replaced under it** when a second `new` re-lays a panel while another run reads `tasks/` (link 3's
  `rmtree_robust`): the same hazard exists on a first lay today; report it, never mend it here.
- **Re-buying the desk's trec seats, `compact-archive`, `reset`, any box change:** the operator's words.
- **`roadmap.md`, the ledger table row (`:46`) and the R19 heading:** the lander's, from your "Rows closed".

## Shared with running chains
Filled by the orchestrator.

## Report
The first line names any owed proof not run, and why (the desk's `instrument` comparison, the panel re-lay if no hub-free
source could be built, the Windows-only checks). Then: the base sha and `git log -1 --format=%cd origin/main`; per link the
commit and +added/−deleted under `promptpotter/`, `webapp/` and in test code, with `test_lines` and `test_facts` before → after
(`python scripts/complexity_ledger.py`); each Census re-test before → after with its command (the two grep counts of row 1, the
row 6 probe's two lists, the row 4 evidence); `build_specs.py` leaving `landing_key.json` byte-equal; `--digests` base vs tip
and per optimizer whether decisions, requests and digests moved; the gate and equals-main; the desk's reading (§ The keys)
as you recounted it; "Rows closed" by bold title (all six, rows 3 and 4 marked "no build"); "Rows to file" none.
