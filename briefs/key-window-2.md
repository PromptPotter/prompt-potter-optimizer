# key-window-2: kind-row, accept-knobs, fork-ask and node-document land as ONE commit; potter's key moves once

**BASE:** `origin/release/next` = `aea1aa00c` (`8a8925e17` + four landed chains, one commit each: gate-reads,
definitions-open, opening-exit, replayed-cell). It must hold the opening-exit and replayed-cell commits
(`git log --oneline 8a8925e17..origin/release/next` shows four); if it does not, stop and report.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** a reshape ships a step
(`application/maintenance/steps.py::STEPS`), a pure translator, never a wipe (operator, 12-04).
**This is a merge chain, not a build.** Four finished arcs, each green on its own tip off `8a8925e17`, become one
tree on BASE. You write no new mechanism; you resolve where the arcs and BASE meet, to the END shape each arc
states. Their reports are your spec: `git show origin/out/<id>-report:report.md` and each arc's commit bodies
(`git log 8a8925e17..origin/arc/<id>`). `gate.py --against` takes a revision.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## The inputs (all off `8a8925e17`)
- `origin/arc/kind-row` (two commits): the selection owns node → member; a manifest row names its member
  (`ManifestNode.member`, `member_data`), capo's two rewrites are rows. Landing key `973c27ee` → `4687d2ed` by the
  step `_rows_name_their_member`. Fingerprints capo, capo-pobb, gepa, levi move; potter's does not; all five
  `treatment:` digests move.
- `origin/arc/accept-knobs` (one commit): the acceptance gate declares `bar` and `thresholds` on `BeatsBarKnobs`
  (`race.py`), a `threshold_gate` record, two couplings. potter, capo, capo-pobb, gepa move by `race.py`'s unrun AST.
  **Its landing key did not move, yet a BASE gepa shadow (`config: {}`) refuses at its tip.** It owes the merge the
  translator `_gates_declare_their_bar`, written and proven in its report's appendix.
- `origin/arc/fork-ask` (two commits): a fork's edge (`from_candidate`) is its mint's own field; a cut takes one
  `ForkSpec`. Landing key `973c27ee` → `0513bc0a` by one step (a fork line without the field refuses, named).
  Potter moves by `escalation.py`'s AST.
- `origin/arc/node-document` (two commits): a node's keys are one derived table (`NodeParam` / `param_row`);
  potter's offer is read once (`ParamOffer` / `param_offers`). Potter moves by unrun AST; no landing key, no step.

## Links (ONE commit at the end; wip pushes to `wip/key-window-2` as you go)
### 1. The four arcs on BASE, in this order
`git diff 8a8925e17 origin/arc/<id> | git apply --3way --index` for kind-row, accept-knobs, fork-ask,
node-document. Known meeting points, each resolved to BOTH sides' end shape, never by dropping one:
- `assets/optimizers/gepa/pipeline.yaml`: kind-row adds a `member:` line to every row; accept-knobs adds `bar` and
  `thresholds` under `minibatch_gate.config`. Both stand. Any other manifest both touch, the same.
- `optimizers/race.py`: accept-knobs owns `BeatsBarKnobs`, `bar_test`, the `Replayed` kind; kind-row's member table
  reads (`NODE_MEMBERS`) are its own. Kind-row's Next pass "a race is an instance by name" is NOT built here.
- `optimizer_manifest.py`, `optimizer_contract.py`, `config_map.py`: kind-row's `row_members` / member data and
  accept-knobs' knob walk and couplings.
- `domain/pipeline_schema.py`: node-document's `param_row`; any kind-row or accept-knobs read of a node's config.
- `runner/entry.py`, `bench/fork.py`, `cycle_state.py`, `inner/spawn.py`: fork-ask's `ForkSpec` against BASE's
  opening-exit (`_start` / `run_job`, the exit by job id) and replayed-cell (`_ran_where`, `BOUGHT_ANSWERS`).
- `potter/escalation.py`, `potter/dispatch/*`, `potter/layer_state.py`: fork-ask's `RebaseRequest.ask` and
  node-document's `param_offers`.
- `inner/spawn.py::inner_campaign_id` (kind-row) against replayed-cell's `_ran_where`; `bench/node_context.py` and
  `tests/edges/test_node_context.py`: replayed-cell's `BenchTarget.transcript` against kind-row's rule fact and any
  node-document bench read.
- **The `definitions-open` check and `Resolution.refuse_unrunnable` are new in BASE and no arc has run them.**
  Kind-row rewrites every shipped manifest: `gate.py --only definitions-open` is the first place a missed row
  shows. Run it right after link 1.
- `tests/edges/test_landing_steps.py`, `docs/specs/code-debt-cleanup.md`, `scripts/complexity_ledger.py`, every
  generated file.
### 2. One step, keys regenerated once
- The intermediate landing keys `4687d2ed` and `0513bc0a` never reached a disk. `STEPS` gains ONE
  `Step(973c27ee2973b68d → <the tip's key>)` composing, in this order: kind-row's `_rows_name_their_member`,
  accept-knobs' `_gates_declare_their_bar`, fork-ask's translator. Each keeps its own def, its own fact in
  `test_landing_steps.py`, and its own counted line in the step's printed summary. Kind-row's and fork-ask's
  translators are taken as their arcs wrote them; if the three are not a plain sequence, stop and say why.
- **`_gates_declare_their_bar` exists only as text in accept-knobs' report appendix, and that text is wrong for
  this tree: it `yaml.safe_load`s and re-dumps the file, which drops the operator's comments and line endings.**
  The one piece you write: re-cut it as line inserts in kind-row's manner (the shipped `bar: parent` and
  `thresholds: []` under the `minibatch_gate` row's `config`, an inline `config: {}` opened into a block, every
  other byte kept, a file it cannot prove refused by name), with its fact. It has no key move of its own, so it
  rides inside the composed step; it is never a separate `Step`.
- The order matters on a gepa shadow: after the step, its `minibatch_gate` row holds `member:` AND `bar` /
  `thresholds`, comments and line endings kept (kind-row's step inserts lines, never re-emits). Prove it on one file
  holding both needs.
- If the merged tree's derived landing key equals `973c27ee2973b68d` it would be a defect (kind-row and fork-ask
  both move it); say what you see.
- Regenerate ONCE, from a green build: `behaviour_keys.json`, `estimator_corpus.json`, `landing_key.json`,
  `data-root.generated.json`, `types.generated.ts`, `openapi.generated.json`, `served-values.generated.ts`, every
  `resolved_schemas.json`.
- The surface ledger: each raised row re-measured on the merged tree with `scripts/complexity_ledger.py`, one
  ceiling per row, the merged tree's, its reason in the commit body (BASE's `package_lines` ceiling is 103246;
  kind-row, accept-knobs and node-document each raised it from 103179; accept-knobs raised `config_leaf_fields`;
  kind-row raised `ladder_edges` and a piece-edge row).

## Rows (in `docs/specs/code-debt-cleanup.md`, same commit)
- Keep every row an arc closed, cut or filed. File every row each report lists under "Rows to file" (kind-row's
  in § 09, except "`member_data` is filed as a bare `dict`", which is one root with the § 02 row below and is
  folded into it; node-document's "Potter's failure panel lists keys the wire withholds"; fork-ask's "A fork naming no
  walked candidate drops its null clear"), by title, with its re-test.
- File this one in § 02, from accept-knobs' report: **The landing key does not hash a member's knob model**
  (accept-knobs, 12-11): `scripts/build_specs.py::derived_landing_key` hashes each `KINDS` row, and
  `OPTIMIZER_SHADOW`'s shape holds a node's `config` (and now `member_data`) as an open dict, so a knob added to a
  shipped member strands an install's manifest shadow with no key move. Root: the landing key reads each member's
  knob and data model. **Re-test:** adding a required knob to a shipped member moves the landing key.

## Never touch
Anything no arc touched, except to resolve a named meeting point. No new knob, default or mechanism: shipped
defaults stay (`bar: parent`, no threshold; `paired_election.crown` `paired_point`; `pool_parent` `false`;
`pobb.stops_on` `p_best`). `ForkStart` stays (its fold into `CycleStart` waits on the operator). `maintenance/
steps.py`: only the one step above.

## Proof
- The full gate green at the tip.
- `gate.py --against <BASE>`: name every key and digest old → new with its cause. Expected to MOVE: potter, capo,
  capo-pobb, gepa, levi, all five `treatment:` digests. Expected UNMOVED: `WORLD`, the estimator,
  `estimator_corpus.json`, **and every leg's requests and decisions** (each arc proved this alone; the merge adds
  none). A moved request or decision is a merge defect: find it, do not accept it.
- `land-data --dry-run` on a copied BASE home holding a gepa shadow with `config: {}`, a capo shadow, an own folder
  of capo's rows and a fork's `cycle_minted` line: walks `973c27ee2973b68d` → the tip's key in one step and refuses
  nothing; and on one holding a fork line with no `from_candidate`: refuses, naming the file.
- kind-row's rule fact (a folder of rows alone is an optimizer, its two rewrites under their own names) and
  accept-knobs' rule facts per knob pass at the tip.

**Push:** `arc/key-window-2`, ONE commit on BASE, subject naming what ships (a manifest row names its member; the
acceptance gate declares its bar; a fork's edge is its mint's field; a node's keys are one table), body under ~1000
characters: what each arc ships, every key old → new, the one step, ledger raises with reasons.
**Report** (`out/key-window-2-report`, ≤400 words): each meeting point and how it was resolved; keys and digests
old → new; the step and its dry-run lines; gate; anything you could not resolve to every side's end shape.
