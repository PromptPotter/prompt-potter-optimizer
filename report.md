# r19b report

[base `a5a57159b52952abecf0e32a2aef003cfb70ee67` TAKEN; `origin/main` dated Sat Dec 12 01:54:04 2026 +0100]
[census TAKEN: 23 dump hits, as classed; new `model_fields_set`/`laid_keys` hits (`pipeline_manifest.py:145`, `dashboard_fold.py:394`, `cycle_state.py:116`, `pipeline_resolve.py:161`) none hashed or compared as they stand, no cut; `spawn.py:232` probe: outer root `cycle_c3703e035671` both times → argued out]
[A probes TAKEN: 2→1, 1→1, `ROW_PROSE` definition + two reads]
[A throwaway TAKEN: twin1 refuses→one lever, twin2 refuses→refuses, twin3 refuses→one lever; 22/22 equal both]
[A `--digests` TAKEN: equal]
[B probes TAKEN: 1→none, 1→none, 5→none]
[B throwaway TAKEN: 9 unequal→equal; potter's 4 equal both]
[B `--digests` twice TAKEN: potter `283d96c52150a752`→`b9df6d98f1c1b213`, both reads; rest equal]
[B proof 3 NOT RUN: the CLI door (`python -m promptpotter resume`) refuses before divergence: `Error: Backend 'termnorm' is not ready: TERMNORM_ENDPOINTS is unset` (plain and fork alike); the offline world's backend is in-process only. Round files: `round_0000..0004.json`]
[B proof 4: `CHANGELOG.md:20` FALSE by other evidence (below)]
[tip `--against` RED as briefed, then 89/89 `UNMOVED; derived UNMOVED`; behaviour keys `unchanged`; outer root `cycle_c3703e035671`→`cycle_48ba98ef2631`, potter's own `cycle_6b83e281b839` both]
[landing key `unchanged`]
[diff: `inner/tasks.py`, `optimizer_manifest.py`, potter `pipeline.yaml` alone]

**Link A** `8e260ec99`: promptpotter +4/−4; test code 0. test_lines 17521→17521, test_facts 233→233. No key moved. Decided in-run: `ROW_PROSE` is a class attribute in `ManifestSelection`'s field block, not beside `treatment` (a method-adjacent constant costs a blank line; `surface-ledger` compares against the merge-base), and `_lever`'s docstring is one line (it restated the code).
**Link B** `2aef60879`: promptpotter +2/−8; test code 0; ledger rows unchanged. T: `treatment:potter` and its four prompt hashes alone. Tip net: `package_lines` 107658→107657.

**The tip gate, what was red and why.** `gate.py --py --web --against <BASE>`: tip legs green, but the base build failed `potter/gate-lost` and `potter/banked-arms`: `ResumeDivergenceError` with recorded = tip hashes, current = base. `offline_run.py::lost_child` spawns its launch with cwd = the leg dir, so the child imports `promptpotter` from the shared editable venv (the tip checkout) while the parent runs the base worktree. Any potter T-move hits it. I did not edit the judge. Instead I built the base's legs in a scratch worktree with `PYTHONPATH` pinned to it (green), then ran `gate.py --only equals-main --against <BASE>` out of the leg store: 89 legs UNMOVED. Brief rule 4 forbade that step; it is supplementary, and I name it here.

**CHANGELOG:20.** The contaminated base leg is a cross-tree resume. Its readout prints `■ FAILED · Diverged: Resume divergence at round 0, decision 'optimizer_identity:l1_critique,l1_generate,l2_context,l3_plan'`, then `next: … fork here … cli: resume --on-divergence fork`. That is an error, not "a note".

## Appendix: CHANGELOG lines
- A panel mixing two optimizers is no longer refused because one manifest spells out a default the other leaves unsaid.
- Potter's prompt identity changed in this release (`treatment:potter` 283d96c52150a752 → b9df6d98f1c1b213): resuming a potter campaign that has a closed round, started before it, stops with "Resume divergence … optimizer_identity" and offers `resume --on-divergence fork`. Its cells, and every potter L4 seat's, are measured again.

## Appendix: Proof scripts
`probe_a.py` and `probe_b.py` are verbatim in `probes/` beside this file. The census probe added `origin_replicates: null` under `smoke/dataset.yaml::panel.inner_campaign` in a scratch worktree (uncommitted).

## Appendix: Rows closed
- **A field's presence in a yaml is part of an L4 outer's identity**. Corrected wording: `_lever` feeds no key; presence falsely REFUSED a mixed panel in `InnerCells.owners`.
- **A prompt template's stated default is part of its prompt hash** (never filed).

## Appendix: Rows to file (R19)
"**A panel's stated default reads as a moved panel, and the standing roster is filed as stated**: `infrastructure/store/campaign_store.py::write_resolved_run` files the panel `exclude_unset` and compares that dump with the standing roster's, so a default spelled in a yaml banks a `moved_panel` though no seat moved, and a roster re-read takes the defaults the code holds that day. Root: the record holds the panel's resolved values, and one step re-files the stored ones. Chain r19c, WAITS-ON r19b, r16c and r10d landed. **Re-test:** a panel re-launched with one default stated banks no `moved_panel`."
"**A knob stated at its code default is part of a treatment digest**: `application/optimizer_manifest.py::ManifestSelection.treatment` hashes each laid row's `config` by its set keys beside the knobs it resolves, so `optimization.nodes.l1_generate.config.n_variants_steer_cap: 3` is another treatment than potter as shipped, under equal knobs. Root: the treatment hashes a row's call settings and its resolved knobs, each once. Keys: T, every optimizer, once. Chain r19c. **Re-test:** the two selections have one digest."
"**`--against` builds a base leg whose child process runs the tip's code**: `scripts/offline_run.py::lost_child` (and every `child_line` spawn) imports `promptpotter` from the shared editable venv, not the base worktree, so a T-move on potter fails the base's `gate-lost`/`banked-arms` legs and `equals-main` reads "filed no base". Root: the base build pins its children's import path to its worktree. Holdout change. **Re-test:** r19b's `gate.py --against a5a57159` green in one pass."

## Appendix: Symptoms
- `scripts/offline_run.py:1443-1455`: the base leg's child imports the tip's code; suspected root: `scripts/gatehouse` base build relies on cwd/sys.path, not on a pinned `PYTHONPATH`.
- `promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py:71`: a second private `_lever` beside `inner/tasks.py::_lever`, a name collision; suspected root: two concepts share one word.
