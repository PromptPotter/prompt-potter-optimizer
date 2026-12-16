# r19c: a treatment digest, a filed roster and a drift notice read resolved values, so a default spelled out is the identity of one left unsaid

## House rules
**Model: Opus** (link A moves every treatment digest; links B and C each move the landing key and ship a pure
translating step; link C moves the served contract).
**BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a fresh fetch (`6638a4e28` when this
was planned; yours also holds r13f). Record it and use the sha everywhere. Every `file:line` below was read at `6638a4e28`: recount each at
your base. `briefs/common.md` binds you; where this brief differs, this brief wins.
**It differs:**
1. **No new test.** Each proof is a probe, a throwaway printed in the report (never committed), `gate.py --changed`,
   `--digests`, `tests/edges/test_step_homes.py` unedited, and the tip's `--against`. One test file is edited, one
   builder: `tests/edges/factories.py::run_wiring` gains the three arguments link C makes `RunWiringRecord` hold.
2. **One dispatch, three links, A then B then C, landed as ONE chain.** Link A alone makes every campaign minted
   before it print a false drift line at its next launch (Symptom 6), and link C is what removes it: never propose
   landing A without C, and no row is filed for a later chain. Link A's treatment move is the operator's to
   confirm at the landing: build all three either way.
3. **You file no ledger row and edit no lander file:** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim.
4. The co-author line names the model you run as.
5. **`--against <REV>` builds the base's legs itself**: no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says. Links B and C move the landing key: if the base build then reads "filed no base" or
   "landing key … which no step leaves", file the base's entries under the base's own engine first (`git worktree
   add --detach /tmp/base <BASE> && (cd /tmp/base && PYTHONPATH=/tmp/base python scripts/offline_run.py)`), then
   run the same gate, and say so.

**NOT LANDED:** `git grep -c '"nodes": {"__all__": {\*self.ROW_PROSE}}' origin/release/next --
promptpotter/application/optimizer_manifest.py` prints 1 (link A), `git grep -c "filed_dump(experiment,
exclude_unset=True)" origin/release/next -- promptpotter/infrastructure/store/campaign_store.py` prints 1 (link B),
and `git grep -c "declared=campaign.treatment" origin/release/next -- promptpotter/application/pipeline_resolve.py`
prints 1 (link C). A link whose line prints nothing is landed: name it, build the others.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r19c <BASE>`; if `origin/wip/r19c` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r19c`, `arc/r19c`,
`out/r19c-report`. Commit as soon as a link's first edit compiles, push `wip/r19c` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes
read, `python scripts/gate.py --changed` green, one commit `type(scope): title` whose body names `r19c link X`,
`git push origin HEAD:refs/heads/wip/r19c`.

**WAITS-ON (content checks on a fresh fetch; both print a count at `6638a4e28`; one prints nothing: stop, build
nothing, report the line):**
- r19b landed: `git grep -c "ROW_PROSE" origin/release/next -- promptpotter/application/optimizer_manifest.py`.
- r16e's link A landed: `git grep -c '"reports"' origin/release/next -- scripts/build_specs.py`. Link B adds one
  part to `scripts/build_specs.py::landing_key_table`, beside the part that link added.
- **The key you leave, printed, never assumed:** `promptpotter/infrastructure/landing_key.json`'s `key` equals the
  `STEPS` tail's to-key (`c9db3e7966ec41bb` at `6638a4e28`, `maintenance/steps.py:2811-2813`). Unequal: stop,
  named. Another equal pair (a chain landed since): go on from it.
- **Dropped, each with its reason** (the ledger's rows still say "WAITS-ON r19b, r16c and r10d landed"): r10d
  landed (it moved `treatment:potter` to `22aada3276381376`, the "old" potter digest below); r16c shares only the
  `STEPS` tail.

**RUNS BESIDE r10c and r16e2. Every shared file, named, on defs apart:**
- **r10c: one file**, `promptpotter/application/maintenance/steps.py`: each chain appends its own translator def
  and its own `Step(` at the `STEPS` tail and edits no existing line; the lander re-chains. The translators read
  lines apart (yours `resolved_run` and `run_wiring`; r10c's `llm_calls`).
- **r16e2: one file beside the `STEPS` tail**, `promptpotter/application/session.py`: yours is
  `Session.record_resolved_run`; r16e2's is `run_stop_record`. `maintenance/steps.py` is the tail append the
  lander re-chains, as with r10c (r16e2's translators read spend lines).
  - `promptpotter/connectors/protocol.py` and `application/views/readout.py` are r16e2's: you edit neither. The
    one clause link B makes false in `protocol.py` rides your report as a lander edit (§ Report).
- **r13f is under you** (your base holds it; `domain/dashboard_fold.py` was its file): link C's one edit there is
  the `defaults_drift` `Field` description, whose text the planner read unchanged in r13f's landing commit
  (`:184-189`, and `:257` unedited). `git grep -c "moved since, under an unchanged origin" <BASE> --
  promptpotter/domain/dashboard_fold.py` prints 1; nothing: the anchor moved, find the field's description and
  say so.
- **r21b and r10e dispatch after this chain lands.** r21b holds `select_optimizer`, `steered_selection`,
  `pipeline_resolve.py::laid_config` and `inner/spawn.py`; r10e holds `ManifestSelection`'s lever defs,
  `inner/tasks.py::cell_optimizer` and `domain/l4/cells.py`, whose `Seat` enters link B's `panels` key part, so
  r10e owes a step if `Seat`'s schema moves. Link B calls `select_optimizer(cell.campaign.optimization, root)`
  and reads the selection's `prompt_hashes()` and link A's new def: the lander re-runs link B's proof 2 after
  r21b lands. A need to edit `select_optimizer`, `_chosen`, `_select`, `_knobs`, `call_settings` or
  `steered_selection` is a stop, named.
- The judge files (`scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
  `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`) are never yours.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`.
`scripts/complexity_ledger.py::BASELINE` and generated files as `common.md`.

## ROOT IT CLOSES

**R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor**
(`docs/specs/code-debt-cleanup.md` § R19). Two rows stand, and this chain closes R19 whole: **an identity reads
resolved values, never which keys a yaml spelled, and never the recipe of a hash.** r19b closed it for an L4 lever
and a prompt hash; these are the last: a treatment's row `config`, a filed roster, the layer an L4 roster holds,
and the notice that compares two treatments.

Rows, each in or out:
- **"A knob stated at its code default is part of a treatment digest"**: **IN, closed whole by link A.** Re-test:
  potter selected with `optimization.nodes.l1_generate.config.n_variants_steer_cap: 3` and potter as shipped have
  one digest.
- **"A panel's stated default reads as a moved panel, and the standing roster is filed as stated"**: **IN, closed
  by link B, its wording corrected in the report.** Read on the code:
  - the row says "a roster re-read takes the defaults the code holds that day". No code re-reads a stored roster
    through its model at base: `connectors/protocol.py::Connector.pinned` (`:344`) has one caller,
    `Connector.experiment` (`:342`), on a DECLARED panel, and `ResolvedRunRecord.experiment` has two readers, both
    by equality (`campaign_store.py::write_resolved_run`, and `views/readout.py:250` reads `moved_panel is not
    None`). The defect at base is the compare alone;
  - link B's compare reads an L4 standing roster back through its model, so the stored roster is re-filed whole
    by one pure step, and the landing key hashes the panel models, or the next default that moves on one is
    silent.
  - **Re-test, worded exactly:** a panel relaunched with a default stated banks no `moved_panel`, where the
    default is (i) a field of its panel model, (ii) a key of an L4 panel's `inner_campaign` at the value every
    seat resolves to without it, (iii) a knob in its `inner_nodes` at its member's default.
  - **Out, each by what this code holds:** `HarborPanel.agent` and `.tasks`, and an extra key of the two lax
    models (`HarborPanel`, `DbllmbenchPanel`: "rides into the pin as it was spelled"). This code holds no default
    for any of them (`connectors/harbor.py:182`: "no agent is this code's default"), so the stated value is the
    only value known, and a key left unsaid is the backend's, unobserved. Not a row.
- **No row, in the root, closed by link C:** the drift notice (`application/pipeline_resolve.py::defaults_drift`)
  compares two treatments by their hashed parts against the mint's, so a move of a hash's recipe reads as a moved
  value, at every launch (Symptom 6). The chain's own link A would trigger it on every standing campaign.

**The census** (recount each at your base; class a new hit by r19b's rule: a dump is IN only where it is hashed or
compared as it stands; a hit you class IN beyond the three links is a cut, one line under "Decided in-run"):
1. `git grep -nE "exclude_unset|exclude_defaults" -- promptpotter` prints 21 lines. IN: `campaign_store.py:688`
   (link B). The other 20 are as r19b's landed brief classed them (a layer of a fold; a record of what was sent;
   already presence-blind; one landed step). `inner/tasks.py:154` is a layer of a fold and stays: link B reads
   what it folds to.
2. `git grep -nE "model_fields_set|laid_keys\(" -- promptpotter/application/optimizer_manifest.py`: the one IN is
   reached through `treatment`'s dump of each row's `config` (a `NodeCall` dumps its set keys alone,
   `domain/pipeline_params.py:129-139`). `:107` and `:114` are carriers, `:490`, `:722`, `:753`, `:868`, `:929`,
   `:937`, `:956` read a sparse document as one. None edited.
3. Every caller of `treatment`: `initialization/mint.py:163`, `initialization/wiring.py:208`,
   `head_to_head_price.py:104`, `maintenance/landing.py:157`, `scripts/offline_run.py:3012`. Link C edits the
   second; the others are unedited.
4. Every holder of the stored roster: `git grep -nE "moved_panel|STANDING_ROSTER|\.experiment\b" -- promptpotter`
   (the readers named above, `domain/cycle_state.py:946-966`, `domain/records/run_wiring.py:151,159`).
   `write_resolved_run` has one caller, `application/session.py:171`, which has two (`initialization/mint.py:481`,
   `initialization/open_cycle.py:196`).
5. Every holder of the drift: `git grep -nE "defaults_drift|DefaultsDrift|default_laid|RunWiringRecord\(" --
   promptpotter tests scripts ':!tests/edges/step_homes'`. Writers: `initialization/wiring.py:191-214`
   (`declare_run_wiring`, three callers: `mint.py:482`, `open_cycle.py:54`, `:179`). Readers: `mint.py:298` with
   `:263` (`ConfigDriftError`'s details), `views/readout.py:350-355`, `domain/dashboard_fold.py:184,257`. One
   landed step (`steps.py:1758`) and its test (`test_landing_steps.py:610-622`) hold old shapes as data and stay.
   Builders: `tests/edges/factories.py:388`. No file under `webapp/app` or `webapp/components` reads it.

**The file set (every file this chain may edit; any other is a cut):**
- link A: `promptpotter/application/optimizer_manifest.py` (`ManifestSelection.treatment`, and one new def on
  `ManifestSelection`), `promptpotter/domain/treatment.py` (the comment on `Treatment.manifest`).
- link B: `promptpotter/infrastructure/store/campaign_store.py` (`write_resolved_run`),
  `promptpotter/application/session.py` (`Session.record_resolved_run`),
  `promptpotter/application/inner/tasks.py` (`ResolvedInnerPanel`: one def, and `resolved`'s docstring),
  `promptpotter/domain/records/run_wiring.py` (the comments on `ResolvedRunRecord.experiment` and `.moved_panel`),
  `scripts/build_specs.py` (`landing_key_table`, and wherever r16e's link A mirrored its `reports` part),
  `promptpotter/application/maintenance/steps.py` (one translator and one `STEPS` row at the tail),
  `promptpotter/infrastructure/landed.py` and `promptpotter/domain/kinds.py` (the comment listing what the key
  hashes, one clause each).
- link C: `promptpotter/domain/records/run_wiring.py` (`RunWiringRecord`, `DefaultsDrift`, `MovedDefault`'s
  docstring, `ResolvedRunRecord.default_laid`), `promptpotter/application/pipeline_resolve.py` (`defaults_drift`
  and no other def), `promptpotter/application/initialization/wiring.py` (`declare_run_wiring`),
  `promptpotter/application/initialization/mint.py` (the one call at `:298`),
  `promptpotter/application/optimizer_manifest.py` (one new def on `ManifestSelection`, or none where link A's
  serves), `promptpotter/infrastructure/store/campaign_store.py` and `promptpotter/application/session.py` (the
  `default_laid` argument and its carry, in the defs link B owns),
  `promptpotter/application/datasets/authored.py` (`default_laid`'s docstring),
  `promptpotter/domain/dashboard_fold.py` (the `defaults_drift` `Field` description),
  `promptpotter/application/maintenance/steps.py` (one translator and one `STEPS` row at the tail),
  `tests/edges/factories.py` (`run_wiring`), and a doc line the link makes false (`git grep -n
  "defaults_drift\|default_laid" -- docs promptpotter/*/CLAUDE.md promptpotter/*/*/CLAUDE.md`).
- Beside them `BASELINE` and regenerated files, by their scripts only (`python scripts/build_specs.py`,
  `python scripts/build_ts_types.py` and what `common.md` names).
Read, never edited: `domain/pipeline_manifest.py`, `domain/pipeline_params.py`, `domain/cycle_state.py`,
`application/views/readout.py`, `application/bench/resume.py`, `application/inner/spawn.py`,
`domain/l4/cells.py`, `connectors/protocol.py`, `connectors/harbor.py`, `connectors/dbllmbench.py`,
`domain/campaign_config.py`,
`tests/edges/test_wiring.py`, `tests/edges/test_step_homes.py`, `tests/edges/test_landing_steps.py`.

## Symptoms (read at `6638a4e28`)

1. `application/optimizer_manifest.py:600-613`: `Treatment.manifest` hashes the manifest with the overlay laid on,
   each row's `config` included, beside `{n: self.knobs(n)…}`. A row's `config` is a `NodeCall`, which dumps its set
   keys alone, so a knob is hashed twice: once resolved, once by whether a yaml or an overlay spelled it.
2. Everything else a `config` holds is hashed elsewhere, by def: on an llm row it is a call key, a knob, a lever or
   a prompt field and nothing else (`domain/pipeline_manifest.py:24-45`, `checked_call`, refuses any other key);
   the call keys, the levers and the prompt fields are in `prompt_hashes` (`:550-565`: `call_settings`,
   `self.levers`, `running_prompt(...).prompt_fields()`) and the knobs in `node_knobs`; a member row's whole
   `config` is its knobs (`_knobs`, `:737-741`). A `NodeCall`'s presence is its value (every field defaults to
   `None` and a null key is stripped, `domain/pipeline_params.py:118-126`). So the row's `config` adds only
   presence to the digest.
3. `optimizer_manifest.py:602`: `self.manifest.laid_over(self.overlay)` lays the overlay onto each row's `config`
   and nothing else (`pipeline_manifest.py:138-151`). Less `config`, it is `self.manifest`.
4. `infrastructure/store/campaign_store.py:688`, `:697`: `write_resolved_run` files the panel `exclude_unset` and
   compares that dump with the standing roster's. Two panels equal as models bank a `moved_panel`.
5. `domain/records/run_wiring.py:151`: `experiment: dict[str, Any] | None` is an open dict. Its shape is its
   connector's `experiment_model` (`connectors/protocol.py:199`), which `scripts/build_specs.py::landing_key_table`
   (`:137`) does not hash: a field or a default that moves on `HarborPanel`, `DbllmbenchPanel`, `InnerTasks` or
   `Seat` moves no landing key. Since the unset dump began (`b8ec9890f`, 2026-11-29) two fields were ADDED with a
   default that states their absence (`HarborPanel.binary_reward`, `InnerTasks.inner_nodes`); no default of a
   standing field moved (the planner read the four class bodies' diffs to `23e4db010`).
6. **The drift notice compares hashes against the mint, at every launch.**
   `application/pipeline_resolve.py:401-419`, `defaults_drift`, compares the running treatment with
   `campaign.treatment`, the MINT's, part by part (`run_wiring.py:47`), and the bench's laid leaves with the
   mint's (`ResolvedRunRecord.default_laid`, FIRST wins). `declare_run_wiring` files the result at the mint and at
   every cycle open, and `views/readout.py:350-355` prints one line per filed record: "what this campaign's
   declaration is a delta over moved since it was declared (manifest): this launch runs today's values".
   - A part is a hash, so a move of its recipe with no value moved reads as a move. After link A that sentence is
     printed, false, for every campaign minted before the landing. `mint.py:298` carries the same drift into
     `ConfigDriftError`'s details.
   - The comparand never moves, so one past move is said at every later launch, a bench default's too. By
     reading; the planner ran one resume on base code, and four launches on a sketch of link C.
   - `application/bench/resume.py:75`, `:95`, `:143-144`: a resume's divergence reads `prompt_hashes` alone, so a
     `manifest` move stops no resume. Unedited.
   **IN, link C.**
7. **An L4 panel's filed roster is its DECLARED panel, so a key stated at the value it resolves to reads as a
   moved panel, link B's `filed_dump` or not:** `application/inner/tasks.py:192`, `ResolvedInnerPanel` ("the panel
   with its cells resolved") holds `inner_panel: InnerTasks` as its one field and its resolved cells in a private
   attribute, so its dump is `inner_campaign` (a `LaidAs(CampaignConfig)` layer, `:58`) and `inner_nodes` as
   spelled. Measured (§ trialled): `task_framing`, `display_metric`, `hard_sample_order` and `run_seed` stated at
   the value every seat already resolves to, and potter's `n_variants_steer_cap: 3` in `inner_nodes`, each move
   the filed roster while each seat's laid config, prompt hashes and knobs are equal. A layer is not a default:
   `inner_campaign` overrides each seat's own block, so it has no resolved form apart from the seats it is laid
   over, and the store, which makes the compare (`campaign_store.py:697`), cannot resolve one. **IN, link B.**
8. `domain/cycle_state.py:946-966`: `STANDING_ROSTER` reads each cycle's LAST record and the chain's first cycle,
   so "the roster FIRST" holds inside a cycle only because `write_resolved_run` re-files the standing roster into
   every later record. Link C removes the same carry for `default_laid`; the roster's stays. Suspected root: no
   first-of fold (R13). Not this chain's: a sketch that filed each launch's own roster read the last one as
   standing.
9. `application/inner/tasks.py:203` and `connectors/protocol.py:200`: "a pinned panel (`Connector.pinned`)" and
   "A pinned panel is its unset-free dump" cite a read no code does at base and a dump link B ends. Link B fixes
   the first; the second is r16e2's file and rides the report as a lander edit.
10. `application/inner/tasks.py:130-136`: `resolve_cells` selects each seat dataset's optimizer and keeps only
    its `CellOptimizer` view, so every later reader selects again (`spawn.py:165`, and link B's new def).
    Suspected root: `InnerCell` holds no selection (`domain/l4/cells.py` cannot hold an application type). Root
    R10, chain r10e (it opens `cell_optimizer` and `cells.py`): print it, never build it.
11. `application/session.py:276-277` and link B's compare both branch on `connector.self_optimization` to ask a
    panel for what only an L4 panel holds. Two sites of one question; suspected root: the panel's resolved form
    is no declaration on `Connector`. Root R10, chain r10e: print it.
12. After link B a standing roster that no longer resolves is banked as a moved panel, and the record cannot say
    which of the two it was (`moved_panel` holds the launch's document). The readout's line stays true of both.
    Suspected root: R14 (a fault is a filed fact some surface reports). Print what the operator sees (§ Link B,
    proof 2); not built here.

## What the planner trialled (desk, scratch worktrees, nothing committed; each line names the sha it ran at)

- **Link A, as its one def** (`6638a4e28`): `treatment` hashing what the new def returns gives capo
  `59b062d37b278ad1` → `7ea7909a2388c935`, capo-pobb `18fa9f081d40af63` → `ce74c16be9bee767`, gepa
  `2b99b32cae956b3b` → `045470ed6fd28203`, levi `490f28c1c5edaa9c` → `b24bd7c82c9c56bd`, potter `22aada3276381376`
  → `2f830b2272ae8efb` (old digests read at `23e4db010`; r16e's link A moved no treatment file). The `manifest`
  part alone moves; every prompt hash is equal (`23e4db010`).
- **The probe of § Proof scripts 1**, over the five optimizers under each `arm_gate` (13 selections; capo and gepa
  refuse `author`), before (`23e4db010`) → after (`6638a4e28`):
  - each knob stated at its resolved value through the overlay: 304 equal and 3 unequal (potter's
    `l1_generate.n_variants_steer_cap`, its one knob no yaml lays, under each gate) → 307 equal, none unequal;
  - each knob and each laid config key moved off its value (another number, another `Literal` member, a shorter
    list): 475 moved, none silent → 475 moved, none silent;
  - untried, 86 (no other value the selection takes): each `prompt_family` and `prompt_version` (call keys, in
    `prompt_hashes`), two empty lists and two one-member knobs;
  - rows no member walks: `score` (capo, capo-pobb, gepa, levi) and potter's `l1_score`, each a gateway with an
    empty `config`; a gateway's `config` is refused at parse (`domain/pipeline_parsing.py:376`, read by the
    critic, not run).
- **A manifest-only move under a closed round, base code** (`4af40f697`; potter, 2 rounds, paused after round 1,
  resumed plain ONCE with `Treatment.manifest` forced to another value): it ran to its end ("2 of 2 rounds, its
  admitted cap"), no divergence; its last `RunWiringRecord.defaults_drift.moved()` reads `['manifest']`.
- **Link C, as a sketch** (`6638a4e28`: each launch files its treatment, its bench leaves and its manifest's
  leaves; the drift reads the chain's last `RunWiringRecord`), potter, 4 rounds, one round a launch, through
  `World.campaign` and `World.resume`, the last wiring's `defaults_drift` after each:
  - mint: `None`;
  - resume 1, `Treatment.manifest` forced to another value, no leaf moved: **`None`**;
  - resume 2, one knob's resolved value forced 3 → 5: `['knobs.l1_generate.n_variants_steer_cap: 3 → 5']`;
  - resume 3, nothing moved since resume 2: **`None`**;
  - a second campaign whose mint filed its manifest leaves `null`, as link C's step files an old line: resume 1
    reads `['optimizer manifest unknown (launched before a launch filed it)']`, resume 2 `None`.
  - A mint files two `run_wiring` lines (`mint.py:482`, then the cycle's open); the second reads the first.
- **A panel model's default** (`4af40f697`, `filed_dump(experiment)` alone, through the world, a `HarborPanel`
  served by `factories.py::fake_connector` as `test_wiring.py`'s fact serves a `DbllmbenchPanel`): launch, then
  the same panel with `binary_reward: false` stated, then `binary_reward: true`: `moved_panel` at base `None`,
  set, set → at the edit `None`, `None`, set.
- **Symptom 7, the defect** (`23e4db010`, the panel `tests/edges/factories.py::l4_panel` installs, one potter and
  one CAPO seat): each of `task_framing: committed`, `display_metric: fitness`, `hard_sample_order: info_gain`,
  `run_seed: 0` stated in `inner_campaign`: the filed roster differs; every seat's laid `CampaignConfig` is equal.
- **Link B's compare, as a sketch of its code edits** (`6638a4e28`, reading link A's def), through run init's
  door (`factories.py::opened_round` on that outer, then `Session.record_resolved_run` again with the launch's
  panel swapped for the re-read one), `moved_panel` per relaunch: after the mint `None`; `run_seed: 0` stated
  `None`; `inner_nodes.potter.l1_generate.config.n_variants_steer_cap: 3` stated `None`; `budget.rounds: 3` set;
  the mint's panel again `None`; the standing roster is the mint's in every record. At `23e4db010`, the resolved
  rosters compared directly: unequal too for that knob at 2, `run_seed` + 1, and one seat's `run_seed: 7`.
  - **A standing roster that no longer resolves:** the CAPO seat's dataset removed from the tier and the panel
    cut to the potter seat: `moved_panel` set, no raise.
  - **A standing roster its model does not validate** (a key renamed in the ledger): `ValidationError`, uncaught.
- **19 passed, unedited, on the three sketches together** (`6638a4e28`): `pytest tests/edges/test_wiring.py
  tests/edges/test_inner_tasks.py tests/rules/test_spawn.py tests/edges/test_landing_steps.py
  tests/edges/test_optimizer_manifest.py tests/rules/test_layer_fold.py`. The sketch kept
  `ResolvedRunRecord.default_laid` and gave the new `RunWiringRecord` fields defaults: it proves the compare, not
  the reshape.
- **The roster step's reach** (`4af40f697`), a probe over the committed step home
  `tests/edges/step_homes/88d7a519e9b05eae` (an L4 outer): one `resolved_run` line holds a roster (its root
  cycle's, line 3); its connector is `campaign.json::declaration.spec.environment.connector` (`promptpotter`);
  read back through its model and dumped whole it gains 20 leaves (each seat's `held_out`, `inner_model`,
  `inner_provider`, `inner_route_order`, …), and a second pass changes nothing. The probe filled from the live
  model, which link B's step must not.
- **The built-in panel models' defaults** (`6638a4e28`, printed off `model_fields`): `InnerTasks.inner_nodes: {}`;
  `Seat`: `held_out: false`, `run_seed: 0`, `inner_dataset`, `inner_model`, `inner_provider`, `inner_route_order`
  each `null`; `ManifestNodeOverlay.config: {}`; `HarborPanel`: `reward_key: null`, `binary_reward: false`,
  `package_cache: null`; `DbllmbenchPanel`: none. `HarborPanel` and `DbllmbenchPanel` allow extra keys.
- **The key.** `6638a4e28` holds `c9db3e7966ec41bb`. With `ResolvedRunRecord` reshaped in a sketch (`4af40f697`),
  `python scripts/build_specs.py` wrote another key.
- **The legs** (`4af40f697`, link A's edit with `filed_dump(experiment)`; `python scripts/offline_run.py
  --straight --l4 smoke`, six legs, tip and base trees each under its own `PYTHONPATH`): on all six, `trace.json`
  and `derived.json` are byte-equal, the nested leg's `l4/` pair included. ONE content-cut id moved: the outer's
  root cycle, `cycle_48ba98ef2631` → `cycle_85d2e4260303` (it hashes its seats' keys, which hash each seat's
  treatment digest). Both ids are that sha's. Not re-run since.
- **Not trialled:** `gate.py` in any form, so `--against`, `surface-ledger`, `layering`, `doc-claims`,
  `served-contract`; either step as code, and the `panels` key part; `test_step_homes.py` (the scratch path is too
  long for that home on Windows); any leg on link B's or link C's code; the forked, resumed and `--l4 pin` legs; a
  fork's first launch under link C; a standing L4 OUTER resumed across link A (read, not run); link A's
  memberless-row edit (the first run measured the defect it mends, § Link A proof 4).

## Link A [T: every optimizer, once]. A treatment hashes a row's call settings and its resolved knobs, each once

**RESUME, do not rebuild.** A first run built this link and stopped at its old stop-if 2: `origin/wip/r19c` holds
it at `a070dd50f` (a `wip:` commit, +24/−18 under `promptpotter/`: `ManifestSelection.manifest_values`, `treatment`
hashing it, the `treatment.py` comment), and `git show origin/out/r19c-report:report.md` holds its census, probes,
proof 1 and digests, each `TAKEN`. Continue from that commit, re-based on your `<BASE>` where it moved; rerun
proofs 1 and 2 after the edit below (the numbers must not move), and run proofs 3 to 5, which it did not reach.

**The decision.**
- **One def on `ManifestSelection` (`manifest_values`, built) returns what `Treatment.manifest` hashes: the values
  a run reads, each once.** The manifest as resolved, less its prose, `main`, `version`, `paper`,
  `resolved_prompts` and each row's `config`: `self.manifest.model_dump(mode="json", exclude={…, "nodes":
  {"__all__": {*self.ROW_PROSE, "config"}}})`; and, by node, each row's resolved values: `{n:
  self.knobs(n).model_dump(mode="json") for n in self.member_nodes}`, both whole dumps. `treatment` hashes them as
  the same two-item list it hashes at base (the planned digests depend on it).
- **A row outside `node_members` keeps its laid `config`** (the lead's decision on the first run's stop). A
  memberless row that is no gateway (kind `agent`, `retriever`, `tool`, `cache`; `row_members`,
  `optimizer_manifest.py:193-203`, skips it) has no resolver and no code default, so the keys laid on it, the
  overlay's over the manifest's, ARE its resolved values. `manifest_values` holds them in the same by-node dict
  as the members' knobs (the two key sets are disjoint), read off `self.manifest.laid_over(self.overlay)` for
  those rows alone, and **only where a key is laid**: an empty `config` is no value, so every shipped manifest
  keeps the planned digest (proof 2). So `.laid_over(self.overlay)` and `ManifestSelection.overlay` keep one
  reader, and the first run's symptom (`overlay` read by nothing) dissolves. Never the parser's refusal: a
  dataset pipeline's backend `tool` and `retriever` rows carry tunables through the same parse
  (`domain/pipeline_parsing.py:376`).
- Links B and C read that def, so what a treatment reads is spelled once. `treatment()` itself needs the run's
  admission and a pack shelf, which neither a panel nor a default can move: that is why they read the def and
  `prompt_hashes()`, never a `Treatment`.
- The comment above the def and the one on `Treatment.manifest` (`domain/treatment.py`) say what is hashed: the
  roster, each row's kind, member and member data, the walks, and each walked member's resolved knobs; a row's
  call settings, levers and prompt are `prompt_hashes`'s.
- Decided against: a `config` dumped whole or re-laid through `call_settings` inside `manifest` (the call keys
  would be hashed twice, in two parts of one digest).
**Owns:** `ManifestSelection.treatment` (callers: census 3) and the new def; `Treatment.manifest` (readers:
`Treatment.digest`, `DefaultsDrift.moved`, the second edited by link C).
**Probes (before → after):** `git grep -c '{\*self.ROW_PROSE}}' -- promptpotter/application/optimizer_manifest.py`
1 → nothing; `git grep -c 'ROW_PROSE, "config"' -- promptpotter/application/optimizer_manifest.py` nothing → 1;
`git grep -c "laid_over(self.overlay)" -- promptpotter` 1 → 1, now inside `manifest_values` and read for rows
outside `node_members` alone (print the line).
**Proof:**
1. § Proof scripts 1 at base and at the link, both outputs in the report: the stated-knob line reads 3 unequal →
   none (the row's re-test is its potter line); the moved line reads the same count both sides and **no silent
   key**; the untried and unwalked lists are as § trialled or each new entry is argued by def.
2. `python scripts/offline_run.py --digests` at base and at the link: all five `treatment:` lines move, `estimator`
   does not. **If your base's five old digests equal the planned old ones, your five new ones equal the planned
   new ones: a difference is a stop, named.** Where an old one differs (a chain moved a treatment since), report
   yours and say which chain.
3. **A manifest-only move under a closed round, in one process at the link's commit** (a throwaway, never
   committed): patch `ManifestSelection.treatment` to return its own result with `manifest` replaced by a
   constant (`model_copy(update={"manifest": "0" * 16})`), run `World.campaign("potter", rounds=2, rows=32,
   step_rounds=1)` (`tests/world.py`), unpatch, `World.resume(hop)`. Print the run's end and the chain's last
   `RunWiringRecord.defaults_drift.moved()`. Expected at link A: it resumes to its end, no divergence, and the
   drift reads `['manifest']`, the false line link C removes (its proof 1 reruns this).
4. **A memberless row's `config` moves the treatment** (the first run's scratch probe, `probe_tool.py` in its
   report: potter's `pipeline.yaml` in a scratch copy given `probe_tool: {type: tool, description: probe, config:
   {x: 1}}` beside `l1_score`, then `optimization.nodes.probe_tool.config.x` laid at 1 and at 2): the two digests
   differ at the link, as at base (`4aab90b3ad7737b2` vs `c7bd5913080c6208` there; the first run's link read
   `90cd42c96d0a0a38` twice). Also print: the digest with `x: 1` laid through the overlay equals the one with
   `x: 1` in the manifest alone, and potter with no such row keeps `2f830b2272ae8efb`.
5. `python scripts/gate.py --changed` green.
**One report line, no stop:** does any code EXECUTE a memberless non-gateway row of an optimizer manifest? Read
from `row_members` outward (`git grep -n "node_members\|member_nodes\|\.nodes\[" --
promptpotter/application/optimizer_manifest.py promptpotter/application/bench`). If none does, name the def where
such a row is read or dropped. Build nothing on the answer: the lead decides it apart.
**Stop-if:** (1) a silent key: a config key whose move changed the digest at base and not at the link. Stop, name
it; the root's premise (Symptom 2) is false for it. (2) A shipped manifest's digest differs from the planned new
one after the memberless-row edit: an empty `config` entered the hash; fix that, never report new numbers.
(3) A prompt hash moves. (4) Proof 3 diverges or refuses: print it, stop. (5) A check compares an old
digest as a constant: name it, stop (a step home holds old digests as data and is left).
**Keys.** L, P, B unmoved. **T: every optimizer's `Treatment.manifest`, so its digest; no prompt hash.** With it,
for every optimizer, each named for the operator in the report with old → new:
- every L4 seat key (`application/inner/spawn.py:254`, `cell_key(…, plan.treatment.digest, …)`), so a FRESH outer's
  bank and root cycle id: a fresh outer replays no cell banked before this landing and buys each again;
- a standing outer that is RESUMED keeps the bank its cycle drew (`session.py::drawn_bank`), so by reading it
  keeps its seat keys and replays its own cells. Read, not run: say so, never assert it;
- a standing campaign, closed rounds or none, resumes with no divergence and no fork offer (proof 3);
- campaigns minted before and after are two arms in the evidence reads (`evidence/read.py:690`,
  `evidence/head_to_head.py:517`); the round price prior starts empty (`head_to_head_price.py:114`); the replicate
  count restarts (`initialization/mint.py:373-377`).
Legs: no decision, request or derived value moves; the nested legs mint their outer under a new root cycle id.

## Link B [L: one move, one pure step]. A roster is filed whole and compared as it resolves, and the key hashes its model

**The decision.**
- **The roster is filed whole:** `filed_dump(experiment)`, no `exclude_unset`, at the mint and as a `moved_panel`.
  `ResolvedRunRecord.experiment`'s comment says so (`protocol.py:200` too, by the lander's hand).
- **Whether a launch's panel moved is read by the launch, which holds the stores and the connector; the store
  files what it is handed.** `Session.record_resolved_run` reads the standing roster (`STANDING_ROSTER`);
  `write_resolved_run` takes the launch's roster document and the moved one (or `None`), and keeps what is the
  ledger's: the standing roster carried FIRST into every record, and no append of an equal record. The store's
  own compare (`doc not in (None, held)`) is deleted, never kept beside the new one.
- **The compare, in this order:**
  1. the two whole documents are equal: not moved, and nothing is resolved (every stored roster is whole once
     the step ran, so an unchanged relaunch costs one dict compare);
  2. they differ, and the panel is one its model holds whole (`HarborPanel`, `DbllmbenchPanel`, a plugin's):
     moved;
  3. they differ, and the connector is a self-optimization one: the standing roster is read back through its
     model (`connector.pinned(standing.experiment)`, the read `Connector.pinned`'s docstring names) and both
     panels answer one new def on `ResolvedInnerPanel` (name it for what it returns), read off
     `resolved(stores)`. It returns exactly: each seat whole (`model_dump(mode="json")`) with the dataset it
     measures, and per seat dataset `cell.campaign.model_dump(mode="json")` less `optimization.nodes`, the
     selection's `prompt_hashes()`, and what link A's def returns (`select_optimizer(cell.campaign.optimization,
     root)`, as `spawn.py:165` selects it). Whole dumps, never `exclude_unset`, never a `NodeCall`'s or a layer's
     set keys, and no part of a treatment spelled here a second time. Moved where the two differ.
  - `session.py` asks it the way `inner_spawn_of` asks the cells (`:276-277`, `connector.self_optimization`;
    Symptom 11). A hook on `Connector`, or a callable handed to the store, is a stop: name why the existing read
    fell short.
  - **Never a seat key, a treatment digest or a cycle id in it:** both rosters are resolved by the launch's code
    against the seat datasets as they are at the launch, so a code default or a treatment that moved under both
    moves neither against the other. What a seat's own block or the code moved under a standing outer is the
    bank's (its seat keys), not the panel's.
  - **A standing roster that no longer resolves is a moved panel, banked as one, and the launch runs:** the
    launch's own panel resolved under the same code and tier, so the two differ. Catch `OperatorInputError` on
    the standing roster's `resolved(stores)` alone (a seat dataset no tier holds, a geometry the code refuses:
    `inner/tasks.py:109-135`). **A standing roster its model does not validate raises, named, and is never
    caught:** `pinned` and `CampaignConfig.model_validate` (`tasks.py:130`) raise pydantic's `ValidationError`,
    which is a corrupt ledger or a landing that owed a step, not a moved panel.
- **Nothing resolved is filed**, so nothing stored moves for Symptom 7. `ResolvedInnerPanel.resolved`'s docstring
  (Symptom 9) and `ResolvedRunRecord.moved_panel`'s comment say what the compare reads.
- **`scripts/build_specs.py::landing_key_table` gains a `panels` part**, beside r16e's `reports` and built the
  same way (`report_models`, `:105-111`: built-in connectors alone): one entry per built-in connector that owns a
  panel, the schema of its `experiment_model`. Like a cell report, a roster is an open dict in its record's
  schema whose shape a model outside it holds; from here a field or a default that moves on a built-in panel
  model moves the key and owes a step. Mirror it wherever r16e mirrored `reports`.
- **One step at the `STEPS` tail, a PURE translator** (`maintenance/migration.py:1-3`), leaving your base's key
  and entering the key the `panels` part makes (name the translator for what it leaves true, as its neighbours
  are). It imports no connector and validates through no live model: this step is replayed under later code on
  every older home (`tests/edges/test_step_homes.py:37`, every box landing), where a live default would be that
  day's.
  - **It carries a literal table in `steps.py`: the defaults of the key it leaves**, by the campaign's connector
    name (`campaign.json`: `declaration.spec.environment.connector`), one entry per built-in connector that owns
    a panel and, under it, per nested model: `ResolvedInnerPanel` / `InnerTasks` (`inner_nodes`), each `Seat` of
    `inner_panel.tasks`, each `ManifestNodeOverlay` under `inner_panel.inner_nodes.<optimizer>.<node>`,
    `HarborPanel`, `DbllmbenchPanel` (§ trialled prints them at `6638a4e28`; read yours off your base). A stored
    roster holds `tasks`, never `axes`: it is a dump of the validated model (`InnerTasks._expand_axes` runs
    before validation).
  - Over every cycle ledger of the tree, inner trees included (read how `steps.py::_drift_names_laid_leaves`,
    `:1758`, walks lines), each `resolved_run` line's `experiment` and `moved_panel`, where not null, gains each
    table key it lacks, at every depth the table names. A key the roster holds is never overwritten; a key the
    table does not name (a lax model's extra) is left as spelled.
  - **Why it is owed:** link B files rosters whole and reads an L4 standing one back through its model; a roster
    left as stated would take whatever default the code holds that day. Filed whole now, while every default is
    the one it ran under (below), it never does.
  - A `moved_panel` that equals its line's `experiment` once both are whole becomes `null`: that launch resolved
    the standing roster, which is what `null` says. Count them apart ("false moves cleared"). This can leave two
    consecutive `resolved_run` lines equal, a pair the writer never appends (`campaign_store.py:699`): leave
    them, lines are addressed by offset. One that still differs stands as banked, an L4 one whose difference is
    a restated layer key included: a step holds no seat dataset to resolve it against.
  - **Refuses, named** (`StepRefusedError` on the ledger): **a roster whose campaign names a connector the table
    does not hold**, a plugin's, installed or not (its defaults are in no key part and on no file, so what the
    launch ran under is unobserved, and leaving it as stated would keep two forms at rest); a campaign file that
    names no connector. Never a guess, never a skip. This is the operator's decision, taken: say it in the
    report's operator appendix with the count your homes gave.
  - A line with both null, and a file already whole, is left byte-equal: a second walk counts nothing.
  - **The table is honest only while no default of a standing field moved since rosters were first filed
    unset** (Symptom 5). Prove both at your base, in the report: (a) `git diff b8ec9890f <BASE>` cut to the class
    bodies of `Seat` (`domain/l4/cells.py`), `InnerTasks` and its `mode="before"` validator `_expand_axes`
    (`application/inner/tasks.py`), `HarborPanel`, `DbllmbenchPanel` and `ManifestNodeOverlay`, each hunk
    classed: a field added with a default that states its absence is fine and named; a moved default is the stop
    below; (b) a throwaway that prints, per table entry, the table's value beside the live model's
    `model_fields[...]` default (and each `default_factory()`): equal, every one, and no defaulted field of a
    live model missing from the table.
**Owns:** `write_resolved_run` and its one caller `Session.record_resolved_run` (callers `mint.py:481`,
`open_cycle.py:196`, unedited); the new def on `ResolvedInnerPanel`; `landing_key_table` (holders
`build_specs.py`'s `main`, `domain/kinds.py`'s and `landed.py`'s comments); the new translator and its `STEPS` row.
**Probes (before → after):** `git grep -c "exclude_unset" -- promptpotter/infrastructure/store/campaign_store.py`
1 → nothing; `git grep -c "doc not in" -- promptpotter/infrastructure/store/campaign_store.py` 1 → nothing;
`git grep -c "\.pinned(" -- promptpotter/application` nothing → 1 (`session.py`); `git grep -c '"panels"' -- scripts/build_specs.py` nothing → a
count; `python scripts/build_specs.py` prints `wrote` for `landing_key.json`, its diff the `key` line and the
`panels` part alone; `git grep -c "Step(" -- promptpotter/application/maintenance/steps.py` rises by one; the new
translator's body names no `connectors` import and no `model_validate`.
**Proof:**
1. **Re-test (i), through the world** (a throwaway, never committed, built as
   `test_a_moved_panel_is_banked_as_moved_while_the_measured_roster_stands` builds its launches, on a
   `HarborPanel`): launch, the same panel with `binary_reward: false` stated, then `binary_reward: true`:
   `moved_panel` reads `None`, set, set at base and `None`, `None`, set at the link.
2. **Re-tests (ii) and (iii) and the two faults, through run init's door** (a throwaway; EVERY row is required,
   none may read `NOT RUN`): the L4 outer `tests/edges/factories.py::l4_panel` installs, opened by
   `factories.py::opened_round`, then relaunched under each panel below (through `World.resume` where the world
   resumes an outer; else `Session.record_resolved_run` again with the launch's panel swapped for the re-read
   one, as the planner did, and say which). Print `moved_panel is None` and whether the standing roster is the
   mint's, per row. Expected, as § trialled:
   - `inner_campaign.run_seed: 0` stated: `None`. At base: set.
   - `inner_nodes.potter.l1_generate.config.n_variants_steer_cap: 3` stated: `None`. At base: set.
   - `inner_campaign.optimization.budget.rounds: 3`: set. One seat's `run_seed: 7`: set. That knob at 2: set.
   - the mint's panel again: `None`.
   - **the CAPO seat's dataset removed from the tier, the panel cut to the potter seat: set, and no raise.**
     Print the readout's line for it (`views/readout.py:253-256`), for Symptom 12.
   - **a key of the standing roster renamed in its ledger line: `ValidationError`, raised.**
3. **The step, on a home it did not write:** `python -X utf8 -m pytest tests/edges/test_step_homes.py
   tests/edges/test_landing_steps.py tests/edges/test_wiring.py tests/edges/test_inner_tasks.py
   tests/rules/test_spawn.py -q` green, unedited. Print the step's own line over home `88d7a519e9b05eae` (its
   `said`): it counts one roster (the planner's probe added 20 leaves there). A count of nothing over every home
   is a failed proof, never a new home. Then the table proof (b) above.
4. **The key hashes the model** (throwaways, each reverted; print the key before the `panels` part and after it,
   per case): `Seat` given one more defaulted field; one `Seat` default moved (`run_seed: 0` → 1), the case the
   part exists for; one `default_factory` default moved (`InnerTasks.inner_nodes`). Say for each whether the
   schema, so the key, moved. A moved default that leaves the key unmoved with the part in is a stop.
5. `python scripts/gate.py --changed` green; `--digests` equal to link A's.
**Stop-if:** (1) A default of a standing field moved in the span: the table would write a value the launch did not
run under. Stop link B, name field, both values and commits. (2) The translator needs a fact that is on no file
of the tree: stop, name it. (3) `test_step_homes.py`, `test_landing_steps.py` or `test_wiring.py` needs an edit to
pass: stop, never edit them. (4) A committed step home holds a roster of a connector outside the table: the
step would refuse a home the gate replays; stop, name the home. (5) A row of proof 2 reads other than expected:
print it, stop; a false move left is the root not closed, a real move missed is worse. (6) The compare needs a
seat key, a treatment digest or anything a launch files: stop, named. (7) Resolving the standing roster at a
launch sends a request or builds a bank (`spawn.py::panel_rows` does both; `resolve_cells` does neither): stop.
**Keys.** **L: one move**, your base's key (`c9db3e7966ec41bb` planned) → the key with `panels`; report both, and
the step's line. P: none expected (`ResolvedRunRecord`'s schema does not move here; `python
scripts/build_ts_types.py`: unchanged). T, B: none. Legs: none expected to move (no leg was run on this link's
compare); a leg home is landed fresh.

## Link C [L: one move, one pure step; P: one move]. A launch files what it ran, and its notice names each value that moved since the launch before

**The decision.**
- **A launch files what it ran that its declaration did not state**, on its `RunWiringRecord`, always:
  - `treatment`: the running `Treatment` (what `declare_run_wiring` computes at `wiring.py:208-210`);
  - `default_laid`: the bench's laid leaves by dotted path (`datasets/authored.py::default_laid`, as
    `session.py:176` calls it);
  - `manifest_laid`: by dotted path, each leaf of what link A's def returns (the manifest's rows and each
    member's knobs: `knobs.l1_generate.n_variants: 4`). A list is one leaf. One small def on `ManifestSelection`
    flattens it, unless a leaf walker the repo already holds fits (`git grep -n "def leaves\|def moved_leaves" --
    promptpotter`): reuse first. `None` only on a line link C's step filed.
- **`ResolvedRunRecord.default_laid` is deleted, with its FIRST carry** (`campaign_store.py:696`,
  `session.py:176`): the mint's `RunWiringRecord` holds the same leaves, and a value two records file is two
  mechanisms.
- **`pipeline_resolve.py::defaults_drift` compares a launch with the launch before it, value by value.** It takes
  the chain's last `RunWiringRecord` (`CampaignStore.last`, `campaign_store.py:602`: chain-wide, as the record's
  docstring says a fork stands on its parent's) and the launch's three values, and returns `None` at a mint
  (no record before) and where nothing moved. `declare_run_wiring` reads the last record before it appends its
  own; `mint.py:298` hands it the `wired` it already read at `:293`. Its signature takes no `Campaign` and reads
  no `campaign.treatment`: the mint's treatment is the mint's `RunWiringRecord.treatment`.
- **`DefaultsDrift` holds what moved, never two treatments:**
  - `bench: list[MovedDefault] | None`: each bench leaf, the launch before's value → this launch's;
  - `manifest: list[MovedDefault] | None`: each manifest leaf, likewise. **`Treatment.manifest`, the hash of
    those leaves, is compared nowhere**, so a recipe that moves with no leaf moved says nothing;
  - `parts: list[str]`: each other field of `Treatment` that differs (`optimizer`, `version`, `prompt_hashes`,
    `behaviour`). These have no value form on file: a prompt hash is the rendered prompt's, which a resume
    already diverges on, and `behaviour` is a code key that moves by design;
  - `None` in `bench` or `manifest`: the launch before filed none (a line link C's step filed), so what moved is
    unknown, never nothing. `moved()` keeps its signature and says it as it says the bench's today: "optimizer
    manifest unknown (launched before a launch filed it)";
  - `declared` and `running` are deleted: the launch before's record and this one's `treatment` are them.
  `MovedDefault`'s docstring says "the launch before" where it says "the mint".
- **It speaks once, on the cycle it applies to:** a drift is filed on the launch at which a value moved and on no
  later one, so `views/readout.py:350-355`, unedited, prints its line once, in that launch's readout, and its
  sentence stays true ("moved since it was declared … this launch runs today's values"). The served fold serves
  the last launch's drift (`dashboard_fold.py:257`, LAST wins, unedited); its `Field` description (`:184-189`)
  says "since the launch before" and what each `null` means.
- **One step at the `STEPS` tail, a PURE translator**, leaving the key link B entered and entering the key your
  reshaped `kinds` rows make. It spells its own compare; it calls no live def and validates through no live
  model. Per campaign tree, each chain's ledgers in order (root, then each fork's; read how `CampaignStore.last`
  reads `CHAIN` for the line before a fork's first):
  - each `run_wiring` line gains `treatment`: its `defaults_drift.running` where it files a drift, else its
    campaign's `campaign.json` `treatment` (that is `defaults_drift`'s own rule at the key it leaves, `:417-418`:
    no drift means the two were equal);
  - `default_laid`: the chain's first `resolved_run.default_laid` with its drift's `bench` leaves laid over
    (`now`; a leaf whose `now` is `null` is dropped); `null` where the mint's is `null` or the drift's `bench` is;
  - `manifest_laid: null`;
  - `defaults_drift`, re-read against the `run_wiring` line before it in its chain: `bench` the leaves that
    differ between the two `default_laid` (`null` where either is); `manifest` `[]` where the two old
    `treatment.manifest` hashes are equal (one recipe hashed both), else `null` (moved, its leaves unknown);
    `parts` as above; the whole drift `null` where all three are empty, and on a chain's first line;
  - each `resolved_run` line loses `default_laid`;
  - count each (lines given a treatment; drifts cleared because they repeated an earlier launch's; drifts whose
    manifest leaves read unknown). A campaign file with no `treatment`, or a drift of a shape the key it leaves
    never wrote: `StepRefusedError`, named.
- **What a campaign minted before this landing prints, once:** its last line holds `manifest_laid: null`, so its
  first launch after the landing says "optimizer manifest unknown (launched before a launch filed it)" and files
  its own leaves; the launch after that says nothing. That is true and not avoidable honestly: no file holds the
  values its old hash was made of, so no step can say they did not move.
**Owns:** `defaults_drift` (callers `wiring.py:205`, `mint.py:298`); `DefaultsDrift` (holders: census 5);
`RunWiringRecord` (writer `declare_run_wiring`; builder `tests/edges/factories.py::run_wiring`; the fold reads
fields this link keeps); `ResolvedRunRecord.default_laid` (reader `pipeline_resolve.py:407`, writer link B's two
defs); the flattening def; the translator and its `STEPS` row.
**Probes (before → after):** `git grep -c "declared=campaign.treatment" -- promptpotter` 1 → nothing; `git grep -c
"default_laid" -- promptpotter/infrastructure/store/campaign_store.py promptpotter/application/session.py` 2 and
2 → nothing in either (print any line left, with its reason); `git grep -n "default_laid" -- promptpotter/domain/records/run_wiring.py` names `RunWiringRecord`'s field
and no `ResolvedRunRecord` one; `git grep -c "manifest_laid" -- promptpotter` nothing → a count; `git grep -c
"Step(" -- promptpotter/application/maintenance/steps.py` rises by one more; `python scripts/build_specs.py` and
`python scripts/build_ts_types.py` each print `wrote`.
**Proof:**
1. **Four launches of one campaign, in one process** (a throwaway; potter, `World.campaign(rounds=4, rows=32,
   step_rounds=1)`, then `World.resume(hop, step_rounds=1)` three times; print the chain's last
   `RunWiringRecord.defaults_drift`, as `moved()` where set, after each):
   - mint: `None`;
   - resume 1, `ManifestSelection.treatment` patched as link A's proof 3 patches it (the hash moved, no leaf
     did): **`None`**. At link A's commit this read `['manifest']`;
   - resume 2, link A's def patched so one knob's value reads 5 for 3: one leaf, `knobs.<node>.<knob>: 3 → 5`;
   - resume 3, the same patch still on: **`None`**.
2. **A campaign minted before the landing** (a throwaway): mint one as proof 1 does, set `manifest_laid` to
   `null` in its `run_wiring` lines as the step files them, resume twice: the first resume's drift reads the
   unknown line, the second `None`. Print the readout line the first prints.
3. **A bench default, once:** proof 1's campaign shape, with `authored.py::default_laid` patched to return one
   leaf at another value from resume 1 on: resume 1 names that leaf, filed → now; resume 2 reads `None`.
4. **The step, on homes it did not write:** `python -X utf8 -m pytest tests/edges/test_step_homes.py
   tests/edges/test_landing_steps.py -q` green, unedited; print the step's `said` over each committed home that
   holds a `run_wiring` line: every such line gained a treatment, and the counts above. Then one home's ledger,
   before and after, for one line that filed a drift at base (or say no committed home holds one).
5. **`ConfigDriftError` still names what moved:** `python -X utf8 -m pytest tests/edges/test_wiring.py -q`
   green, unedited (`test_a_resume_whose_origin_moved_refuses_naming_what_moved` resumes through
   `resolve_resume`); print the `defaults_moved` detail one refused resume carries.
6. `python scripts/gate.py --changed` green; `--digests` equal to link A's.
**Stop-if:** (1) Proof 1's resume 1 reads anything but `None`: a hash is still compared; stop, name the def.
(2) Any launch after the one a value moved at files a drift for it: stop. (3) A reader of `DefaultsDrift.declared`
or `.running` outside census 5: name it, stop. (4) A webapp file reads `defaults_drift`'s old fields (`git grep -n
"defaults_drift\|DefaultsDrift" -- webapp/app webapp/components webapp/lib ':!*generated*'` prints nothing at
`6638a4e28`): a hit is a cut, named. (5) `views/readout.py` needs an edit: stop, it is r16e2's; say what line
would be false. (6) The translator cannot tell a chain's order from the tree's files: stop, name the ledger.
(7) `test_step_homes.py` or `test_landing_steps.py` needs an edit: stop.
**Keys.** **L: one move** (link B's key → yours), one step. **P: one move** (`DefaultsDrift`'s served shape;
`RunWiringRecord` is on no wire): report `SERVED_CONTRACT` old → new, and that no webapp reader moved. T, B: none.
Legs: none expected to move; a resumed leg files no drift before or after (the planner ran none).

## The tip's proof (once)

`python scripts/gate.py --py --web --against <BASE>` at the tip, covering the three links: green, every leg
`UNMOVED; derived UNMOVED`, and the behaviour keys file printed `unchanged`. Beside it:
- `--digests` on both sides: the five `treatment:` lines differ, `estimator` does not;
- per nested leg, from the `leg <name> <home>` line the build prints, on both sides: the outer's root cycle under
  `…/campaigns/promptpotter-self.*/cycles/`, which differs, and potter's own in a straight leg, which does not;
- `git diff --stat <BASE> HEAD -- promptpotter tests webapp scripts` names § File set alone (regenerated files
  apart).
**Stop-if:** (1) a leg's decisions, requests or derived values move: a defect, stop, named. (2) A leg whose moved
lines differ only in the outer's root cycle id or a seat key is the canon's gap, not this chain's: no rebuild;
report leg, file and both lines, push `wip/r19c`, stop. (3) The behaviour keys file reads anything but `unchanged`.

## Proof scripts

1. **The treatment probe** (a throwaway; print it verbatim in the report). Enter through
   `maintenance/landing.py::entry_root()` under a scratch `PROMPTPOTTER_HOME`. For each
   `optimizer_names(root)` and each `arm_gate` of `off`, `review`, `author` (a refused selection is printed and
   skipped): `choice = bench_choice(root, name).model_copy(update={"arm_gate": gate})`, `selected =
   select_optimizer(choice, root)`, `base = selected.treatment(frozenset(Presumption), PackShelf(install=
   root.block_packs, account=None))`. Print `base.digest`, `base.manifest` and `stable_hash(base.prompt_hashes)`.
   Then, with `with_key(node, key, value) = choice.model_copy(update={"nodes": {node:
   ManifestNodeOverlay(config={key: value})}})` and a selection that raises skipped:
   - **stated:** for each `node` in `selected.member_nodes` and each `key, value` of
     `selected.knobs(node).model_dump(mode="json")` with a value: is the digest of `with_key(node, key, value)`
     equal to `base.digest`? Count equal and unequal; list the unequal, marking a key absent from
     `selected.manifest.nodes[node].config.laid_keys()` "(unlaid)".
   - **moved:** for each row of `selected.manifest.nodes` and each key of its knobs and its laid config, the first
     other value the selection takes (a number ±1 or +2, a float halved, a flipped bool, another member of the
     knob field's `Literal`, the list less its last entry or with its first repeated, the string with `x`
     appended): is the digest unequal? Count moved; list each **silent** key and each **untried** one.
   - **unwalked:** each row not in `selected.member_nodes`, with its kind and its laid config keys.

## Lander's checks

1. `git diff --stat <BASE> arc/r19c` names only § File set. `git diff --stat <BASE> arc/r19c -- tests scripts`
   shows `tests/edges/factories.py`, `scripts/build_specs.py` and, where the report names a raise,
   `complexity_ledger.py`.
2. **Link A moves every optimizer's treatment digest, with no step.** A stored digest is not a shape. **The
   operator's yes on this move was pending when the chain was planned: confirm it before the cherry-pick.** The
   three links land together or not at all: link A without link C prints a false line on every standing
   campaign, and link C's notice reads link A's def. On a yes, say to him and in the CHANGELOG, with each old →
   new digest:
   - **a fresh L4 outer re-buys its cells:** every seat key moves, so it replays no cell banked before this
     landing; a standing outer that is resumed keeps its own (read, not run);
   - **a plain resume runs:** it does not stop and offers no fork (no prompt hash moved). The first launch of a
     campaign minted before this landing says once that its optimizer manifest is unknown (no file holds what
     its old hash was made of); no launch after that says it;
   - campaigns before and after are two arms in the evidence reads; the price prior and the replicate count
     restart, for every optimizer.
3. **No paid L4 run between r19b's and this landing counts on replay after it**: a cell banked there is paid for
   and bought again by the next fresh outer.
4. **Both steps walk every home at the next landing: `land-data --dry-run` on the desk and on the box first.**
   Link B's refuses every campaign whose roster's connector is a plugin's, installed or not: the refusal names
   the ledger, and that campaign is the operator's to drop or to translate by hand before the landing.
5. Landing order beside the other stepping chains: r16e link A (landed), then r19c, r10c, r16e2 in the order they
   report. Re-chain each `Step`'s from-key to the tail and regenerate `landing_key.json` and the specs after
   each cherry-pick. r10e and r21b are re-based on this chain; rerun link B's proof 2 after r21b lands.
6. The ledger (R19): strike both rows; R19 holds none and closes (its header, the at-a-glance row and its
   probe line with it). Row 1's wording is corrected from the report. Symptoms 10 and 11 go to r10e's brief;
   Symptoms 8 and 12 are filed under the roots they name or declined, named, at this landing.
7. **Lander only:** the planner's trials at `4af40f697` ran `scripts/offline_run.py --straight --l4 smoke` from
   scratch worktrees, and the leg store is the clone's (`scripts/processes.py::clone_cache`), so the desk
   checkout's store holds twelve entries of theirs: six built on uncommitted edits (`straight/capo/2d54042b876f…`,
   `straight/capo-pobb/3dead2cc4392…`, `straight/gepa/8d7561a3e97a…`, `straight/levi/6d2c0bb48076…`,
   `straight/potter/69e3454ca10d…`, `nested/potter/d3a21668e209…`) and six on `4af40f697` unedited
   (`straight/capo/dc5fcb2e078a…`, `straight/capo-pobb/777a1a7573cc…`, `straight/gepa/a3ade6142faf…`,
   `straight/levi/d4bb6e3e5794…`, `straight/potter/9feda368268a…`, `nested/potter/ce9b0fa955b2…`). Delete the
   first six before the desk gate.

## Report (`report.md` on `out/r19c-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>` or `NOT RUN: <why>`: [base sha;
the three WAITS-ON lines; the `dashboard_fold.py` anchor] [census 1-5: counts, new hits classed] [A probes] [A proof 1: stated
3 → none; moved, silent, untried, unwalked] [A `--digests`: five old → new, equal to planned or named] [A proof 3]
[A proof 4: the memberless row at 1 and at 2] [A: is a memberless non-gateway row executed, or the def that drops
it] [B the default span, each hunk classed; the table against the live models] [B probes]
[B proof 1: three launches base → link] [B proof 2: eight relaunches, and by which door] [B proof 3: the step's
line over `88d7a519e9b05eae`] [B proof 4: three cases, key before → after] [C probes] [C proof 1: four launches]
[C proof 2: unknown once] [C proof 3: a bench leaf once] [C proof 4: the step's lines] [C proof 5] [landing key:
base → link B → link C] [served contract old → new] [tip `--against`: legs UNMOVED, count; behaviour keys; the
outer's root cycle both sides] [the tip's diff]. Then per link: the commit, +added/−deleted under `promptpotter/`
and in test code; `test_lines`, `test_facts` before → after; `package_lines` and any `BASELINE` raise with its
reason; key moves; decided in-run.
Appendices:
- **For the operator** (plain words, old → new digests), first line: "A fresh L4 outer re-buys its cells; a plain
  resume runs, and a campaign started before this release says once that its optimizer manifest is unknown."
  Then the lines of § Lander's checks 2 and 4, each true to what you ran, "read, not run" where you did not, and
  the count of rosters link B's step refuses over the committed homes (none expected).
- **CHANGELOG lines** (a user's view): "An optimizer setting written out at its default value no longer counts as a
  different optimizer." "Every optimizer's identity changed in this release. A new self-optimization run measures
  its cells again instead of replaying earlier ones, and campaigns started before this release are compared
  apart from campaigns started after it." "A campaign you resume now tells you which default moved, with its old
  and new value, once, at the launch it moved; it no longer repeats the warning at every launch. The first
  resume of a campaign started before this release says once that its optimizer's earlier settings were not
  recorded." "A panel that spells out a default, or a self-optimization panel that spells out a setting its
  seats already had, no longer reads as a different panel than the one a campaign measured." "A landing refuses a
  campaign whose panel belongs to a plugin connector: its defaults were never recorded."
- **Lander edits** (verbatim, applied at the landing, never by you): `promptpotter/connectors/protocol.py`,
  `experiment_model`'s docstring: "A pinned panel is its unset-free dump." becomes "A pinned panel is its whole
  dump." Add any other line of a file outside § File set that a link makes false, with its exact new text.
- **Proof scripts** (verbatim). **Rows closed** (bold titles; row 1 with its corrected wording).
- **Rows to file:** none. **For r10e's brief:** Symptoms 10 and 11. **For the lead:** Symptoms 8 and 12, each
  with its root and what you measured of it.
- **Symptoms** (`file:line`, symptom, suspected root).
