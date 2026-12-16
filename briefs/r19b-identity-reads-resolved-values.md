# r19b: an L4 lever and a prompt hash read a row's and a template's resolved values, so a field stated at its default is the identity of one that omits it

## House rules
**Model: Opus** (link B moves a treatment digest). **BASE: `<BASE>`** = the sha `git rev-parse origin/release/next`
prints after a fresh fetch, holding r10b and r24e and NOT r16b; record it and use the sha everywhere. Every
`file:line` below was read at tree `12924fa1095102f46218083e103c8f805a07ad07` (r10b and r24e on `818388667`):
recount each at your base. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test, no step, no judge hunk.** Each proof is a probe, a throwaway script printed in the report (never
   committed), `gate.py --changed`, `--digests` and the tip's `--against`.
2. **The only digest that may move is `treatment:potter`, at link B.** Any other moved digest, a moved landing key, or
   a moved decision or request on any leg is a failed proof.
3. The co-author line names the model you run as.
4. **`--against <REV>` builds the base's legs itself** (`scripts/gate.py:73-77`): no `/tmp/base` worktree and no
   `/tmp/hb` run, whatever `common.md` § Proof says.

**NOT LANDED:** `git grep -c "exclude_unset" origin/release/next -- promptpotter/application/inner/tasks.py` prints
2 and `git grep -c "prompt.model_dump(exclude_unset=True)" origin/release/next --
promptpotter/application/optimizer_manifest.py` prints 1. Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r19b <BASE>`; if `origin/wip/r19b` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r19b`, `arc/r19b`,
`out/r19b-report`. Commit as soon as a link's first edit compiles, push `wip/r19b` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes
read, `python scripts/gate.py --changed` green, one commit `type(scope): title` whose body names `r19b link X`,
`git push origin HEAD:refs/heads/wip/r19b`.

**WAITS-ON (content checks on a fresh fetch; either false: stop):**
- r02b landed: `git grep -c "_reclaim_forks_partial" origin/release/next -- promptpotter` prints nothing.
- r10b landed: `git grep -c "_resolved_row" origin/release/next -- promptpotter/application/optimizer_manifest.py`
  prints 3 (nothing before it).

**RUNS BESIDE (r10d, r24f, r24g, judge chains; r16c when its hold lifts). ONE named shared file:
`promptpotter/application/optimizer_manifest.py`, with r10d.** Your hunks there, and no other line: the prose roster
beside `ManifestSelection.treatment` and its one read (`:608`), the prompt dump (`:557`), and `running_prompt`'s
docstring clause (`:642`). r10b's `_read_manifest` and `_resolved_row` (`:99-118`) are read, never edited. You ship
no step, so `application/maintenance/steps.py` is not yours; you edit nothing under `webapp/`, `scripts/` or
`tests/`.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and generated files as `common.md`.

## ROOT IT CLOSES

**R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor**
(`docs/specs/code-debt-cleanup.md` § R19). This chain's part: **an identity reads resolved values, never which keys
a yaml spelled.**

Rows, each in or out:
- **"A field's presence in a yaml is part of an L4 outer's identity"** (R19's one row; r10b's report, Symptoms):
  **IN, closed whole by link A.** Its wording is corrected in the report: `_lever` feeds no key. Its one reader is
  the equality in `InnerCells.owners`, so presence falsely REFUSES a mixed panel; it keys nothing apart.
- **A prompt template's stated default is part of its prompt hash** (found by this brief's census, never filed):
  **IN, closed by link B; never file it.**
- **A panel's stated default reads as a moved panel, and the standing roster is filed as stated**
  (`infrastructure/store/campaign_store.py:688`, `:697`; found by the census): **OUT, to chain r19c** (root R19;
  WAITS-ON r19b, r16c and r10d landed, r16c itself waiting on r16b's fix; files
  `infrastructure/store/campaign_store.py`, `application/maintenance/steps.py`,
  `application/optimizer_manifest.py`, and the step home its judge chain commits). Its root is the stored record,
  not the comparison: the roster re-reads through its connector's model, so a stated-form file takes whatever
  defaults the code holds at the read, and a resolved-form launch beside a stated-form stored roster would bank a
  false `moved_panel` on every standing campaign. The mend is the resolved panel on disk and one step. Read from
  the code, not trialled. Row text in § Report, appendix "Rows to file".
- **A knob stated at its code default is part of a treatment digest** (`optimizer_manifest.py:599-611`; found by
  the census, measured): `Treatment.manifest` hashes each laid row's `config`, a `NodeCall` that dumps its set
  keys alone (`domain/pipeline_params.py:137`), beside the knobs it already resolves (`call_settings` `:400-405`,
  `_knobs` `:737-741`). **OUT, to chain r19c** (the same chain). Its mend re-shapes what every treatment hashes, so
  every optimizer's digest moves once, potter's a second time: the orchestrator names that before it is built, and
  this chain does not build it. Row text in the same appendix.

**The census of presence-keyed dumps** (`git grep -nE "exclude_unset|exclude_defaults" -- promptpotter`, 23 lines;
recount, and class any new hit by the rule below before link A):
- **IN:** `application/inner/tasks.py:267` (link A); `application/optimizer_manifest.py:557` (link B).
- **OUT to r19c:** `infrastructure/store/campaign_store.py:688`.
- **Not this root, a layer of a fold:** the dump is the stated keys of one layer, laid over what stands and
  re-validated, and every identity reads the validated whole (`config_map.py::measured_address` dumps the spec
  with no narrowing): `inner/tasks.py:154`, `inner/spawn.py:232`, `datasets/authored.py:174`,
  `datasets/ingest.py:92`, `domain/campaign_config.py:413`, `:459`, `:630`, `infrastructure/llm/model_catalogue.py:86`,
  `presentation/teleprompter.py:115`.
- **Not this root, what was sent:** a record or a reading of the keys an edit or a call named, where a key's
  presence is the fact (a `NodeCall` key laid is a key sent): `datasets/draft_patch.py:80`,
  `datasets/origin_resolve.py:187`, `application/free_tier.py:180`, `application/path_patch.py:98`,
  `domain/command_payloads.py:548`, `:603`, `domain/draft_edit.py:56`, `:143`.
- **Already presence-blind:** `domain/bank.py:46` and `domain/l4/cells.py:38` dump with `exclude_defaults` ("a
  default is one key spelled or not").
- **History:** `application/maintenance/steps.py:1902` is a landed step's translation.
The rule for a new hit: a dump is IN only where it is hashed or compared as it stands. A hit you class IN beyond the
two links is a cut (one line under "Rows to file", under R19), never built.
**The same channel in its other spelling** (`git grep -nE "model_fields_set|laid_keys\(" -- promptpotter`; recount,
and class any new hit by the same rule):
- a `NodeCall`, a `Budget` and a money patch are sparse documents whose set keys are the fact (a key laid is a key
  sent; an axis named is an axis capped), and their hits read them so, but for the one r19c takes
  (`Treatment.manifest`, above);
- `optimizer_manifest.py:107` (`_read_manifest`) and `:114` (`_resolved_row`) are carriers: they hand a manifest's
  and a row's presence forward on purpose, which is why Symptom 1 stands after r10b. After link A no reader of a
  row's presence stands (`git grep -nE "exclude_unset" -- promptpotter/application/inner/tasks.py` holds `:154`
  alone, a layer), so they key nothing. r10b's hunks, not edited.
**One layer is argued out by reading, not by trial:** `inner/spawn.py:232` lays a seat's stated keys, and the plan
it feeds is cut from the validated config; the origin hash was not read. The census settles it: build
`offline_run.py --straight --l4 smoke` twice in a scratch tree, the second time with one `inner_campaign` key of
the smoke panel stated at its `CampaignConfig` default (uncommitted), and print the outer's root cycle directory
both times (the glob of § The tip's proof). Equal: argued out, say so. Unequal: print each seat's key both times
(`source_pin.instrument` of the outer's banked samples, `tasks.py::ResolvedInnerPanel.samples`); only an unequal
seat key is `spawn.py:232`'s, and is a cut with its row under R19 for r19c; equal seat keys under an unequal root
are the outer's own stated panel, r19c's first row, named and not built.

**The file set (every file this chain may edit; any other is a cut):**
- link A: `promptpotter/application/inner/tasks.py`, `promptpotter/application/optimizer_manifest.py` (the roster
  and `:608`);
- link B: `promptpotter/application/optimizer_manifest.py` (`:557`, `:642`),
  `promptpotter/assets/optimizers/potter/pipeline.yaml` (five lines: `:206`, `:239`, `:254`, `:302`, `:331`).
Beside them `BASELINE` and regenerated files. Read, never edited: `domain/l4/cells.py`, `domain/pipeline_manifest.py`,
`domain/optimizer_template.py`, `application/bench/resume.py`, `tests/edges/test_inner_tasks.py`,
`tests/rules/test_spawn.py`. `docs/concepts/l4.md:46` cites `_lever` and stays true under link A.

## Symptoms (read at tree `12924fa1`)

1. `application/inner/tasks.py:267`: `_lever` dumps the manifest row `exclude_unset`, less `config`. A row's unset
   fields (`member_data`, `description`, `makes`, `optimizer`; `domain/pipeline_manifest.py:60-78`, `_RowFields`
   and `ManifestNode`) are then absent from one lever and `None` in another that spells them.
2. `domain/l4/cells.py:144-158`: `InnerCells.owners` is the lever's ONE reader (`git grep -n "\.levers\[" --
   promptpotter` prints `:152` alone). It refuses a panel whose two manifests declare one node "unlike". No hash,
   key or file reads `CellOptimizer.levers`.
3. The same lever holds the row's prose where a yaml states it, so two manifests that describe one node in other
   words are refused too, though `ManifestSelection.treatment` already reads a row "less its prose"
   (`optimizer_manifest.py:598-610`, the literal `{"description", "makes"}` at `:608`).
4. `application/optimizer_manifest.py:557`: `prompt_hashes` hashes `prompt.model_dump(exclude_unset=True)`. A
   template that states `thinking_style: ''` hashes apart from one that omits it, and both render one text.
   `running_prompt`'s docstring (`:642`) calls the template "set only where authored or edited".
5. What that hash reaches, so what link B moves for potter:
   - `Treatment.prompt_hashes` and so `Treatment.digest` (`domain/treatment.py`);
   - a seat's key (`inner/spawn.py:253`, `cell_key(..., plan.treatment.digest, ...)`), so its outer's bank and
     root cycle id;
   - a resume's per-round identity (`bench/resume.py:73-88`, the stored `closed_state.prompt_hashes`): under the
     default `on_divergence` (`domain/run_mode.py:22`, `HALT`) a plain `resume` of a campaign holding a closed
     round raises `ResumeDivergenceError` (`resume.py:177`), kind `optimizer_identity:` and the moved nodes, at
     its first banked round; `--on-divergence fork` forks there, `accept` runs on. A campaign with no closed round
     gets no divergence (`_stale_generation`, `resume.py:133`, returns `None` on an empty `prior`);
   - evidence arms (`evidence/read.py:685`, `SubjectCycle.arm_id`; `evidence/head_to_head.py:517`): campaigns
     minted before and after are two arms;
   - the round price prior (`head_to_head_price.py:108`): summed over campaigns of the equal digest, so there is
     none until new ones land;
   - the replicate count (`initialization/mint.py:373-377`): per digest, so it restarts beside standing campaigns.
6. Shipped today: `assets/optimizers/potter/pipeline.yaml` states `problem_description: ''` on four prompts and
   `thinking_style: ''` on one; capo's, gepa's and levi's templates state one field each and omit five.

## What the planner trialled (desk, scratch worktree of `818388667`, nothing committed)

- **Symptom 2, reproduced.** capo beside a twin whose `survival` row is re-validated with its four unset fields
  stated at their defaults: the two rows are equal as models, their levers differ, and `owners` raises "runs node
  'survival' of 'capo-twin' unlike an earlier cell's 'capo'". With link A's dump: one lever, no refusal. Over the
  five shipped optimizers, each of the 22 node-and-pair lever comparisons reads equal before and after.
- **Symptom 4, reproduced.** Every shipped template re-validated with its unset fields stated as `''`: equal
  render and equal `prompt_fields()`; unequal `exclude_unset` dump for the nine capo, gepa, levi and capo-pobb
  templates.
- **`--digests`, per form** (the critic read the same values on r10b's tree). Base: `treatment:potter
  283d96c52150a752`, capo `59b062d37b278ad1`, capo-pobb `18fa9f081d40af63`, gepa `2b99b32cae956b3b`, levi
  `490f28c1c5edaa9c`. Link A alone: all equal. Link B as `prompt.prompt_fields()`: potter → `b9df6d98f1c1b213`,
  the rest equal; with potter's five `''` lines deleted too: the same six lines. Link B as a whole
  `prompt.model_dump()` instead: potter equal, and capo, capo-pobb, gepa and levi all move.
- **The legs, links A and B together** (`offline_run.py --straight --l4 smoke`, six legs: the five straight and the
  nested; before the yaml deletion): on every leg `trace.json`, `derived.json` and the unzipped
  `derived-values.json.gz` are byte-equal to base. ONE content-cut id moves: the outer's root cycle
  (`cycle_c3703e035671` → `cycle_48ba98ef2631`), which hashes its seats' keys; the canon labels it, so no derived
  line shows it. Potter's own root cycle (`cycle_6b83e281b839`) and the eleven inner campaign ids are equal.
  `served.json` differs on every leg, capo's too, in timestamps, durations and the per-mint campaign suffix alone.
- **The second channel.** Potter selected with `optimization.nodes.l1_generate.config.n_variants_steer_cap: 3`
  (its code default) beside potter as shipped: equal knobs, unequal `Treatment.manifest`, unequal digest. This is
  the row r19c takes.
- **Keys.** `python scripts/build_specs.py` prints `landing_key.json` unchanged. The estimator is NOT proven by
  `--digests`, whose `estimator` line prints the committed keys file (`offline_run.py::BehaviourKeys.held()`): it
  is proven by the tip gate printing `unchanged` for the behaviour keys file. `tests/edges/test_inner_tasks.py`,
  `tests/rules/test_spawn.py`, `tests/edges/test_optimizer_manifest.py`, `tests/edges/test_wiring.py` and
  `tests/edges/test_landing_steps.py` pass unedited on both links.
- **Not trialled:** `gate.py --against`; `--l4 pin`, `l4-authored`, the forked and forked-resumed nested legs; the
  behaviour keys file under the yaml deletion; the prose roster as a name (the trial spelled the literal twice);
  an old potter home resumed under link B (its proof 3); a seat key under a panel that states a default (the
  census probe); link A alone on a leg.

## Link A [no key]. A lever is its row's resolved values, less its prose

**The decision.** `_lever` dumps the row whole, as `ManifestSelection.treatment` already does, less `config` (laid
beside it from `call_settings`) and less the row's prose. The prose roster is named ONCE, beside `treatment` in
`optimizer_manifest.py`, and both read it: `treatment`'s `"nodes": {"__all__": ...}` (`:608`) and `_lever`'s
`exclude`. Grep the name for a collision first. Nothing else in `_lever` moves; `tasks.py:154` stays (a layer).
**Owns:** `tasks.py::_lever` (holder `cell_optimizer`, `:256`; reader `cells.py:152`); the literal at
`optimizer_manifest.py:608` (no other holder: `git grep -n '"description", "makes"' -- promptpotter`).
**Probes:** `git grep -c "exclude_unset" -- promptpotter/application/inner/tasks.py` 2 → 1; `git grep -c
'"description", "makes"' -- promptpotter` 1 → 1 (the roster's own definition); `git grep -n "<the roster's name>" --
promptpotter` prints its definition and two reads.
**Proof:**
1. The throwaway of § trialled, first bullet, printed at base and at the link: `owners` refuses → one lever; a
   second twin that differs in `member_data` still refuses; a third that differs in `description` alone refuses
   at base and is one lever at the link. The 22 shipped comparisons equal both sides.
2. `python scripts/offline_run.py --digests` equal to base on every treatment line (the roster move leaves
   `Treatment.manifest` byte-equal).
3. `python scripts/gate.py --changed` green.
**Stop-if:** a digest moves (the roster changed what `treatment` excludes): stop, name it.
**Keys:** L, T, P, B unmoved. No leg's decisions, requests or ids move, by reading (`CellOptimizer` is a dataclass
and `levers` has the one reader); the tip's `--against <BASE>` is its proof, with link B's.

## Link B [T: `treatment:potter`]. A prompt hash reads the text its node runs

**The decision (the orchestrator's, final: a treatment move is routine here and is not held).** `prompt_hashes`
hashes `prompt.prompt_fields()` (`domain/optimizer_template.py:60`, the fields a render reads, non-empty, in render
order) in place of the `exclude_unset` dump. `running_prompt`'s docstring loses "set only where authored or
edited". Potter's five `''` template lines (`pipeline.yaml:206`, `:239`, `:254`, `:302`, `:331`) are deleted in the
same commit: they key nothing any more.
**Why this form and not a whole `model_dump()`:** a whole dump is presence-blind too, but it keys the model's field
roster, so a field the template model gains re-keys every optimizer though no text moved. `prompt_fields()` is the
text. This form moves potter alone; the whole dump would move the other four.
**Owns:** `ManifestSelection.prompt_hashes` (holders: `treatment` `:597`, `bench/cycle.py:343`,
`bench/resume.py:95`, `:144`, `runner/entry.py:105`; none edited).
**Probes:** `git grep -c "exclude_unset" -- promptpotter/application/optimizer_manifest.py` 1 → nothing; `git grep
-c "set only where authored" -- promptpotter` 1 → nothing; `git grep -cE "^    (problem_description|thinking_style):
''" -- promptpotter/assets/optimizers/potter/pipeline.yaml` 5 → nothing.
**Proof:**
1. The throwaway of § trialled, second bullet: per shipped template, the twin's hash unequal → equal (nine
   templates), and potter's four equal both sides.
2. `--digests`, read twice: after the code edit and after the yaml deletion. Both times `treatment:potter`
   `283d96c52150a752` → one new value (the planner read `b9df6d98f1c1b213`; report yours) and every other
   treatment line equal.
3. **What an old campaign gets, measured; ONE attempt.** No leg resumes a home another tree minted. At link A's
   commit build a potter campaign that holds at least one closed round, by the offline run's own door, in a kept
   `PROMPTPOTTER_HOME`; print its round files. Resume that campaign from link B's tree under the same home, plain,
   then once more with `--on-divergence fork`. Report each exact line or error, verbatim. Expected by reading:
   plain, `ResumeDivergenceError`, kind `optimizer_identity:` naming potter's four nodes, at the first banked
   round; with `fork`, a fork cut there. No closed round in the home, or no door that resumes a home another tree
   built: NOT RUN, say which; never edit a judge file for it and never try a second door.
4. **The CHANGELOG, checked against proof 3.** `CHANGELOG.md:20` reads "A campaign you already ran resumes with a
   note that its optimizer changed since". If proof 3's plain resume did anything else, name that line as false in
   the report, with what a user sees instead. You do not edit `CHANGELOG.md`.
**Stop-if:** (1) Proof 3: stop only where a campaign holding a closed round resumes with no divergence, or is
refused under another kind; the divergence itself, raised as an error, is the expected outcome. (2) A check
compares potter's old hash as a constant: name it and stop. A stored home under `tests/edges/step_homes/` holds
the four old hashes as data and is left. (3) `--digests` after the yaml deletion differs from before it: revert
the yaml hunk, keep the code edit, and say so.
**Keys:** T: `treatment:potter` and potter's four prompt hashes (`l1_generate`, `l1_critique`, `l2_context`,
`l3_plan`). With them, for potter alone: every seat key of a potter cell (`cell_key`) and the root cycle id of an
outer whose bank holds one, so a banked potter cell stops replaying; a standing campaign with a closed round
diverges on resume; campaigns before and after are two evidence arms; the round price prior starts empty; the
replicate count restarts. L, P, B unmoved. Legs: the nested legs mint their outer under a new root cycle id; no
decision, request or derived line moves on any leg.

## The tip's proof (once)

`python scripts/gate.py --py --web --against <BASE>` at the tip, covering both links: green, every leg `UNMOVED;
derived UNMOVED`, and the behaviour keys file printed `unchanged`. Beside it:
- `--digests` on both sides: `treatment:potter` alone differs;
- `python scripts/build_specs.py` prints the landing key unchanged;
- per nested leg, from the `leg <name> <home>` line the build prints, on both sides: the outer's root cycle,
  `<home>/potter/data/projects/default/campaigns/promptpotter-self.*/cycles/cycle_*`, which differs (the seat
  keys moved), and potter's own in a straight leg, `<home>/potter/data/projects/default/campaigns/*/cycles/cycle_*`,
  which does not;
- `git diff --stat <BASE> HEAD -- promptpotter tests webapp scripts` names `inner/tasks.py`,
  `optimizer_manifest.py` and potter's `pipeline.yaml` alone (a regenerated file apart).
**Stop-if:** (1) a leg's decisions or requests move, or a leg that runs no potter node reads moved: a defect, stop.
(2) A leg whose moved lines differ only in the outer's root cycle id or a seat key is the canon's gap, not this
chain's: no rebuild; report leg, file and both lines, push `wip/r19b`, stop. (3) The behaviour keys file reads
anything but `unchanged`: the yaml deletion moved a behaviour key; revert that hunk, re-run, and say so.

## Lander's checks

1. `git diff --stat <BASE> arc/r19b` names only the file set; `optimizer_manifest.py` is the one file r10d also
   edits, and this chain's hunks there are the four named.
2. **Link B moves `treatment:potter`, by design and with no step.** A stored hash cannot be translated: it is not
   a shape, and an edited prompt's old text is not on disk beside it. What follows, for potter alone, each in the
   CHANGELOG line and said to the operator with old → new digest:
   - a banked cell of a potter seat is measured again (its seat key moved);
   - a campaign holding a closed round does on resume what link B's proof 3 printed;
   - campaigns before and after are two arms in the evidence reads;
   - the round price prior for potter starts empty, and the replicate count restarts.
3. **Potter moves again at r19c** (`Treatment.manifest`). **No paid potter L4 run between r19b's and r19c's
   landings**: a cell banked there is paid for and voided.
4. `CHANGELOG.md:20`: if the report names it false against proof 3, reword it from the report's line.
5. The ledger (R19): strike its one row at this landing, with the wording corrected (a false refusal, no key);
   file r19c's two rows from the report under R19. Neither is this landing's product: both stand at `<BASE>`,
   and the census found them. No row is filed for the prompt hash (link B closes it).
6. **Lander only:** the planner's trial left six entries in the desk's leg store under a scratch tree's key; they
   match no committed tree.

## Report (`report.md` on `out/r19b-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha] [census: both greps,
hits classed, new hits; the `spawn.py:232` probe's two directories, and seat keys if unequal] [A probes] [A
throwaway: three twins, base → link] [A `--digests` equal] [B probes] [B throwaway: nine unequal → equal] [B
`--digests` twice: potter old → new, the rest equal] [B proof 3: the round files; the plain resume's line; the
fork's line; or NOT RUN and which] [B proof 4: `CHANGELOG.md:20` true or false] [tip `--against`: legs UNMOVED,
count; behaviour keys `unchanged`; the outer's root cycle and potter's own, both sides] [landing key unchanged]
[the tip's diff]. Then per link: the commit, +added/−deleted under `promptpotter/` and in test code; `test_lines`,
`test_facts` before → after (each unchanged); each probe before → after; key moves; decided in-run.
Appendices: **CHANGELOG lines** (a user's view: "a panel mixing two optimizers is no longer refused because one
manifest spells out a default the other leaves unsaid"; and one line, true to proof 3's run, saying what a user
sees when they resume a potter campaign started before this release, and that its cells are measured again);
**Proof scripts** (verbatim); **Rows closed** (bold titles); **Rows to file**, which holds these two under R19,
verbatim, and any cut:
"**A panel's stated default reads as a moved panel, and the standing roster is filed as stated**:
`infrastructure/store/campaign_store.py::write_resolved_run` files the panel `exclude_unset` and compares that
dump with the standing roster's, so a default spelled in a yaml banks a `moved_panel` though no seat moved, and a
roster re-read takes the defaults the code holds that day. Root: the record holds the panel's resolved values,
and one step re-files the stored ones. Chain r19c, WAITS-ON r19b, r16c and r10d landed. **Re-test:** a panel
re-launched with one default stated banks no `moved_panel`."
"**A knob stated at its code default is part of a treatment digest**:
`application/optimizer_manifest.py::ManifestSelection.treatment` hashes each laid row's `config` by its set keys
beside the knobs it resolves, so `optimization.nodes.l1_generate.config.n_variants_steer_cap: 3` is another
treatment than potter as shipped, under equal knobs. Root: the treatment hashes a row's call settings and its
resolved knobs, each once. Keys: T, every optimizer, once. Chain r19c. **Re-test:** the two selections have one
digest."; **Symptoms** (`file:line`, symptom, suspected root).
