# g2-leg-store: a world run is an artifact, built once by content and read by every consumer

**BASE:** `90b96d35e` (release/next, with s1-store-walk and g1-gate-split landed). `common.md` binds you; where it
differs, this brief wins.
**SPEC:** this brief; its facts come from a recon critique at `469c355ab` (re-read each at BASE). Second of
three gate chains; the schedule rewrite follows on the same graph module.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

A world run is a pure function of its sources and knobs (`offline-run.md`: two runs of one tree are byte
identical), yet nothing owns it as an artifact. Each consumer rebuilds it under its own flags in its own home:
the gate's served-values check runs potter's 27 legs (318 s, 2,282 MB reserved) to read one straight run
(`offline_world.py::served_reads`); walk-world runs `--straight --l4`; the plugin proof runs `--optimizer example
--straight`; offline-run and offline-run-controlled run every optimizer; the cloud proof runs a base home. In one
gate those invocations were 1,462 s of 3,149 s of check time, and their reservations left 2.6 GB free, which
serialised pytest and offline-run behind them. A cached unit today is a home stamped by its argv
(`offline_run.py::holds_run`), so two checks wanting one leg cannot share it. Three caches stand for one idea
(`last_green.py`, `offline_run.py::GREEN`/`STAMP`, the gate's `Check.builds` stamps). And the behaviour key file is
written by the last check of a pass that every other check reads (`offline_run.py::main` exits 1 on `wrote`), so
a moved key costs a second near-whole gate: 74 of 533 commits in 30 days moved it.

## The shape (links are yours to cut, one decision each)

1. **One leg store.** A leg is `(optimizer, knobs)`; its directory in the clone's cache is keyed by the content it
   reaches. `offline_run.py` becomes a library: `leg(...) -> Path`, built once, read by everyone. A leg may stand
   on another (the walk world is the L4 leg built into a copy of potter's straight leg, keyed on both). The pool
   (`Workers`, `serve_legs`) stays as the store's only builder.
2. **Consumers read.** Served values, the walk world, the plugin proof and `equals-main` read legs; none runs
   the engine. `equals-main` compares two stores, so a base's legs are built once per base. pytest's shared runs
   move onto the store in a later chain (the test tiers own `tests/`); leave `tests/` alone.
3. **Keys are computed when legs are built**, before any reader starts: the key file and estimator corpus are
   the build's outputs, so no reader ever runs on a stale key and a moved key costs no second pass.
4. **One cache.** `GREEN`, `STAMP` and whichever of `last_green.py` and the `builds` stamps the store makes
   redundant go; state which survives and why.
`main`'s modes (`--straight`, `--controlled`, `--l4`, `--against`) stay as the human door onto `leg(...)` until a
later chain moves the leg checks into pytest; do not move them now.

Probes: one full gate builds potter's straight leg once (count builds in the gate's log); served-values and
walk-world each read a leg and run no engine; a commit moving only the key file re-runs no reader; full-gate wall
on the cloud box before and after.

## Owns
`scripts/offline_run.py`, `scripts/offline_world.py` (readers only), `scripts/last_green.py`, the gate's graph and
offline/served/walk/plugin check modules, `scripts/build_ts_types.py` (`--served`), `webapp/e2e/walk_world.py`, `docs/developer/offline-run.md`, the rows
of `code-debt-cleanup.md` § 14 these close, and the row "`offline_run.py --against` cannot compare across a moved
shape" (it rides with this chain: a stored leg is read as its run filed it).
**Never touch** `promptpotter/`, `webapp/` outside `e2e/walk_world.py`, `tests/`, `scripts/processes.py`,
`webapp/playwright.config.ts`.

## Proof
- Each probe. `gate.py --changed` per link; the full gate once at the tip.
- equals-main per `common.md`: every leg's decisions and requests UNMOVED, digests equal, the key file unmoved.

**Push:** `arc/g2-leg-store`. **Report** (`out/g2-leg-store-report`, at most 400 words): links as +/−; builds per
gate before and after; per-check wall before and after; gate wall; Rows closed; Rows to file; Symptoms.
