# recon7 (all at af7b0a825; paths under promptpotter/; [U] = not verified)

## Q1 Cycle.optimizer readers
Def: application/bench/cycle.py:190 `Cycle.optimizer`, a functools.cached_property = select_optimizer(self.config.optimization) (:192). 29 reads. Steer enters only via round_context (runner/round.py:175).
NOTE: Treatment.digest, resolved_overrides and mint.treatment do NOT read Cycle.optimizer (see (b) end).

(a) STEERED, 17 (inside a round walk, has RoundContext `ctx`/`self._round`/closure):
- bench/node_context.py:200 _drawn (draws; round_ in hand)
- :351 BenchRuler.admission
- :452 BenchCalls.prompt (node_config + manifest)
- :456 BenchCalls.levers
- :463 BenchCalls._context (node_config -> routed call settings, temperature)
- :550 BenchChildren.child (length_budget)
- :604 BenchChildren.edit (length_budget)
- :621 BenchChildren._demo_keys (draws)
- :711 BenchContext.knobs (reached_knobs)
- :716 BenchContext.fire (selected = ..., uses [U])
- :746 BenchContext.access (selected = ..., uses [U])
- :754 BenchContext.drawn (draw_owner)
- runner/round.py:118 author_arm (shot_cap), has ctx
- :307 announce_opening (arms_per_round), has ctx
- :323 announce_opening (model(node) -> call settings shown in ProposeOpened)
- :527 close_round (round_facts(stood)); only cycle+round_num [U whether facts read knobs]
- runner/measure.py:362 readable closure (selector.covered(cycle.optimizer,...)), ctx in scope at :350

(b) CONFIG, 11 (identity/manifest/roster/drift/plan; must NOT see the steer):
- bench/cycle.py:242 replay_priors (SliceMap(self.optimizer.slices): roster of slices)
- bench/cycle.py:355 round_state (name, prompt_hashes(), outputs: identity stamped on the round)
- bench/resume.py:231 _divergence -> line_divergence(..., cycle.optimizer, ...); resume.py:104 `current = optimizer.prompt_hashes()` is the drift check
- bench/resume.py:235 _stale_generation(..., cycle.optimizer); :161-162 compares (manifest name, prompt_hashes)
- bench/node_context.py:271 BenchLineage.reelected: plan.reference.permanent. Plan structure, not a knob -> (b). (It has self._round, so a steer could reach it, but needs none.)
- node_context.py:529 BenchChildren.child (node_source(optimizer.name,...)), :631 _variation (optimizer.name): provenance name
- runner/round.py:178 round_context (plan; this is where the steer is attached, built BEFORE ctx exists)
- runner/round.py:187 run_init (plan.initializers; origin, once per cycle)
- runner/round.py:452 _crowned (elects_on: display metric identity)
- runner/round.py:534 close_round (phases for line_outlay)
Named identity paths, none via Cycle.optimizer:
- Treatment.digest domain/treatment.py:21; built by ManifestSelection.treatment application/optimizer_manifest.py:602 (hashes manifest, knobs per member_nodes, prompt_hashes), called from initialization/mint.py:248 on its own select_optimizer(self.cycle.config.optimization) (:244) and initialization/wiring.py:306. Config-only by construction.
- resolved_overrides application/optimizer_manifest.py:1160: pure fn of L4 overrides, used inner/spawn.py:112 (inner_campaign_id). Config-only.
- resume drift check: bench/resume.py:104,161-162 (above), plus entry.py:131/170 stamping prompt_hashes from its own select_optimizer.

(c) CANNOT REACH, 1:
- runner/measure.py:109 round_origin_panel(cycle, scoring_pool): round_cells(...) = panel layout size, signature has no ctx/round_num. Sole caller measure.py:385, in a fn that already holds ctx (:350 uses ctx) [U exact enclosing def], so the fix is passing ctx.

BenchLineage.reelected (node_context.py:249/271) = (b) CONFIG.

Other select_optimizer(config.optimization) callers outside Cycle (all config-only, unaffected): bench/held_out.py:291 (round_cells), commands/measuring.py:107, config_map.py:249, evidence/ab_replay.py:101, head_to_head.py:569, free_tier.py:159, preflight.py:99/154/334, jobs/holds.py:622, origin.py:102, pipeline_resolve.py:416/572, runner/entry.py:131.

## Q2 resolve_dataset( by name
Def infrastructure/store/dataset_access.py:367. 16 call lines (incl. :382 in definition_version).
DOOR (11):
- application/datasets/authored.py:368 draft_definition (DatasetBasis name)
- datasets/startability.py:73 offered_dataset(name)
- startability.py:78 campaign_dataset(stores, campaign) (campaign holds only dataset_name; this IS the by-campaign door)
- startability.py:131 dataset_reading(name)
- startability.py:195 checkin_rows (DatasetBasis name)
- inner/spawn.py:250 panel_rows (names from panel.cells.by_dataset)
- inner/tasks.py:140 InnerTasks.resolve_cells (panel names)
- jobs/launcher/admission.py:83 _definition_read.read (first read of a launch; name)
- pipeline_resolve.py:335 basis_source (draft basis name; same basis as authored.py:368 resolves again [U same flow])
- preflight.py:410 _nested_definitions (nested names from declared nodes)
- infrastructure/store/dataset_access.py:382 definition_version(name)
RE-READ (5), carrier to take:
- inner/spawn.py:271 _open_seat(cell.dataset): take the ResolvedDataset/RunnableDefinition panel_rows/panel cells already hold [U caller]
- origin_listing.py:130 list_origins: existence check on canonical.dataset_name -> campaign_dataset(stores, canonical)
- preflight.py:405 _nested_definitions(dataset_name): take the RunnableDefinition the caller's session/config holds (checkin/session.dataset) [U caller]
- views/measurement_log.py:416 and :418 _leaderboard_page: resolves cells.name twice (once via cells.stores, once via art_store); take one ResolvedDataset carried on CellsScope

Counts:
- select_optimizer( in initialization/mint.py: 2 (:172 in a campaign_config fn, :244 optimizer property).
- dataset_campaign_layers( : def authored.py:62; callers 3: authored.py:70, authored.py:180, pipeline_resolve.py:316.
- dataset_overlay: field domain/records/run_wiring.py:118; written initialization/wiring.py:255 and pipeline_resolve.py:655; read pipeline_resolve.py:533, pipeline_responses.py:757 (2 readers).
- HostDefinition keyword set: class application/embedded_run.py:80 (+ __all__ :49, isinstance :112); only construction presentation/teleprompter.py:112. Spelled 2 times (class fields + the one call) [U field list not read].
