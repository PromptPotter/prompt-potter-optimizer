# x23-land1: land BOOK, BOX and LAUNCHVERBS on release/next

This is a LANDING. The chains are finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x23-land1` after every commit) and the trailer.

**Base:** `007ad987090b39f057ff2ff0f357056bc8a3ce2a` = release/next, the 120-column reflow (`style: one ruff format ...`). All three chains were built on
it.

**Inputs, all on origin:** each chain's commit below and its report (`git show origin/out/x23-<id>-report:report.md`).
Read each report whole before you cherry-pick. Each report's Rows closed, Rows to file, CHANGELOG and Decided in-run
sections are your landing list.

| Chain | Commit | Report's claim |
|---|---|---|
| book | `cff59c191` (on `arc/x23-book-2`) | package −274; one ask, one account read, one rate shape; landing key moves (rates cache `$defs`) |
| box | `fd93299dd` | package −176; one room read; machine-status serves no limit; unknown holders null |
| launchverbs | `7c543a08a` | package −217; the CLI launches through one application door |

**On `arc/x23-land1`:** `git cherry-pick -n` each commit in that order. The three chains share call lines in these
files. Keep both chains' intent, with the later chain's shape winning where they collide:
- `shared/errors.py`: BOOK's `MachineBusyError` and BOX's `CycleBusyError` both gain nullable unknowns.
- `jobs/launcher/admission.py`: BOOK's structure, plus BOX's `check_launch_quotas` and `Opening(` call lines.
- `initialization/stages.py`: BOOK's `LaunchAsk` lines and BOX's `Opening(` lines.
- `presentation/cli/commands/launch.py`: LAUNCHVERBS deleted `held_run`. Carry BOX's intent (the account-bound line
  reads quota-status) into LAUNCHVERBS's `_launch`/`_watch`.
- `application/commands/launching.py`: BOOK's `launch_refusal(... tier=tier_ceiling(stores))` call inside
  LAUNCHVERBS's shape.
- `views/render/answers.py`: BOX's machine-status line beside LAUNCHVERBS's moved price renderer.
- `tests/test_spend.py` and `tests/test_security.py`.

Then:
1. Regenerate, never hand-edit: `python scripts/build_specs.py`, `python scripts/gate.py --only ts-types`, the landing
   key, and `python scripts/gate.py --only offline-run`. The reports say no behaviour key moves, so any move is a
   finding: name it with its leg. The landing key moves once, from BOOK's rate rename.
2. The ledger, `docs/specs/code-debt-cleanup.md`:
   - **Close** what the reports closed. BOX's open half of "Single-caller store delegators" is already cut in its
     commit: keep it.
   - **Check** HOLDS' row "Two ProviderSend builders in wallet.py" against its re-test (`git grep -c "ProviderSend("
     -- promptpotter/infrastructure/llm/wallet.py` == 1). If it is met, delete the row.
   - **Do not file** BOX's "machine-busy refusal fills an unknown holder with `""`" (BOOK fixed it) or BOOK's
     `opening.py::refuse_taken_cycle` row (BOX fixed it). Prove each by grep at the tip.
   - **File** BOX's "An admission gate is per registry instance, its OS lock per open file" and LAUNCHVERBS' "A
     head-to-head's end lines name no arm key", each at the end of its section with root and re-test.
   - **Stale row:** delete the row that cites `quota.py`'s `http_status`, which is gone.
3. `CHANGELOG.md` [Unreleased], in a user's words, short:
   - machine-status no longer serves the two limits quota-status serves;
   - an unknown release time or holder reads as unknown;
   - head-to-head's end lines and price table;
   - a refused Ctrl+C stop prints like any refusal;
   - `--step-rounds` on a fork or check-in is refused up front;
   - an incomplete origin's kept check-in is said once.
4. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding: name it
   with its cause.
5. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x23): land book, box, launchverbs`. Body: each
   chain's gist in one clause with its −`promptpotter/` lines, `package_lines` old → new, the landing key's move (rates
   cache refetched, no run data wiped), and the ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x23-land1` (one commit on the base). Never push `release/next`: the orchestrator moves
it.

**Report** (`out/x23-land1-report`, at most 200 words):
- the commit, and its +/− by area;
- each conflict and its resolution;
- key and contract moves;
- the baseline change;
- the gate's result;
- anything a report asked of the landing that you did not do, and why.

The reports' Symptoms sections stay with the orchestrator: do not act on them.
