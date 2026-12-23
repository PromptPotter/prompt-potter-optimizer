# r19d: an optimizer's behaviour key reads what its un-run code means, never how it is spelled

**ROOT:** R19, "An identity names what was measured or decided, never bytes, mtimes, a control or a monitor", and
its row "**An un-run statement keys the spelling of a name it imports or uses**"
(`scripts/offline_run.py::_unvouched`, `_bound`): a rename re-keys an optimizer whose decisions did not move. The
trigger was eva. It renamed `MATCHERS` to `FUNCTIONS` in one import line of
`optimizers/potter/dispatch/injections/catalogues.py`, and every decision and request stayed the same. Potter's key
still moved from `85f23d7994912851` to `876ac2af373c5a80`. The banked ran-lines show `catalogues.py:52`, the line
that reads the name, **ran**. The move came from the module-level import alone, through `_bound`'s set of bound
names.

r19d is the last link before the evaluator root's freeze (F; `briefs/evaluator-root-plan.md` § 4, D14). After F the
fingerprint is frozen and L4 may start. What r19d buys is that, after the freeze, a rename no longer voids L4's
cells. Its landing re-keys every built-in once.

**FILE SET** (every file this chain edits; § File set names each def and holder):
- `scripts/offline_run.py`:
  - `unrun`, `_unvouched` and `draws_material`, rewritten;
  - `_bound`, deleted;
  - `behaviour_keys`: what `cut_from_keys` reads, and its docstring;
  - the new defs D8 names, beside `unrun`.
- `tests/rules/test_offline_run.py`: delete the import fact (`:21-28`) and `_unvouched` from the import and the
  module docstring. The `{}` literals in `:18-19` take the new empty shape only if `draws_material`'s parameter type
  changes.
- `docs/architecture.md` §0.5, the bullet "An optimizer's behaviour key" (`:227-230`): the rule, worded in § Keys.
- `docs/developer/offline-run.md:97`: the fingerprint's parenthetical.
- `docs/developer/refactor-arcs.md:19-21`: the clause "a refactor moves no behaviour key".
- `promptpotter/application/optimizer_contract.py:678-679`: the `fingerprints` comment, comment text only.
- `promptpotter/application/optimizer_manifest.py::behaviour_key`: its docstring's first sentence
  (`:1137-1139`), docstring text only. The plugin sentence after it stands (§ Symptoms 1).
- `promptpotter/application/optimizers/potter/CLAUDE.md:43`: the sentence on what re-keys potter.
- Generated, by its script: `promptpotter/assets/behaviour_keys.json` (the offline run). Also
  `scripts/complexity_ledger.py::BASELINE`, if raised.

**ROWS IT DISSOLVES:** R19's r19d row (the one quoted above), filed with the root's ledger section. R19's only other
row is B1's export fold. **If R19 holds no other row at your base, R19 closes;** the table row is the lander's. If the
r19d row is not at your base, the report carries its closing text instead. The roadmap's § The order line (`:117`)
is restated, not dissolved. It is a lander file and rides the report. **This chain files no row.**

## House rules
**Model: Opus.** One link: the key's source half reads meaning, and every built-in is re-keyed once.

**BASE: `<BASE>`** = `origin/release/next` at claim, **containing E2 and C2** (§ WAITS-ON). Record its sha after a
fresh fetch and use it everywhere.

Every `file:line` and count below was read at `b3c08fa44`, after evd landed. Between that tree and yours, B1, B2,
C1, C2, E1 and E2 land. They edit potter's and the peers' member files and `scripts/offline_run.py`'s leg rows.
So **cite defs, and recount every line, count, seed and key at your base**. A number below is evidence for the
design, never a target.

`briefs/common.md` binds you. Where this brief differs, this brief wins. **It differs:**
1. **No new test function.** `tests/CLAUDE.md` § When a test exists: a moved key is loud (the gate is red until the
   file is committed), and the silent direction, a behaviour change that moves no key, is held by the legs' traces
   and by D1's soundness. The proof is the probes, the printed throwaway (§ The link; never committed),
   `gate.py --changed`, and at the tip `--against <BASE>` and `--digests`.
   - **One fact goes:** `tests/rules/test_offline_run.py:21-28` pins the rule this chain replaces ("a member's
     import keys the names it binds"). `tests/CLAUDE.md`: "A change that replaces a mechanism deletes the facts that
     pinned it, in the same commit."
   - The function's first half (`draws_material`, `straight_draws`) stays.
2. **No designed red at base.** Every check is green at `<BASE>`; any red at base stops you, named. At the tip the
   gate's `offline-run` check is red until the regenerated `behaviour_keys.json` is committed. Commit it in the same
   commit, as the offline run wrote it, never by hand.
3. **This chain is the holdout lane's own entry, last before F** (plan § 5, "The holdout lane").
   - It edits `scripts/offline_run.py`, at the defs § File set names and nowhere else.
   - It changes no scenario: no `Leg` row, knob, leg kind, `LEG_OUTPUTS`, `tests/journeys/`, `served_leg.py`,
     `offline_world.py`, `leg_store.py`, `gatehouse/` or `gate.py`.
   - It changes no package code. Its three package hunks are a comment, a docstring and a `CLAUDE.md` line. So the
     judge it edits meets no code it wrote (`tests/CLAUDE.md` § The holdout), and the lander's
     `git diff --stat <BASE> arc/r19d -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py`
     shows only your named defs.
4. **You edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` (`:116-118`) and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim.
5. **Entry-point parity:** all five entry points read the key through one def,
   `optimizer_manifest.py::behaviour_key`, off the generated file. This chain changes how the file is generated
   and nothing that reads it. No adapter takes a hunk.
6. The co-author line names the model you run as.
7. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree and no `/tmp/hb` run.
8. **No paid call. The source half is static:** the key reads the source text and never imports or runs package
   code to compute it. The trace half (`BehaviourTrace`, ran-lines) is untouched.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):

| Check | Prints at `b3c08fa44` |
|---|---|
| `git grep -c "def _bound(" origin/release/next -- scripts/offline_run.py` | 1 |
| `git grep -c "by the set of names they" origin/release/next -- docs/architecture.md` | 1 |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/r19d <BASE>`. If `origin/wip/r19d` exists, continue from it: read
  `git log` and `git show` on it first.
- ENV as `common.md`. Push only `wip/r19d`, `arc/r19d` and `out/r19d-report`.
- Commit as soon as your first edit compiles. Push `wip/r19d` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**The link ends** with:
- its probes read;
- the throwaway printed;
- `python scripts/gate.py --changed` green;
- one commit whose body names `r19d` and each hunk in `scripts/offline_run.py` by def;
- `git push origin HEAD:refs/heads/wip/r19d`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `b3c08fa44` |
|---|---|---|---|
| E2 landed: the crown and the ruler read named parts (P-readers 0) | `git grep -cE "cell_objectives\|class (BeatsBarTest\|PairedTTest)\|ROW_GRADES\[\|graded_response\|CapoObjective\|minibatch_improves\|clears_threshold\|class CrowningBar\|BENCH_COLUMNS\|DisplayMetric\|scoreboard_rank_key" <BASE> -- 'promptpotter/**/*.py'` | nothing | 108 / 28 files |
| E1 landed (E2's own wait): no declarer elects on a fixed column | `git grep -cE "DisplayMetric\|elects_on: ClassVar" <BASE> -- 'promptpotter/**/*.py'` | nothing | 40 / 16 files |
| **C2 landed: the check-in proposes the evaluator. PLACEHOLDER: the lead writes the exact def C2 adds at dispatch, from C2's brief** | `git grep -c "evaluator\." <BASE> -- promptpotter/application/datasets/origin_readiness.py` (C2 gives `CHECKLIST_FIELDS` proposable `evaluator.<name>` fields) | ≥ 1, as the lead words it | nothing |
| the import rule stands | `git grep -c "_bound(" <BASE> -- scripts/offline_run.py` | 2 (the def and its one call) | 2 |
| the source half's walk stands | `git grep -c "def _unvouched(nodes: list\[Any\], ran: set\[int\], path: str, \*, inside: bool) -> list\[str\]:" <BASE> -- scripts/offline_run.py` | 1 | 1 |
| `unrun` keys by path | `git grep -c "def unrun(name: str, home: Path) -> dict\[str, list\[str\]\]:" <BASE> -- scripts/offline_run.py` | 1 | 1 |
| one material, one fixpoint check | `git grep -cE "def (draws_material\|cut_from_keys\|_toolkit)\(" <BASE> -- scripts/offline_run.py` | 3 | 3 |
| ran-lines by PEP 669 | `git grep -c "sys.monitoring" <BASE> -- scripts/offline_run.py` | 1 | 1 |
| the key file's shape | `git grep -c "fingerprints: dict\[str, str\]" <BASE> -- promptpotter/application/optimizer_contract.py` | 1 | 1 |
| `unrun` has one caller | `git grep -n "unrun(" <BASE> -- scripts tests` | the def and `behaviour_keys`' call | `:3529`, `:3568` |

- **BASE green:** `python scripts/gate.py --only offline-run`.
- **Print, never assume, the keys you leave:**
  - `promptpotter/assets/behaviour_keys.json` whole. At `b3c08fa44`: world `5`; capo `c45967e4f77ae838`,
    capo-pobb `d726f796374ad18a`, gepa `4a9163cd68fbc188`, levi `cd71fc889e8461b7`, potter `876ac2af373c5a80`;
    estimator `5d6ef83953f2391a`. B1, B2, C1, E1 and E2 each move some of these, so yours differ.
  - `python scripts/offline_run.py --digests`.
- **Where the landed tree contradicts a decision below, stop the link on the green prefix and name the def and the
  contradiction; never redesign it.**

**RUNS BESIDE: nothing in the holdout lane.** r19d is that lane's last entry before F (plan § 5).
- **r22g's validation-gate leg and r24g's keyword hunks** land before r19d or wait until after L4's first pilots
  (plan D28). If either has an unlanded hunk in `scripts/offline_run.py` at claim (an `arc/` or `wip/` branch the
  lead names), stop and ask the lead. Never merge it.
- **F waits on you.** F's stop-if "a key's inputs name anything but closure ids" reads your material.
  - D1 keys no name of the package's own: locals, fence and engine bindings, and module objects become ids or
    values.
  - What stays spelled, and why, is D3. F's brief states those names as admitted, or F stops on them. Say so in
    your report.
- Any chain touching a member or toolkit file after you moves P or B again. That move is the behaviour key working,
  not a conflict.

## What this lane decides (final)
- **D1. An un-run statement is keyed by what it reads, never by a spelling.** The pieces are the same as today: every
  module-level statement, each def's decorators and defaults, and each statement inside a def whose line span
  never ran. Each piece is written in one normal form:
  - **a local** by its position in its scope: parameters first, then each name the body binds, in source order of
    first binding, less `global`/`nonlocal` names. A lambda and a comprehension are scopes of their own; a PEP 695
    type parameter is placed in its own scope.
  - **a binding whose value is a literal** (one target, `ast.literal_eval` holds) by that value, wherever it is
    defined.
  - **a fence binding** by its closure id. A fence binding is a top-level binding of a member's or the toolkit's
    file, the set `unrun` walks. Its closure id is the hash of its whole definition in this same normal form, each
    read inside replaced by that read's own token.
    - A strongly connected component of fence bindings is hashed whole. Each member's form has its in-component
      reads as one constant; the component id is the hash of its members' sorted forms; a member's id is the hash
      of [component id, its own form]. So no id depends on the order the walk met them.
  - **an engine binding** (any other package module's) by its edge id: the hash of its own definition in this
    normal form, every package read inside it left as one blank hole.
  - **a package module read as an object** by its closure id (fence) or edge id (engine) over its statements.
  - **a builtin** by its name; **a third-party binding** by its dotted name (the lock pins what it is).
  - **an import statement** keys nothing. A name is keyed where it is read. **A name a def binds by an import in
    its own body** is keyed by what it imports, never by its place among the locals: swapping
    `from m import n as x` for `from m import o as x` moves the key (seed BI).
  - **an annotation** (a parameter's, a return's, a variable's) is read like any expression. A parameter's is read
    in the enclosing scope, where Python evaluates it.
  - **A name's referent** is resolved off the source. A module binding wins over an import. An import follows its
    alias: a submodule to the module; else the target module's own binding; else, through that module's re-export,
    on (a cycle stops). Relative imports are read from the importer's package; `TYPE_CHECKING` imports count.
- **D2. The engine is read at its edge, never followed.** What holds, exactly:
  - **Read:** an engine definition's own text, its literals by value. So an edit to an engine body that un-run
    fence code calls moves the key (V2, M5), and its name does not (X1, R5, R6).
  - **Not read:** which package bindings that definition reads in turn. Each is one blank hole, so swapping one for
    another inside it moves nothing (seed EH, measured). Engine code past it is not read either.
  - **Why:** the trace vouches for the engine past the edge, as it does for every engine line a straight run
    reaches. Following the engine whole re-keys on engine refactors no decision shows (§ Census 5, design A).
  - **This is the source half's stated blind spot.** Report it in the §0.5 text, never hide it.
- **D3. What stays spelled, and why:**
  - **Spelled, because no static reader can resolve it:** an attribute name (`x.attr`, whose owner a static reader
    cannot know), a keyword argument's name, a class body's own names (attributes).
  - **A class's own name and its docstring are data, kept.** A model's schema reads both (`title`, `$defs`,
    `description`), and so do `__name__` readers in the package (§ Census 3).
    - **Its price, measured on potter at `b3c08fa44`:** potter's un-run code reads 249 classes, 109 fence and 140
      edge, out of 563 bindings, so **renaming a class re-keys** (K1, K2).
    - 112 of them are pydantic models and 5 are exceptions, where the name is data.
    - The other 132 (enums, protocols, dataclasses, plain classes) keep their names only because this rule is
      conservative.
    - Narrowing it to "a model or an exception keeps its name" frees them. That would miss a non-model class a
      schema nests (a `TypedDict` or a dataclass in a model's field), which is why it is not the default.
    - **The lead may narrow it at dispatch; the brief ships the conservative rule.**
  - **A def's and a module's docstring are prose, dropped.** A def's name and a module-level target's name in its
    own binding statement are dropped too.
  - Today a def docstring on a line no run reaches is keyed. Potter's material holds about 200 such pieces at
    `b3c08fa44`.
- **D4. The material:** each fence file's units in source order. A unit is one top-level statement's pieces, each
  piece keeping its structural prefix (`def/`, `If.body/`). The files form a multiset, sorted by canonical JSON,
  never by path.
  - A file move or a module rename moves nothing.
  - A reorder inside a file moves the key (seed RO): registration order (`@signal`, `walked(...)`) is behaviour, and
    a reader cannot tell which orders are.
  - Every fence file contributes its list, empty included.
- **D5. Vouching is unchanged:** a statement inside a def is vouched where any line of its span ran (`_unvouched`'s
  rule today). The span is `lineno..end_lineno`, or for a `match_case` its pattern's first line to its body's last.
  Branch-level vouching is not this lane's (§ Symptoms).
- **D6. An unresolved read refuses the build.** It is named `file:line name`, with no spelling fallback. Expected 0:
  measured 0 on all five built-ins at `b3c08fa44` once PEP 695 scopes and module-level `:=` targets are read
  (§ Census 4).
- **D7. `cut_from_keys` reads text, never ids alone:** the material's text, and every form a closure id or an edge
  id hashes. A literal behind an id is checked as if it were in the material.
- **D8. Where it lives:**
  - It sits in `scripts/offline_run.py`, beside `unrun`: no new file, no package module. It is the holdout's own
    mechanism and the gate's entry key already covers that file.
  - It reuses `shared/import_walk.py::package_modules` for the module map. It reads the source text only.
  - **The defs:**
    - `_unvouched`, rewritten to walk as today and emit normal-form pieces;
    - one class or function set for the package's parsed bindings and import aliases (the referent, D1);
    - one for a statement's normal form in its scopes;
    - one for the ids (D1's components; D2's edge).
  - **`_bound` is deleted.** That also dissolves its name collision with `shared/hashing.py::_bound`, a different
    def.
  - Name the new defs as the repo names things (`conventions.md` § Naming), and grep for collisions first.
- **D9. Not this lane's, named:** two more source identities key spellings through `hashing.py::normalized_*`. Each
  is § Symptoms 1 and 2 and the lead's decision. Neither takes a hunk here beyond the `behaviour_key` docstring:
  - the plugin branch of `optimizer_manifest.py::behaviour_key`;
  - `datasets/loaders.py::_source_identity`, the cut identity, a **T** key.

**Options weighed.** Each was prototyped and keyed on potter's banked straight entry, over § The link's seeds, on
eva's tree `064d685f3`. evd's landing (`064d685f3` → `b3c08fa44`) moved no design's key. The chosen one is D1 to
D7.

| Design | Eva's pair | X1 (engine rename) | V2 (engine body) | K1 / K2 (class rename, fence / engine) | D1s (def docstring) | Why not |
|---|---|---|---|---|---|---|
| **D1 to D7 (chosen)** | equal | unmoved | moved | moved / moved | unmoved | n/a |
| Same, def docstrings kept | equal | unmoved | moved | moved / moved | moved | keys prose (~200 pieces of potter's) |
| Fence by closure id, engine by its name | equal | **moved** | unmoved | unmoved / moved | moved | an engine rename re-keys (R19's own class), and engine bodies are blind |
| Everything by closure id, the engine followed whole | **moved** | unmoved | moved | unmoved / unmoved | moved | eva's formula refactor re-keys potter; 26 of 80 commits against 12 (§ Census 5); drops class names a schema carries |
| Today (`_bound`, `ast.dump`) | moved | moved | unmoved | moved / moved | moved | the row |

Also rejected, unprototyped:
- **A name keyed by its position in the scope** (the plan's sketch): an inserted binding renumbers every later one,
  and an import still spells its target.
- **Every name stripped:** `f(a, b)` keys as `f(b, a)`.
- **Tracing a $0 run for referents:** un-run code has no runtime referents, and `co_names` are spellings.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **Every holder of the defs you change.**
   `git grep -nE "_unvouched|\b_bound\b|\bunrun\(|draws_material" <BASE> -- scripts tests docs promptpotter`.
   - At `b3c08fa44`, in `scripts/offline_run.py`: the defs, `:523` (a comment) and `:3529` (the one call).
   - Elsewhere: `tests/rules/test_offline_run.py`, `docs/developer/offline-run.md:49`, `:97` and
     `docs/specs/roadmap.md:117`.
   - Not yours: `shared/hashing.py:64, 69, 80` is `normalized_tree`'s own `_bound`, and `views/readout.py` and
     `sample_measurement.py` hold `self._bound` attributes.
2. **Every sentence that states the old rule.**
   `git grep -nE "names they bind|by its AST|cannot vouch|un-run member code|an unrun line keys" <BASE> -- docs promptpotter scripts`,
   plus `docs/architecture.md:227-230`. At `b3c08fa44`:
   - `offline-run.md:97`, `roadmap.md:117`, `optimizer_contract.py:679`, `optimizer_manifest.py:1138` and
     `potter/CLAUDE.md:43`;
   - in `offline_run.py`: `:3500`, `:3570-3571` and `:3600`.

   Each is in § File set. One outside it is a cut.
3. **What reads a name or a docstring as data** (D3's size).
   `git grep -nE "__name__|__qualname__|getmembers|model_json_schema|__doc__" <BASE> -- promptpotter/application/optimizers`:
   15 lines / 5 files at `b3c08fa44`.
   - `potter/dispatch/schemas.py:572-595` (model schemas, `_model.__name__`);
   - `injections/registry.py:44-47` (the `_r_` prefix, on a ran path);
   - `optimizers/__init__.py:17-29` (member discovery by module);
   - `l1_wire_schema.py:144`;
   - `facade.py:106` (an exception's class name).

   Package-wide, `__doc__` is read off model classes only (`task_context.py:151`, `host_surface.py:108`,
   `command_payloads.py:816`, `hierarchy.py:478`, `named_rows.py:25`, `reads.py:155`, `cli/main.py:765`). That is
   D3's class rule. A def's `__doc__` read anywhere is a cut.
4. **The material at your base.** For each built-in, print:
   - today's key recomputed from its banked straight entry, equal to the held fingerprint;
   - then, under D1: files; units; pieces; fence bindings read; edge bindings read; edge-id collisions (two engine
     bindings with one own form); unresolved reads (must be 0); `cut_from_keys`' tokens (must be none).

   At `b3c08fa44` the brief writer's prototype of D1 to D7 read, from banked entries (`.gate_cache/legs/straight/`,
   and `full/capo/` for CAPO's seeded draw):

   | built-in | today's key reproduced | units | pieces | fence | edge | collisions | unresolved | cut |
   |---|---|---|---|---|---|---|---|---|
   | potter | `876ac2af…` = held | 420 | 1785 | 348 | 215 | 1 | 0 | none |
   | capo | `c45967e4…` = held | 99 | 678 | 94 | 107 | 0 | 0 | none |
   | capo-pobb | `d726f796…` = held | 101 | 665 | 90 | 104 | 0 | 0 | none |
   | gepa | `4a9163cd…` = held | 101 | 695 | 91 | 96 | 0 | 0 | none |
   | levi | `cd71fc88…` = held | 49 | 197 | 54 | 51 | 0 | 0 | none |

   - Today's material for potter: 30 files, 2012 entries.
   - **What stays spelled in potter's 1785 pieces:** 1111 attribute nodes and 590 keyword nodes (D3). Of its 563
     bindings read, 249 are classes (fence 109, edge 140): 112 pydantic models, 5 exceptions, 132 others.
   - Potter's one collision: `optimizer_contract.py::Draw` and `domain/arms.py::Concluded`, each a union of two
     holes. An un-run swap of one for the other would not move the key. Recount it; a new collision is reported,
     never patched.
5. **What each design would have cost over history** (the evidence D2 rests on). Over the last 80 first-parent
   commits to `b3c08fa44`:
   - today's fingerprint moved potter on 12;
   - a fence def that un-run code reads changed its text on 9, all of them among the 12;
   - an edge engine def's text changed on 12, 5 of them where today's key held (text proxy, names included, so
     pure renames count);
   - design A (the engine followed whole) on 26, 16 of them where today's key held. Eva's own commit is among the
     26, not the 16, since today's key moved on it too. Under A it moved because it refactored the formula engine
     that five of potter's un-run units reach; under D1 it holds.

   Not a target: say only whether your recount agrees.

## File set (every def changed and every holder; any other file is a cut)
- `scripts/offline_run.py`:
  - `unrun`: returns D4's material, and its docstring says so.
  - `_unvouched`: D1, D3 and D5.
  - D8's new defs.
  - `_bound`: deleted.
  - `draws_material`: its parameter's type and docstring.
  - `behaviour_keys`: D7, and its docstring's "(`unrun`)" sentence.
  - `_BODIES` stays or folds into the walk.
- `tests/rules/test_offline_run.py`: house rule 1.
- `docs/architecture.md:227-230`, `docs/developer/offline-run.md:97`, `docs/developer/refactor-arcs.md:19-21`: the
  rule as § Keys words it.
- `promptpotter/application/optimizer_contract.py:678-679`, `optimizer_manifest.py::behaviour_key`'s docstring
  (`:1137-1139`), `optimizers/potter/CLAUDE.md:43`: the same rule, in their own few words.
- `promptpotter/assets/behaviour_keys.json`: regenerated.

**Read, never edited:**
- `shared/import_walk.py`, `shared/hashing.py`;
- `application/optimizers/__init__.py::member_files`;
- `domain/treatment.py`, `domain/l4/cells.py`;
- `datasets/loaders.py`;
- every other holdout file.

## Symptoms at `b3c08fa44`
1. **A plugin's behaviour key keys spellings and the engine's whole text.**
   - Where: `optimizer_manifest.py::behaviour_key`'s branch for a manifest outside the package (`:1145-1151`).
     It hashes `normalized_module` (names kept) over the plugin's files and the import closure the plugin reaches,
     because there is no trace to vouch.
   - Effect: a rename anywhere in that closure re-keys it.
   - Suspected root: D1's normal form with no edge, since nothing vouches. The cut is module-level; a binding-level
     cut would miss attribute dispatch.
   - Owner: the lead's. No plugin is banked in L4.
2. **A cut's identity keys spellings** (`datasets/loaders.py::_source_identity`, `_reached`).
   - It digests each reached def's `normalized_defs` text under its `(module, name)`, so renaming a def a recipe
     reaches re-cuts the bank and moves **T** for every campaign on it.
   - Same class as this lane's row. It is a T key, and the cache the archive files by it may be at stake, so it is
     the lead's decision.
   - Recommended: fold it before F, where a T move voids no banked L4 cell, with D1's form moved to `shared/`.
3. **Vouching is by line, not by branch.** `if a: x()` on one line is vouched when the test ran, even if `x()`
   never did. A one-line conditional, ternary or short-circuit hides its untaken arm from the key. Not measured;
   report a count if you meet one.
4. **A moved fingerprint names no unit.** The gate says `wrote …`, and nothing says which unit moved. The estimator
   writes its corpus beside its key, and that is the precedent. A per-unit label (display only, never keyed) would
   answer it. Report what your throwaway printed per unit; the decision is the lead's.
5. **Four engine names are defined in two modules each** (`optimizer_contract.py`'s `Bounds`, `Draw`, `Replay`,
   `Ruler` against another module's own binding), against "Names are distinct". D1 needs no qualifier for them,
   since it keys no engine name. One line for the lead.

## The link [P, B]. Un-run code keys its meaning; every built-in re-keys once
**Probes** (print before and after):

| Probe | At `b3c08fa44` | Target |
|---|---|---|
| `git grep -c "def _bound(" -- scripts/offline_run.py` | 1 | nothing |
| `git grep -c "_unvouched" -- tests/rules/test_offline_run.py` | 3 | nothing |
| `git grep -cE "names they bind\|by the set of names they\|by its AST" -- docs promptpotter scripts` | 6 lines / 5 files | nothing |
| `git diff --stat <BASE> HEAD -- promptpotter ':!promptpotter/assets/behaviour_keys.json'` | - | the three text hunks alone |
| `git diff --stat <BASE> HEAD -- scripts ':!scripts/offline_run.py' ':!scripts/complexity_ledger.py'` | - | empty |
| `python scripts/offline_run.py` (default flags), run twice | `unchanged` | first `wrote promptpotter/assets/behaviour_keys.json`, then `unchanged`: a fixpoint, no `refused` |

**The printed throwaway (never committed).** It checks the source half alone, on the banked ran-lines, by same-line
edits.

How to run it:
- Copy the tip's `promptpotter/` and `scripts/` into a temp tree.
- Apply one seed per copy. Each seed is a same-line edit, an edit appended at a file's end, or (RO) a swap of two
  module-level lines, so no ran line inside a def moves. MR also carries the moved file's ran-lines to its new
  path.
- Key potter with the tip's `unrun` and `draws_material`, reading the banked straight entry's trace and ran-lines.
  Never run a leg.

How to read it:
- Print each seed's key against the unseeded tip's, `moved` or `unmoved`. Beside it, print today's material from
  `<BASE>`'s `_unvouched` on the same copy.
- Pick each instance at your tip by its class. The instances named are those eva's tree `064d685f3` held, where
  the brief writer's prototype ran them (evd moved none). B1 to E2 may have moved them.
- A class with no instance at your tip is printed as `none found`, with the grep that looked.

| Seed (class; the instance at `064d685f3`) | D1 must read | Measured at `064d685f3` (D1 / today) |
|---|---|---|
| R1 a fence def renamed everywhere; an un-run line calls it (`behavior_checks.py::_touches_param_scope`, its self-call `:255`) | unmoved | unmoved / moved |
| R2 a fence constant renamed; an un-run line reads it (`L2_RATIONALE_FLOOR_CHARS`, read `:308`) | unmoved | unmoved / moved |
| R3 a fence constant imported across files, renamed; read un-run (`RECOMBINATION_VALUE_STEM`, `catalogues.py:186`) | unmoved | unmoved / moved |
| R4 a local renamed in its def; an un-run line reads it (`rationale`, `behavior_checks.py:305-308`, attributes untouched) | unmoved | unmoved / moved |
| R5 an engine literal renamed; read un-run (`pipeline_schema.py::SCHEMA_RENAME_PARAM`, `l1_wire_schema.py:70`) | unmoved | unmoved / moved |
| R6 **eva's shape:** an engine table renamed; read on a ran line, imported at module level (`FUNCTIONS`, `catalogues.py:52`) | unmoved | unmoved / moved |
| X1 an engine def renamed; read un-run (`results_health.py::evidence_starved_node`, `panels.py:97`) | unmoved | unmoved / moved |
| MR a member module renamed, its importers re-pointed, its ran-lines carried to the new path (`potter/behavior_checks.py`) | unmoved | unmoved / moved |
| D1s a def's docstring reworded on a line no run reaches (`behavior_checks.py:265`) | unmoved | unmoved / moved |
| V1 a ran line of a def no un-run line reads (`catalogues.py:52`) | unmoved | unmoved / unmoved |
| V3 an import re-pointed, same spelling, to another module's binding of the **same** value (`catalogues.py:9`'s `RECOMBINATION_VALUE_STEM`, 160 → an appended `pipeline_schema.py` binding of 160) | unmoved | unmoved / unmoved |
| M1 an un-run line's value changed (`behavior_checks.py:308`, `False` → `True`) | moved | moved / moved |
| M2 a fence constant's value changed (`behavior_checks.py:287`, 40 → 41) | moved | moved / moved |
| M3 V3's re-point to a **different** value (160 → 8) | moved | moved / **unmoved** |
| M4 a ran line of a fence def an un-run line calls (`behavior_checks.py:252`) | moved | moved / **unmoved** |
| M5 an engine literal's value changed; read un-run (`SCHEMA_RENAME_PARAM`'s string) | moved | moved / **unmoved** |
| V2 an engine def's body changed; read un-run (`evidence_starved_node`, `>=` → `>`) | moved | moved / **unmoved** |
| K1 a fence class renamed; read un-run (`facade.py::MandatoryPanelStarvedError`) | moved (D3) | moved / moved |
| K2 an engine class renamed; read un-run (`domain/records/rounds.py::RoundWarningRecord`) | moved (D3) | moved / moved |
| D2s a model class's docstring reworded (`schemas.py:170`, `L1Recombination`) | moved (D3) | moved / moved |
| BI an un-run line imports in its def's body under one local name, then the same line imports another binding under that name. Key the two copies against each other (`behavior_checks.py:308`: `from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM as x; return False, x`, then `SCHEMA_TOGGLE_PARAM as x`) | moved (D1) | moved / moved |
| EH an engine definition at the edge reads another package binding in place of one (`domain/connector.py:33`, `unit_count`'s `unit_plural(unit)` → `unit_count(unit)`; potter reads `unit_count` un-run) | **unmoved** (D2's blind spot, stated) | unmoved / unmoved |
| RO two module-level statements of a member file swap places (`dispatch/bundle.py:103` and `:105`, two constants) | moved (D4) | moved / moved |

**And eva itself, as a pair:** key potter's banked straight entry under D1 on eva's parent `3261b58bc` and on eva
`064d685f3`. Use `git archive` trees, D1's defs and each tree's own package. They must be equal. Under today's code
they are `85f23d79…` and `876ac2af…`, and the brief writer's prototype read them equal under D1. If your D1 defs
cannot run against those trees (a def they import moved since), print that, and R6 at your tip stands for the pair.

**Stop-ifs:**
- **A seed reads other than its row says.** Stop and name the seed and the unit that moved: file, statement and
  line, printed for display and never keyed.
- **An unresolved read at your base or tip.** Stop and name `file:line name`. Never key its spelling.
- **`cut_from_keys` refuses the new material**, or the second default run writes again (no fixpoint): stop, name the
  token or the key.
- **A key outside the five fingerprints and their five `treatment:<name>` digests moves.** That includes
  `estimator`, `cell_estimator`, `treatment:example` (a plugin), `WORLD`, any root cycle id, bank cut or bench-set
  identity under `--against`. Stop and name it. A root cycle id reads its origin and measured knobs
  (`mint.py::root_cycle_id_of`), never the treatment.
- **A leg's decisions or requests move under `--against <BASE>`.** This chain changes no package code: stop, name
  the leg.
- **The new code imports or runs package code to compute the source half** (house rule 8): stop. The fix is a
  source read.
- **A holdout file other than `scripts/offline_run.py` needs a hunk**, or another chain's unlanded hunk sits in it:
  stop, name it.

## Keys (the ledger's letters)
- **P, B (behaviour keys): all five built-ins' fingerprints move, once.** Print each old → new, and `WORLD`
  (unchanged).
  - **Why:** the material's shape changes. There are no paths; names become ids; def and module docstrings drop.
  - `behaviour_keys.json`'s `estimator` and `estimator_corpus.json` are unchanged.
- **T: every built-in's `treatment:<name>` digest moves with its fingerprint** (`domain/treatment.py::Treatment.behaviour`).
  So every L4 cell key moves (`l4/cells.py::cell_key`).
  - None is banked to keep: L4 starts after F.
  - `treatment:example` (a plugin, its own branch) and every root cycle id, bank cut and cell estimator are
    unmoved. `--digests` at base and tip shows exactly five lines moved.
- **L, SC: none.** No filed shape, no served shape.
- **The rule, for § 0.5 and the four doc sites** (reword to fit each; this is the content):
  - "What the world ran is keyed by its behaviour. What it never ran is keyed by what the code means: every name it
    reads by what that name is, never by its spelling.
    - A local is its place in its scope.
    - A literal is its value.
    - A member's or the toolkit's binding is the closure id of its definition.
    - An engine binding is its own definition's text. Which package names that definition reads, and the engine
      past it, are not keyed: there the trace stands for the engine, as it does for every engine line a straight
      run reaches.
  - So renaming a module-level def, constant, table, local or module, moving an import, rewording a def's docstring
    or moving a file re-keys nothing.
  - Any edit to an un-run statement, to a member's definition one reads, or to an engine definition's own text,
    re-keys its optimizer once.
  - A class keeps its name and docstring, because a model's schema reads them. An attribute (a method, a field), a
    keyword or a class body's own names stay spelled."
- `refactor-arcs.md:19-21` becomes "**renaming a top-level binding, a local or a module moves no behaviour key**; a
  refactor of code no straight run reached, or of a definition such code reads, re-keys its optimizer once, and so
  does renaming a class, method or field it spells (`offline-run.md`)". Before, a refactor of un-run code re-keyed
  silently against that line's claim.
- **What moves beside, named for the operator:**
  1. Every built-in optimizer's behaviour key changes once at this landing, and with it each built-in's treatment
     digest. No L4 cell is banked before the freeze, so nothing measured is voided.
  2. From here, these leave an optimizer's key as it was:
     - renaming a top-level function, constant, table, local variable or module inside an optimizer, or one the
       engine gives it;
     - rewording a function's docstring.

     Changing what un-run code does, or what a definition it reads does, still re-keys it. Renaming a method, a
     field or a keyword argument still re-keys wherever un-run code spells it.
  3. **Three edits now re-key that did not before**, each a real hole closed:
     - a same-spelled import pointed at a different value (M3);
     - an edit to a line the straight run did reach, inside a definition that un-run code also calls (M4);
     - an edit to an engine definition that un-run code calls (M5, V2).
  4. Renaming a class still re-keys, because its name is data a model's schema carries. Potter's un-run code reads
     249 classes, so this is the largest rename class left (D3).

## Lander's checks
1. `git diff --stat <BASE> arc/r19d` names only § FILE SET. Under the holdout paths, only `scripts/offline_run.py`,
   at the defs the commit body names.
2. The full gate on the landing, then `--digests` at base and tip: exactly five `treatment:` lines and five
   fingerprints moved.
3. The ledger:
   - R19's r19d row deleted.
   - R19's table row: CLOSED if no row stands, with the date and `r19d`; else PARTLY with its count.
   - Symptoms 1 and 2 put to the lead as one decision: "fold the cut identity and the plugin key onto D1's form,
     moving T once before F, or file them under R19".
   - Roadmap `:116-118` restated from the report. `CHANGELOG.md` takes the report's lines.
4. F's brief states D3's spelled names as admitted under its "closure ids only" stop-if: attributes, keywords, class
   names, builtins, third-party dotted names.

## Report (`report.md` on `out/r19d-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON, the C2 placeholder as the lead worded it;
- the census: five classes, counts, new hits; the material table per built-in;
- the six probes; the throwaway's twenty-three rows and the eva pair;
- the tip:
  - `--against` (legs UNMOVED, with the count);
  - `--digests` at base and tip;
  - the five fingerprints old → new;
  - the tip's diff by file;
  - a doc's line count before → after.

**Then:**
- the commit, with +added / −deleted in `scripts/offline_run.py` and in test code;
- `test_lines` and `test_facts` before → after; any `BASELINE` raise, with its reason;
- what was decided in-run;
- the new defs' names.

**Appendices:**
- **CHANGELOG lines** (a user's view): "What moves beside" 1 to 4, reworded for a reader who has never seen the
  code.
- **Rows closed:** R19's r19d row. Its re-test, as this lane proves it: "renaming a module-level def, constant or
  table, or a local, that a member file imports and uses in un-run code leaves `behaviour_keys.json` as it was;
  changing an un-run statement still moves it. A class rename re-keys by D3." **Rows to file:** none, unless a cut.
- **Roadmap and ledger text**, verbatim for the lander.
- **Symptoms:** `file:line`, symptom, suspected root. Answer Symptom 3 with a count if you met one.
