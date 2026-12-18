# r21c report: STOPPED at link 4 (a journey breaks); links 1–3 green on `arc/r21c`

## Checklist
- Base `906c28cbb` (v0.9.2): TAKEN. Every WAITS-ON guard held; r16f/h/i have no `wip`. Census: six classes matched the brief, no new hits, no cuts.
- Link 1: TAKEN. Probes: `author=InputAuthor.OPTIMIZER` in pipeline_resolve 1→0; `individual_id=ArmKey(measured)` 1→0; `outer_arm: Mapping` 1→0; `OperatorInputError` in pipeline_manifest →0; `span.own` 3→1. Seat: OPERATOR→`OperatorInputError optimizer_overlay`, OPTIMIZER→`CellFaultError`; a valid arm's inner campaign/cycle ids equal base under both authors. Openers hand `pass_arm`.
- Link 2: TAKEN. Probes: `cell_hop`/`_seated`/`CellHop` →0; `except OptimizerOutputError` in spawn 1. Re-test: `ValueError` and `TypeError` → `CellFaultError {'refused','seat'}` as OPTIMIZER, `OperatorInputError` as OPERATOR. Beat: not laid→None; after mint = base body. Laid-before-mint and rebase not printed apart (None by code). Heartbeat: a clean body raises the beat's fault after it; a raising body keeps its own, with a note.
- Link 3: TAKEN. `OptimizerChoice` →0; `choice: OptimizationConfig` 3. Specs rewrite nothing.
- Link 4: **STOPPED: a journey breaks.** `tests/journeys/test_landing.py::test_a_landing_plans_every_file_each_leg_wrote_and_drops_none`: its landing process calls `plan_landing` → `check_treatment` → `select_optimizer` on a home it never entered. The judge reads `model_row` → `host_catalogue()` → `entered_home()`, which raises `RuntimeError`. At base, `_effort_floors` reaches `model_row` only for nodes laying no effort, so no selection there read the catalogue. The fix lies outside the file set: the catalogue read keyed by the selection's `Root`, not the process global, or `plan_landing` entering its home. Its proofs all held (Appendix B). The commit is `d9dfc1b92` on `wip/r21c`.
- Link 5: built on link 4's judge (`0fccc6a92`, `wip/r21c`): STOPPED with it. Its proofs held.
- Tip `arc/r21c` = `8298a13b2`: `gate.py --against 906c28cbb` 33 green, 105/105 legs UNMOVED. `--digests` line-equal to base. Landing key and served contract unmoved.
- At `0fccc6a92`: 2 red, `journeys` (above) and `equals-main`, where `capo/interrupted(/new)` moved derived files only (cache hits 3→4, `bought` 17→16). Decisions, requests and raw were UNMOVED; `capo/interrupted` is unmoved at `8298a13b2`.

## Commits (`promptpotter/` +/−; tests +/−)
1. `f6afc304b` +127/−72; +12/−3 (setup rewires: `identity_world.py`, `factories.py:156`)
2. `5fdbec6d5` +146/−87; +6/−3 (`test_spawn.py`, `identity_world.py`)
3. `8298a13b2` +10/−19; +4/−10 (`test_optimizer_manifest.py::_Packs.drawing`)
4. `d9dfc1b92` (wip) +87/−17. L `32e6e59479390a39`→`7773c4e420f3b89e`, parts: `model catalogue`, `mint-campaign`, `head-to-head`, `resolve-origin`. Contract `8a857057c18b0b79`→`0e20a983d62de6af`, losing only `maximum: 2.0`.
5. `0fccc6a92` (wip) +25/−0

`test_lines` 18017→18023 at the arc; `test_facts` 246 unchanged. `BASELINE` raises, each named in its commit: `package_lines` 111021→111135 (arc; links 1–2's carriers: `PassArm`, `OuterArm`, `CellLine`) and →111219 (wip); `p_reads` 274→279 (link 1). The arc grows `promptpotter/` by +105 lines net.

In-run decision: link 4's judge passes the clamp's temperature, not `DeterminismClamp`, so no `piece_edges` raise.

## Appendix A: CHANGELOG lines (the arc's)
- "In a self-optimization run, a candidate you write yourself at the arms gate, accepted there, that an inner optimizer refuses once its run is set up (because that inner optimizer's settings changed since) now stops the run and says so, as any problem in your own settings does. It was recorded as a failed candidate before."
- "In a self-optimization run, a candidate an inner optimizer refuses while reading its settings is recorded as that candidate's failure and names the inner task it was set up for."
- "A self-optimization cell still waiting for its turn to send no longer names a previous inner run in its progress."
- Links 4–5's two lines (catalogue ranges; the clamp past 2) wait for their landing.

**Rows closed:** **An operator's arm is typed the optimizer's at the seat**; **A seat's arm is resolved outside its door**. **L2's `temperature` steer is bounded by nothing its model declares** stays open (link 4).

**Rows to file:**
- Symptom 10, verbatim, under R13, owner r13h: "`domain/records/llm_calls.py::LLMCallProgressRecord.inner` (`:131`) is filed on every call beat, but no call beat is handed an `inner_fn` (`bench/llm_call.py`, `runner/round.py`, `scoring/judges/call.py`): a field no writer sets. Its readers are `domain/dashboard_fold.py:448` and `domain/narration.py:526`. Deleting it moves L (the ledger kinds) and owes a translating step with its step home."
- New, under link 4's root: `model_catalogue.py::host_catalogue` reads the process's `entered_home()`, a global standing in for the selection's keyed `Root`. It blocks a judge at the one selection. Owner: the r21c successor.

**Symptoms:** 1, 2, 9 fixed in link 1; 3–6 and 11 in link 2; 7, 8 and 12 in links 4–5 (wip). Link 5's probe counts 2 per file (the import and the call), not the brief's 1.

## Appendix B: link 4–5 proofs (on `wip/r21c`)
- Steer `1e300`→`OptimizerOutputError optimizer_overlay`, and `run_end` maps it to `optimizer_output_refused`. `1.5` passes; with no row, `1e300` passes.
- An operator overlay at `5.0`→`OperatorInputError`. A clamp at `5.0`→`OperatorInputError`, under `select_optimizer` and `steered_selection`. A clamp of `0.5` over a node at `5.0` is admitted.
- A `max_tokens` range, or `low>high`, is refused at the parse, naming the file. A row with `high: 0.2` refuses `land_at_entry` (capo nodes at 1.0).
- A full-run stop was not reached: no L2 fired in the world campaign.
- `land-data --dry-run` on a base-landed home: "nothing to translate".
- Link 5: a child at `temperature: 5` gives `not_accepted_by_model ["0..2"]`; `unrunnable_refusal` returns `pipeline_config_invalid`; with no row, nothing is refused.
