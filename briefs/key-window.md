# key-window: window-c and knobs-model link 4 land as ONE commit on release/next; potter's key moves once

**BASE:** `4b0b7c78a` (origin/release/next: `529c5856a` + seven landed chains, one commit each: rewrite-kind,
knobs-model links 1–3, gate-probes, browser-door, carriers-go, logs-on-log, store-callers). `common.md` binds you;
where it differs, this brief wins. **It differs on data:** a reshape ships a step
(`application/maintenance/steps.py::STEPS`), never a wipe (operator, 12-04).
**This is a merge chain, not a build.** Two finished arcs, both green on their own tips off `529c5856a`, become one
tree on BASE. You write no new mechanism; you resolve where the two arcs and BASE meet, to the END shape each arc
states. Their reports are your spec: `git show origin/out/window-c-report:report.md` if it still exists, else the
arcs' commit bodies (`git log 529c5856a..origin/arc/window-c`, `git log -1 origin/arc/knobs-model-2`).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## The inputs
- `origin/arc/window-c` (tip `476aade80`, seven commits off `529c5856a`): every close holds its election; the exact
  bound on a constant paired side; a parent's evidence pools and the advance reads the crown's bar; `pobb.stops_on`;
  the origin panel files no previous pick; one fork round; the solver pin as a seat layer. Keys base → its tip: potter
  `31851c5d`→`e9355969`, estimator `9938073f`→`3f9308d1`, capo, capo-pobb, gepa, levi all moved; landing key
  `b8dc6f35`→`206b01d1`→`44a97fb0`→`973c27ee` by three steps.
- `origin/arc/knobs-model-2` (tip `4fa1c908f`, ONE commit off `d49f21899`, which BASE already holds as its second
  commit's content): couplings are declared on the model that declares the knob (`ClassVar` on `PoBBKnobs`,
  `EscalationKnobs`, the bench config model), one typed predicate over `CouplingFacts`, `config_map.coupling_decls`;
  `potter/couplings.py`, `NodeMember.couplings`, `Race.__init__`'s third parameter and the bench `COUPLINGS` table go.

## Links (ONE commit at the end; wip pushes to `wip/key-window` as you go)
### 1. Window C on BASE
- `git diff 529c5856a origin/arc/window-c | git apply --3way --index` (its base is an ancestor of BASE). Known
  meeting points, each resolved to BOTH sides' end shape, never by dropping one:
  - `optimizer_contract.py`: window-c's `Selection`, `MeasuredRound`, `Bounds` and vocabulary imports; BASE's
    `Rewrite` slots (`LlmNode.unknown_slots`), the deleted manifest registry, `CountKnob.coupling`.
  - `capo/members.py`, `gepa/members.py`: BASE re-cut the proposers onto `optimizers/rewrite.py::Rewrite`; window-c
    edited selection and race reads there.
  - `scripts/offline_run.py`, `scripts/offline_world.py`: BASE (rewrite-kind, carriers-go) and window-c both edit.
  - `inner/spawn.py`, `runner/entry.py`: BASE's `job_cycle` / `run_job` (carriers-go) and window-c's seat layers.
  - `campaign_store.py`, `hierarchy_listing.py`, `cycle_index.py`: BASE's store-callers folds and window-c's reads.
  - `docs/specs/code-debt-cleanup.md`, `scripts/complexity_ledger.py` ceilings, every generated file.
### 2. Link 4 of knobs-model on that
- `git diff d49f21899 origin/arc/knobs-model-2 | git apply --3way --index`. The one real conflict: window-c ADDED
  couplings as rows in `potter/couplings.py` and fields on `PoBBKnobs` / `ElectionKnobs` (pooling refused under
  `sign_test`; ε inert under `stops_on: e_process`; `e_process` refused where a selector declares no admission), and
  link 4 DELETES that file. **Re-home each of window-c's couplings onto the knob model that declares its knob, in
  link 4's shape** (`couplings: ClassVar`, a predicate over the model's own value plus `CouplingFacts`). At the end
  `potter/couplings.py` does not exist and `git grep -cE "Callable\[\.\.\., bool\]|\*facts: object" --
  promptpotter/domain/phase_acts.py` is 0.
- `race.py`: link 4 owns `Race.__init__`'s signature and `PoBBKnobs`' `couplings`; window-c owns `stops_on`,
  `PoBBCheck`, `EliminationCut`, `PBestTest`. Both stand.
- **Faithfulness:** dump `declared_couplings` (name, knobs, severity, relation, consequence) for the five manifests
  on window-c-on-BASE (after link 1) and at the tip: equal, in order.
### 3. One step, keys regenerated once
- The intermediate landing keys `206b01d1` and `44a97fb0` never reached a disk. `STEPS` gains ONE
  `Step(b8dc6f35352bd8bf → <the tip's key>)` composing window-c's three translators in their order (the
  `crowned_on` fill, `epsilon_stop` → `stops_on`, the origin panel's dropped key, the key-only round move). If
  composing them is not a plain sequence of the three functions, stop and say why; keep three steps rather than
  rewrite a translator.
- Regenerate ONCE, from a green build: `behaviour_keys.json`, `estimator_corpus.json`, `landing_key.json`,
  `types.generated.ts`, `openapi.generated.json`, `served-values.generated.ts`, every `resolved_schemas.json`.
- The surface ledger: each raised row re-measured on the merged tree with `scripts/complexity_ledger.py`, its
  reason in the commit body (window-c raised `config_leaf_fields` 109 and `package_lines`; link 4 raised
  `package_lines`): one ceiling per row, the merged tree's.

## Rows (in `docs/specs/code-debt-cleanup.md`, same commit)
File these three, each in its section, by title, with its re-test:
- **No check that every escalation knob carries a rung coupling** (knobs-model, 12-10): `EscalationKnobs.couplings`
  lists its knobs by hand; the `_READ_ON` assert went with `potter/couplings.py`. Root: the rung a knob is read
  under is declared on the field. Re-test: a new `EscalationKnobs` field without a rung fails at import.
- **`RunStanding.vs_origin` still reads the panel** (window-c, 12-10): `webapp/lib/derivations/candidate-views.ts:18`
  holds it. Root: the standing holds the declared pick's level on the line's paired-lift ladder.
- **`shared/statistics.py` rebuilds no capo leg** (window-c, 12-10): a gate hole; an edit there moved capo's
  decisions and no leg was rebuilt until a later link. Root: the leg store keys capo's legs on it.
Keep every row either arc closed, cut or filed. Window-c's and link 4's Symptoms stay as their reports list them.

## Never touch
Anything neither arc touched, except to resolve a named meeting point. No new knob, default or mechanism:
`paired_election.crown` stays `paired_point`, `pool_parent` `false`, `pobb.stops_on` `p_best` (the operator's).
No `gepa/`, `capo/`, `levi/` edit beyond the merge. `maintenance/steps.py`: only the one step above.

## Proof
- The full gate green at the tip (31 checks).
- `gate.py --against 4b0b7c78a` (a revision): name every key and digest old → new with its cause. Expected to MOVE:
  potter, the estimator, capo, capo-pobb, gepa, levi; `WORLD` unmoved. **Potter's request and decision moves must
  be exactly window-c's** (its report names them per link); link 4 and the merge add none: compare against
  `gate.py --against` run on `origin/arc/window-c` vs `529c5856a`, and say so.
- `land-data --dry-run` on a copied BASE home (and one holding a declaration with `epsilon_stop`): walks
  `b8dc6f35352bd8bf` → the tip's key in one step and refuses nothing.
- Each L4 pin seat's `source_pin.instrument` at BASE and the tip, old → new.

**Push:** `arc/key-window`, ONE commit on `4b0b7c78a`, subject `feat(election, race, couplings): …` naming what
ships, body under ~1000 characters: what each half ships, every key old → new, the one step, ledger raises with
reasons. **Report** (`out/key-window-report`, ≤400 words): each meeting point and how it was resolved; the re-homed
couplings; the faithfulness dump; keys and digests old → new; the step; the seats; gate; anything you could not
resolve to both sides' end shape.
