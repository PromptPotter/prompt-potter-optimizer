# r10: an optimizer is a manifest of library members: every member runs under its row's name, a row states its kind once, a reply schema and a recipe's keys are their member's and their connector's

## House rules
**Model: Opus.** **BASE: <BASE>** (`origin/release/next` `838b8db73`). Every `path:line` below was read at <BASE>;
recount each in your census, and cite ledger rows by bold title. `briefs/common.md` (read it:
`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins. **It differs:** (1) you
file NO ledger row: what you cannot close stops that link on a pushed green prefix and is said in the report, under
R10; (2) you delete only the facts a link's census lists, never one you meet; (3) no xdist, no WSL gate; the co-author
line names the model you run as; (4) `CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md`
are the lander's this wave and you never edit them: the report carries each CHANGELOG line and each ledger row closed
or reworded, verbatim; (5) you have no real home: every check
on stored user data is the lander's (§ Lander's checks); (6) save rule: push `wip/r10` after every commit, and a `wip:`
commit at least every ~20 minutes; (7) equals-main is read at links 1 and 2 as well as the tip (§ The keys B):
those links are proven by it alone; (8) `scripts/complexity_ledger.py::BASELINE` and every generated file
(`landing_key.json`, `docs/specs/*.generated.*`, the behaviour keys and the like) you regenerate on your own branch
for your gates; the lander regenerates them after the cherry-pick and never merges their hunks, so they count as no
shared file. A `BASELINE` raise names its reason in the report.
**NOT LANDED:** `git log --oneline --grep "r10 link" origin/release/next` prints nothing, and
`git grep -c "one instance under its own name" -- promptpotter/application/optimizer_manifest.py` prints 1.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r10 <BASE>`; if `origin/wip/r10` exists, continue from it
instead (common.md § successor); a resume brief is `r10b`.
**WAITS-ON (content checks on <BASE>; a false one stops you):**
- R21 landed: `git grep -c "class NodeCall(_LaidDocument)" -- promptpotter/domain/pipeline_params.py` prints 1.
- the landing key you leave is `88d7a519e9b05eae` (`promptpotter/infrastructure/landing_key.json` `key`, the `enters`
  of `STEPS`' last `Step`); if `STEPS`' last `enters` moved on `origin/release/next`, stop and say so.
- the manifest step helpers stand: `git grep -c "class _ManifestLines" -- promptpotter/application/maintenance/steps.py`
  prints 1 (`steps.py::_members_named` is the precedent link 3's step follows).
- the holdout reads members by their LIBRARY name: `git grep -c 'layer == "l1_generate"' -- scripts/offline_world.py`
  prints 1, and `git grep -c 'NODE_MEMBERS.table\["minibatch_gate"\]' -- tests/edges/test_optimizer_members.py` prints 1.
- **link 5 alone waits on r16 landed** (it is the one link touching the two files r16 edits, `maintenance/landing.py`
  and `connectors/harbor.py`): when you reach it, `git fetch origin release/next` and
  `git grep -c 'usd_sum' origin/release/next -- promptpotter/application/maintenance/landing.py` prints >= 1. Met:
  rebase your arc onto `origin/release/next` (links 1 to 4 touch neither file), gate it, name the new base in the
  report, then build link 5. Not met: the chain stops on the green prefix of links 1 to 4 and a later chain `r10b`
  carries link 5.
**Every link ends the same way:** `python scripts/gate.py --changed` green, one commit whose subject names
`r10 link N` and whose body keeps common.md's form (three one-line bullets, under 1000 characters: probes before →
after; the named hunks; smells fixed), `git push origin HEAD:refs/heads/wip/r10`. A resume starts at the first link
`git log --oneline origin/wip/r10` lacks. **No paid call.**

**ROOT (R10):** an optimizer is a manifest of library members; a plugin completes every registry. **ROWS IT CLOSES**
(ledger § R10):
1. **A member row's `type` restates its member's `kind`** (link 3), whole;
2. **Every member but `rewrite` is one instance under its own name** (links 1, 2), whole;
3. **A race is an instance by name whose datum is a class** (link 2), whole, by Decision 1's root, not the row's sketch;
4. **A plugin node's reply model has no schema registry** (link 4): closed, re-test owed as a holdout (§ Proof);
5. **A connector's recipe keys are core's** (link 5): closed, re-test owed as a holdout; `r10b`'s if link 5 waits.
**R10 stays PARTLY, one row open: A banked L1 variant reaches the browser untyped**, whole, a later chain `r10c`'s
(WAITS-ON r10 and r24d landed; Decision 3).
**NOT this chain's:** R21's open row **An inner seat's selection refusal is typed the operator's**. R10 moves which
member a row runs, never who authored an overlay: `select_optimizer`'s refusal type and `inner/spawn.py::_open_seat`'s
catch stand as they are (`git grep -c 'code != "optimizer_overlay"' -- promptpotter` is the same at your tip). Nor
r02's: the row is R21's, chain `r21b`, after r10 and r02 land (it edits `select_optimizer`,
`initialization/mint.py:112` and `inner/spawn.py`).
**FILE SET (every file the chain may edit; any other is a cut):**
- application: `optimizer_contract.py`, `optimizer_manifest.py`, `optimizers/**` (every file), `bench/node_context.py`
  (link 1's one accessor), `maintenance/landing.py` (link 5 alone: `complete_registries`; a link 1 to 4 edit that
  seems to need `shipped_members` stops that link), `maintenance/steps.py` (link 3's step), `datasets/loaders.py`
  (link 5).
- domain: `pipeline_manifest.py` (link 3), `pipeline_parsing.py` (link 4, the `_registered` call site alone),
  `dataset_source.py` (link 5).
- infrastructure: `data_root.py` (link 3: only if `OPTIMIZER_SHADOW`'s adapter is renamed; § Link 3).
- connectors: `protocol.py` (link 5), and ONE hunk of `harbor.py`, its `panel_recipes=` line (:1463, link 5).
  **`maintenance/landing.py` and `connectors/harbor.py` are r16's files too; link 5 alone touches them and runs only
  after r16 has landed, so while the two chains run together they share no file.**
- assets: `promptpotter/assets/optimizers/*/pipeline.yaml` (link 3), `promptpotter/assets/optimizers/*/resolved_schemas.json`
  (deleted, link 4).
- the example plugin: `examples/optimizer-plugin/**` (its members' `name` declarations, its manifest's rows, its README).
- scripts, never a judge file: `scripts/build_optimizer_schemas.py`, `scripts/build_specs.py`, `scripts/build_release.py`
  (:124). A moved import in `scripts/complexity_ledger.py` stops the link (House rules 8 is its `BASELINE` alone).
- docs, in the commit of the code they describe: `promptpotter/application/CLAUDE.md`,
  `promptpotter/application/optimizers/potter/CLAUDE.md`, `examples/optimizer-plugin/README.md`,
  `docs/developer/node-standard.md`, `docs/operations/datasets.md`,
  `promptpotter/assets/datasets/CLAUDE.md`, `docs/concepts/l4.md` only where a symbol it cites moves; and
  `docs/developer/stable-api.md`, **the one file shared with chain r24d, hunk-fenced**: yours is :69 (link 4), theirs
  § The event stream (:108–117); touch nothing else there.
- generated, by their scripts only: `promptpotter/infrastructure/landing_key.json` and
  `docs/specs/data-root.generated.json` (`python scripts/build_specs.py`), `promptpotter/assets/behaviour_keys.json`
  and `promptpotter/assets/estimator_corpus.json` (the offline run). **No served type moves:**
  `docs/specs/openapi.generated.json`, `served_contract.py` and `webapp/` stay byte-equal; a move there stops the link
  that made it, named.
- tests: no new test function. A fact pinning a mechanism a link replaces is deleted where your census finds one
  outside `tests/journeys/` and `tests/edges/` (the planner's census found none: no test names `row_members`, `RowBuilt`
  or `Race(`).
**NEVER:** `webapp/**`, `application/views/**`, `read_params.py`, `cycle_reads.py`, `pipeline_responses.py`,
`domain/hierarchy.py` (r24d's); `domain/round_audit.py`, `domain/dashboard_fold.py` and
`potter/behavior_checks.py`'s banked-reply reads (the open row's, `r10c`'s); `application/inner/**` (r02's);
`domain/spend*.py`, `infrastructure/llm/**`, `application/wallet.py` and the rest of `connectors/harbor.py` (r16's);
`CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md` (the lander's); `tests/edges/**` and
every judge file (§ Proof).
**THE BAR:** readability first. Every decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign. `ManifestSelection`'s public surface (every property and method name and
return a caller outside `optimizer_manifest.py` reads) does not move: its callers sit in three other chains' files.

## Why one chain
Rows 1 to 3 are one sentence, "a row names a member and runs it under its own name", and share `row_members`, every
`members.py` and every shipped manifest. Rows 4 and 5 are the same registry read from the other side: a fact a plugin
declares (a reply model, a recipe's keys) is read off the registered member, never off a core table beside it. The
landing key moves once (link 3); the behaviour keys are regenerated at
links 1, 2 and the tip. Each link ends green, so a stop leaves a pushed prefix and the rest is `r10b`'s.

## Decisions (each named in the report as taken)
1. **The three races are three entries of one `Race` class, each test declaring its library name; there is no one
   `race` entry made of data** (the lead's decision, taken: the end shape on the code, against the ledger's sketch).
   `rewrite`'s data never changes its declared contract; a race's test changes all of it: its `knobs`, `reads`,
   `sees` and `consults` are its test's, the registry validates a member's declarations per ENTRY at registration
   (`optimizer_contract.py::_validate`) and `scripts/build_specs.py::member_models` hashes its knobs per entry. One
   `race` entry made of `member_data: {test: …}` would be a second name-to-class table inside the library and a
   contract that varies by datum; a plugin adds a race today by registering an entry, as `CapoInit`, `GepaReflect`
   and `LeviSeed` are separate entries of one `Rewrite` class. The smell the row names is the hand-passed name beside
   a class and the six declarations copied by hand. Its root, once link 2 builds every member under its row's name:
   each test declares its own library name (`race.py::Test.name`: `paired_t`, `pobb`, `minibatch_gate`, the names the
   three entries hold today), `Race(test)` reads it, and `Race` reads its test's declarations through.
2. **Shipped rows keep their names.** A member's draws are seeded by its row's name and its decisions stamped with it
   (`bench/node_context.py:632,636`), and the judges lay knobs by row (`scripts/offline_run.py:454–464,516–523`). No
   shipped manifest renames a row, so no decision and no request moves. What moves is what a manifest MAY say.
3. **The row "A banked L1 variant reaches the browser untyped" leaves r10 whole.** Its root is the served read (re-test: `git grep -cE "as L1Variant" -- webapp/components`
   = 0, 1 at <BASE>), and a member-side parse landed without its consumer would be shaped blind. A later chain `r10c`
   (WAITS-ON r10 and r24d landed) closes it in one piece: the member's read of its banked reply, potter's checks, the
   audit read, the live `dashboard.json::current_round.nodes` home, `L1Variants.tsx`, `NodePane.tsx`,
   `scripts/build_ts_types.py::_served_roots`, one P move. For its planner: the member is found through the cycle's
   selection by ROW (`selected.member(node)`), never `llm_nodes()[node]`, which link 2 makes a different key space.
4. **A manifest row is TWO TYPES, each one shape, and resolution is the one door between them** (link 3; the lead's
   decision, taken: one shape per type; a key move never decides a shape). The AUTHORED row is the stored file's
   shape: `member` XOR `type`. Its schema is the one every door validates a file with, the loader's and
   `infrastructure/data_root.py`'s `optimizer manifest` kind alike, and it refuses `member` + `type` itself. The
   RESOLVED row always holds a kind, read off the member at resolution; every reader of a selected manifest
   (`parse_manifest`, `PipelineManifest.laid_over`, the swap check, `Treatment.manifest`, `inner/tasks.py::_lever`)
   holds resolved rows. No model reads two shapes, and no fill happens before a validation. What this moves is named
   in § The keys as a consequence. The planner's scratch trial covered a fill-at-load shape that is NOT this one; it
   stands only for the count: 36 `type:` lines above a `member:` line in the four whole shipped manifests and the
   example's (capo 12, potter 12, levi 5, gepa 4, example 3). Which `kinds` rows move under two types is unread
   (§ The keys L).
5. **A reply schema is derived at selection, and the committed registries go** (link 4). The planner ran the
   derivation at <BASE> against every shipped optimizer: the two keys any node reads (`l1_generate/1`,
   `l1_critique/1`) are equal to the committed entries as parsed JSON; `l2_context/1` and `l3_plan/1` are in potter's
   file and read by no node (neither row names a `schema_family`); capo, capo-pobb, gepa and levi read none.
6. **harbor states its own recipe's keys** (link 5): core's `RECIPES` drops `harbor_tasks`. Keeping the row in core
   beside a registered one is the row's own symptom.

## Proof, tests and the holdout
- **No link adds a test function.** The legs are the test: the whole offline run, equals-main, the step homes
  (`tests/edges/test_step_homes.py` walks link 3's step twice), `definitions-open` (link 5: every shipped definition
  still parses), `optimizer-plugin` (links 2, 3: the example selects and runs under its rows), and the three throwaway
  scripts (A and B below, C in link 5), which you do not commit.
- **The holdout is not yours** (`tests/CLAUDE.md` § The holdout), and neither is `tests/edges/**` (chain h16b's). They
  reach r10's code by these names, ALL KEPT, with their meaning:
  - `optimizer_contract.py::NODE_MEMBERS` (`.table`, `.get`), keyed by LIBRARY name; `llm_nodes()` the same
    (`scripts/offline_world.py:528` maps each member's `response_model.__name__` to its library name and branches on
    `"l1_generate"`, `"l1_critique"`, `"l2_context"`, `"l3_plan"`; `scripts/offline_run.py:2820–2824` reads
    `type(member)`'s file per entry; `tests/edges/test_optimizer_members.py:25` reads `table["minibatch_gate"]` as an
    `Eliminator`; `tests/edges/test_inner_tasks.py:39,73` hands `NODE_MEMBERS.get("l1_critique")` and
    `("l1_generate")` to `BenchContext`). So a registered entry stays a usable member instance under its library name.
  - `optimizers/__init__.py::member_files`, `optimizers/rewrite.py::{Rewrite, ReplyForm}` and `Rewrite.made.form`
    (`offline_world.py:39,735`), `ManifestSelection.{members, member, member_nodes, llm_nodes, node_config,
    directories}`, `select_optimizer`, `bench_choice`, `running_prompt`, `optimizer_names`, `optimizer_directory`.
  - potter's knob vocabulary: `l1_generate.recombination_host` takes `"l1_generate"` or `"l2_context"`
    (`offline_run.py:268,522`). The `Literal` stands (link 1 says what its values name).
  No re-point hunk is expected; one that seems needed stops that link. The lander checks
  `git diff <BASE> <arc> -- tests/journeys tests/edges scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py`
  is empty.
- **A holdout the lander briefs, not a link:** row 4's re-test ("a folder node with a plugin model selects") needs a
  plugin member declaring a `response_model` on the example optimizer's leg. Link 4 proves the mechanism with script B;
  the report names the scenario as owed. **A second owed holdout, row 2's:** script B proves a manifest of renamed rows
  SELECTS, not that a run addresses its rows; a leg running an optimizer whose rows differ from its members' names is
  the judge of that, and the report names it as owed beside what script B's straight run did. The judge itself joins
  by the old identity: `scripts/offline_run.py:2842` looks `packages`, keyed by library name (:2820–2824), up by
  `selected.member_nodes`, rows; report it as a symptom for the judge chain (a renamed row's package would drop out of
  its optimizer's reach). **A third, row 5's** ("a plugin connector declaring a new panel recipe parses its
  definition"): script C proves the mechanism, a leg is the judge, named as owed. Rows 4 and 5 read "closed, re-test
  owed as a holdout" until the lander's legs exist: no row is marked on a script nobody committed.
- **Script A, the identity proof** (write it to `/tmp/r10_t.py`; run it at <BASE> and at every link's tip, each in an
  empty home, the tree chosen by `PYTHONPATH`: `git worktree add /tmp/r10_base <BASE>`, then
  `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=/tmp/r10_base .venv/bin/python -X utf8 /tmp/r10_t.py > /tmp/t_base.txt`,
  the same with `PYTHONPATH=$PWD` into `/tmp/t_tip.txt`, then `diff`):
  ```python
  import json
  from promptpotter.application.inner.tasks import cell_optimizer
  from promptpotter.application.maintenance.landing import complete_registries, entry_root
  from promptpotter.application.optimizer_manifest import bench_choice, optimizer_names, select_optimizer
  from promptpotter.config.prompt_blocks import PackShelf
  from promptpotter.domain.pipeline_params import resolved_key
  from promptpotter.infrastructure.store.stores import build_stores
  from promptpotter.shared.hashing import stable_hash
  from promptpotter.shared.identity import default_identity

  complete_registries()
  root = build_stores(default_identity(), root=entry_root()).root
  for name in optimizer_names(root):
      s = select_optimizer(bench_choice(root, name), root)
      t = s.treatment(frozenset(), PackShelf(install=root.block_packs, account=None))
      print(f"{name} rows", json.dumps({n: m.name for n, m in s.node_members.items()}))
      print(f"{name} manifest", t.manifest)
      print(f"{name} prompt_hashes", stable_hash(t.prompt_hashes))
      print(f"{name} levers", stable_hash(json.loads(json.dumps(cell_optimizer(s, None).levers, default=str))))
      used = sorted(k for c in s.node_configs.values() if (k := resolved_key(c.schema_family, c.schema_version)))
      print(f"{name} schemas", stable_hash({k: s.resolved_schemas[k] for k in used}))
      print(f"{name} behaviour", t.behaviour)
      print(f"{name} digest", t.digest)
  ```
  **The bar, at every link:** every `rows`, `manifest`, `prompt_hashes`, `levers` and `schemas` line equal to
  <BASE>'s; `rows` an identity (`{node: node}`) for every shipped optimizer. Only `behaviour` and `digest` may differ,
  and only at a link that committed regenerated behaviour keys (§ The keys B); at link 3 alone `manifest` and `levers`
  may differ too, each named old → new per optimizer with the dumped field that moved (§ The keys T). At <BASE> the planner read, in an empty
  home: `manifest` capo `c1e23b8f907ca8c3`, capo-pobb `d8d2720cba960969`, gepa `816d0e2a1a20c02b`, levi
  `372246cbda6b8b7e`, potter `71fc17d583127322`; `digest` capo `0a6ea75d84178122`, capo-pobb `44d724e3ee2a5d44`, gepa
  `d3748ff6df94af4d`, levi `17e3ff89e80866a3`, potter `10e1bcb7f16170d4`. Any other differing line stops
  the link that caused it, named with what it would void.
- **Script B, the renamed rows** (links 2 to 4; `/tmp/r10_rows.py`): in an empty home, write
  `<home>/optimizers/potter-rows/pipeline.yaml`, a copy of the shipped potter manifest with `name: potter-rows` and
  EVERY row renamed (`l1_generate` → `gen`, `l1_critique` → `crit`, `l2_context` → `steer`, `l3_plan` → `plan`,
  `pobb` → `cut`, `adaptive_queue` → `draw`, `paired_election` → `elect`, `escalation` → `ladder`, `mating` →
  `mate`, `locus_crossover` → `cross`, `block_pool` → `blocks_in`, `demo_pool` → `shots_in`, `l1_score` → `grade`) in
  `nodes`, `pipelines` and `main`, each row's `member:` left naming its library entry, every `prompt_family`,
  `schema_family`, `resolved_prompts` key and the `recombination_host` value left as shipped. It must select
  (`select_optimizer(bench_choice(root, "potter-rows"), root)`), hash (`.treatment(...)`), and print
  `{node: type(member).__name__}`. Red at <BASE> ("one instance under its own name"), green from link 2 on, and at
  link 4 with no `resolved_schemas.json` anywhere. From link 3 on its member rows state no `type`. **A second
  manifest, `potter-twice`:** the shipped potter manifest with one more row `gen2` (`member: l1_generate`, its config
  `l1_generate`'s) walked beside `l1_generate`; it must REFUSE at load, and you report the refusal's words (link 1:
  they name the member and the two rows). Then try `scripts/offline_run.py --optimizer potter-rows --straight`
  under that home and report what it did; it gates nothing (its draws differ by Decision 2, and the judges script
  potter by its shipped rows).
- **At the tip:** common.md § Proof at the tip (the full gate, equals-main against <BASE>'s world, `--digests` both
  sides).

## The keys
- **L (landing key): moves ONCE, at link 3.** `Step("88d7a519e9b05eae", <build_specs.py's key>, "r10 link 3: a manifest
  row that names its member states no type", _kind_stated_once)`, appended last in `STEPS`. Expected `kinds` rows:
  `optimizer manifest` (the authored row's schema), and `check-in manifest` only if the row schema it pins moves
  (unread by the planner under Decision 4: name which), nothing else; a row outside them stops the
  link, named. Links 1, 2, 4 and 5 leave `landing_key.json` byte-equal: link 2 keeps every entry's name, `knobs`
  and `made_of` (`build_specs.py::member_models` hashes exactly those; `members` is read per entry: the `rewrite`
  entry alone is made of data, and the three race entries keep their names and knobs by Decision 1), link 4's files
  are no `KINDS` row, link 5's
  `RECIPES` is in no generated file. `python scripts/build_specs.py` after each link; a moved key at any link but 3
  stops it, named.
- **T (treatment digests): every built-in's moves, and an install optimizer's.** `behaviour` hashes the
  optimizer's fingerprint, and each fingerprint moves at links 1 and 2 (§ B); an install optimizer's `behaviour`
  hashes its manifest directory (`optimizer_manifest.py::behaviour_key`), whose file link 3's step rewrites, so its
  digest moves too. `Treatment.prompt_hashes` moves for none (script A; Decision 5). **Consequences of Decision 4,
  named and never a reason to reshape:** `Treatment.manifest` and `inner/tasks.py::_lever` dump the RESOLVED row
  (`_lever` under `exclude_unset`, r02's file, unedited), so each is expected equal to <BASE>'s where resolution sets
  the kind as a stated field in the dump's order; if either moves, it moves at link 3 alone and you name it old →
  new per optimizer. A moved `levers` line is a moved L4 outer identity: the outer estimator's `estimator` verdict
  under equals-main moves with it, and an existing L4 outer campaign's resume is then UNREAD by this brief, the
  lander's to read (§ Lander's checks 3). What reads `Treatment.digest`:
  - `domain/l4/cells.py::cell_key` (`inner/spawn.py:245`), laid into each outer bank row's pin as its `instrument`
    (`inner/tasks.py:215`): **every banked L4 outer cell stops replaying under its key, whatever optimizer its seat
    runs** (capo, capo-pobb, gepa, levi, potter all move), so an outer round asks each cell's inner campaign again.
    What that ask costs, as the planner READ it and did not run it: an inner campaign's id hashes the seat's pin and
    the arm's edits, never the treatment (`spawn.py::inner_campaign_id`), so in a FRESH outer cycle (its own inner
    tree) the inner campaign is minted and run again, its target cells replaying where the tenant's archive holds
    them; in a RESUMED outer cycle the inner campaign already in its tree is found by that id and resumed
    (`spawn.py:259–272`), and `resolve_resume` refuses only a moved origin, floors, backend revision or cell identity
    (`mint.py:253,307`), never a moved treatment, so it continues on what it banked. Where script A's `levers`
    line holds at link 3, an existing L4 OUTER campaign is expected to resume with
    `defaults_drift`'s note naming `behaviour` and preflight's `InstrumentNovel` note. The lander confirms it on the
    desk (§ Lander's checks 3); this is what `potter/CLAUDE.md` calls voiding banked origins. **The paid re-ask is
    the operator's standing rule (a key move never defers a root), inside the day's cap.**
  - `initialization/mint.py::_numbered` (:371): a head-to-head arm's replicate number counts the standing campaigns
    on its digest, so the first arm of each optimizer minted after this landing is replicate 1 again, on replicate
    1's seed.
  - `evidence/head_to_head.py:545–547`: a campaign minted before the landing and one after are two arms, never
    pooled. Visible consequence: in a group that already holds an arm, the old and the new digest of ONE optimizer
    read as two arms and are CONTRASTED with each other (`_pairs(list(arms.values()))`), on one seed.
  - `head_to_head_price.py`: an optimizer's round price reads campaigns on its digest, so it reads unpriced until one
    exists on the new digest.
  - `pipeline_resolve.py::defaults_drift`: a resume of any existing campaign carries the drift note; it warns and
    never refuses. No resume diverges: `prompt_hashes` is what a resume diverges on, and it is unmoved.
  No target-cell archive key reads a treatment (`domain/treatment.py`: "no measurement key reads it"): **no banked
  target cell of any optimizer stops replaying.**
- **B (behaviour keys): all five fingerprints move; no decision and no request does.** A fingerprint hashes its
  straight run's decisions and requests, and by AST every statement of its member packages outside a function body or
  never reached (`docs/developer/offline-run.md` § Proving parity). Links 1 and 2 edit class bodies and module
  statements in every package (`name` declarations, `MEMBERS`, `steers`, `phase`, `Race(...)`), so the unrun half
  moves: at link 1 potter, and capo and capo-pobb only if `variation/members.py:168` changes; at link 2 all five. The
  trace half must not: **`gate.py --against <BASE>` reads `UNMOVED` on every leg, decisions and requests both, at
  links 1 and 2 and at the tip, and `derived UNMOVED` at the tip.** A leg reading moved stops the link, named: no
  optimizer's decision rule and no selection rule changes in this chain, and the operator is told before any does.
  Run `python scripts/gate.py --only offline-run` at links 1 and 2 and commit the regenerated
  `behaviour_keys.json` / `estimator_corpus.json` in that link's commit, so each prefix lands; name each fingerprint
  old → new (at <BASE>: capo-pobb `c45e1ecb6a488984`, potter `8943f49e4e252a76`; read the rest from the file).
  `estimator` and `world` are expected UNMOVED (the L4 leg's inner decisions and requests do not move; `estimator`
  moves only with a `levers` line at link 3, § T, named there); `--digests`,
  the L4 identity digests, moves with the fingerprints and is named.
  Decision 1's consequences: no manifest row, no landing key and no treatment moves for the races beyond the
  fingerprints above, and the holdout's `NODE_MEMBERS.table["minibatch_gate"]` keeps reading.
- **P (`SERVED_CONTRACT`): unmoved.** `python scripts/build_ts_types.py` at the tip leaves
  `webapp/lib/api/types.generated.ts` byte-equal. The open row's P move is `r10c`'s (Decision 3).

## Order
Census (no commit), then links 1 to 4, then link 5 if its WAITS-ON holds. Link 1 is a pure refactor under <BASE>'s
row-equals-name rule, proven by equals-main before link 2 lifts the rule. Link 5 is the tail with its own WAITS-ON
("r16 landed"), so links 1 to 4 are the landable prefix and `r10b` carries link 5 where it waits.

## Link 1 — potter addresses a member by its class, never by a row's name
**Decision.** Two things are spelled `"l1_generate"` today and are one string only because a row must carry its
member's name: the LIBRARY name (which member; potter's own layer vocabulary) and the ROW (where the bench files that
member's config, steer, audit, phase and overlay). After this link potter reaches a row only through the selection.
**Owns** (the planner's census; recount, and classify every hit of
`git grep -nE '"(l1_generate|l1_critique|l2_context|l3_plan|escalation|adaptive_queue|paired_election|pobb)"|\b(L1Generate|L1Critique|L2Context|L3Plan|Escalation|Mating)\.name\b' -- promptpotter/application/optimizers`):
- ROW addresses, each re-pointed to the row the selection holds for the member's class:
  `potter/members.py:261` (`knobs_of(Escalation.name, …)`), `:379`, `:490` (`OptimizerPhase(node=…)` in a class body:
  a member's phase names its own row, so it is read off the instance), `:383` and `:473` (`steers` keyed by a node
  name), `:400` (`Calls.levers(L1Generate.name)`), `:421` (`Steer.onto("l1_generate", …)`), `:475`
  (`steered_layout(L1Generate.name, …)`), `:662`, `:679` (`_fire_layer(ctx, L2 | L3, …)` hands the module's instance,
  not the roster's); `potter/escalation.py:255` (`ConfigOverrides(nodes={"l1_generate": …})`);
  `potter/behavior_checks.py:41,289` (`audit.nodes.get(…)`); `potter/dispatch/facade.py:185`
  (`steer.nodes.get("l1_generate")`); `potter/l1.py:106` (`recombination_offer`); `variation/members.py:168`
  (`written != [Mating.name]`).
- LIBRARY names, which stand: `potter/dispatch/layout.py::NODE_LAYOUTS`'s keys and every lookup by a layer
  (`layout.py:311,347,360`, `facade.py:152,414`, `injections/{catalogues,l1_failures,layer_state,registry}.py`,
  `schemas.py:409`, `l1.py:97,168,172`, `validators.py:216,220`), and `knobs.py:132`'s
  `recombination_host: Literal["l1_generate", "l2_context"]`, whose values name the hosting MEMBER
  (`members.py:262` compares it to the member's library name, never a row).
- The contract: `optimizer_contract.py::LlmNode.steers` becomes `Mapping[type, frozenset[str]]`, keyed by the steered
  member's class; its three readers resolve the class to its row through the roster
  (`optimizer_manifest.py::_steered_axes`, `_refuse_unheld_steers`, `steered_selection`), and
  `ManifestSelection.steered_axes` keeps returning rows. `steered_selection`'s `OptimizerOutputError` typing does not
  move (R21's open row reads it as precedent).
- The one accessor: `optimizer_contract.py::NodeContext.row(member: type) -> str`, "the row of the ONE roster member of
  that class", implemented in `bench/node_context.py` by `ManifestSelection.roster_one` (:415). A site holding the
  selection calls `roster_one` itself (add it to the `SelectedOptimizer` protocol if
  it is not there). No second accessor, no name passed down a call chain where the callee holds a context.
- The load holds what `roster_one` assumes: at <BASE> it is a bare tuple unpack, so a second `l1_generate` row would
  raise `ValueError: too many values to unpack`, at selection or lazily mid-round. Every class a member hands `row()`
  or `roster_one` is one it DECLARES (a `consults` or `steers` key), and the load refuses, by
  `_walk_refused` naming the member and the two rows (or that none holds it), a roster holding none or two of a class
  so addressed. Its docstring says the load already holds every consulted edge to one member: find that check in
  your census and widen it to `steers` keys and to two rows, one check, never a second beside it (if none exists,
  this is it). A member's own row is read off the instance; a row of a member no one addresses by class may repeat.
**Probes.** Before → after: `git grep -cE '\b(L1Generate|L2Context|L3Plan|Escalation|Mating)\.name\b' -- promptpotter`
7 (6 in `potter/members.py`, 1 in `variation/members.py`) → only the library-name comparisons you list in the commit body; `git grep -c 'onto("l1_generate"' -- promptpotter`
1 → 0; `git grep -c 'nodes={"l1_generate"' -- promptpotter` 1 → 0;
`git grep -cE 'nodes\.get\("l[12]_' -- promptpotter/application/optimizers/potter` 3 → 0.
**Proof.** Script A's bar; `gate.py --only offline-run`, then `gate.py --against <BASE>`: every leg `UNMOVED`; potter's
fingerprint old → new, each other built-in's old → new or "unmoved". **Keys:** L none, T potter's `behaviour` (and any
optimizer whose fingerprint moved), B as named.
**Stop-if.** A site needs a row where it holds neither a context nor a selection (a pure function under
`dispatch/injections/`): hand it the row from its caller that does, once; if that takes a new field on
`dispatch/bundle.py`'s bundle, that is the fix; if it would take a module global, stop and name the site. A class
handed to `row()` that no declaration of the calling member names: stop and name it, never a second declaration list.

## Link 2 — every member runs under its row's name; a race test names itself
**Decision.** A registered entry is a member under its library name; a row runs `entry.built(node, row.member_data)`,
that member under the row's name. One path for every member: `rewrite` stops being the exception.
**Owns.**
- `optimizer_contract.py`: `NodeMember.built(self, node: str, data: Mapping[str, Any] | None) -> NodeMember` (the
  default: this member under *node*'s name, refusing a row that states `member_data` for a member made of none, by
  the row's path) and `NodeMember.made_of: ClassVar[type[StrictModel] | None] = None`; `class RowBuilt` deleted
  (:508–516) with its holders: `optimizer_manifest.py:27,187,199`, `scripts/build_specs.py:19,92` (re-point to
  `made_of is not None`), and the comment at `domain/pipeline_manifest.py:64`. `NodeMember.name` is documented as "its row's name on a built member, its library name on
  the registered entry"; `_MemberShape.name` and `Registry` are untouched.
- `optimizer_manifest.py::row_members` (:185–208): the `elif node != entry.name …` refusal (:201–206) goes; every
  entry is built. The `entry.kind is not row.type` check stays until link 3.
- `optimizers/rewrite.py`: `DataRewrite` (:209–211) stays its own class, the `rewrite` entry, and the ONE class
  stating `made_of = RewriteData`; it loses only its private `built` path, now every member's default. `Rewrite`
  states none, so its subclasses (`CapoInit`, `GepaReflect`, `LeviSeed`, `LeviParadigmShift`, `LeviRefine`, the
  example's `Propose`) are made of no data with no reset anywhere. `Rewrite.made` and `.made.form` keep their names.
- Every member's class-level `name` becomes an instance-settable default, as `rewrite.py:135` already is. Take the
  list from the census command, never a count:
  `git grep -nE "^\s+name(: ClassVar\[str\]| = \")" -- promptpotter/application/optimizers examples` (it also prints
  `potter/dispatch/injections/registry.py:61`, which is no member and stands; the `Rewrite` subclasses and
  `race.py:742` spell theirs bare). `OperatorSeat` (`optimizer_contract.py:1014`) is no library entry and stands.
- `optimizers/race.py`: `Test.name: ClassVar[str]` (`PairedTTest` `paired_t`, `PBestTest` `pobb`, `BeatsBarTest`
  `minibatch_gate`); `Race.__init__(self, test)` reads it; the three `MEMBERS` tuples
  (`capo/members.py:320`, `gepa/members.py:270`, `potter/members.py:687`) say `Race(PairedTTest)` and so on. The
  hand copy of the test's declarations onto the instance (:87–89: `knobs`, `reads`, `sees`, `consults`,
  `abort_lenses`, `stop_disqualifies`) goes: `Race` declares each as a read-through property of its test, so the
  datum is read, never copied. Checked at <BASE>: `_MemberShape` validates `from_attributes` (`knobs`, `reads`,
  `sees`, `consults`), and the other two are read off the instance (`mask/tree_lens.py:41`,
  `runner/measure.py:220`), as the `Eliminator` protocol's properties (`optimizer_contract.py:869,873`).
  `tests/edges/test_optimizer_members.py:25–29` takes the `minibatch_gate` entry as an `Eliminator`,
  hands it to `BenchContext` and calls `.race(ctx, RoundSamples)`: all three keep working on the entry.
- `potter/members.py:684–687`: `L2`/`L3` are entries only; nothing fires or reads a module-level instance (link 1
  re-pointed `_fire_layer`).
- Any member holding per-instance state set in `__init__` or lazily: list each in the census; a built copy must not
  share a mutable with its entry.
- Docs: `examples/optimizer-plugin/README.md`, `docs/developer/node-standard.md:65`, `application/CLAUDE.md` where
  they say a row carries its member's name.
**Probes.** `git grep -c "one instance under its own name" -- promptpotter/application/optimizer_manifest.py` 1 → 0;
`git grep -cE "Race\(\"" -- promptpotter/*.py` 3 → 0; `git grep -c "class RowBuilt" -- promptpotter` 1 → 0;
`git grep -c "self.knobs, self.reads, self.sees = " -- promptpotter/application/optimizers/race.py` 1 → 0; script B
red → green (`potter-rows` selects, `potter-twice` refuses in link 1's words).
**Proof.** Script A's bar (`rows` an identity on every shipped optimizer); script B; `gate.py --only offline-run` and
`--against <BASE>`: every leg `UNMOVED`; `gate.py --only optimizer-plugin` green; `landing_key.json` `members`
byte-equal, read per entry (`git diff <BASE> -- promptpotter/infrastructure/landing_key.json` empty).
**Keys:** L none; T every built-in's `behaviour`; B all five fingerprints old → new.
**Stop-if.** A leg's decision moves: some read took a library name for a row (or the reverse); name the leg and the
field, fix the read once, and stop on a second miss. A reader takes one of the six race declarations off
`type(member)` rather than the member (a property reads as no value there): name it and stop.

## Link 3 — a manifest row that names its member states no `type`
**Decision 4.** Two types, each one shape; resolution is the one door.
**Owns.**
- `domain/pipeline_manifest.py`: the AUTHORED row (what `AUTHORED_MANIFEST` validates a file as) states `member` XOR
  `type`: a row naming a member states no `type` and is refused by its own validator if it
  does ("names its member, whose kind is its type: state `member` alone"); a row naming none states the `type` the
  bench runs (`measurement`, the check-in's `llm`). The RESOLVED row, `ManifestNode` as every reader holds it, keeps
  `type: NodeKind`, required. Name the two so neither reads as the other; a manifest of each (the authored file, the
  resolved `PipelineManifest`) follows its row. No `type: NodeKind | None`, anywhere. `CheckinPipelineManifest`
  (:139, a `PipelineManifest` whose one row names no member and states `type: llm`, `CHECKIN_MANIFEST` its only
  door) holds a row no resolution changes: leave it on the resolved type, unedited, unless its row's schema is
  shared with the authored one; say in the commit which it is.
- `optimizer_manifest.py`: resolution is the one door from an authored manifest to a resolved one, where the loader
  already has the registry: each member row's kind is `NODE_MEMBERS.get(member).kind`. `row_members`' kind check
  (:195–198) goes (there is no second statement to contradict); `_resolved`'s swap check (:833), `laid_over`
  (`pipeline_manifest.py:241`) and every other `.type` reader hold resolved rows, unchanged.
  `scripts/build_optimizer_schemas.py:22` reads through the same door.
- `infrastructure/data_root.py:151`: `OPTIMIZER_SHADOW` validates a stored manifest with the authored adapter, so
  the pinned `optimizer manifest` schema is the one shape and refuses `member` + `type` at that door too. Edit the
  line only if the adapter's name moves.
- The four whole shipped manifests' member rows (capo, gepa, levi, potter; `capo-pobb` is a switch and holds none)
  and `examples/optimizer-plugin/example/pipeline.yaml`'s lose their `type:` line, 36 in all; `score` / `l1_score` keep `type: measurement`. `docs/developer/node-standard.md` and the example README follow.
- `maintenance/steps.py`: `_kind_stated_once`, on `_ManifestLines` as `_members_named` (:1529) is: in every stored
  `optimizers/*/pipeline.yaml`, each row holding a `member` key loses its `type` line, counted; a row with no
  `member` stands; a switch file (no `nodes`) stands; a file the lines cannot be edited in refuses the landing, named.
  Pure: it reads no registry. **A stored row whose `type` contradicts its member** was refused at selection under
  the key the step leaves (`optimizer_manifest.py:195`) and starts selecting as its member's kind once the line
  goes: the step counts it APART and names it (file, row, the type it stated, its member's kind). It knows a kind
  from a frozen table of the library names that key shipped and their kinds, in the step, as `_MEMBER_ROW_TYPES` and
  `_REWRITES_BY_NAME` are; a row naming a member outside that table (a plugin's) is a third tally, "kind unread:
  no shipped member", never counted as agreeing.
**Probes.** `git grep -c "entry.kind is not row.type" -- promptpotter/application/optimizer_manifest.py` 1 → 0;
`git grep -cE "^    type: (llm|sampler|eliminator|selector|algorithm|controller)$" -- promptpotter/assets/optimizers examples/optimizer-plugin`
→ 0 (the check-in's manifest is outside those paths). `data_root`'s door, run before and after: through the adapter `OPTIMIZER_SHADOW` holds (`AUTHORED_MANIFEST` at
<BASE>, `data_root.py:38,151`), validate <BASE>'s shipped `capo/pipeline.yaml` as read (`git show
<BASE>:promptpotter/assets/optimizers/capo/pipeline.yaml`, every member row stating both): accepted at <BASE>,
refused after, in the authored row's words; `git grep -c "AUTHORED_MANIFEST" -- promptpotter/infrastructure/data_root.py`
2 → 2 or the new name's count, never a second adapter beside it.
**Proof.** Script A's bar, `manifest` and `levers` named equal or old → new (§ The keys T); the step homes walked
twice (the second walk counts
nothing); `gate.py --only optimizer-plugin`; `landing_key.json` moves `key` and `optimizer manifest`'s row, and
`check-in manifest`'s only if its row's pinned schema moved (name which); no other row.
**Keys:** L one step; T an install optimizer's digest (its manifest file is rewritten), and each built-in's
`manifest` and an L4 outer's `levers` only if script A shows them moved, named; B none expected (the loader's new
lines are run lines: if a fingerprint moves, name it).
**Stop-if.** A third `kinds` row moves; a reader must hold an authored row where it needs a kind (name it: it reads
through resolution, never a second fill); or the two types cannot be told apart without a flag on one model: stop and
name the reader, never one model of two shapes.

## Link 4 — a node's reply schema is its member's; no registry file
**Decision 5.** `ManifestSelection.resolved_schemas` keeps its name, keys and entries; its source is the member.
**Owns.**
- `optimizer_manifest.py`: `_schemas` (:786–792) and `_read_schemas` (:107–109) deleted; `_whole` and `_resolved`
  return the manifest alone (the swap's `schemas[key] = source_schemas[key]` copy, :838–839, goes: a swapped row
  brings its member); `_select` builds `{resolved_key(schema_family, schema_version): entry}` for each row whose member
  is an `LlmNode` declaring a `response_model` and whose config names a schema, the entry exactly what
  `scripts/build_optimizer_schemas.py::_entry` writes today (`fields`, `json_schema{name: <row>, strict, schema}`);
  that function moves here as the one builder and the script imports it for the check-in.
- A row whose config names a `schema_family` its member declares no model for is refused at selection in
  `pipeline_parsing.py::_registered`'s words (:232–241), by the same call (:419–420): nothing else in that file moves.
- `promptpotter/assets/optimizers/{capo,gepa,levi,potter}/resolved_schemas.json` deleted;
  `scripts/build_optimizer_schemas.py` writes the check-in's file alone (its `row_members` import and `_manifests`
  loop go); `scripts/build_release.py:124`'s `assets/optimizers/*/*.json` row goes (check `pyproject.toml`'s
  package-data for the same glob and name it in the report if it must move: that file is not yours).
- Docs: `docs/developer/stable-api.md:69`, `examples/optimizer-plugin/README.md:22–28`, `optimizer_contract.py:579`'s
  comment.
**Probes.** `git grep -c "resolved_schemas.json" -- promptpotter/application/optimizer_manifest.py` 2 → 0;
`git ls-files "promptpotter/assets/optimizers/*/resolved_schemas.json" | wc -l` 4 → 0.
**Proof.** Script A's `schemas` and `prompt_hashes` lines equal; script B selects with no registry file in its folder;
`gate.py --only optimizer-schemas` green; `scripts/smoke_wheel.py:101`'s `potter.resolved_schemas` still non-empty.
**Keys:** none.
**Stop-if.** A `schemas` or `prompt_hashes` line differs: the derived entry is not the committed one; name the key and
the differing path, and stop (a schema that moves re-keys potter's resume stamps).

## Link 5 — a connector states its recipe's keys; the parse reads one completed roster
**WAITS-ON (this link's own).** r16 landed: `git grep -c 'usd_sum' origin/release/next --
promptpotter/application/maintenance/landing.py` prints >= 1 after a fresh fetch. Met: rebase onto it first (see the
header). Not met: do not start; the chain ends on links 1 to 4 and `r10b` carries this link.
**Decision 6.** One roster of panel recipes, each row a `PanelRecipe` carrying its `Recipe`.
**Owns.**
- `connectors/protocol.py::PanelRecipe` (:68–73) gains what `Source.of` checks, a `domain/dataset_source.py::Recipe`
  (`keys`, `fetches`), required; `connectors/harbor.py:1463` states `harbor_tasks`'s
  (`("agent", "environment", "template", "fields", "task_prefix")`, `fetches=True`), the one hunk there.
- **The one roster**: every panel recipe by name, core's `repo_file` (`loaders.py:190`, stating its
  `Recipe(("path", "tasks"))`) and each registered connector's `panel_recipes`, completed once by
  `maintenance/landing.py::complete_registries` after `CONNECTORS.complete` (:123), refusing a name core or another
  connector holds, naming both (harbor always registers: `connectors/__init__.py::_builtins` imports every module of
  the package, and its optional import is `Connector.extra`'s, so a core-only install still parses a `harbor_tasks`
  definition). The parse and the loader both read it: `Source.of` (:66–88) takes a panel recipe's keys from its
  row's `Recipe`, raising `domain/kinds.py::RegistryIncompleteError` where it is read before completion;
  `loaders.py::builds_bank` (:267) and `build_panel` (:275) read the same roster, so :275's per-connector merge goes.
  The completed table sits at domain rank beside `Source` (as `domain/optimizer_state.py::STATE_KINDS` is completed
  from above), typed by what the parse reads off a row (its `Recipe`), so domain imports no connector. Reuse
  `KindTable`'s discipline; add no registry class if a small completed mapping on the module holds it.
- `domain/dataset_source.py::RECIPES` holds the three bank rows only (`rows`, `columns`, `table`, `BANK_RECIPES`'):
  five at <BASE>, three after; `repo_file` and `harbor_tasks` are stated once each, on their `PanelRecipe`.
- **Script C** (throwaway, `/tmp/r10_recipe.py`, never committed): register a stand-in connector whose
  `panel_recipes` holds one row of a new name with its `Recipe`, run `complete_registries`, and print that
  `Source.of` parses a section naming it and refuses one lacking a key the `Recipe` reads; then a second stand-in
  holding the same name, and print the refusal's words (it names both).
- Docs: `docs/operations/datasets.md:73`, `promptpotter/assets/datasets/CLAUDE.md:11`, `application/CLAUDE.md`
  § Registries complete at import.
**Probes.** `git grep -c '"harbor_tasks": Recipe' -- promptpotter/domain/dataset_source.py` 1 → 0;
`git grep -c "harbor" -- promptpotter/domain/dataset_source.py` → 0;
`git grep -c '"repo_file": Recipe' -- promptpotter/domain/dataset_source.py` 1 → 0;
`git grep -c "connector.panel_recipes" -- promptpotter/application/datasets/loaders.py` 1 → 0.
**Proof.** `gate.py --only definitions-open`; script C's printed lines; `tests/rules/test_dataset_source.py` and
`tests/edges/test_landing.py` green unedited; `landing_key.json` byte-equal. **Keys:** none (no leg reads harbor).
**Stop-if.** A process parses a `source:` before `complete_registries` ran (the lazy CLI `--help` path): name it; never
a fallback to core's rows. The roster cannot sit where both the parse and the loader read it without domain importing
a connector: stop and name the import, never a second table joined by name. `harbor.py` at your base differs from
<BASE> at :1463: take the line as it reads.

## Lander's checks (on the desk, before landing; never the runner's)
1. `python -m promptpotter land-data --dry-run` on a copy of the desk home, walked twice: link 3's step counts each
   stored `optimizers/*/pipeline.yaml` row it edited and refuses nothing; the second walk counts nothing. Its
   apart tallies (a row whose `type` contradicted its member; a plugin member's kind unread) are read by name: each
   such optimizer starts selecting at this landing, and the operator hears which.
2. Every optimizer the desk home serves still selects (`landing.py::check_every_treatment`, which the dry run runs):
   an install folder whose row binds a `schema_family` its member declares no model for now refuses by name.
3. T: per campaign whose dataset starts `promptpotter-self/`, its id and the count of inner trees under
   `<home>/.inner/<campaign>~*/` (the outer cycles whose banked cells are asked again), the command printed beside the
   number; "none" where there is none, never 0 for an unread store. Then, on a COPY of the desk home with the offline
   world or the smallest pinned family, confirm § The keys T's read-not-run claim before the operator resumes a real
   one: a resumed L4 outer cycle plans (no `config_drift`), notes the drift, and its first re-asked cell resumes its
   inner campaign rather than faulting. If it faults or strands, the landing waits on the operator. Where the report
   names a moved `levers` line (link 3), this resume is unread, not expected: read it here first. The re-ask is paid,
   inside the day's cap; every digest old → new, an install optimizer's too, is in the report.
4. The holdout diff of § Proof is empty. The two files shared with r16 are `maintenance/landing.py` and
   `connectors/harbor.py`, both link 5's alone: confirm link 5's commit sits on a base holding r16
   (`git grep -c 'usd_sum' -- promptpotter/application/maintenance/landing.py` >= 1 at its parent), `harbor.py`'s diff
   is the one `panel_recipes=` hunk and `landing.py`'s is `complete_registries` alone; an arc that stopped at link 4
   touches neither. `docs/developer/stable-api.md`'s diff is the :69 hunk alone (r24d's is § The event stream).
5. Brief the owed holdouts: the example plugin's leg with a member declaring its own `response_model` (row 4's
   re-test), a plugin connector declaring a new panel recipe whose definition parses (row 5's), and a leg whose rows
   differ from their members' names (row 2's). Rows 4 and 5 are marked closed in the ledger with "re-test owed as a
   holdout" until those legs exist.
6. File the ledger and CHANGELOG lines from the report (they are yours; the chain edited neither), and regenerate
   `BASELINE` and every generated file after the cherry-pick, never merging the arc's hunks of them.

## Report (`report.md`, pushed to `out/r10-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) script A's diff at every link;
(2) script B at links 2 to 4: `potter-rows`, `potter-twice`'s refusal in its words, and what the straight run did;
(3) equals-main per leg at links 1, 2 and the tip;
(4) the step walked twice, its three tallies; (5) `optimizer-plugin`, `optimizer-schemas`, `definitions-open`, and
`data_root`'s door probe; (6) link 5: its WAITS-ON's printed count, then script C or "waits on r16, `r10b`'s";
(7) any stopped link and
its green prefix. Then per link its commit, +added / −deleted under `promptpotter/` and in test code
(`git diff --shortstat`), `test_lines` and `test_facts` before → after, and its probes before → after; the landing key
old → new (link 3); each fingerprint old → new by link, every built-in's treatment digest old → new, `manifest` and
`levers` equal or old → new at link 3, `estimator` and `world` old → new or unmoved, `--digests` both
sides; a `BASELINE` raise with its reason; Decisions 1 to 6 as taken.
**Appendices (no limit):** "Rows closed", verbatim for the lander: each row's bold title and its closing or reworded
ledger text (rows 4 and 5 "closed, re-test owed as a holdout"; row 5 only if link 5 ran), and for the race row this
line restating its root, since the row's sketch was not followed: "each test declares its library name; three
entries of one `Race` class, which reads its test's declarations through". "Standing under R10": **A banked L1
variant reaches the browser untyped**, whole and untouched, chain `r10c`'s (WAITS-ON r10 and r24d landed); link 5,
`r10b`'s, where it waited; the three owed holdouts; R21's row **An inner seat's selection refusal is typed the
operator's**, untouched, R21's, chain `r21b`, after r10 and r02 land (`select_optimizer`,
`initialization/mint.py:112`, `inner/spawn.py`). "CHANGELOG", the lines below verbatim, cut to what landed.
"Symptoms"; then each moved `landing_key.json` row's old → new digest, script A's output at <BASE> and the tip, the
equals-main verdict per leg, the base sha with `git log -1 --format=%cd origin/main`, and the lander's checks as owed.

## CHANGELOG (`### Changed`, plain words; the lander files them under `[Unreleased]`)
- **An optimizer manifest may name its rows freely**: a row runs the library member its `member:` names under the
  row's own name, so one manifest can hold two rows of one member. A row that names a member no longer states a
  `type`; manifests you keep in your install are rewritten by the update. (Links 2, 3.)
- **An optimizer plugin's node can answer in its own structured reply**: the reply schema is read from the member that
  declares it, and the `resolved_schemas.json` files beside the shipped manifests are gone. (Link 4.)
- **A connector plugin declares its own `source:` recipe**: its keys are checked from the connector's declaration, where
  a recipe the core did not list was refused. (Link 5; only if it ran.)
- **Self-optimization runs ask their cells again after this update**: every optimizer's identity moves with the
  change, so a cell banked before it is not reused under its old key. Campaigns you already ran still resume, with a
  note that the optimizer changed since; the first head-to-head arm of each optimizer started after the update counts
  as replicate 1. (Links 1, 2. The lander words the resume claim once check 3 confirms it.)

## Symptoms demand
A smell you saw in a file the link owns is fixed there and named in that link's commit-body bullet "smells fixed"; one
that does not fit, and every smell in a file you do not own, is one line of the report's "Symptoms" appendix
(`file:line`, symptom, suspected root), never a ledger row (§ House rules 1). Seen by the planner, for your list:
`scripts/offline_run.py:2842` joins library-keyed `packages` by row name (the judge chain's);
`potter/resolved_schemas.json` held two entries no node read; `inner/tasks.py::_lever` dumps a manifest row under
`exclude_unset`, so a field's presence in a yaml file is part of an L4 outer's identity (r02's file).
