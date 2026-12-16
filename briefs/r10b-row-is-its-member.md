# r10b: a manifest row is its member under the row's name: a layout is its member's declaration, a reply schema is the member's, a member row states no `type`, a connector states its recipe's keys

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/scn/r10b` (release/next holding r10 links 1 and 2 and h10b links 1 to 4,
plus h10b's red scenario and, where h10c has landed, h10c's red leg; the stub names its sha). Every `path:line`
below was read at `origin/release/next` `fdecd1c57`, `origin/arc/r10` `fca3f95` or `origin/wip/r10` `462ccb4`;
recount each in your census, and cite ledger rows by bold title. `briefs/common.md` binds you; where it differs,
this brief wins. **It differs** exactly as r10's brief § House rules (1) to (8) does (`git show
origin/brief/wave-5:briefs/r10-optimizer-is-a-manifest.md`: read it whole; this chain carries its links 3, 4 and 5
and its Lander's checks): you file no ledger row; you delete only the facts a census lists; no xdist, no WSL gate;
`CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md` are the lander's; no real home; push
`wip/r10b` after every commit and a `wip:` commit at least every ~20 minutes, the first as soon as your first edit
compiles; `BASELINE` and every generated file are regenerated on your branch, a raise named.
**r10's brief was read at `838b8db73`, before its own links 1 and 2:** re-derive every `path:line` of its § Links
3 to 5 at <BASE>; where its Proof says script B, read the frozen example and the frozen leg instead.
**Checks that read red at <BASE> on purpose, each for one reason:** `optimizer-plugin`, ending at selection on the
example's row whose `schema_family` names no registry entry, which link 2 turns green; and, where h10c is on your
base, `journeys`' rule `a_renamed_row_runs_its_member` on leg `potter/renamed-rows`, which link 1 turns green. Any
other red at base stops you, named.
**Trialled by the planner** (scratch worktrees on `462ccb4` and `fdecd1c57`, nothing committed): link 1's wall and
what lies past it: a potter manifest with every row renamed ends `adapter_output_owed` (`round 1 crit, run 3x:
'crit'`), and with a throwaway alias of the four renamed LLM rows onto `NODE_LAYOUTS` the same straight run completes
its four rounds under `gen`, `crit`, `cut`, `ladder`, `elect` (L2 and L3 never fired: their path is unread, the
frozen leg's to show; the alias is the patch, never the fix); link 3's draft applied to `fdecd1c57` with r10 links 1
and 2, `build_specs.py` re-run, and `pytest tests/edges/test_landing_steps.py tests/edges/test_step_homes.py
tests/edges/test_landing.py tests/rules/test_dataset_source.py` green on h10b's facts and home (24 passed). **Not
trialled:** link 1's fix as code, link 2, link 4, any gate or equals-main run.
**NOT LANDED:** `git log --oneline --grep "r10b link" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r10b <BASE>`; if `origin/wip/r10b` exists, continue from
it (common.md § successor); a resume brief is `r10d` (`r10c` is the banked-variant chain's name).
**WAITS-ON (content checks on <BASE>; a false one stops what it names):**
- r10 links 1 and 2 landed: `git grep -c "one instance under its own name" --
  promptpotter/application/optimizer_manifest.py` prints nothing; `git grep -c "def built" --
  promptpotter/application/optimizer_contract.py` prints 1.
- h10b landed and frozen: `git ls-files tests/edges/step_homes | grep -c "optimizers/gepa/pipeline.yaml"` prints 1;
  `git grep -c "_MEMBER_LINES" -- tests/edges/test_landing_steps.py` prints nothing; `git grep -c "response_model" --
  examples/optimizer-plugin` prints >= 1.
- **link 1 alone waits on h10c** (its judge): `git grep -c "a_renamed_row_runs_its_member" --
  tests/journeys/served_leg.py` prints >= 1 and `git grep -c "renamed_rows" -- scripts/offline_run.py` prints >= 2.
  False: do NOT build link 1 (a fix with no judge is its author's own); build links 2 to 4, and say in the report
  that link 1 is `r10d`'s, WAITS-ON h10c frozen. Links 2 to 4 wait on h10c for nothing.
- r16 landed (link 4's two shared files): `git grep -c 'usd_sum' -- promptpotter/application/maintenance/landing.py`
  prints >= 1 (2 at `fdecd1c57`).
- the key link 3's step leaves is `STEPS`' last `enters` at <BASE> (`88d7a519e9b05eae` at `fdecd1c57`, equal to
  `promptpotter/infrastructure/landing_key.json` `key`); see SHARED for what the lander does where another chain's
  step landed first.
**Every link ends the same way:** `python scripts/gate.py --changed` green (but a designed red not yet turned), one
commit whose subject names `r10b link N` and whose body keeps common.md's form, `git push origin
HEAD:refs/heads/wip/r10b`. **No paid call.**

**ROOT (R10):** an optimizer is a manifest of library members; a plugin completes every registry. **ROWS IT CLOSES**
(ledger § R10):
1. **A renamed potter row dies at render** (h10c's row; link 1), whole: the half of **Every member but `rewrite` is
   one instance under its own name** that r10's re-test could not see. "Whole" covers `potter/behavior_checks.py`'s
   two audit reads by link 1's census (§ Link 1), closed there or stated in the closing text as standing and why;
2. **A plugin node's reply model has no schema registry** (link 2), whole, re-tested by the frozen example;
3. **A member row's `type` restates its member's `kind`** (link 3), whole;
4. **A connector's recipe keys are core's** (link 4): closed on its script (r10's script C), which the lander re-runs;
   no committed judge, by the charter (a definition refused at parse is visible).
**R10 stays PARTLY, one row open: A banked L1 variant reaches the browser untyped**, whole, chain `r10c`'s (WAITS-ON
r10b and r24d landed; r10's Decision 3). **NOT this chain's:** R21's **An inner seat's selection refusal is typed the
operator's** (`r21b`).
**FILE SET (every file the chain may edit; any other is a cut):**
- link 1, under `promptpotter/application/optimizers/potter/`: `dispatch/{layout,facade,l1_wire_schema,schemas}.py`,
  `dispatch/injections/{registry,catalogues,l1_failures,layer_state}.py`, `{validators,members,l1}.py`, its
  `CLAUDE.md`; `behavior_checks.py:41,289` ONLY where the census reads `audit.nodes` keyed by row (§ Link 1); and
  ONE named re-point outside the package: `tests/rules/test_guard_evidence.py:7,14`, which imports
  `NODE_LAYOUTS["l1_generate"]` (its import and that one read move to the spec's new home; the commit body names the
  hunk; no assertion changes).
- links 2 to 4: r10's brief § FILE SET as it stands for its links 4, 3 and 5 (`optimizer_manifest.py`,
  `optimizer_contract.py`'s `LlmNode.response_model` comment, `domain/pipeline_manifest.py`,
  `domain/pipeline_parsing.py`'s `_registered` call site, `maintenance/steps.py`,
  `maintenance/landing.py::complete_registries` and, at link 3, its `land` / `land_at_entry` /
  `check_every_treatment` with their callers' one argument (`main.py`, `worker.py`, `presentation/admin_bot.py`,
  `presentation/cli/main.py`, `presentation/cli/commands/writes.py`), `datasets/loaders.py`, `domain/dataset_source.py`,
  `connectors/protocol.py`, ONE hunk of `connectors/harbor.py` (its `panel_recipes=` line, `:1458` at `fdecd1c57`),
  `infrastructure/data_root.py`'s `OPTIMIZER_SHADOW` line only if the adapter is renamed,
  `assets/optimizers/*/pipeline.yaml`, `assets/optimizers/*/resolved_schemas.json` (deleted),
  `scripts/build_optimizer_schemas.py`, `scripts/build_specs.py`, `scripts/build_release.py`'s
  `assets/optimizers/*/*.json` row, the docs it lists, `docs/developer/stable-api.md:69`).
- the example plugin, **two named hunks only** (it is h10b's frozen scenario): link 3 drops the `type:` line of each
  row naming a `member` in `examples/optimizer-plugin/example/pipeline.yaml`; links 2 and 3 fix the README's lines
  they make stale. No row, member or prompt of the example changes.
- generated, by their scripts only: `landing_key.json`, `docs/specs/data-root.generated.json`,
  `assets/behaviour_keys.json`, `assets/estimator_corpus.json`. `docs/specs/openapi.generated.json`,
  `served_contract.py` and `webapp/` stay byte-equal.
**NEVER:** every judge file (`scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
`scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`), `tests/edges/**` (the step home and both step files
included), the example's members and rows; `webapp/**`, `application/views/**`, `read_params.py`, `cycle_reads.py`,
`pipeline_responses.py`, `head_to_head_price.py`, `domain/hierarchy.py`, `domain/arm_reading.py` (r24e's);
`application/inner/**` (r02b's); `scoring/turns.py`, `backend.py`, `domain/spend*.py` and r16b's defs in
`connectors/harbor.py` (below); the rest of `potter/behavior_checks.py` (its banked-reply reads),
`domain/round_audit.py`, `domain/dashboard_fold.py` (`r10c`'s); `CHANGELOG.md` and `docs/specs/*.md` (the lander's).
**SHARED WITH RUNNING CHAINS (two files with r16b, running now; one with r02b; one with r24d):**
- **`application/maintenance/steps.py::STEPS`**, with **r16b** (its links 4 and 5 each append a `Step`) and
  **r02b** (its link 3 appends one). Yours: `_kind_stated_once` and its helpers above the table, and ONE `Step`
  appended last. Theirs: their translators and their rows. Every chain's first step is written leaving
  `88d7a519e9b05eae`. **Whoever lands later** (the lander, never you): moves its rows below the landed ones, sets the
  first's `leaves` to the tail's `enters`, re-runs `build_specs.py`, sets each appended step's `enters` to the key
  printed on the merged tree (`leaves` AND `enters` both move, for every step appended after the first to land),
  and re-runs `tests/edges/test_step_homes.py` (h10b's home at `88d7a519e9b05eae` keeps its name and walks every
  step). Your translator reads optimizer manifests only (`optimizers/*/pipeline.yaml`) and theirs read none, so the
  order is free. Report line: "built leaving `88d7a519e9b05eae`, entering <key>".
- **`connectors/harbor.py`**, with **r16b** link 3, which owns its context-limit defs (an agent episode's hold: the
  defs around `:119`, `:429-445`, `:927-928`, `:975`, `:1038-1047`, `:1113-1114` at `fdecd1c57`). Yours: the
  recipe-key statement on the `Connector(...)` literal's `panel_recipes=` line (`:1458`), nothing else. Disjoint.
- `docs/developer/stable-api.md` with r24d, hunk-fenced (yours `:69`, theirs § The event stream).
**THE BAR:** readability first. r10's Decisions 1 to 4 are taken (its report, `git show origin/out/r10-report:report.md`);
its Decisions 5 and 6 are taken here as its brief states them. `ManifestSelection`'s public surface does not move.

## Why one chain
One sentence, four sides: a row names a member and runs it under the row's name, and a fact a member declares is
read off the member, never off a table beside it keyed by a name. A layout sits in `NODE_LAYOUTS` keyed by a string
(link 1); a reply schema sits in a file beside the manifest (link 2); a row states its member's kind a second time
(link 3); a recipe's keys sit in a core table beside the connector that owns the recipe (link 4). Links 1 and 2 are
the same sentence about two declarations. The landing key moves once (link 3).

## Link 1: a layout is its member's declaration; `NODE_LAYOUTS` goes (WAITS-ON h10c, § House rules)
**Wrong (the frozen leg's red, and three silent twins):** `NODE_LAYOUTS` (`potter/dispatch/layout.py`) is a second
roster keyed by library name beside the members that own each entry: `injections/registry.py::LayoutNode` (`:60-76`
at `fca3f95`) already reads `NODE_LAYOUTS[type(self).name]` in its three methods. Every other reader indexes it with
whatever string it holds, and that string is in the wrong key space in both directions:
- a ROW handed to the library-keyed table: `facade.py::DispatchHub.fill` (`node = view.ctx.node`),
  `PotterView.layout(node)` through `layout.py::resolve_node_layout`, raise `KeyError` under a renamed row (`'crit'`,
  three sends, `adapter_output_owed`); `l1_wire_schema.py::_lever` (`node.name not in NODE_LAYOUTS`) returns no lever
  for it and `validators.py::l1_inner_layout_applies` (`NODE_LAYOUTS.get(row)`) skips its proposal unjudged, both
  silently;
- a LIBRARY LITERAL handed to a row-keyed read: `PotterView.layout(node)` is `resolve_node_layout(node,
  self.ctx.read(Calls).levers(node))`, one parameter in two key spaces; `l1.py:97` (`view.layout("l1_generate")`,
  feeding `citable_fields`) and `injections/layer_state.py:95` (`b.layout("l1_generate")`, the `l1_layout` panel L2
  reads) pass the literal, and `ManifestSelection.levers` returns `{}` for a name no row holds: the FLOOR layout, not
  the one the row renders. No error.
**Decision (the lead's, taken).** A layout spec is its member class's declaration: `LayoutNode.layout:
ClassVar[NodeLayoutSpec]`, as `response_model` is. The four specs stay module constants in `layout.py`, bound on the
four `LayoutNode` subclasses (`members.py`: `L1Generate`, `L1Critique`, `L2Context`, `L3Plan`). **`NODE_LAYOUTS` is
deleted**, with its import-time loop's asserts kept over the four constants. `resolve_layout_override`,
`resolve_node_layout`, `steered_layout` and `layout_levers` take a `NodeLayoutSpec`, never a node name. A row
reaches a spec only as `selection.member(row).layout`; a member reaches its own as `self.layout` / `type(self).layout`.
`PotterView.layout` takes the member CLASS and reads its levers at `selected.roster_one(<class>)` (through
`NodeContext.row`), so no caller hands it a string. No `row → member → name` lookup, no resolver def added to
`layout.py`, no dict beside the roster.
**Owns.** Census, never a count, three classes:
- every reader of the table: `git grep -n "NODE_LAYOUTS" -- promptpotter tests` (at `fca3f95`: `layout.py`,
  `facade.py`, `l1_wire_schema.py`, `schemas.py:409`, `validators.py:216,220`, `members.py:475`,
  `injections/{registry,catalogues,l1_failures,layer_state}.py`, `tests/rules/test_guard_evidence.py:7,14`): each
  reads the spec off the member class it names in source (`L1Generate.layout` for a `"l1_generate"` literal) or off
  the member its row runs;
- a library literal handed to a row-keyed read: `git grep -nE
  "\.(layout|levers|recombines|recombination_offer|prompt)\(\"" -- promptpotter/application/optimizers/potter`:
  each takes the class or the row `roster_one` gives;
- the two sites that hold neither a context nor a selection, each handed its member by the caller that does, once:
  `l1_wire_schema.py::_lever` gets the row's member off the selection its caller holds (a `PipelineNode` row's
  member, never `node.name` tested against a table); `validators.py::l1_inner_layout_applies(overlay)` gets the INNER
  selection and reads each overlay row's `member(row).layout` (the L4 path: a renamed inner row's layout proposal is
  judged).
- **`behavior_checks.py:41,289`** (`audit.nodes.get("l1_generate")` / `("l2_context")`): answer in one census line
  who writes `RoundAudit.nodes` and by what key. By ROW: those two lines are yours (`roster_one(L1Generate)` /
  `(L2Context)`), nothing else in the file. By member: they stand, and row 1's closing text says so.
**Probes.** `git grep -c "NODE_LAYOUTS" -- promptpotter tests` → 0; `git grep -c 'layout("l1_generate")' --
promptpotter` 2 → 0; `git grep -c "node.name not in NODE_LAYOUTS" -- promptpotter` 1 → 0; `git grep -c
"class LayoutNode" -- promptpotter` 1 → 1. The frozen rule on the frozen leg: `python scripts/gate.py --only
offline-run` then `--only journeys`, `a_renamed_row_runs_its_member` red → green, its `l1_layout` clause included
(that clause stays red under an alias on the table: it is what tells this root from the patch).
**Proof.** `gate.py --against <BASE>`: every existing leg UNMOVED, decisions and requests (shipped rows are their
members' names, so no read changes its answer); r10's script A (its brief § Proof) equal on `rows`, `manifest`,
`prompt_hashes`, `levers`, `schemas`; `tests/rules/test_guard_evidence.py` green on its one re-point.
**Keys:** L none. **B: potter's fingerprint MOVES** (four class bodies and `layout.py`'s module statements change;
a fingerprint hashes every statement outside a function body), and capo-pobb's or any optimizer's whose run imports
the package: name each old → new, commit the regenerated keys. **T: each moved optimizer's `behaviour` and treatment
digest move with it**: its banked L4 outer cells are asked again, paid, inside the day's cap (r10's brief § The keys
T; the operator's standing rule, named for him in the report before the landing). No decision and no request moves.
**Stop-if.** The leg stays red on another line once the layouts are the members' (another row-for-library read):
fix it once where its file is yours, name it; a second, or one in a file not yours, stops the link with the
traceback. A third site holds neither context nor selection: stop, name it; never a module global.

## Link 2: a node's reply schema is its member's; no registry file (r10's link 4)
r10's brief § Link 4 and Decision 5, whole, re-derived at <BASE>: `optimizer_manifest.py::_schemas` and
`_read_schemas` go, `_select` builds each row's entry from its member's `response_model` (the entry exactly what
`scripts/build_optimizer_schemas.py::_entry` writes, that function moved here as the one builder), a row binding a
`schema_family` its member declares no model for is refused in `pipeline_parsing.py::_registered`'s words, the four
`resolved_schemas.json` go, `build_release.py`'s row goes. **`scripts/build_optimizer_schemas.py` survives**,
writing the check-in's file alone: the gate's `optimizer-schemas` check holds it by path
(`scripts/gatehouse/regenerators.py`, `graph.py`), and gatehouse is not yours.
**Probes.** `git grep -c "resolved_schemas.json" -- promptpotter/application/optimizer_manifest.py` 2 → 0;
`git ls-files "promptpotter/assets/optimizers/*/resolved_schemas.json" | wc -l` 4 → 0.
**Proof.** `gate.py --only optimizer-plugin` red → green (the frozen example's own model selects and its run is
judged); script A's `schemas` and `prompt_hashes` lines equal; `gate.py --only optimizer-schemas` green;
`scripts/smoke_wheel.py`'s `potter.resolved_schemas` non-empty.
**Keys:** L none (`landing_key.json` byte-equal). **B and T, likely moves, named:** this link rewrites
`optimizer_manifest.py::_select`, which every optimizer's run reaches, and r10's links 1 and 2 moved all five
fingerprints by edits in that module (its report § Keys at the tip). Run `gate.py --only offline-run` and report
each shipped optimizer's fingerprint and treatment digest old → new or "unmoved" (capo, capo-pobb, gepa, levi,
potter); each moved one brings the same paid re-ask of its banked L4 outer cells as link 1's. Decisions and requests
UNMOVED on every leg.
**Stop-if.** A `schemas` or `prompt_hashes` line differs: name the key and path, stop (it re-keys potter's resume
stamps). `pyproject.toml`'s package-data names the glob: say so in the report; that file is not yours.

## Link 3: a manifest row that names its member states no `type` (r10's link 3; its draft is `462ccb4`)
r10's brief § Link 3 and Decision 4, whole. **Start from the draft:** `git diff fca3f95 462ccb4 -- promptpotter
examples scripts docs ':!promptpotter/infrastructure/landing_key.json' ':!docs/specs' | git apply -3`, then
re-derive each hunk against <BASE> (link 2 has since moved `optimizer_manifest.py` and
`build_optimizer_schemas.py`; the example's manifest holds h10b's rows, so its `type:` lines are counted anew), run
`python scripts/build_specs.py`, and set the step's `enters` to the key it prints. The planner applied the draft to
`fdecd1c57` with r10 links 1 and 2: it applied clean (`scripts/complexity_ledger.py` apart, regenerated) and printed
`key` `88d7a519e9b05eae` → `f80e8e84fca3f9e9`, `optimizer manifest` `948dfc5a030f1c90` → `102d3e8e12f47fb7`,
`check-in manifest` unmoved; yours may differ after link 2: name it.
**The step:** `Step(<STEPS' last enters at <BASE>>, <the printed key>, "r10 link 3: a manifest row that names its
member states no type", _kind_stated_once)`, last in `STEPS`, with its three tallies (agreed; contradicted, named;
kind unread: no shipped member).
**Probes.** `git grep -c "entry.kind is not row.type" -- promptpotter/application/optimizer_manifest.py` 1 → 0;
`git grep -cE "^    type: (llm|sampler|eliminator|selector|algorithm|controller)$" -- promptpotter/assets/optimizers
examples/optimizer-plugin` 36 at `fca3f95` (capo 12, gepa 4, levi 5, potter 12, example 3; recount at <BASE>, where
h10b link 6 added a row) → 0; `data_root`'s door probe as r10's brief states it.
**Folded here (r10's lander check 2 found it): the landing has two doors and only one checks the treatments.**
`landing.py::check_every_treatment` (every optimizer the root installs selects, and the check-in) is called by
`land_at_entry` alone, under `every_treatment=True`, which `main.py` alone passes: `land()` never calls it, so
`python -m promptpotter land-data` and its `--dry-run` (`presentation/cli/commands/writes.py`) walk a root whose
install optimizer no longer selects and say nothing; it is found when the server starts. Your step is the first
that can make an install manifest stop selecting (a contradicted `type`), so the door that proves a landing must
say it. **Decision:** `land()` is the one landing and it checks every treatment on the tree it has walked (the
clone under a dry run and before any write; a refusal there leaves the root unwritten, as a step's does), each
refusal carried in the `Landing` by the optimizer's name and said by every door through the one tally the doors
already print; `land_at_entry` reaches the check through `land`. Your census names what `every_treatment=False`'s
callers (`worker.py`, `admin_bot.py`, `cli/main.py`) hold then: where the flag has no reader left it goes, in this
commit; where a landed root must still be checked at a server's start (an install manifest edited after the
landing), the entry calls the same def and the commit body says why both stand. No second check def, no CLI-only
branch. `presentation/cli/commands/writes.py` joins the FILE SET for the print alone, if the tally does not carry
it. **Probe:** `git grep -c "check_every_treatment(" -- promptpotter` before → after, with each caller named;
throwaway proof: a scratch home with one install manifest whose row's `type` contradicts its member, `land-data
--dry-run` prints the refusal naming that optimizer, exit non-zero, root byte-equal (print it; no committed fact:
the refusal is visible).
**Proof.** `pytest tests/edges/test_step_homes.py tests/edges/test_landing_steps.py` green UNEDITED: h10b's home
(`step_homes/88d7a519e9b05eae/optimizers/gepa/pipeline.yaml`) is what your step bites on (the planner's trial: green
with the draft; without the home, `no home … makes these steps count`), walked twice, the second counting nothing.
Script A's bar (`manifest` and `levers` equal or old → new per optimizer); `gate.py --only optimizer-plugin`.
**Keys:** L one step; `kinds` rows `optimizer manifest`, and `check-in manifest` only if its pinned row schema moved
(name which); T an install optimizer's digest (its file is rewritten); B none expected.
**Stop-if.** As r10's brief § Link 3; and: a fact under `tests/edges/` reads red (h10b made the two old-manifest
facts walk their own step alone, so none should): stop, print it; never edit it.

## Link 4: a connector states its recipe's keys; the parse reads one completed roster (r10's link 5)
r10's brief § Link 5 and Decision 6, whole (its WAITS-ON, r16 landed, holds at <BASE>). `harbor.py`'s line is
`:1458` at `fdecd1c57`: take it as it reads, and touch no def of r16b's there (§ SHARED). Script C is your
throwaway; its printed lines go in the report for the lander to re-run.
**Probes, proof, keys, stop-if:** as r10's brief § Link 5 (`tests/rules/test_dataset_source.py` green unedited: it
parses a `harbor_tasks` source under `tests/conftest.py`'s completed registries).

## The keys (the whole chain)
- **L:** once, link 3. Links 1, 2 and 4 leave `landing_key.json` byte-equal; a move elsewhere stops that link.
- **T:** potter's digest (and any optimizer's importing its package) moves at link 1; any optimizer's whose
  fingerprint link 2 moves; an install optimizer's at link 3 (its manifest directory is hashed). What reads
  `Treatment.digest`, and what a moved one costs, is r10's brief § The keys T, unchanged: banked L4 outer cells of a
  moved optimizer are asked again (paid, the operator's standing rule, inside the day's cap), the first head-to-head
  arm of it counts as replicate 1 again, no banked target cell stops replaying.
- **B:** `gate.py --against <BASE>` reads every existing leg's decisions and requests UNMOVED at every link and at
  the tip, `derived` too. No optimizer's decision rule changes in this chain; the operator is told before any does.
  `potter/renamed-rows` reads moved once, at link 1 (a run stopped at round 1 → a whole run): named, expected.
- **P:** unmoved (`python scripts/build_ts_types.py` leaves `webapp/lib/api/types.generated.ts` byte-equal).

## Lander's checks (on the desk, before landing; never the runner's)
r10's brief § Lander's checks 1 to 4 and 6 (the dry run walked twice with the step's three tallies read by name;
the L4 outer resume read on a copy; the shared-file hunks), **with its check 2 corrected:** at <BASE> the dry run
does NOT run `check_every_treatment` (only the server's start does); after link 3 it does, so check 2 is read off
`python -m promptpotter land-data --dry-run` on the landed tree, and before link 3 off a server start on a copy.
**The desk, measured by the lander at r10:** the desk home holds no `optimizers/` folder (the step rewrites nothing
there, its three tallies read zero), and its four L4 campaigns already refuse `config_drift` on resume at base
(stored `l1_generate` hash, 12-11): no desk campaign is affected by this chain's step or its key moves. And:
5. The holdout diff is empty: `git diff <BASE> arc/r10b -- tests/journeys tests/edges scripts/offline_run.py
   scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py`; the example's diff is the
   `type:` lines and README lines alone; `tests/rules/test_guard_evidence.py`'s is link 1's one re-point.
7. Row 4's script C re-run on the landed tree; its lines beside the row's closing text.
8. `STEPS`: § SHARED's re-chain, for whichever of r10b, r16b (two steps) and r02b lands later; `harbor.py`'s diff is
   the one `panel_recipes=` hunk.
9. **r10 link 2's CHANGELOG line "An optimizer manifest may name its rows freely" is HELD (lead, 12-16)** and is
   filed with this chain's link 1, replacing link 1's line where both would say the same. If link 1 waited (h10c
   not frozen), the line stays held for `r10d`.

## Report (`report.md`, pushed to `out/r10b-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) `a_renamed_row_runs_its_member`
red at base for its one reason, green at link 1 with its `l1_layout` clause, or "link 1 waits on h10c, `r10d`'s";
(2) `optimizer-plugin` red at base for its one reason, green at link 2; (3) script A's diff at every link; (4) the
step homes green unedited, the step's tallies, "built leaving `88d7a519e9b05eae`, entering <key>"; (5) equals-main
per leg at every link and the tip; (6) script C's lines; (7) any stopped link and its green prefix. Then per link
its commit, +added / −deleted under `promptpotter/` and in test code, `test_lines` and `test_facts` before → after,
its probes before → after; the landing key and each moved `kinds` row old → new; **every shipped optimizer's
fingerprint and treatment digest old → new or unmoved, per link, with the paid re-ask each move brings**; a
`BASELINE` raise with its reason; decisions as taken; `audit.nodes`' key and what link 1 did with the two reads.
**Appendices:** "Rows closed" (the four bold titles with their closing text; row 4 "closed on its script, re-run by
the lander"); "Standing under R10" (**A banked L1 variant reaches the browser untyped**, `r10c`'s; R21's row,
`r21b`'s; link 1 where it waited); "CHANGELOG" (below, cut to what landed, the held line with link 1); "Symptoms"
(`file:line`, symptom, suspected root), with this of the planner's for your list: `inner/tasks.py::_lever` dumps a
row under `exclude_unset`, so a field's presence in a yaml is part of an L4 outer's identity (r02b's).

## CHANGELOG (`### Changed`, plain words; the lander files them under `[Unreleased]`)
- **An optimizer manifest may name its rows freely**: a row runs the library member its `member:` names under the
  row's own name, so one manifest can hold two rows of one member, potter's included: potter finds each node's
  prompt layout by the member the row names, where a row named otherwise stopped the run at its first critique.
  (r10 link 2's line, held until this chain's link 1; file it once, here.)
- **An optimizer plugin's node can answer in its own structured reply**: the reply schema is read from the member that
  declares it, and the `resolved_schemas.json` files beside the shipped manifests are gone. (Link 2.)
- **A manifest row that names a member no longer states a `type`**; manifests you keep in your install are rewritten
  by the update. (Link 3.)
- **`land-data` and its `--dry-run` now name an installed optimizer that no longer loads**, where only a server
  start said so. (Link 3.)
- **A connector plugin declares its own `source:` recipe**: its keys are checked from the connector's declaration,
  where a recipe the core did not list was refused. (Link 4.)
- **Self-optimization runs ask potter's cells again after this update** (and any other optimizer's the report names
  as moved): its identity moves with the change, so a cell banked before it is not reused under its old key.
  (Links 1, 2; cut to the optimizers that moved.)

## Symptoms demand
A smell in a file the link owns is fixed there and named in that link's commit body; one that does not fit, and
every smell in a file you do not own, is one line of the report's "Symptoms" appendix, never a ledger row.
