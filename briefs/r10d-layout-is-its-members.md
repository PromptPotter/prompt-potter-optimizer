# r10d: a layout is its member class's declaration, so a row renders and is steered by the layout laid on it, whatever its name

## House rules
**Model: Opus** (one link; it moves behaviour keys and the treatment digests that hash them). **BASE: `<BASE>`** =
the sha `git rev-parse origin/scn/r10d` prints after a fresh fetch: release/next as it stands at the freeze
(holding r10b's links 2 to 4, r30i and r19b), plus h10c's frozen leg and rule. Record it and use the sha
everywhere. Every `file:line` under the potter package was read at `d416abca2` (unmoved from `e8083b394`); those
in `optimizer_manifest.py` move under r19b: recount each at your base. Judge sites are cited by def. `briefs/common.md` binds you; where this
brief differs, this brief wins. **It differs:**
1. **No new test, no step, no judge hunk.** The proof is the frozen rule on the frozen leg, the probes,
   `gate.py --changed` and the tip's `--against`. ONE named re-point in a test file (§ File set).
2. **One check reads red at `<BASE>` on purpose:** `journeys`' rule `a_renamed_row_runs_its_member` on leg
   `potter/renamed-rows`, naming `adapter_output_owed` and `round 1 crit, run 3x: 'crit'`. Your link turns it
   green. Any other red at base stops you, named (a second red on that leg included: h10c's brief left one
   reading unverified, how the other rules read a leg that paused owed). **At the tip `--against <BASE>` prints
   `potter/renamed-rows: no base`** (the leg holds a trace at your tip and none at its base): the one red line of
   `--against`, expected and named.
3. **You file no ledger row and edit no lander file:** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim. `doc-claims` will read red on
   `docs/specs/roadmap.md` § R27's citation `dispatch/layout.py::NODE_LAYOUTS["l1_critique"]` (`:78` at
   `d416abca2`): that one red is expected at `--changed` and at the tip; name it for the lander with the
   citation's new target, `dispatch/layout.py::L1_CRITIQUE_LAYOUT`.
4. The co-author line names the model you run as.
5. **`--against <REV>` builds the base's legs itself** (`scripts/gate.py:73-77`): no `/tmp/base` worktree and no
   `/tmp/hb` run, whatever `common.md` § Proof says.

**NOT LANDED:** `git grep -c "NODE_LAYOUTS" origin/release/next -- promptpotter | wc -l` prints 10 (files).
Prints 0: stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r10d <BASE>`; if `origin/wip/r10d` exists, continue
from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r10d`, `arc/r10d`,
`out/r10d-report`. Commit as soon as your first edit compiles, push `wip/r10d` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **The link ends:** its probes read,
`python scripts/gate.py --changed` green but item 3's `doc-claims`, one commit `type(scope): title` whose body
names `r10d` and the test re-point, `git push origin HEAD:refs/heads/wip/r10d`.

**WAITS-ON (content checks at `<BASE>`; either false: stop, build nothing):**
- **h10c frozen** (a fix with no judge is its author's own): `git grep -c "a_renamed_row_runs_its_member" --
  tests/journeys/served_leg.py` prints >= 2 and `git grep -c "renamed_rows" -- scripts/offline_run.py` prints
  >= 2.
- r10b landed: `git grep -c "_resolved_row" -- promptpotter/application/optimizer_manifest.py` prints 3, and
  `git ls-files "promptpotter/assets/optimizers/*/resolved_schemas.json"` prints nothing.
- r19b landed: `git grep -c "ROW_PROSE" -- promptpotter/application/optimizer_manifest.py` prints a count.

**RUNS BESIDE (r24f, r16b2, judge chain h02b; r30i and r19b landed). No shared file.**
- **`promptpotter/application/optimizer_manifest.py`: you need NO hunk there** (the planner's sketch of this link
  edits none: `ManifestSelection.levers`, `_resolved_levers`, `_select`'s `lever_refusals` and
  `resolved_overrides` already reach a layout through the row's member). A need to edit it is a stop, named.
- The judge files (`scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
  `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`) are never yours: the lander checks you left them
  byte-for-byte.

## ROOT IT CLOSES

**R10 · An optimizer is a manifest of library members; a plugin completes every registry**
(`docs/specs/code-debt-cleanup.md` § R10). This chain's part: **a fact a member declares is read off the member,
never off a table beside it keyed by a name.**

Rows, each in or out:
- **A renamed potter row dies at render; a lever read by library name gets the floor layout**: **IN, and NOT
  closed whole.** Closed here: the render (`DispatchHub.fill`, `PotterView.layout`), the floor read (`l1.py`,
  `injections/layer_state.py`), the review's audit reads (`behavior_checks.py`'s four block readers), the table itself and
  the stale `dispatch/schemas.py:1` docstring. Re-test: the frozen leg's `l1_layout` clause green. The row's text
  also names `l1_wire_schema.py`: that site is the next row, and it stays open.
- **An outer's layout edit of an inner row is shaped and judged by that row's name** (the open half of the row
  above, found by this brief's census): `dispatch/l1_wire_schema.py:71-77` (`_lever`) and `validators.py:212-232`
  (`l1_inner_layout_applies`) meet an INNER optimizer's row as a `PipelineNode` of the L4 dataset's schema
  (`domain/l4/cells.py:211`, built from `CellOptimizer.outer_levers`, a lever's name to its JSON type), and find
  the layout's shape by reading the row's name as a library name. An inner potter row named apart from its member
  gets no `layout` property on the outer's wire and its proposal is skipped unjudged, silently. **OUT, to chain
  r10e** (root R10; WAITS-ON r10d and r19b landed and its own judge frozen, **h10d**: a nested leg whose inner
  panel holds a renamed potter; files `application/optimizer_contract.py::LlmNode.outer_levers`,
  `application/optimizer_manifest.py::ManifestSelection.outer_levers`, `domain/l4/cells.py`,
  `application/inner/tasks.py::cell_optimizer`, `domain/pipeline_schema.py::ParamFacts`, potter's
  `dispatch/l1_wire_schema.py` and `validators.py`). **Why out, kept by the ledger:** the potter package holds no
  inner selection (a member sees its target as `optimizer_contract.py::Target.schema` alone), so r10b's "handed
  its member by the caller that holds the inner selection" names a caller that does not exist; the root is the
  cell optimizer stating each lever's wire schema, a change to the L4 contract and its served shape with keys of
  its own, and a silent loss no leg reads today. In this chain the two sites read the member registry
  (`optimizer_contract.py::llm_nodes`, which `validators.py:220` reads already) in place of the deleted table:
  what they answer for every name is unmoved. Row text in § Report.
- **A banked L1 variant reaches the browser untyped**: OUT, chain `r10c`'s, as the ledger says.

**The census, three classes** (recount each; a hit outside § File set is a cut, one line under "Rows to file"):
1. every reader of the table: `git grep -n "NODE_LAYOUTS" -- promptpotter tests docs` (31 lines in 10 package
   files, `tests/rules/test_guard_evidence.py:7,14`, `docs/concepts/dispatch-hub.md` six lines,
   `docs/specs/roadmap.md` § R27, one line, and the ledger's own row, which names the table bare and which
   `doc-claims` does not read);
2. a library literal handed to a view read: `git grep -nE
   "\.(layout|levers|recombines|recombination_offer|prompt)\(\"" -- promptpotter/application/optimizers/potter`
   prints six: `injections/layer_state.py:95` and `l1.py:97` are this root (a layout read by a literal). The
   other four (`injections/catalogues.py:195,201`, `l1.py:106,168`) compare the literal with the knob
   `L1GenerateKnobs.recombination_host` (`knobs.py:132`, a `Literal` of two member names): a knob's value, no
   row lookup. They stand; say so in the row's closing text;
3. a library literal handed to the round's audit: `behavior_checks.py:41,289` (`audit.nodes.get("l1_generate")`,
   `("l2_context")`). `RoundAudit.nodes` is keyed by the ROW each call was filed under
   (`domain/cycle_state.py:597`, `[record.node]`; the planner's renamed runs file `gen`, `crit`, `steer`), so
   under renamed rows the review's behaviour checks read no block and report nothing, silently. The literals sit
   in `_l1_block` and `extract_l2_output`; `extract_l1_variants` and `_shown_l1_prompt` read through them, and
   none of the four takes a context. Their holders: `:45`, `:53`, `:171`, `:202`, `:261`, `:277` (over
   `prior_rounds`) and `:333`. IN (§ The link). The frozen rule reads none of them and no sketch built them:
   their proof is a probe and one printed read.

**The file set (every file this chain may edit; any other is a cut):** under
`promptpotter/application/optimizers/potter/`: `dispatch/layout.py`, `dispatch/facade.py`,
`dispatch/l1_wire_schema.py`, `dispatch/schemas.py`, `dispatch/injections/{registry,catalogues,l1_failures,
layer_state}.py`, `members.py`, `l1.py`, `validators.py`, `behavior_checks.py` (`ValidatorContext` and the four
block readers `_l1_block`, `extract_l1_variants`, `_shown_l1_prompt`, `extract_l2_output` with their seven call
sites; no check's judgement moves. These are the banked-reply readers the ledger gives `r10c`, which is not
running: r10d takes their signatures, r10c their typing), and its `CLAUDE.md` only where a line goes stale;
`docs/concepts/dispatch-hub.md` (`:5`, `:11`, `:157`, `:193`, `:244`, `:261`: each citation re-pointed to the constant or the
member class); **ONE named re-point** in `tests/rules/test_guard_evidence.py:7,14` (its import and that one read
move to `L1_GENERATE_LAYOUT`; the commit body names the hunk; no assertion changes). Beside them `BASELINE` and
regenerated files (`assets/behaviour_keys.json`, `assets/estimator_corpus.json`), by their scripts only.
Read, never edited: `application/optimizer_manifest.py`, `application/optimizer_contract.py`,
`application/bench/node_context.py`, `domain/l4/cells.py`, `domain/cycle_state.py`.

## Symptoms (read at `e8083b394`)

1. `dispatch/layout.py:70`: `NODE_LAYOUTS` is a second roster keyed by library name beside the members that own
   each entry; `injections/registry.py:60-76` (`LayoutNode`) already reads it as `NODE_LAYOUTS[type(self).name]`
   in its three methods.
2. A ROW handed to the library-keyed table: `dispatch/facade.py:141-152` (`DispatchHub.fill`: `node =
   view.ctx.node`, `view.layout(node)`, `NODE_LAYOUTS[node].mandatory`) raises `KeyError` under a renamed row
   (`'crit'`, three sends, `adapter_output_owed`).
3. A LIBRARY LITERAL handed to a row-keyed read: `facade.py:334-336` (`PotterView.layout(node)`) is
   `resolve_node_layout(node, calls.levers(node))`, one parameter in two key spaces; `l1.py:97` and
   `injections/layer_state.py:95` pass `"l1_generate"`, and `optimizer_manifest.py:545` answers `{}` for a name
   no row holds: the FLOOR, not the layout the row renders. No error.
4. `layout.py:192-204`: the table's import-time loop asserts each entry; `injections/registry.py:48-50` checks
   the table's panels against the registered injections. Both are checks over a roster that goes.
5. `dispatch/schemas.py:1`: "regenerate via `scripts/build_optimizer_schemas.py`" is false for an optimizer's
   models since r10b (a reply schema is its member's model, read at selection).
6. `members.py` imports `dispatch/*` and nothing under `dispatch/` imports `members.py`, so a module under
   `dispatch/` cannot name a member class.

## What the planner trialled (desk, scratch worktrees of `e8083b394`, nothing committed)

- **The link, sketched whole** in the form § The link states: 12 files, +217 / −199 (the table's re-indent is most
  of both). It imports with no cycle (`dispatch/l1_wire_schema.py` importing `injections/registry.py` included),
  and `ruff check` reads only import order.
- **Shipped potter, straight, through `run_one`, base beside the sketch:** `trace.json` byte-equal, all nine
  request files byte-equal.
- **Renamed potter** (h10c's manifest, map and laid layout, the sibling's config re-keyed): at base `ended
  adapter_output_owed`, `round 1 crit, run 3x: 'crit'`; under the sketch four rounds, ledger node names `crit` 12,
  `gen` 12, `cut` 6, `elect` 4, `steer` 3, `ladder` 1, and the `steer` request's `CURRENT L1 LAYOUT` panel shows
  the laid order (`budget_state` first). Under an alias on the table in place of the sketch, that panel shows the
  floor: the clause that tells this root from the patch.
- `pytest tests/rules/test_guard_evidence.py tests/edges/test_optimizer_manifest.py`: green on the one re-point.
- **Keys:** `python scripts/offline_run.py --digests` prints every line equal to base under the sketch. That is
  NOT the proof of "no digest moves": a treatment hashes its optimizer's behaviour key, read off the committed
  keys file, which only the full offline run regenerates (§ Keys).
- **Not trialled:** the frozen leg and rule themselves (h10c had not run); `gate.py` in any form; the regenerated
  behaviour keys and the digests after them; any nested (L4) leg; `layering` and `surface-ledger` on the sketch.

## The link [B, T]. A layout is its member class's declaration; `NODE_LAYOUTS` goes

**The decision (the lead's, taken; its form settled by the sketch).**
- The four specs are module constants of `dispatch/layout.py`: `L1_GENERATE_LAYOUT`, `L1_CRITIQUE_LAYOUT`,
  `L2_CONTEXT_LAYOUT`, `L3_PLAN_LAYOUT`. `LayoutNode` declares `layout_spec: ClassVar[NodeLayoutSpec]`, and
  `members.py` binds one on each of `L1Generate`, `L1Critique`, `L2Context`, `L3Plan`, as `response_model` is
  bound. **`NODE_LAYOUTS` is deleted**, and no tuple, dict or list of the four takes its place.
- **One word per thing:** a `NodeLayoutSpec` is a `layout_spec` on the member and on the view (no holder of that
  name today: `git grep layout_spec -- promptpotter webapp` is empty); `layout` stays the resolved `L1Layout`
  (`PotterView.layout`, `PotterView.generate_layout`). The planner's sketch spelled the member's `layout` and
  the view's `spec`: do not follow it there.
- **Who reads which:** a row reaches a spec only through its member (`self.layout_spec` inside a member; the
  member's `layout_spec` handed to the view it builds). A module under `dispatch/` that named `"l1_generate"` in
  source reads the constant `L1_GENERATE_LAYOUT` (Symptom 6: it cannot import the class, and a constant named in
  source is keyed by nothing). `members.py` and above read the class (`L1Generate.layout_spec`).
- `resolve_layout_override`, `resolve_node_layout`, `steered_layout` and `layout_levers` take a `NodeLayoutSpec`,
  never a node name. `LayoutNode`'s three methods hand them `self.layout_spec`.
- **A spec checks itself:** the import-time loop's five asserts (`layout.py:192-204`) become `NodeLayoutSpec`'s
  own validator, so each constant is checked where it is built. **A member checks its panels are registered:**
  `registry.py:48-50` becomes `LayoutNode.complete` (`self.layout_spec.possible` against `injection_table()`), run
  where every registry completes (`maintenance/landing.py:136-137`); `L1Generate.complete` (`members.py`, a bare
  `injection_table()` call) is then the base's and goes. `registry.py:52`'s citable check reads
  `L1_GENERATE_LAYOUT.mandatory`.
- **`PotterView` holds its node's spec, handed by the member that builds it** (three sites: `l1.py:244`,
  `l1.py:307`, `members.py:542`; each caller is the member or its `adapt` / `propose`, which hands
  `self.layout_spec`): `PotterView.layout` is its own node's layout, read at its own row (`calls.levers()`), and
  takes no argument; `DispatchHub.fill` reads `view.layout` and `view.layout_spec.mandatory`. A second read,
  `PotterView.generate_layout`, is the layout of `generate_row` (the row the view already holds for
  `l1_overrides`) under `L1_GENERATE_LAYOUT`: `injections/layer_state.py:95` reads it. No caller hands a view a
  string to look a layout up by.
- `dispatch/l1_wire_schema.py::_lever` and `validators.py::l1_inner_layout_applies` read
  `llm_nodes().get(<name>)` and that member's `layout_spec` where it is a `LayoutNode` (§ ROOT, row 2: the name
  is still a library name there; r10e's).
- **The review reads each block at its member's row:** `behavior_checks.py::ValidatorContext` carries the row of
  `L1Generate` and of `L2Context`, set where the member's `round_facts` holds the selection (the chain is
  `members.py::review_facts` → `l1.py::_behavior_per_round`, `:361-386`), and the four block readers take the
  row they read `audit.nodes` at. No literal `"l1_generate"` or `"l2_context"` indexes an audit. **A constraint
  you close, not the brief:** `selected.roster_one(L2Context)` RAISES on a roster holding none
  (`optimizer_manifest.py::ManifestSelection.roster_one`, a one-tuple unpack), and `optimizer_contract.py` is
  not yours to edit; a roster with no L2 must read no L2 block, as today. Say in the report how you closed it.
  NOT in the planner's sketch.
- `dispatch/schemas.py:1`: the docstring loses its second clause.
**Owns:** `layout.py::NODE_LAYOUTS` and its four functions (holders: the census's class 1, every line);
`PotterView.layout` (holders `facade.py:145`, `l1.py:97`, `layer_state.py:95`); `PotterView.__init__` (the three
sites); `LayoutNode` (its four subclasses, `members.py:197,351,372,479`); `behavior_checks.py::ValidatorContext`
(holder `l1.py::_behavior_per_round`) and its four block readers `_l1_block`, `extract_l1_variants`,
`_shown_l1_prompt`, `extract_l2_output` (their seven call sites, `:45`, `:53`, `:171`, `:202`, `:261`, `:277`,
`:333`).
**Probes (before → after):** `git grep -c "NODE_LAYOUTS" -- promptpotter tests docs/concepts` 12 files → nothing;
`git grep -c 'layout("l1_generate")' -- promptpotter` 2 files → nothing; `git grep -c "node.name not in
NODE_LAYOUTS" -- promptpotter` 1 → nothing; `git grep -c "class LayoutNode" -- promptpotter` 1 → 1; `git grep -c
"build_optimizer_schemas" -- promptpotter/application/optimizers/potter/dispatch/schemas.py` 1 → nothing; `git
grep -cE "^(L1_GENERATE|L1_CRITIQUE|L2_CONTEXT|L3_PLAN)_LAYOUT = " --
promptpotter/application/optimizers/potter/dispatch/layout.py` nothing → 4; `git grep -cE
'nodes\.get\("l[12]_' -- promptpotter/application/optimizers/potter/behavior_checks.py` 2 → nothing.
**Proof.**
1. The frozen rule on the frozen leg: `python scripts/gate.py --only offline-run`, then `--only journeys`:
   `a_renamed_row_runs_its_member` red → green, its `l1_layout` clause included. Print the rule's lines both
   sides.
2. Shipped rows are their members' names, so no read changes its answer: `python scripts/gate.py --py --web
   --against <BASE>` at the tip: every existing leg `UNMOVED; derived UNMOVED`; `potter/renamed-rows: no base`
   is the one red line of `--against`, expected and named (house rule 2).
3. `tests/rules/test_guard_evidence.py` green on its one re-point; `layering` green (the sketch adds one import,
   `l1_wire_schema.py` → `injections/registry.py`, inside the package; a raised `ladder_edges` is a failed proof).
4. **`package_lines` rises, named:** the sketch, formatted, is +217 / −196 under `promptpotter/` (a spec's
   validator in place of the loop, five `layout_spec` declarations, the view's second read, `LayoutNode.complete`),
   before the review's two rows. Hunt deletions first (a def the table's going leaves with one caller); the
   raise that stays edits `BASELINE` with that reason in the commit body. No other ledger row rises.
5. The review under renamed rows, printed once (a throwaway, never committed): on the frozen leg's data root,
   one closed round's behaviour checks at base (`<BASE>` cannot run it: say so) and at the tip (the L1 checks
   read `gen`'s block, by name).
**Stop-if.**
- The leg stays red on another line once the layouts are the members' (another row-for-library read): fix it
  once where its file is yours, name it; a second, or one in a file not yours, stops the chain with the
  traceback.
- A fourth site builds a `PotterView`, or a site holds neither a member nor a view: stop, name it; never a
  module global, never a lookup by name.
- The review's rows cannot reach `ValidatorContext` from a member that holds the selection without a def outside
  § File set, or the L2 row cannot be read without `optimizer_contract.py`: leave `behavior_checks.py` unedited,
  cut its two literals with their row text under R10 for `r10c`,
  and say so on the report's first line.
- The fix needs a line of `optimizer_manifest.py`, `optimizer_contract.py` or `bench/node_context.py`: stop, name
  the line and why.
- Any existing leg's decisions or requests move: a defect, stop.
**Keys.**
- **L: none.** No stored shape moves; no step. `python scripts/build_specs.py` prints the landing key unchanged.
- **P: none.** `served_contract.py`, `docs/specs/openapi.generated.json` and `webapp/` stay byte-equal.
- **B: potter's fingerprint MOVES, and potter's alone.** A fingerprint hashes every statement outside a function
  body in the files declaring its roster's members (`scripts/offline_run.py::_unvouched`), and this link
  rewrites `layout.py`'s module statements, four class bodies and one module docstring. The planner printed each
  shipped roster's member packages: potter's alone holds the potter package (capo and capo-pobb: `capo`, `pools`,
  `race`, `rewrite`, `variation`; gepa: `gepa`, `race`; levi: `levi`). Name potter's old → new from the gate's
  behaviour-keys line (`f896d8b1067b169b` at `e8083b394`); another fingerprint moving is a stop, named. Commit
  the regenerated keys and say whether `estimator` moved.
- **T: `treatment:potter` moves with it** (`optimizer_manifest.py::ManifestSelection.treatment`'s
  `behaviour_key`), no other. Run `--digests` at base and again AFTER the keys are regenerated; name old → new
  (potter's base value is r19b link B's new one, read it at your base; capo `59b062d37b278ad1`,
  capo-pobb `18fa9f081d40af63`, gepa `2b99b32cae956b3b`, levi `490f28c1c5edaa9c` stay). For potter: a banked L4
  outer cell of a potter seat is asked again, paid; a standing campaign holding a closed round diverges on a
  plain `resume`; campaigns before and after are two arms in the evidence reads. A nested leg mints its outer under a new root cycle id (the canon labels it): a leg
  whose moved lines differ ONLY there is the canon's, reported and not rebuilt.
- No decision and no request moves on any leg.

## Lander's checks

1. `git diff --stat <BASE> arc/r10d` names only § File set; `git diff --stat <BASE> arc/r10d -- tests/journeys
   scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py
   promptpotter/application/optimizer_manifest.py` is empty; `tests/rules/test_guard_evidence.py` holds the one
   re-point.
2. `docs/specs/roadmap.md` § R27 (`:78` at `d416abca2`): re-point `dispatch/layout.py::NODE_LAYOUTS["l1_critique"]`
   to `dispatch/layout.py::L1_CRITIQUE_LAYOUT` (the one `doc-claims` red the chain left). `--against` prints
   `potter/renamed-rows: no base`, its one expected red.
3. **The treatment move, said to the operator before the landing with old → new digests.** Potter's digest
   moved at r19b link B and moves again at r19c: run **no paid potter L4 between this landing and r19c's** (a
   cell banked there is paid for and voided).
4. The ledger (R10): the row "A renamed potter row dies at render" is CUT to its open half, under the report's
   title and text (chain r10e, judge h10d); no row is added. R10 stays PARTLY with that row and r10c's. `docs/developer/offline-run.md`: h10c's row for
   `potter/renamed-rows` is filed with this landing.
5. r10's held CHANGELOG line (its link 2: every member runs under its row's name) is released with this landing.
6. **Lander only:** the planner's trials wrote no leg-store entry (they ran `run_one` in scratch homes).

## Report (`report.md` on `out/r10d-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha] [census: the three
classes, counts, new hits; how `roster_one(L2Context)`'s raise was closed] [probes, seven] [the rule's lines at
base and at the tip] [the review's printed read] [`--against`: legs UNMOVED, count; `potter/renamed-rows: no base`] [behaviour keys: each fingerprint old → new; `estimator`] [`--digests` base
and after: each old → new] [landing key unchanged] [`doc-claims`: its one red] [the tip's diff]. Then: the
commit, +added/−deleted under `promptpotter/` and in test code; `test_lines`, `test_facts` before → after (each
unchanged); decided in-run.
Appendices: **CHANGELOG lines** (a user's view: "an optimizer whose rows you renamed in your own manifest now
runs: each row shows and steers the layout laid on it"; and one line saying which shipped optimizers' banked L4
cells are measured again and that a campaign started before this release reports on resume that its optimizer
changed); **Rows closed** (none whole: the row's closed half, naming the four `recombination_host` literals as
standing and why, and the review's two reads); **Rows to file**, which holds the open half the ledger's row is
cut to, verbatim, and any cut:
- **An outer's layout edit of an inner row is shaped and judged by that row's name** (r10d, 12-16): potter's
  `dispatch/l1_wire_schema.py::_lever` and `optimizers/potter/validators.py::l1_inner_layout_applies` find an inner node's layout by
  reading its row name as a library name (`optimizer_contract.py::llm_nodes`), since the L4 dataset's schema carries a
  lever's name and JSON type alone (`domain/l4/cells.py::CellOptimizer`); an inner row named apart from its member is
  offered no `layout` and its proposal goes unjudged, silently. Root: the cell optimizer states each lever's wire
  schema as its member declares it, and the outer reads it off the target node. Chain r10e (files:
  `optimizer_contract.py::LlmNode.outer_levers`, `optimizer_manifest.py::ManifestSelection.outer_levers`,
  `inner/tasks.py::cell_optimizer`, `domain/l4/cells.py`, `domain/pipeline_schema.py::ParamFacts`, potter's
  `dispatch/l1_wire_schema.py` and `optimizers/potter/validators.py`; every symbol resolves at `d416abca2`), WAITS-ON r10d and r19b landed and its judge h10d frozen (a nested
  leg whose inner panel holds a renamed potter). `promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py:71`
  holds a second private `_lever` beside `inner/tasks.py::_lever`, two concepts under one word (r19b's report):
  r10e renames or deletes it. **Re-test:** that leg's outer request offers `layout` on the renamed
  inner row.

Then
**Symptoms** (`file:line`, symptom, suspected root).
