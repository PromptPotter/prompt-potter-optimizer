# b6-gate: CI proves both platforms, and the push reads CI's word (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `935d07f6f`. b5-node, b5-refusal2 and b6-pool run beside you, and none touches a
file you own. (b6-pool owns `scripts/offline_run.py` and `scripts/processes.py`.)

**Operator decision (11-29).** A `windows-latest` CI job carries the checks whose verdict depends on the platform. A
push to main then reads CI's word on the exact commit it pushes, and runs nothing on the desk.

**Why.** The push of `1fa61e035` to main took 1,993 s on the desk. `scripts/gate.py::_prove_tips` re-ran 28 of 31
checks through `::_proven_in` in a throwaway checkout, and CI had already passed that sha in about 4 minutes.
`::_ci_of` asks CI only about the main a push lands on (the remote sha), never about the tip.

**Links.** Each link is one commit, in this order.
1. **The gate names its platform-bound checks.**
   - `scripts/gate.py::Check` gains the fact that its verdict depends on the platform. Decide each check's value
     from what it runs: paths, processes, signals, file locks, a venv build. List your reason per check in the
     report. The critique's guess is `pytest`, `offline-run`, `offline-run-controlled` and `optimizer-plugin`;
     `mypy` already checks both `_PLATFORMS` on either machine.
   - One gate flag runs exactly those checks.
   - **Do not edit `.github/`.** The orchestrator adds the `windows-latest` job that runs your flag on the draft
     PR. Report the exact `run:` line it should use.
2. **The push reads CI's word on the tip.**
   - On a push to main, `_prove_tips` asks `_ci_of` about the pushed sha itself. The newest run of the CI
     workflow on that sha counts. Its conclusion `success` means pass: it covers every job in the workflow.
     No checkout and no check runs.
   - Anything else refuses: red, cancelled, pending, no run, an unreachable GitHub, or no `gh`. The refusal names
     the sha, the run's url, and `gh pr checks`. There is no local fallback.
   - `_prove_tips`'s `_proven_in(tip, …)` call and its `missing`/`_BORROWED` precheck go. `_proven_in` itself stays:
     `_prove_index` (the pre-commit `--staged` path) reads it.
   - Prove the five verdicts (success, red, cancelled, pending, no run) with a test that stubs the `gh` call. A
     live `gh` may be absent in the cloud; the orchestrator runs the live dry run on the desk.
   - Update `.githooks/pre-push`'s comment and every doc line that describes the push gate.

**The landing order.**
- Link 1 lands first.
- Link 2 lands only after the `windows` job is green on at least two PR runs, with its wall time recorded. That
  wall time is the wait before every push to main.

**Old code. Each item reaches 0 by def:** `_prove_tips`'s `_proven_in` call and its `missing`/`_BORROWED` block.

**Data.** None.

**Owns:**
- `scripts/gate.py::{Check,_prove_tips,_ci_of}`, the flag in `main`, and the `Check(...)` rows' new field;
- `.githooks/pre-push`'s comment;
- the gate's own test;
- the docs that describe the push gate.

**Not yours:** `.github/`, `scripts/offline_run.py`, `scripts/processes.py`, `promptpotter/`.

**Done when:**
- The flag runs exactly the platform-bound checks.
- The stubbed test shows the five verdicts, and only `success` passes.
- `git grep -n "_proven_in(tip" -- scripts` is 0 [1].
- The full gate is green.
