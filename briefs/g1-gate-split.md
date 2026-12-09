# g1-gate-split: the gate is a package by job, and a check is keyed by its own module

**BASE:** `469c355ab` (release/next). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief; its facts come from a recon critique at BASE. First of three gate chains:
a leg store (one content-keyed store every consumer of a world run reads) and a schedule rewrite follow it on
the same files, so leave the scheduler's logic and `offline_run.py` as they are.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

`scripts/gate.py` is 2,870 lines holding four jobs: in-repo check implementations (`_layering` ~339–635,
`_doc_claims` ~978–1505, `_faults`, `_instruction_files`, `_size_tokens`, `_lockfile`, `_advisories`), the graph
and scheduler, the venv manager (`_reexec_pinned`, `_surplus`), and the git doors (`_prove_index`, `_prove_tips`,
`--commit-msg`, `--staged`). Every check's `reads` carries the whole gate file, so one edit to a doc-claims helper
re-keys the offline run, pytest and the browser walk (about 25 minutes of desk greens). `tests/test_gate.py` reaches
private names (`gate._prove_tips`, `gate._red_specs`, `complexity_ledger._Facts`).

## Links (one commit each)

1. **The package.** Split the gate by job: one module per in-repo check, the graph (checks, keys, staleness,
   scheduling, moved as is), the environment (the pinned venv), the doors (hook, `--staged`, `--push`,
   `--commit-msg`, the index and tip proofs). Name the package distinctly (grep for collisions); the command every
   doc, hook, workflow and skill names stays `python scripts/gate.py` with its flags. Mechanical: no check's
   verdict, selection or schedule changes in this link.
2. **A check reads its own module.** Each check's `reads` names its own module and what it actually imports, never
   the whole gate; the graph's own files key only the checks that run through them. `tests/test_gate.py` reaches
   public names only. Delete its two facts no admission rule keeps (`tests/CLAUDE.md`: a fact guards a SILENT or
   UNRECOVERABLE failure): `test_a_red_playwright_run_names_each_red_spec`, and of
   `test_the_ledger_rereads_only_a_changed_file…` keep only a counting half if a miscount would be silent.

Probes: `wc -l` of the largest gate module (target: none past ~800); an edit to a doc-claims helper alone makes
`gate.py --changed` select doc-claims and not pytest, offline-run, walk-world or playwright (print the selection
before and after); `git grep -nE "gate\._[a-z]" -- tests` = 0.

## Owns
`scripts/gate.py` and the new package, `scripts/complexity_ledger.py` (imports and its baseline rows the split
moves; a raised row is named with its reason in the commit body), `tests/test_gate.py`, `.githooks/*`,
`.github/workflows/*.yml` (paths only), docs and `.claude/` lines naming gate internals.
**Never touch** `scripts/offline_run.py`, `scripts/build_ts_types.py` (s1-store-walk's), `scripts/processes.py`,
`scripts/last_green.py`, `webapp/`, `promptpotter/`, any other `tests/` file.

## Proof
- Each probe. `gate.py --changed` per link; the full gate once at the tip, every check's verdict as at BASE.
- equals-main per `common.md` (nothing under `promptpotter/` moves, so every leg UNMOVED and digests equal).

**Push:** `arc/g1-gate-split`. **Report** (`out/g1-gate-split-report`, at most 400 words): links as +/−; module
sizes; the selection probe before and after; gate wall at the tip; Rows closed; Rows to file; Symptoms.
