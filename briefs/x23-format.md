# x23-format: one mechanical reflow of the repo at 120 columns

A MECHANICAL commit, decided by the operator (12-03): it changes no AST, so no behaviour moves. Where this brief and
`common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main, and the landing-owned file list
  (this commit is its own landing: it edits `BASELINE` and regenerates what it must).
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`, push
  `wip/x23-format` after the commit) and the trailer.

**Base:** `6b976daafc510e110d53683d6469dd65a6839f14` (release/next tip, after v0.9.1 and both x22 landings). No other chain is in flight: this commit
runs alone.

**The change, all in one commit:**
1. `pyproject.toml`: `[tool.ruff] line-length` 100 → 120; add `[tool.ruff.format] skip-magic-trailing-comma = true`;
   add `[tool.ruff.lint.isort] split-on-trailing-comma = false` (lint selects `I`, and isort's default fights the
   formatter's setting).
2. `ruff format .`, then `ruff check --select I --fix .`, then `ruff check .` green. Touch nothing by hand except
   what the next two steps name.
3. **Generated files.** Where a gate check compares a generated Python file with its generator's output
   (`served_contract.py` and any other), the generator's output must equal the formatted file: either the generator
   already emits what `ruff format` leaves alone, or the file goes in `extend-exclude` with a one-line reason. Pick
   per file, and name which. Then `python scripts/build_specs.py` and `python scripts/gate.py --only ts-types`.
4. **Line-shaped probes.** A reflow can move a probe that counts lines: `RoundWarningRecord\($` and
   `^\s+.docker.,$` in `promptpotter/infrastructure/CLAUDE.md`, and any other `<!-- probe: ... -->` that
   `gate.py --only doc-claims` turns red. Fix the probe's pattern or count so it states the same claim; never
   reflow code back by hand to keep a count.
5. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. `package_lines` falls by thousands;
   any row that RISES is a finding: name it with its cause.
6. `python scripts/gate.py --only offline-run`: no behaviour key and no estimator corpus may move ("formatting and
   comments never key", `offline_run.py::_unvouched`). A move is a stop: report it, push nothing.

**Commit:** `style: one ruff format at 120 columns, no magic trailing comma`. Body: the three keys, the exact
commands of step 2 (so the commit can be replayed on a straggler), each generated-file choice, each probe changed,
`package_lines` old → new, and "no AST change: behaviour keys unmoved".

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why (known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`).

**Push:** `HEAD:refs/heads/arc/x23-format` (one commit on the base). Never push `release/next`.

**Report** (`out/x23-format-report`, at most 200 words): the commit; lines changed and `package_lines` old → new
(and tests/scripts separately); each generated-file choice; each probe changed; the gate's result.
