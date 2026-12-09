# c1-ci: CI runs each verdict once; the commit hook pays only what a commit can change in seconds

**BASE:** `2e3e8619d` (release/next, with g1-gate-split landed). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief. Its facts come from a recon critique at `469c355ab` (findings 7 and 8), re-read on BASE.
Two gate chains follow on adjacent files: a leg store (one content-keyed store every consumer of a world run
reads; it will mark which offline legs the platform decides) and a test re-tiering (it will mark which tests
the platform decides). Leave per-test and per-leg platform marks to them.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

- `.github/workflows/ci.yml` runs four cold jobs per push:
  - `check` runs `gate.py --py`;
  - `windows` runs `--platform-bound` (pytest, offline-run, controlled, plugin);
  - `webapp` runs `--web`, with its own `uv` setup, `npm ci` and Chromium install;
  - `wheel` syncs again to build.

  Altogether that is four `uv sync`s, one `npm ci` and one Chromium install. Potter's straight run is built more than
  once per push, because `--py` and `--web` each need the offline world: the browser walk reads offline-run's
  potter world.
- `.githooks/pre-commit` runs `gate.py --staged`. The `commit` tier in `scripts/gatehouse/graph.py` includes
  `surface-ledger` (50.5 s on the desk) and `doc-claims` (20.8 s). The tier means "a commit can change its answer in
  seconds", and these two stopped being that. On a dirty tree, `doors.py` checks the index out into a temp checkout
  and runs there.

## Links (one commit each)

1. **One Linux job owns every verdict but the platform's.** Merge `check` and `webapp` into one job: one `uv` setup,
   one `npm ci`, one Chromium install, and one `gate.py` run over py and web. That way the offline world is built
   once and every reader of it reads that build. Fold `wheel` into the same job as a step after the gate if it
   needs nothing the job lacks; otherwise keep it, and say why in the commit body. `windows` stays as
   `--platform-bound`. Keep the pinned action SHAs; add nothing unpinned. Cache only what is content-keyed by its
   lockfile (the uv cache, `~/.npm`, Playwright's browser by version). Never cache a green across commits.
2. **The commit tier is what a commit changes in seconds.** Move `surface-ledger` and `doc-claims` out of the
   `commit` tier into `edit`, so `--changed` and CI still run them and the hook does not. Re-read every `commit`
   check's wall on BASE (`gate.py --staged` on a one-line `.py` edit, timed). Any other check over ~5 s moves the
   same way; name each one with its wall in the commit body. Update the hook's header comment and any doc line that
   names the commit tier's members.

Probes:
- The number of `uv sync` / `setup-uv` / `npm ci` / `playwright install` steps across `ci.yml`, before → after.
- The checks `gate.py --staged` selects on a one-line `.py` edit, with the wall, before → after.
- `git grep -nE "surface-ledger|doc-claims" -- .githooks docs` names no commit-tier membership.

## Owns
`.github/workflows/ci.yml`, `.githooks/*`, and the `tier=` values in `scripts/gatehouse/graph.py`'s check
table (no other line of that file). Also doc and `.claude/` lines naming CI jobs or the commit tier.
**Never touch** `publish.yml`, `scripts/offline_run.py`, `scripts/gatehouse/offline_legs.py`, `scripts/processes.py`,
`scripts/last_green.py`, `tests/`, `webapp/`, `promptpotter/`.

## Proof
- The full `gate.py` at the tip, green, with every check's verdict as at BASE. Nothing under `promptpotter/` moves,
  so equals-main is not needed: say so.
- CI cannot run from the cloud session. Validate `ci.yml` with `actionlint` only if it is already installed; never
  install it. Otherwise give the YAML parse (`python -c "import yaml…"`) and walk each job's steps in the report.

**Push:** `arc/c1-ci`. **Report** (`out/c1-ci-report`, at most 300 words): links as +/−; each probe before → after;
the hook's selection and wall; anything in `ci.yml` you could not decide without a CI run (Symptoms).
