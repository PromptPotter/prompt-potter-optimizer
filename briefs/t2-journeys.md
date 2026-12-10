# t2-journeys: the offline run builds legs and pytest judges them

**BASE:** `facbbd4c8` (release/next with g2-leg-store, t1-test-tiers, g3-schedule, s2-holders and wb1-electionc
landed). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief and `tests/CLAUDE.md` § Three tiers (journeys are its third tier). The facts were read at
`a15038b00`; re-read each at BASE, since WB1c and S2 both edited `scripts/offline_run.py` (WB1c's
`hold_up_doors` now asserts a withheld hold, and the rebase leg forks on the paired-lift ladder).

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

A world run has two runners and two judges. G2 made the leg store the one builder of legs: the pool, through
`Workers`, `serve_legs`, `run_child_leg`, `build` and `run_legs`. But `scripts/offline_run.py` (about 4,250
lines) still judges what it built in a runner of its own:
- `Leg.check` is a predicate per leg over its directory: `straight_leg`, `read_warm`, `skipped_leg`,
  `adopted_leg`, `seeded_leg`, `even_leg`, `unhealed_leg`, `diverged_leg`, `said_leg`, `replicated_leg`,
  `bench_paused_leg`, `bench_refused_leg`, `capped_leg`, `unpriced_leg`, `arrived_leg`, `healed_leg`, and the rest
  `leg_table` and `potter_legs` name.
- `INVARIANTS` (`served_wrong`) is fourteen rules over a `ServedLeg`.
- `read_legs` counts failures in table order; `main`'s exit code is the verdict.

pytest is the repo's judge everywhere else. A red leg check therefore prints a line in a log rather than naming
a fact; it cannot be run alone, selected, or read by the test tier the charter names for it. And a leg's
judgement and its build are one exit code, so `Stored.file` files an entry only once its checks held. That makes
a store entry mean "built and judged green by the code of that moment", not "this tree's run".

## The shape (links are yours to cut, one decision each)

1. **The store files what ran.** A leg's entry is filed once its process exits 0, and its directory is the run.
   No predicate runs in the builder. `behaviour_keys`, the estimator corpus and the coverage reach (`unrun`,
   `ran_lines`) stay the builder's outputs: they are what the build makes, not judgements.
2. **`tests/journeys/` judges.** Each `Leg.check` predicate and each `INVARIANTS` rule becomes a pytest fact named
   as the fact, through a fixture in `tests/journeys/conftest.py` that returns a stored leg's directory. A leg the
   store lacks is built through the pool, the one builder; the fixture never runs the engine in-process. A
   fact reading a sibling leg names it, so a missing sibling is a build error, not a skipped fact.
3. **Journeys are their own gate check.** A new `journeys` check runs `pytest tests/journeys` after `offline-run`,
   since it reads the store. The `pytest` check runs `tests/rules tests/edges`, reads no leg, and starts at t = 0
   (G3's schedule). Without this split pytest waits about 700 s on the build, which is the hold G3 removed.
4. **The leg table is data.** `Leg` keeps `optimizer`, `dir`, `knobs` and `names`; `check`, `reads`, `ran_green`
   and `read_legs` go. `main`'s judging modes go with them: `--straight`, `--controlled` and `--l4` stay only as
   knobs that pick which entries to build, and `--against` moves to where its one reader is
   (`gatehouse/offline_legs.py::equals_main`, comparing two stores). State each mode's fate in the report.
5. **One fact per former check, none weakened:** a moved predicate's assertions are equal or its rewrite is
   named. A predicate that printed and returned False becomes an `assert` with the same message.

## Owns
`scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/gatehouse/offline_legs.py`, and the
`scripts/gatehouse/graph.py` `CHECKS` rows for `offline-run`, `pytest` and the new `journeys`. Also `tests/journeys/`
(new), `pyproject.toml`'s pytest block (`testpaths` and markers only), `tests/CLAUDE.md` § Three tiers (the
journeys paragraph only), `docs/developer/offline-run.md`, `.github/workflows/ci.yml` (only where a check name
moves), and the § 14 rows this closes.
**Shared with `t1-tiers-2`, which runs beside you:** `tests/CLAUDE.md` (you edit § Three tiers' journeys
paragraph, it edits § Shape) and `pyproject.toml`'s pytest block (you add `tests/journeys` to `testpaths`).
**Never touch:** `promptpotter/`, `tests/rules/` and `tests/edges/`, `webapp/`, and `uv.lock`.

## Proof
- **Probe:** `git grep -cE "def read_legs|check: Callable|served_wrong|ran_green" -- scripts/*.py == 0`.
- Every former check runs as a fact, by a name map from predicate or rule to test id. Break one leg on purpose
  (one knob flipped in a scratch commit you do not push), show `pytest tests/journeys` names the fact red,
  then revert it.
- **Full gate on the cloud box at BASE and at the tip:** the wall, each check's start offset (G3's log
  lines), and `pytest` starting at t ≈ 0.
- **equals-main per `common.md`:** the builder runs the same legs, so every digest and the key file stay
  unmoved.

**Push:** `arc/t2-journeys`. **Report** (`out/t2-journeys-report`, ≤400 words): links as +/−; the name map's
size; each `main` mode's fate; gate wall and pytest's start before and after; Rows closed; Rows to file;
Symptoms.
