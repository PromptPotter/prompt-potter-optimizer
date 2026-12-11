# fork-ask: a cut takes one ask; the arm it resolved to stand on is the mint's own field

**BASE:** `8a8925e17` (release/next `4b0b7c78a` plus the window-c / knobs-model-4 landing; base on it once it is
`origin/release/next`). Every file:line and count was read there; recount at BASE. `common.md` binds you; where it
differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote; a file it
cannot translate refuses the landing, named; NEVER a wipe (operator, 12-04). `gate.py --against` takes a revision.
**Keys:** potter `8a4054bdd07e414c` MOVES in link 2, by `escalation.py`'s AST alone (`offline_run.py::unrun` :2135
keys potter's straight leg; whether it runs `rebase_request` is read, not run: either way the scope's bound
names key, and `ForkSpec` joins them): **no potter leg's
requests or decisions move, the REBASED leg's (:2483) included; one that does is a bug, never a regeneration.** The
lander regenerates it once, in the merged potter-key landing with your sibling chains: report old → new and its
cause apart. UNMOVED: capo `a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi
`0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`, `WORLD` `5` (`domain/fork.py` is no toolkit file, `_toolkit`
:2130). **Landing key `973c27ee2973b68d` MOVES in link 1** (`CycleMintedRecord` is a `RECORDS` kind under
`file_kinds.py::LEDGER`; `build_specs.py::derived_landing_key` :85 hashes its shape): one step, below.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `code-debt-cleanup.md:497–501` (**A cut's ask is spelled beside its resolved edge**): `RebaseRequest` and
  `ForkSpec` both spell `trigger, reason, issued_by`; `cut_fork` and `cut_run_fork` take them as three kwargs,
  because `ForkSpec` also holds `from_candidate`, which only the cut can resolve (`bench/fork.py::fork_edge`).
- A mint already files what its cut resolved beside what was asked (`parent`, `forked_at_offset`, `cut_round`,
  `lineage.py:108–112`); the arm is the one resolved fact filed inside the ask.

## Where the plan is wrong
- **"One fork kind" is two pairs, in two rows, decided in two places:**
  - WHO ASKED A CUT: the trio, spelled by three askers (`bench/fork.py::cut_operator_fork` :270–284, an operator's;
    `bench/resume.py::_branch` :196–202, a divergence's; `escalation.py::rebase_request` :251–260 through
    `runner/entry.py::_cut_rebase_fork` :204–209, a layer's) and frozen with the edge at `cut_fork` :171–172.
    **This chain.**
  - WHAT THE FORK STARTS ON: `command_payloads.py::ForkStart` (:342, the wire) into `lineage.py::CycleStart`
    (:33, the mint's), decided at `commands/launching.py::fork_start` (:106–141) and
    `bench/fork.py::operator_start` (:246–263). **Not this chain: you edit neither class nor either def.**
- **"It deletes `ForkStart`" and "a wipe of `cycle_minted`" are the second pair's** (rows :491–496, :1177–1179),
  and those two rows name two different roots. Row :491's (the mint files the start AS ASKED) has no translator:
  an old line holds no `ParamIntent` rows nor the served menu they were drawn on (`narrowing_of`,
  `pipeline_schema.py:972`, keeps only what differs from it, then `declare_steered_values` folds the steer in), no
  null clear where no walked candidate was named (`operator_start` :250–255 lays `cleared` in that branch alone),
  and not which `origin_prompts` were sent (:251 merges the arm's). That is the operator's word: § Next pass 1.
- **The first pair's reshape is a pure field move:** every filed fork line holds `fork.from_candidate`
  (`_fork_is_whole`, `lineage.py:118–123`; `ForkSpec.from_candidate` has no default). Nothing is derived.
- **carriers-go fenced `RebaseRequest` ("keeps its name and keywords")** to hold potter's key. This chain is the
  one that moves them; the name stays.
- **No subclass to dodge the key:** `RebaseRequest(ForkSpec)` would keep `escalation.py` byte-equal and file a
  request as an ask. A request HOLDS an ask.
- `domain/CLAUDE.md:7` is stale at BASE (`ForkSpec.keep_rounds`: 0 hits) and its probe (`ForkSpec\(` ≤ 2) breaks
  in link 2, where each asker builds one: rewrite the line and its probe in link 2's commit.

## Links (one commit each)
**Doors:** an operator's fork enters at `launching.py::fork_cycle` from all five entry points; a rebase and a
divergence are in-run (`entry.py::_run_line`, `resume.py`). No route moves. Served: `CycleDeep.from_candidate`
(`hierarchy.py:225`, an address string) stays; `ForkSpec` is in no generated file (0 in openapi, asyncapi,
`types.generated.ts`). Regenerate specs and types: the one diff expected is the `cycle_minted` record's schema.

### 1. The edge is the mint's: `from_candidate` leaves `ForkSpec` [landing key, ONE step; no behaviour key]
- **Wrong:** `ForkSpec` (`domain/fork.py:121–130`) holds an ask and a resolution, so nothing can hand one to the
  cut: `cut_fork` rebuilds it from its three fields once `fork_edge` answers (`bench/fork.py:171–172`).
- **The decision:** `CycleMintedRecord.from_candidate: RoundArm | None`, beside `cut_round`, a fifth part of
  `_fork_is_whole`. `ForkSpec` is `trigger`, `reason`, `issued_by` and `direction`. `CycleIndex` carries the
  field as it carries the mint's other four (`cycle_index.py:57–61`, `cycle_state.py:1013–1016`).
- **The step:** `Step("973c27ee2973b68d", <regenerated>, "fork-ask: a fork's edge is its mint's", …)` through
  `_mend_lines(tree, "cycle_events.jsonl", …)` (:140): a `cycle_minted` line whose `fork` is not null gets
  `line["from_candidate"] = line["fork"].pop("from_candidate")`; one whose `fork` holds none raises
  `StepRefusedError(ledger, …)`; a root's line stands. `_mend_ledgers` reads a fork's first line as its mint
  (:102, :108): unchanged. `index.json` is derived (`campaign_store.py:92–95`) and refolds: confirm no
  `data_root.py::KINDS` row hashes `CycleIndex`; if one does, the same step carries it. Facts in
  `tests/edges/test_landing_steps.py`: a carried fork, a refused one, a root untouched. If a sibling's step lands
  first the lander re-chains your `from` key: name both keys in the report.
- **First, prove (else a Symptom):** `CycleIndex.stood_below` :81–83 never reaches :83, since a fork's
  `cut_round` is never null (`_fork_is_whole`). Delete the branch and its half of the docstring.
- **Holders:** `domain/fork.py:121–130`; `records/lineage.py:103–123`; `bench/fork.py:47–77, 126–136, 171–175`;
  `cycle_index.py:57–61, 77–88`; `cycle_state.py:134–136, 1013–1016`; `origin.py:193–198`;
  `hierarchy_subtree.py:511–514`; `tests/edges/test_fork.py:197`, `test_rewind.py:136`,
  `test_store_writes.py:46–50, 109–124`; `steps.py::STEPS`, `landing_key.json`, the regenerated specs.
- **Probe:** `git grep -cE "fork\.from_candidate" -- 'promptpotter/*.py' 'tests/*.py'` 5 in 5 → 0;
  `git grep -c from_candidate -- promptpotter/domain/fork.py` 1 → 0; `land-data --dry-run` on a copied BASE
  home holding one fork names its carried line.

### 2. A cut takes one ask [potter key, by AST; no step]
- **Wrong:** the trio is declared four times (`RebaseRequest` `fork.py:138–140`, `ForkSpec` :122–124,
  `cut_fork` `bench/fork.py:144–146`, `cut_run_fork` :183–185) and spread by hand at three askers.
- **The decision:** `cut_fork(stores, parent, fork_from_round, ask, *, named, start)` and `cut_run_fork` alike,
  `ask` a `ForkSpec`, filed as given. `RebaseRequest.ask: ForkSpec` replaces its three fields; its
  `fork_from_round`, `config_overrides` and `hangs_from` stay (where to cut and on what, never who asked).
  `rebase_request` builds the ask it already words (:230–231). `cut_operator_fork`'s signature stays, so
  `stages.py::LaunchRequest.stand` (:215), `scripts/offline_run.py:532` and its callers in six test files are
  untouched.
- **Faithful means:** every filed `reason` and `issued_by` byte-equal (the operator's two default reasons
  :275–280, `resume_divergence:{kind}`, `{layer_id} fork_proposal`, `Principal(f"{layer_id}/round_{n}", …)`),
  and `_sibling_id` (:89–93) hashes the same values.
- **Holders:** `domain/fork.py:133–152`; `bench/fork.py:89–93, 139–224, 266–284`; `bench/resume.py:193–202`;
  `runner/entry.py:191–216` (`_cut_rebase_fork` alone); `optimizers/potter/escalation.py:18, 223–260`;
  `tests/edges/test_run_bill.py:209–214`; `domain/CLAUDE.md:7`. `members.py:542–597`, `domain/stop.py:22, 43`
  and `test_escalation.py:240, 264` read the request whole or its `hangs_from`: no edit.
- **Probe:** `git grep -cE "^    (trigger: ForkTrigger|reason: str|issued_by: Principal),?$" --
  promptpotter/application/bench/fork.py promptpotter/domain/fork.py` 12 (6 + 6) → 3 (`ForkSpec`'s own);
  the row's re-test: `cut_fork` takes one ask value; potter's key old → new with every leg's requests equal.

## Owns
The defs and holders above. **Shared files** (edit only your defs):
- `runner/entry.py`: yours `_cut_rebase_fork` (:191–216). `opening-exit` has `_start` and `run_job` (:332–359).
- `domain/fork.py`: yours `ForkSpec`, `RebaseRequest`. `ConfigOverrides`, `ForkRemainder`, `ForkDecline` stand.
- `bench/fork.py`: yours `_fork_sibling_setup`, `_sibling_id`, `rebased_detail`, `cut_fork`, `cut_run_fork`,
  `cut_operator_fork`. In `cut_run_fork` the job, claim and `land_job` lines (:194–223) are `opening-exit`'s to
  read: pass the ask through, change nothing else there.
- `steps.py::STEPS`, `landing_key.json`, `behaviour_keys.json`, the generated specs: every chain's; the lander
  regenerates once on the merged tree.
**Never touch:** `command_payloads.py::ForkStart`, `ForkCyclePayload`; `lineage.py::CycleStart`;
`launching.py::fork_start`, `fork_preview`; `bench/fork.py::operator_start`, `declare_steered_values`;
`stages.py`, `jobs/launcher/**`, `jobs/registry.py`, `mint.py`, `inner/spawn.py`, `held.py` (`opening-exit`,
`replayed-cell`); `domain/pipeline_schema.py`, `domain/pipeline_manifest.py`, `optimizer_manifest.py`,
`potter/dispatch/bundle.py`, `l4/cells.py`, `race.py`, the knob models, `archive_queries.py` (`kind-row`,
`accept-knobs`, `node-document`, `replayed-cell`); every `optimizers/**` file but `escalation.py`, and in it
`rebase_request` and its import line alone.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger, none
  raised.
- **At the tip:** the full gate, then `gate.py --against 8a8925e17`: potter MOVES, old → new, every leg's
  decisions and LLM requests equal; capo, capo-pobb, gepa, levi, the estimator and `WORLD` UNMOVED.
- **The step:** the three facts; `land-data --dry-run` on a copied BASE home; the landing key old → new.
- **Docs, same commit:** `domain/CLAUDE.md:7`; `code-debt-cleanup.md:497–501` (closed); rows :491–496 and
  :1177–1179 stand. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `CycleIndex` re-spells its mint field by field (`cycle_state.py:1013–1016`), now five of them.
- `operator_start` drops a null clear on a fork that names no walked candidate (`bench/fork.py:250–255`).
  PLAUSIBLE: write the fact, file the row; the def is not yours.
- `fork_preview` builds a whole `LaunchRequest` and a `CycleStart` to price a steer (`launching.py:151–157`).
- `test_store_writes.py::mint_fork` (:46) writes a fork's mint by hand beside `cut_fork`.
- `ForkTrigger`'s docstring says one value per caller of `cut_fork`; `cut_operator_fork` files two.

## Next pass (by def)
1. **`ForkStart` goes** [operator's word, or a root that files nothing new]: row :491's root needs a wipe of
   `cycle_minted.start` (untranslatable, above); row :1177's (one wire model validated into the record) needs
   the node document typed once first (`node-document`: `pipeline_overlay` is `dict[str, dict[str, Any]]` on the
   wire, `dict[str, NodeCall]` on the mint), then a decision on where `node_narrowing`'s rows are resolved.
2. **`CycleIndex` holds its mint** [no landing key if `index.json` stays derived].
3. **A fork narrows a dead param axis** (row :487) [potter's window].

**Push:** `arc/fork-ask`. **Report** (`out/fork-ask-report`, ≤400 words): links +added/−deleted; probes before →
after; the step, its three facts and the landing key old → new; potter's key old → new with its cause and each
leg's requests and decisions; every other key unmoved; gate and `--against`; Rows; Symptoms.
