# knobs-model: a knob's couplings come from where the knob is declared (move 9)

**BASE:** `529c5856a` (origin/release/next). Every file:line was read there. `common.md` binds you; where it differs,
this brief wins (data migrates by a step, never a wipe: root `CLAUDE.md` § Non-negotiables).
**Keys:** links 1–3 move NO behaviour key and no landing key: they edit no member package and no toolkit file
(`scripts/offline_run.py::unrun` keys `optimizers/<package>/**`, `optimizers/*.py` and `variation/`;
`optimizer_contract.py`, `optimizer_manifest.py`, `config_map.py` sit outside). At BASE: potter `31851c5d539fdc6d`,
capo `d867633c066c3a33`, capo-pobb `67560c03becb8fac`, gepa `641bf5a3db13e478`, levi `384153aa1f7aba2d`, estimator
`9938073f025fe11e`, landing key `b8dc6f35352bd8bf`. A move of any in links 1–3 is a failed proof: no digest folds a
preflight note (`offline_run.py:1715` reads a `run_phase`'s phase and stop alone) and the world holds out a demo pool
(`offline_run.py:369`), so link 2's renamed note is not said there.
**LINK 4 MOVES KEYS: potter, capo, capo-pobb and gepa** (it edits `race.py`, which those packages import, and
potter's package; levi imports no `race`). It goes on its own branch, so the lander lands 1–3 now and 4 inside
window-c's key window, where the one regeneration is. No link moves a filed shape: `Coupling`'s dumped fields
(`domain/phase_acts.py:89–97`, filed through `records/run_phase.py`) stay; only `predicate` (excluded from the dump)
is free. A link that would move `landing_key.json` stops and is named.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- A coupling is bound to its run in three places with three signatures. `Coupling.predicate` is
  `Callable[..., bool]` and `violated(*facts: object)` (`phase_acts.py:98–102`): the bench's take `(config, budget)`
  (`config_map.py:130, 141`), a member's `(config, knobs, declared, selected)` (`potter/couplings.py:20–57`), and two
  binders re-derive the member's four facts: `config_map.py::_member_couplings` (:150–172) and
  `optimizer_manifest.py::_refuse_couplings` (:662–673, passing `None` for the config).
- The bench's config map words a member's fact: `_draw_couplings` (:175–193) imports `CountKnob` and `DemoPool` to
  say what a shot count needs, and names the knob by `member.name` while `CountKnob.count` reads it through
  `reached_knobs` (the consulted owner's). All three draws at BASE own their knob (`capo/members.py:103, 209`,
  `potter/members.py:211`), so no ghost is served today; nothing checks it.
- #94 and #97 add knobs next (`design-root-moves.md` 9e): each new coupling would be written against these binders.
- The end shape names the move and bounds no shape: `architecture.md:46–47` (an optimizer's knobs are its nodes'
  `config`, declared), `backbone-v2.md:88`.

## Where the plan is wrong
- window-b § Next pass 2's four line numbers hold at BASE; its "Probe 3 → 0" counts the three defs.
- `design-root-moves.md` 9a says the served row facts (`source`, `never_axis`, `pickable`, `role`) are assembled in
  `pipeline_responses.py`. Read: `_knob_rows` (:651–670) sets `source` off the fold's stamps and the literal
  `pickable="any"`; `never_axis`, `role` and `pickable` are call-key rules in `domain/pipeline_schema.py` (:697–721)
  that no knob has. Both row builders already read one def, `pipeline_schema.py::knob_row` (:831; callers
  `pipeline_responses.py:665`, `pipeline_schema.py:1251`). Making those three "field metadata" would invent a
  declaration nothing reads: no link. The served-row half of move 9 is link 3 alone.
- 9a's demo says `--help` shows a new knob. No def lists a knob in help (`presentation/cli/main.py:429, 465` are
  prose): § Next pass, not here.
- 9b found no ledger row. Two exist: `code-debt-cleanup.md:641–648` (its third clause is `_draw_couplings`' name)
  and `:662–664` (the ledger's private imports). The first row's re-test can never read 0: `maintenance/steps.py:445,
  451` is a step that must keep the string. Link 2 re-scopes it.
- 9c says the move must sit in the key window. Only link 4 must.
- No `severity="refused"` literal exists at BASE (7 lines: 6 `inert`, 1 `collision`), so `_refuse_couplings` refuses
  nothing today. Narrowing `CouplingSeverity` moves a filed shape: not here, a Symptom.

## Links (one commit each)
**Doors:** every link lands below the doors: the preflight's notes (`preflight.py:151`, every Start), the `config-map`
read (`read_params.py:786`: REST, its CLI verb, the webapp's `KnobClashes.tsx` and `RowHoverCard.tsx`) and the
selection every entry resolves (`select_optimizer`). No route and no served type moves. Link 2 renames one
coupling's `name` in `ConfigMapResponse.couplings` and `active`. Regenerate types and served values by their
scripts (`served-values.generated.ts` holds no coupling at BASE: expect no diff, and say what moved).

### 1. One binder of a member's couplings
- **Wrong:** the two binders above. The ghost check (`config_map.py:155–156`) runs on the config-map path only.
- **The decision:** the selection binds each member's couplings once, a read on `ManifestSelection`: the knob names
  made dotted paths (`node_config_path`), a name the member's knob model lacks refused there, the predicate bound to
  that member's knobs, declared knobs and the selection. `_refuse_couplings` and `declared_couplings` read it;
  `_member_couplings` and `_member_predicate` go. `check_couplings(selected, config, budget)` keeps its signature,
  and `declared_couplings` its order (the bench's, each member's in roster order, then the draws').
- **Holders:** `config_map.py:150–172, 196–201`; `optimizer_manifest.py:662–673, 904`; readers `preflight.py:151`,
  `pipeline_responses.py:684, 689`; `tests/rules/test_optimizer_members.py:25, 82`.
- **Probe:** `git grep -cE "member\.couplings" -- 'promptpotter/*.py'` 2 (two files) → 1;
  `git grep -cE "_member_couplings|_member_predicate" -- 'promptpotter/*.py'` 4 → 0.

### 2. A shot count's coupling is its draw's
- **Wrong:** `_draw_couplings` and `_starves_shots`, as above; its name, `<node>.shots_without_demo_pool`, is a
  deleted validation reason's (`steps.py:444–456` translated that reason away).
- **The decision:** `optimizer_contract.py::CountKnob` (:135–145) states its coupling: it already names the knob
  model and the knob, so the path is the OWNER's (`ManifestSelection.knob_owner`), never the drawer's. Link 1's read
  yields it after the members' own. Named for its knob (`<owner>.<knob>_without_demo_pool`); a name is a free
  string in a filed note, so no step. `config_map.py` drops `CountKnob`, `DemoPool` and `functools`.
- **Holders:** `config_map.py:1, 10, 15, 175–197`; `optimizer_contract.py:135–145`; `optimizer_manifest.py:413`
  (`shot_cap`, a second reader of the same draw: it stays); `code-debt-cleanup.md:645–648` (cut the row to its open
  half; its re-test becomes `_stamps` names no catalogue).
- **Probe:** `git grep -cE "_draw_couplings|_starves_shots|CountKnob|DemoPool" --
  promptpotter/application/config_map.py` 8 → 0; `git grep -c "shots_without_demo_pool" -- promptpotter
  ':!promptpotter/application/maintenance/steps.py'` 1 → 0; the design's fixed point,
  `git grep -cE "_member_couplings|_draw_couplings" -- 'promptpotter/*.py'` 3 → 0.
- **A rule fact** (a row beside `tests/rules/test_optimizer_members.py:73–85`): capo on a split with `demo: 0` is
  told a shot count is inert; at `demo > 0` it is not. The ghost path is link 1's refusal, in production.

### 3. The knob walk is public
- **Wrong:** `scripts/complexity_ledger.py:554, 930` imports `config_map._walk` and `_unwrap_optional` and re-walks
  `CampaignConfig`'s annotations by path (:559–565) to find what a knob holds (row `code-debt-cleanup.md:662–664`).
- **The decision:** `config_map` serves the walk by a public name, and `KnobDecl` carries what the ledger re-derives
  (the field's annotation), so the ledger reads decls and imports nothing private. Grep the new name first.
- **Holders:** `config_map.py:26–77`; `scripts/complexity_ledger.py:551–565, 928–937`; readers of `KNOBS` and
  `node_decls` (`pipeline_resolve.py:10, 336`, `pipeline_responses.py:9, 657, 669`;
  `tests/edges/test_fork_steer.py:23, 186` reads the groups). The surface ledger's `config_leaf_fields` row reads
  the same number before and after (`complexity_ledger.py:977`).
- **Probe:** `git grep -cE "import .*\b_(walk|unwrap_optional)" -- scripts/complexity_ledger.py` 2 → 0. Close the row.

### 4. Couplings are declared on the model that declares the knob [KEYS: potter, capo, capo-pobb, gepa]
**Separable. Branch `arc/knobs-model-2` off link 3's tip (the runner's authorized second branch), its wip pushes to
`wip/knobs-model`; never on `arc/knobs-model`.**
- **Wrong:** three side tables, each policed by a check of its own: the bench's `COUPLINGS`
  (`config_map.py:120–147`) with an import-time ghost block (:204–209); `potter/couplings.py` (73 lines: `POBB`
  handed to `Race("pobb", PBestTest, POBB)` at `potter/members.py:691` through `race.py::Race.__init__` :84–85;
  `LADDER` built off `_READ_ON`, whose assert :53 polices it against `EscalationKnobs`' fields, hung on a member at
  `members.py:607`); `NodeMember.couplings` (`optimizer_contract.py:458`).
- **The decision:** a knob model states its couplings (a `ClassVar` on the model: `PoBBKnobs`, `EscalationKnobs`,
  the config model whose fields the two bench couplings name), in names relative to itself. Link 3's walk yields
  them with its prefix, and its one ghost check replaces the three. One typed predicate signature for all: the
  model's own value plus one facts value (config, budget, declared, selection); `Callable[..., bool]` and
  `*facts: object` go. `NodeMember.couplings`, `Race.__init__`'s third parameter, `potter/couplings.py` and the
  import-time block go; link 1's read keeps the draws' couplings alone. The walk stays in `config_map.py`;
  `_refuse_couplings` reaches it without raising a `ladder_edges` row (both files are rank A1: check `--edges`),
  else the link stops and says so.
- **First, prove it is faithful:** at link 3's tip, dump `declared_couplings` (name, knobs, severity, relation,
  consequence) for each of the five manifests; the same dump at link 4's tip is equal, in order. `pobb` is one
  registered member, so capo-pobb reads `POBB` at BASE too: no optimizer gains or loses a note.
- **Holders:** `potter/couplings.py` (whole); `potter/members.py:35, 115, 607, 691`; `potter/knobs.py:199`
  (`EscalationKnobs`); `race.py:56, 84–85, 471` (`PoBBKnobs`); `optimizer_contract.py:42, 458`;
  `domain/phase_acts.py:98–102`; `config_map.py:112–147, 196–209`; `domain/campaign_config.py` (the config model);
  `tests/rules/test_optimizer_members.py:73–85`. `COUPLING_SEVERITY_TONE` (`config_map.py:113`, mirrored to
  `KnobClashes.tsx:43`) stays.
- **Probe:** `git grep -cE "member\.couplings|self\.couplings|^COUPLINGS|couplings: ClassVar" -- 'promptpotter/*.py'`
  6 lines in 5 files → 3 (one `ClassVar` on each of the three declaring models);
  `git grep -cE "Callable\[\.\.\., bool\]|\*facts: object" -- promptpotter/domain/phase_acts.py` 2 → 0;
  `potter/couplings.py` is gone.

## Owns
Links 1–3: `application/config_map.py`, `optimizer_manifest.py::_refuse_couplings` and the new read,
`optimizer_contract.py::CountKnob`, `scripts/complexity_ledger.py`'s knob readers, the rule fact. Link 4 adds the
holders it lists. **Never touch:** `Coupling`'s dumped fields and `CouplingSeverity`; `CampaignConfig`'s fields (each
moves every `measured_address`; a `ClassVar` is no field); `maintenance/steps.py`; `scripts/gate.py`,
`scripts/gatehouse/*`.
**Shared files** (two chains run beside you; edit only your defs, never theirs):
- `optimizer_contract.py`: yours `CountKnob` (2), `NodeMember.couplings` (4); `rewrite-kind` edits `RewriteKnobs`
  and `Proposer`.
- `race.py` (4 only): yours `Race.__init__` and `PoBBKnobs`' class body; `window-c` edits `field_p_best`,
  `PoBBCheck`, `BeatsBarTest`, `minibatch_improves`.
- `potter/knobs.py` (4 only): yours `EscalationKnobs`; `window-c` edits the recombination knobs (:120–131).
- `domain/campaign_config.py` (4 only): yours one `ClassVar`; `window-c` edits `origin_panel_cells`.
- `promptpotter/assets/behaviour_keys.json` (4 only): window-c regenerates it too; the lander regenerates last.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges` and `piece_edges` by pair, none raised.
- **At link 3's tip:** the full gate, then `gate.py --against <BASE>`: every fingerprint, the estimator, every
  optimizer's decisions and requests, and `WORLD` UNMOVED; `landing_key.json` unmoved; `land-data --dry-run` on a
  copied BASE home names nothing. The `config-map` answer of a potter and a capo campaign, BASE against tip: equal
  but the one renamed coupling.
- **At link 4's tip:** the same, against link 3's tip. MUST be named old → new: potter, capo, capo-pobb, gepa.
  UNMOVED: levi, `WORLD`, every decision and request (a fingerprint moves by its unrun AST alone). The estimator:
  named, moved or not, with its cause. The faithfulness dump, equal. Regenerate `behaviour_keys.json`, the estimator
  corpus and the generated files from a green build.
- **The surface ledger:** no row raised. **Docs, same commit:** `code-debt-cleanup.md:641–648, 662–664` as above.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `_refuse_couplings` and `CouplingSeverity`'s `refused` have no declarer at BASE (no such literal).
- `pipeline_responses.py:664` writes `pickable="any"` because `NodeConfigParam.pickable` is required and a knob has
  no steer bound; `:655–656` re-lays the node knobs into the dumped config to read a value by path.
- A member's knob model is dumped to JSON Schema twice: `config_map.py:50` and
  `optimizer_manifest.py::_carrying_knobs` (:708).

## Next pass (by def)
1. **A knob table for a node's keys** [none]: `PipelineNode`'s seven per-key fields are the parse-side copy
   (`code-debt-cleanup.md:656–661`); `pipeline_schema.py:1233–1252` builds a row from them, then overwrites it with
   `knob_row`. Gate: potter's prompt bytes unmoved.
2. **`--help` lists the knobs** [none]: `new --set` names a knob path only in prose (`cli/main.py:429, 465`); the
   lazy help imports no application model, so it reads a generated table off link 3's walk.
3. **#94's and #97's knobs** [potter, peers]: each a field, its coupling on its model (link 4's shape). After link 4.

**Push:** `arc/knobs-model` (links 1–3), then `arc/knobs-model-2` (link 4). **Report** (`out/knobs-model-report`,
≤400 words): links +added/−deleted; probes before → after; every digest and fingerprint old → new or unmoved, with
its cause, links 1–3 and link 4 apart; the landing key; the faithfulness dump; gate; Rows; Symptoms.
