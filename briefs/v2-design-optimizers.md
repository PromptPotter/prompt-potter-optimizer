# Design: an optimizer is yaml over one node library (tree `adfdae41d`, read-only pass, 2026-11-30)

**The one root.** The registry is keyed by manifest node name and each member class holds its name (`name: ClassVar[str]`, 32 under `optimizers/`), so **one class serves one node of one optimizer**. Every edge is then a class too (`consults: frozenset[type]`, `knobs_of(Escalation.name, …)`, slices one-writer per class). A generic node needs **kind ≠ instance**: the yaml node keeps its name (the instance), names a library `kind`, and wires its edges by instance name. That is the contract's "own big fix"; the four kinds below follow from it.

**A correction to the brief's falsifier (measured).** `treatment:<name>` cannot stay equal across any code move: `optimizer_manifest.py::behaviour_key` hashes `offline_run.py::unrun`, which keys each member file's module-level and unrun statements by **package-relative path + AST**. And `Treatment.manifest` hashes node names, `type`, config and every knob dump. So § 4 splits "equal" into what must be byte-equal (the trace) and what re-keys by a named part.

## 1. The node kinds

Roles stay the bench's (`optimizer_manifest.py::RoundPlan`: sampler, proposers, eliminator, measurement, selector, survivor, adapters, controller). Four kinds are shared by the optimizers; the statistics stay library functions (`scoring/paired.py::paired_mean_t`, `pobb.py::field_p_best`, `gepa::pareto_frequencies`, `levi::_lloyd`/`_calibrate`, `greedy_column_subset`).

**`race`** (MEASURE, eliminator). In: the live walks' taken rows (`race_protocol.py::View`), priors, an optional per-arm bar. Out: `Decision(stops, sends)`, one `Elimination` per stop, one replayable cut record, optional standing snapshot.

| Knob | capo | gepa | potter / capo-pobb | Real? |
|---|---|---|---|---|
| `test` | `paired_t` (`alpha`) | `beats_bar` (strict mean gain) | `p_best` (`epsilon`, `epsilon_floor`, `epsilon_stop`) | method |
| `against` | the racing field | the arm's own parent bar | field + parent prior | method |
| `keep` (cut once this many beat it; lock in at ≤ keep) | `survival.size` | – | – | method |
| `objective` | fitness less length penalty | objective | graded rows | method |
| `cut_means` | verdict | verdict | stopped (not a verdict) | method (today `stop_disqualifies`) |
| row policy (`row_choice`, `refit`, `shape`, `dispatch`, `read_order`) | random / per_candidate / batch | same | informative / per_decision / per_round / rolling / launch | method, already one policy (`row_policy.py::send_rows`) |

Accidental, goes: three `Race` subclasses, three record shapes, three ruling wordings, `BlockRace` + `next_block` (`send_rows` at random/per_candidate/batch sends the same slice, read off the code; the `Decision.rows` third field is `[U]`).
Replaces: `capo/members.py::PairedTCut` 102–121, `PairedTKnobs` 260–267, `_cell_objectives`…`_labels` 270–300, `PairedTRace` 303–401, `PairedT` 404–434 (189); `gepa/members.py::MinibatchTested` 118–127, `minibatch_improves` 249–256, `_GateRace` 259–333, `MinibatchGate` 336–350 (108); `scoring/race_protocol.py::next_block` 97–106, `BlockRace` 150–196 (57); `potter/members.py::PoBB` 316–338 (23). `potter/race.py` 190, `pobb.py` 199, `row_policy.py` 279 move to the toolkit whole: they are the generic race already (capo-pobb instances them by yaml `swap`).

**`panel`** (MEASURE, sampler). In: the search split, its own frozen keys. Out: `RoundSamples(cells, order, block_size)`.
Knobs: `held` (a frozen prefix: capo 30×10 blocks, gepa 50, levi 150), `subset` (none; levi `css` size 30 + three weights, chosen once on the seed round's rows), `fresh` (none; gepa 3 drawn at random per round), `block_size`. Real: all four. Accidental: three classes each re-deriving "first N in bank order, frozen".
Replaces: `capo::BlocksKnobs`/`Blocks` 205–257 (53); `gepa::ParetoSet` 51–53, `MinibatchKnobs`/`Minibatch` 135–186 (55); `levi::ProxyCssKnobs` 164–195, `ProxySelected` 215–225, `ProxyCss` 228–265 (81). Potter's `adaptive_queue` is a second sampler kind, not a `panel` value: its order reads the δ ruler and the parent's crowning cells (a different method, not a knob).

**`archive`** (SELECT, ranking selector). In: `MeasuredRound`, its `Archive` slice. Out: `Ranking(standing, arms, verdict_reason, ranked)`, the slice, optionally the next parent.
Knobs: `keep` = `all` (capo: mean over every cell read, earlier rounds included; `survival` trims) | `pareto_front` (gepa) | `niches` (levi: `centroids`, `cvt_samples`, `descriptors`, `lloyd_iterations`); `scored_on` = walked | held; `admits_partial` (capo true); `elects_on` (capo fitness, others composite); `next_parent` = none | `frequency` (gepa).
Replaces: `capo::PopulationKept` 123–143, `PopulationSelector` 636–687 (73); `gepa::ParetoScores` 56–60, `CandidateRefused` 130–132, `Pareto` 389–478 (98); `levi` slices 53–86, `MapElitesKnobs` 313–341, `MapElites` 379–461 (146). Potter's `paired_election` (`election.py` 281) is a second selector kind: one incumbent elected on paired readings returns a `Selection`, not a ranking.

**`rewrite`** (PROPOSE, llm proposer). In: parents, the node's yaml template, slots. Out: `Proposals` through `Children.child` / `.edit`.
Knobs: `proposes` (opens / adds / edits, today a ClassVar), `arms`, `parents` = origin | lineage parent | mated | archive `softmax` (levi `sampler_temperatures`, `n_inspirations`, `inspiration_drop`) | archive `cluster_reps` (levi `n_clusters`) | archive `next_parent` (gepa); `locus` = one | round_robin (gepa); `asks` = each | chain (levi_seed shows each seed the ones before); `parse` = `prompt_tag` | `fenced` | `list` (capo_init) | `schema` (potter's L1 wire); `rewrites` (exists); `shots` = none | random (capo_init).
**It rides the hub.** Today six `compile_prompt(` sites under capo/gepa/levi are a second prompt path, and the hub cannot serve them: it sits in `potter/dispatch/` behind the member fence (`gate.py::_MEMBER_FENCE`), its renderers take a per-node `PotterView`, and `injection_table()` asserts `l1_generate` facts. So: `bundle.py::signal`, `compose.py`, `facade.py::DispatchHub`, `injections/registry.py` move to the toolkit; the view gains a per-call **subject** (parents, scores, rows, idx, rng) set at each ask; each paper slot becomes one `@signal` renderer on the subject (`task_description`, `parent_prompt`, `mates`, `graded_examples`, `parent_failures`, `inspirations`, `representatives`, `parent_score`), filled by `fill`'s existing slot path (`template.slots() ∩ table`); `NODE_LAYOUTS` and the citable-mandatory assert become the node's yaml `layout` and a load check per manifest. No `caller_extras` carry a slot.
Replaces: `capo::init_prompt`…`mutation_prompt` 73–99, `CapoInitKnobs`…`CapoInit` 437–535, `_mated`/`CapoCrossover` 538–561, `CapoMutate` 591–611 (171); `gepa::ReflectionModules` 63–67, `_example`…`fenced` 82–115, `GepaReflect` 189–246 (97); `levi::_prompt`…`refine_prompt` 89–161, knobs 464–481 + 582–603, `LeviSeed` 484–509, `LeviParadigmShift` 512–579, `_softmax_pick`/`LeviRefine` 606–673 (275); `paper_templates.py` 105 folds in. Potter's `L1Generate` shell (`potter/members.py` 208–313) becomes an instance; `l1.py`, the wire schema and validators are its `parse: schema` library.

Existing library kinds, kept: `mating`, `locus_crossover`, `survival` (`variation/`), `pool` (`pools/`). Joining them: `shots` (`capo::mutate_shots`/`cross_shots`/`FewShot`/`ShotCrossover` 146–202 + 564–588, knob `move`: mutate | cross), `rejoin` (`capo::PopulationRejoin` 614–633). Potter-only library kinds, any manifest may instance: `adaptive_queue`, `paired_election`, `critique`, `steer` (l2/l3), `ladder`. **Honest size:** most of potter's ~7,000 lines IS node library (hub + signals ~3,900, L1 wire + validators ~1,600, ladder ~900); what goes is the shells, not that.

## 2. The yaml (end state; node names unchanged, they seed the RNG and stamp every decision)

```yaml
capo:   run_init [demo_pool: pool]
  default: blocks: panel {held: 300, block_size: 30}  ->  mating {offspring: 4, donor_from: population, tournament: 1}
    -> capo_crossover: rewrite {proposes: edits, parents: mated, parse: prompt_tag}   # slots task_description, mother, father
    -> shot_crossover: shots {move: cross} -> capo_mutate: rewrite {proposes: edits, parents: self} -> few_shot: shots {move: mutate, k_max: 5}
    -> population_rejoin: rejoin -> paired_t: race {test: paired_t, alpha: 0.2, against: field, keep: @survival.size,
         objective: {length_penalty: @capo_init.length_penalty}, cut_means: verdict, row_choice: random, shape: per_candidate, dispatch: batch}
    -> score -> population: archive {keep: all, scored_on: walked, admits_partial: true, elects_on: fitness} -> survival {size: 10}
  initial_population (before_default): capo_init: rewrite {proposes: opens, parents: origin, arms: 10, parse: list, shots: random, k_max: 5, length_penalty: 0.05}
capo-pobb: extends capo; swap paired_t -> pobb: race {test: p_best, ...}        # unchanged: the proof a node is already yaml-instanced
gepa:   default: minibatch: panel {held: 50, fresh: 3, block_size: 3}
    -> gepa_reflect: rewrite {proposes: opens, arms: 1, parents: @pareto.next_parent, locus: round_robin, parse: fenced, emits: bar}
    -> minibatch_gate: race {test: beats_bar, against: bar, cut_means: verdict, row policy as capo} -> score
    -> pareto: archive {keep: pareto_front, scored_on: held, admits_partial: false, elects_on: composite, next_parent: frequency}
levi:   default: proxy_css: panel {held: 150, subset: css, size: 30, rank_weight: 0.5, separation_weight: 0.5, redundancy_weight: 0.15}
    -> levi_refine: rewrite {proposes: opens, arms: 9, parents: {archive: map_elites, pick: softmax, temperatures: [0.3, 0.7, 1.0, 1.2]},
         n_inspirations: 1, inspiration_drop: 0.2, feedback_failures: 3, failure_below: 1.0}
    -> levi_paradigm_shift: rewrite {proposes: adds, arms: 1, parents: {archive: map_elites, pick: cluster_reps, n_clusters: 3}} -> score
    -> map_elites: archive {keep: niches, centroids: 50, cvt_samples: 5000, descriptors: [...], lloyd_iterations: 100, scored_on: held}
  initial_population (alone): levi_seed: rewrite {proposes: opens, arms: 4, parents: origin, asks: chain}   # template levi_paradigm_shift/1
potter: run_init [block_pool: pool, demo_pool: pool]
  default: adaptive_queue {as today} -> l1_generate: rewrite {proposes: opens, arms: n_variants, parents: parent, parse: schema,
         layout: {floor, mandatory, possible}, ...today's knobs} -> mating -> locus_crossover
    -> pobb: race {test: p_best, epsilon: 0.05, against: field_and_parent, cut_means: stopped, row_choice: informative, refit: per_decision,
         shape: per_round, dispatch: rolling, read_order: launch} -> l1_score -> paired_election {as today}
    -> l1_critique: critique -> escalation: ladder {fires: [l2_context: steer, l3_plan: steer], ...patiences}
```

Nothing needs Python of its own: every node names a library kind; every edge (`@survival.size`, `archive: map_elites`, `emits: bar`) is an instance name the load closes (`_open_edges`); every prompt slot is a registered signal, refused at `new` otherwise (`unknown_slots`). `levi_paradigm_shift.interval` goes: it only derived `levi_refine`'s arms (`interval - 1`).

## 3. The contract a third party writes

**yaml alone**, when the kinds suffice: one `pipeline.yaml` (nodes, `kind`, config, walks, `resolved_prompts`). **Plus one node file as a PR** when a kind or a knob value is missing:
- **the node**: `optimizers/<kind>.py`, one class: its role Protocol, a `Knobs` `StrictModel` (each field `Annotated[T, Knob(Estimand…)]`, no default), the `CycleRead`s it `sees`, the slice kinds it holds. It reads everything through `NodeContext`; it names no other node.
- **its registry row**: none written by hand; the kinds package is walked as `injection_table()` walks renderers (`shared/named_rows.py::walked`), so a hand list cannot drop it.
- **its knobs' schema**: the `Knobs` model is the schema (served generically; `_validate` already refuses a defaulted knob). A new value on an existing knob is one `Literal` member plus its branch.
- **its test**: one manifest fixture using the kind, run by `scripts/offline_run.py --optimizer <fixture>`; the PR shows `--against <base home>` UNMOVED for all five built-ins (a new kind file no roster names enters no fingerprint) and commits the fixture's key.

**What today's contract asks that the new one does not** (`examples/optimizer-plugin/README.md`): a `pyproject.toml` entry point **per node**; a member class per manifest node carrying `name`, `kind`, `sees`, `reads`, `writes`, `consults`, `draws`; a `prompts.py` filling templates by hand; a `StateSlice` and a `Replayed` class per decision; `ManifestDir`; a hand-built race or selector to reuse an idea a built-in already has (the fence bars importing another optimizer's package: `optimizers\.potter` imports from capo/gepa/levi = 0).

## 4. The falsifier

Per link, on the offline world (`python scripts/offline_run.py`, then `--against <the home run on the link's base>`):
- **Byte-equal, every link:** each leg prints `UNMOVED; derived UNMOVED`: `capo`, `capo-pobb`, `gepa`, `levi`, `potter`, their nested legs (`resumed`, `crossed`, `crossed-resumed`, `crossed-l2`, `skipped`, `skipped-resumed`, `pressed`, `warm`, `unhealed`, `l4`; names off the script's constants, the full set per optimizer `[U]`), and the `--controlled` arms. That is `BehaviourTrace.moved`: `decisions` (rounds, ledger, race standings, harness call counts), `requests`, `inner_requests`. The in-run MOVED/UNMOVED lines (crossover resume, skip twin, press, foreign campaign) stay UNMOVED.
- **`estimator`: equal through every link** (it hashes potter's inner decisions and inner requests only). `[U]` if an inner ledger stamps the treatment digest it moves at each re-key; then it is named with them.
- **`treatment:*`: re-keyed, by a named part.** Links 1–5 move `Treatment.behaviour` alone (`unrun`, the file moves); `prompt_hashes` and `manifest` stay equal because no yaml changes. Link 6 moves `manifest` once (the `kind` key and knob moves). Each link commits `assets/behaviour_keys.json` and names old → new in its body. Printing the three parts apart needs a 3-line probe on `selected.treatment(...)` `[U: no verb prints them]`.

Where a rewrite risks a call or a draw, and what holds it:
1. **RNG seed.** `node_context.py::BenchReplay.rng` seeds `run_seed:round:{member.name}{tag}`; `decide` stamps `node=member.name`; `StopSignal.check_name` is the node. Hold: the instance name is the yaml node name, unchanged; link 1 moves the 8 `_member.name` reads to the instance.
2. **Race iteration order.** `PairedTRace.cut` walks `view.walks` in order and files one `RaceSnapshot` per tested arm; gepa files none; PoBB's θ draws are seeded by `len(cells)` with the arm last. Hold: a `test` row returns stops and its snapshots in today's order; snapshot presence is per `test` until link 7.
3. **gepa's bar.** The parent's minibatch is measured inside `GepaReflect.propose`, before the ask. Hold: `rewrite`'s `emits: bar` keeps that read where it is (slice kind `minibatch_bars` kept); the race only reads it.
4. **levi's draws.** One `rng(f":{idx}")` per refinement: temperature, softmax pick, drop, inspirations, then the failures sample inside the prompt builder. Hold: the subject carries that rng; `parent_failures` is its only later draw, rendered once. `_generator` (numpy) keeps its seed source `[U]`.
5. **capo_init's draws.** `rng.sample(instructions)`, then per child `randint` + `sample` for shots, in creation order. Hold: `shots: random` draws inside `rewrite`'s child loop, same order.
6. **Call identity.** The fake answers by call index: `ask_each({i: …})` against chained `ask(prompt, i)`. Hold: knob `asks`, idx assigned as today.
7. **Request bytes through the hub.** A slot's text is `_joined` items; untrusted runs are fenced by `compose.py` with the same `fence_untrusted`. gepa's examples are one untrusted item; levi's `## Failures` + fence + blank line is a trusted head and an untrusted body. Separator and trailing bytes `[U]`: where they cannot match, the static head moves into the yaml template (requests equal, `prompt_hashes` re-keyed, named).
8. **A paper node's call record.** `fill` returns an `InjectionBreakdown`; if the call record files it, `decisions.ledger.optimizer_calls` moves for capo/gepa/levi `[U]`. That is a state newly reported, declared in link 5's body, never silenced.
9. **Lever resolution.** `LayoutNode.resolved_levers` adds a layout to a node's levers, which `_node_digest` hashes. Hold: a node declaring no `layout` resolves no lever.

## 5. The chain (each link one commit, gate-green, § 4's check; estimates from the defs that go, statistics kept)

| # | Link | Goes | Owns | Done when (`git grep -cE`, today → 0) | Lines |
|---|---|---|---|---|---|
| 1 | **race**: one `Race` instanced as `paired_t`, `minibatch_gate`, `pobb`; yaml untouched (each instance carries its `test` and that test's knobs model) | § 1 `race` list | new `optimizers/race.py`, `optimizers/row_policy.py`; `potter/{race,pobb,row_policy}.py` (moved); capo, gepa, potter `members.py`; `scoring/race_protocol.py`; `bench/node_context.py` | `"BlockRace\|next_block" -- promptpotter scripts` 10 → 0; `"class (PairedTRace\|_GateRace\|PoBBRace)\|class (PairedT\|MinibatchGate\|PoBB)\("` 6 → 0 | +150 / −377 |
| 2 | **panel** | § 1 `panel` list | new `optimizers/panel.py`; capo, gepa, levi `members.py` | `"class (Blocks\|Minibatch\|ProxyCss)\("` 3 → 0 | +120 / −189 |
| 3 | **archive** | § 1 `archive` list | new `optimizers/archive.py`; capo, gepa, levi `members.py` | `"class (PopulationSelector\|Pareto\|MapElites)\("` 3 → 0 | +260 / −317 |
| 4 | **hub out of potter**: toolkit hub, per-call subject, layouts in yaml-shaped data | `layout.py::NODE_LAYOUTS` (30 refs), `registry.py` l1 assert, `PotterView` as the hub's argument type | `potter/dispatch/**` → `optimizers/dispatch/**`; `gate.py::_MEMBER_FENCE` | `"optimizers\.potter\.dispatch" -- promptpotter` 47 → 0 | +60 / −100 |
| 5 | **rewrite**: paper proposers on the hub; `shots`, `rejoin` join `variation/` | § 1 `rewrite` list, `paper_templates.py`, capo shots defs | new `optimizers/rewrite.py`, `dispatch/injections/paper.py`; capo, gepa, levi `members.py` (emptied, deleted); `variation/members.py` | `"compile_prompt\(" -- promptpotter/application/optimizers` 6 → 0; `ls optimizers/{capo,gepa,levi}` gone | +400 / −750 |
| 6 | **the contract**: `kind` in yaml, registry by kind, edges by instance, fingerprint follows the roster's kind files, potter's shells become instances, the example plugin becomes yaml | `consults` (22), `name: ClassVar[str]` (32), `optimizers/__init__.py::member_package_dir`/`builtin_members`/`BUILTIN_PACKAGES` (9), `NODE_MEMBERS.get/.table` by name (29), `potter/members.py` shells, the per-node entry-point group | `optimizer_contract.py`, `optimizer_manifest.py`, `optimizers/__init__.py`, `assets/optimizers/*/pipeline.yaml`, `scripts/offline_run.py::unrun`, `examples/optimizer-plugin/**`, `potter/members.py` | `"consults" -- promptpotter` 22 → 0; `"name: ClassVar\[str\]" -- promptpotter/application/optimizers` 32 → 0; `"member_package_dir\|BUILTIN_PACKAGES" -- promptpotter scripts` 6 → 0 | +250 / −600 |
| 7 | **names** (fork 3): record and slice kinds to the generic names (`paired_t_cut`, `minibatch_gate`, `elimination_cut` → one; `capo_objective`, `pareto_*`, `elite_archive` → `archive`) | the kept kind strings | the three kind files | `"kind=\"(paired_t_cut\|minibatch_gate\|elimination_cut)\"" -- promptpotter` 3 → 0 | +0 / −60 |

Total ≈ +1,240 / −2,390. Links 2 and 3 are disjoint from each other only by def, not by file (capo, gepa, levi `members.py`): they run as a chain, 1 → 2 → 3 → 4 → 5 → 6 → 7. Link 7 moves `decisions` by design and wipes run data (no reader of two shapes).

## 6. Forks for the operator

1. **"Digests equal" cannot hold for `treatment:*`.** Accept the per-link invariant of § 4 (trace byte-equal, `estimator` equal, treatment re-keyed by a named part), and land the chain together so banked origins are voided once. **Recommend: accept.** The alternative freezes every member file where it is.
2. **Race first, or rewrite first.** By the defs, `rewrite` removes more (≈ −350 against ≈ −227). **Recommend: race first, as briefed:** it needs no hub move and proves instance ≠ class on the smallest surface.
3. **Link 7, the generic record names.** It moves decisions and wipes run data for a naming gain. **Recommend: do it, last, alone**; a generic node filing `paired_t_cut` is a name that stopped describing its contents.
4. **One parent-picking node.** gepa picks in the selector, levi in the proposer, capo and potter in `mating`. Folding all into `mating` moves gepa's and levi's draws (seed is the node name). **Recommend: not in this chain**; the knob stays where the draw is today, and the fold is its own ablation-bearing change.
5. **Potter-only kinds.** `adaptive_queue`, `paired_election`, `ladder`, `critique`, `steer` stay kinds of their own. **Recommend: yes**; folding them into `panel` / `archive` would be an enum hiding a class.
6. **Where a third party's yaml lives.** Today a manifest needs a Python package for its entry point. **Recommend:** a manifest directory under the workspace is read as a dataset's is, and the entry-point group stays for node kinds alone.
7. **Paper-node calls gain an injection breakdown on their call record** (§ 4 risk 8) `[U]`. **Recommend: accept the declared move**; the alternative is a hub path that reports nothing.
