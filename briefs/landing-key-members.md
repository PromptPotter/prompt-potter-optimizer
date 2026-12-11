# landing-key-members: the landing key reads each shipped member's knob model, and a row-built member's data model

**BASE:** `32ca67513` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** `common.md` says any data may be
wiped. It may NOT (operator, 12-04): a landing-key move ships ONE step in
`application/maintenance/steps.py::STEPS`; a file it cannot translate refuses the landing, named; never a wipe.
`gate.py --against` takes a revision.
**Keys:** landing `302cc7149db54116` MOVES in link 1 (the key's own input grows; no file on disk reshapes, so the
step has a title and no translator, as `steps.py:1557` "landing: the key hashes schemas without their words").
**Potter `e843554d9d68b483` UNMOVED, with every leg's requests and decisions:** a paid re-seat runs at it; a moved
potter key is a bug, never a regeneration. Link 1 edits no file a behaviour key reads: capo `b28bfb4ad5688889`,
capo-pobb `e1cd3ed1d93ef0a7`, gepa `4dd4920690d2fdbd`, levi `39d9729c161ad457`, estimator `3f9308d1ccaa0e83`,
`WORLD` `5` all UNMOVED there. Link 2 edits `optimizers/rewrite.py`, a toolkit file (`offline_run.py::_toolkit`
:2131) keyed by AST for each optimizer whose members import it: potter's do not (its one toolkit import is
`race.py`, `potter/members.py:106`); a peer's key may move there by AST alone, named old → new with its cause.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `code-debt-cleanup.md:179–184` (**The landing key does not hash a member's knob model**):
  `scripts/build_specs.py::derived_landing_key` (:85–88) hashes each `data_root.py::KINDS` row, and
  `OPTIMIZER_SHADOW`'s shape (`data_root.py:152`, `AUTHORED_MANIFEST`) holds a node's `config` and its
  `member_data` (`pipeline_manifest.py:51`, `dict[str, Any] | None`) as open dicts.
- It already cost a landing: accept-knobs added `bar` / `thresholds` to a shipped member, its key did not move,
  and a BASE gepa shadow (`config: {}`) refused at its tip (`key-window-2.md:19–22`). The reader that names such
  a shadow exists (`landing.py::_shadow_why` :472–484, `check_treatment`); it runs only when a landing does, and
  a landing runs only when the key moves (`landing.py:619`, `steps_from(landed.key, landing_key(), STEPS)`).

## Where the plan is wrong
- **The row's root names two models; only one is declared.** A member's knob model is a class fact
  (`optimizer_contract.py::NodeMember.knobs` :473, a `ClassVar`; 26 declarations in 10 files under
  `optimizers/`). A row-built member's data model is not: `RowBuilt` (:506–511) declares `built` alone, and
  `RewriteData` (`rewrite.py:78`) is named only inside `DataRewrite.built` (:212–213). So the data half is a
  second link, and it is the one that touches a keyed file.
- **Hash the shipped members, never the registry.** `NODE_MEMBERS.table` (`optimizer_contract.py:1084`) holds
  every entry-point plugin on the machine that builds: a build box with one installed would ship another key.
  The shipped set is `optimizers/__init__.py::builtin_members` (:15) plus the application's own built-ins that
  `landing.py::complete_registries` (:124) registers: today one literal at :135,
  `NODE_MEMBERS.complete(*builtin_members(), (rewrite.__name__, rewrite.REWRITE))`. Name that set once, in
  `landing.py` beside that line, and let both the registration and the key read it. **Not in
  `optimizers/__init__.py`:** any file whose parent is `optimizers/` is toolkit (`offline_run.py::_toolkit`
  :2131), keyed by AST for every optimizer whose members import it, and whether potter's do was not read.
- **`data_root.py` cannot hold it.** `infrastructure/` imports no `application/` (the layering check); the
  members live in `application/`. The key's reader is `scripts/build_specs.py`, which may import both.
- **Every knob edit now moves the landing key.** That is the row's intent, and its cost is a landing per knob
  chain (the desk's dry run walks about 10,800 files). An added knob WITH a default strands no shadow and still
  moves the key: accept that (a schema is hashed whole, as every other row's) and say so in the step's title
  line; do not build a "can strand" classifier.

## Links (one commit each)
**Doors:** none. No entry point, route or served shape moves; `openapi`, `asyncapi` and `types.generated.ts`
regenerate with no diff. Expected diffs: `landing_key.json`, and `docs/specs/data-root.generated.json` only if
you pin the member models there (decide: `data_root()` :69–72 is "the shapes a release must keep loading", and a
shadow's knobs are such a shape, so pinning them is consistent; one sentence in the report either way).

### 1. The key hashes each shipped member's knob model [landing key; a step with no translator]
- **Wrong:** `derived_landing_key` (:85–88) reads `KINDS` alone.
- **The decision:** beside the rows, the key hashes `{member name: wordless knob schema}` over the shipped set,
  through `_wordless` (:75–82) as every row is. One def answers the shipped members' models; the key and (if you
  pin them) `data_root()` both read it.
- **The step:** `Step("302cc7149db54116", <regenerated>, "landing: the key hashes each shipped member's knobs;
  no file's shape")`, no def. Nothing is translated and nothing can be refused by it; the landing that walks it
  runs the shadow proof, which is the point.
- **Holders:** `scripts/build_specs.py:55–88, :128–137`; `optimizers/__init__.py:15–19` (read, never edited);
  `landing.py:113–135`; `steps.py::STEPS`; `landing_key.json`;
  `tests/edges/test_rewind.py:12` (it imports `row_schema` from `build_specs`: the pattern for your fact).
- **Probe:** the row's re-test as a rule fact: a shipped member's knob model given one more required field
  derives another key, and a reworded field description derives the same one. `land-data --dry-run` on a copied
  BASE home holding a shadow that lacks a required knob: the step walks, and the proof refuses, naming
  `optimizers/<name>/pipeline.yaml` (build that shadow by deleting a knob line from a copy of a shipped
  manifest; a shadow of today's shape must pass).

### 2. A row-built member declares its data model [landing key again inside this chain: ONE step still]
- **Wrong:** `RowBuilt` hides the model `built` validates by, so nothing outside the member can read what a
  `member_data` holds; `ManifestNode.member_data`'s comment says "typed by that member" and no reader can ask.
- **The decision:** `RowBuilt` declares its data model as `NodeMember` declares `knobs`; `DataRewrite.built`
  validates by the declared one (`OperatorInputError.validating`, its `under` path unchanged, so every refusal
  byte stands); link 1's def reads it beside the knobs. Your step's `enters` key is the tip's: one step for
  both links.
- **First, read (else cut the link and say so):** for each of the five optimizers, whether `rewrite.py` is in
  `unrun`'s file set (`offline_run.py:2143–2151`: the roster's `member_files`, then each toolkit file they
  import). **If potter's set holds it, link 2 is cut, whole.** For each peer whose set holds it, the key moves
  by one class-body statement: say which, old → new, and that its requests and decisions are equal.
- **Holders:** `optimizer_contract.py:506–511`; `optimizers/rewrite.py:78, :207–213`; `landing.py:135`;
  `optimizer_manifest.py:187–205` (reads `built`; no edit expected); `pipeline_manifest.py:50–51` (the comment).
- **Probe:** `git grep -c "RewriteData" -- promptpotter/application/optimizers/rewrite.py` 5 → the class, its
  one declaration on `DataRewrite` and its uses in `Rewrite`; a rule fact: `RewriteData` given one more required
  field derives another landing key.

## Owns
`scripts/build_specs.py::{derived_landing_key, data_root, row_schema}`; the shipped-set def; `RowBuilt`;
`DataRewrite`. **Shared files** (edit only your defs):
- `optimizer_contract.py`: yours `RowBuilt` alone. `NodeMember`, `NODE_MEMBERS`, the registry: read.
- `optimizers/rewrite.py`: yours `DataRewrite` and one declaration. `Rewrite`, `RewriteData`'s fields and every
  template: no edit (capo's two rewrites are rows of it; a moved field moves their requests).
- `maintenance/landing.py`: the shipped-set def and `complete_registries`' one line (:135) reading it. Its
  `_proof` (:732–753) is `box-lines`'.
- `steps.py::STEPS`, `landing_key.json`, `data-root.generated.json`, `scripts/complexity_ledger.py`: every
  chain's; append your own step and regenerate for your own proof; the merge chain (`key-window-3`) re-does them
  once. Your step composes with `box-lines`' as words in the merged step's title.
**Never touch:** every other file under `application/optimizers/**` (potter's above all, and
`optimizers/__init__.py`);
`infrastructure/data_root.py`, `domain/records/box.py`, `infrastructure/holders.py`, `outbound.py`,
`jobs/registry.py`, `maintenance/reset.py` (`box-lines`); `runner/entry.py`, `jobs/launcher/opening.py`
(`start-in-the-run`); `store/io.py`, `store/read_model.py` (`checkpoint-frames-bounded`, in flight);
`domain/pipeline_manifest.py`'s models (a typed `member_data` there is the next pass); every shipped
`pipeline.yaml`; every earlier step's def; any `pytestmark` line (`tests-ask-what-they-read`).

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, none raised without its reason.
- **At the tip:** the full gate, then `gate.py --against 32ca67513`: **potter UNMOVED; every leg's requests and
  decisions UNMOVED;** estimator and `WORLD` unmoved; each peer key either unmoved or moved by `rewrite.py`'s AST
  alone, named. Print all six values.
- **The step:** `land-data --dry-run` on a copied BASE home: one step walks `302cc7149db54116` → your key,
  refuses nothing on today's shadows; the stranded-shadow case above refuses, the file named.
- **Docs, same commit:** `code-debt-cleanup.md:179–184` closed; `domain/kinds.py:38–39`'s docstring and
  `landing.py:113`'s comment if what the key reads is restated there. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `views/render/maintenance.py:50` prints a refusal without its path (row :57): check your dry-run output names
  the shadow.
- `ManifestNode.member_data` and `config` are open dicts on the filed model; the schema the key now hashes sits
  beside the row, not in it.
- `steps.py::_declaring_the_bar` and `::_naming_members` each walk a manifest's rows (row :61): yours adds none.
- A plugin member's knobs are in no key: an install with a plugin and a shadow of it is unproven by any landing.

## Next pass (by def)
1. **`OPTIMIZER_SHADOW`'s shape types a row by its member** (`pipeline_manifest.py::ManifestNode`): `config` and
   `member_data` validated at the row, so the `KINDS` row's own schema carries what this chain hashes beside it.
   Needs `domain/` to read member models it cannot import: a design chain.
2. **A plugin's shadow** is proven at boot or at a landing: decide which, with the row filed above.

**Push:** `arc/landing-key-members`. **Report** (`out/landing-key-members-report`, ≤400 words): links
+added/−deleted; the shipped set and its count; probes before → after; the step and its dry-run lines; the
landing key old → new per link; all six behaviour values and `WORLD` with each cause; whether link 2 was built
or cut, and why; gate and `--against`; Rows; Symptoms.
