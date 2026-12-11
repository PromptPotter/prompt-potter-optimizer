# r30b: the changed gate reports what it left unbuilt and is no slower than at BASE (R30, follow-up to r30)

**OVERRIDES (2026-12-11; these win over every line below):**
1. **Names.** The parent arc is exactly `origin/arc/r30-gate-answers-from-what-changed` and its report
   `origin/out/r30-gate-answers-from-what-changed-report`; every shorter name below (`arc/r30-gate-answers`) is
   wrong. **Push your result to `arc/r30b-gate-critique-amendments`** (the only arc your runner may push), never a
   `-2` or `-3` of the parent; your report's first line is `ARC: arc/r30b-gate-critique-amendments`.
2. **You FINISH the parent, you do not only amend it.** Where its report shows a link unbuilt or a probe not met,
   build it as `git show origin/brief/wave-5:briefs/r30-gate-answers-from-what-changed.md` states it, corrected by
   this brief. A row is closed here or the chain stops with the reason; nothing is filed as a new row.

**What this is:** an independent critique read `r30` after it was dispatched. You run on `r30`'s finished arc and
make it right BEFORE it lands. The lander squashes `r30` and you into ONE commit, so you may undo what a link of
`r30` built; nothing you undo needs a transition. Same root (R30), same rows, same Owns.
**BASE:** the tip of `origin/arc/r30-gate-answers` (`git fetch origin` first). Absent: the parent has not
finished; stop and report that, build nothing. If `origin/arc/r30-gate-answers-2` already exists (the parent's
own second push), BASE is that tip and you push `-3`: say so in the report's first line.
**Read first:** `git show origin/out/r30-gate-answers-report:report.md`, then `git log 8b05fe366..BASE`, then the
parent brief (`briefs/r30-gate-answers-from-what-changed.md` on `origin/brief/wave-5`): its Owns, Never touch,
keys and data rule bind you unchanged. `common.md` binds you; where it differs, this brief wins. **It differs:**
your base is an arc tip, so skip its ancestor-of-`release/next` check (check instead that `8b05fe366` is an
ancestor of BASE); no wipe, no step; `gate.py --against` takes a revision; **no xdist, no WSL gate**; the report
is ≤300 words; the co-author line names the model you run as.
**The release/next base is `8b05fe366`.** Every file:line below was read THERE (and re-read at `d1526bc71`, which
differs from it in docs only). The parent moved code: find each def by `path::symbol`, never by line.
**Keys (NONE moves):** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing `9ab505120376e654`.
**ROOT (unchanged):** the gate answers from what changed. Sharpened by the critique: **a state the gate enters
it reports, and reporting costs no wall.** "A leg's key moved, its entry is unbuilt, its behaviour unvouched" is
such a state; building legs on every product edit is the dearest way out of it and is not taken.
**FINDINGS CLOSED (critique numbers):** 1, 2, 3, 4, 6 (your half), 7, 9 (Owns), 10 (your three), 11 (one
sentence), 12 (re-read as probes). Dropped, with reasons: § Dropped.
**Each link is a TARGET STATE with its probe.** It holds whether the parent built the old shape, stopped short of
it, or never reached it: state per link which of the three you found, then make the target true.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Fable (links 1, 2 and 4 are design-bearing on a tree the planner could not see).

## Why (the critique's evidence, verified at `8b05fe366`)
- Parent link 3 makes `offline-run` under `--changed` build the STRAIGHT entry of capo, capo-pobb, gepa and levi.
  Their last walls on the 16-core desk (`.gate_cache/legs/walls.json`): 38.9 + 39.0 + 20.0 + 31.0 =
  **128.9 leg-seconds per product edit**, beside pytest, which already doubles beside the stack there.
- It does not buy what the row asks. `offline_run.py::leg_table` returns before the `seed-1` row unless `beside`
  (:2421, row :2436–2437), and `run_legs` passes `beside=full` (:2840). `tests/journeys/test_straight.py:37–43`:
  CAPO's first draw "leaves one racer too many to settle; its second draw settles four". So the settled race path
  runs in `capo/seed-1`, a FULL-entry leg (desk wall 43.4 s), which no changed gate builds before or after.
- The store's key is not the gap. `last_green.py::OFFLINE_RUN_READS` (:18–26) holds all of `promptpotter/`, and
  `reached_keys` (:2331–2337) hashes it less the unreached member packages: an edit to `shared/statistics.py`
  already moves every entry's store key. The gap is the asking: `graph.py::query` (:820–827) keeps a landing
  check only on a `scripts/` path, `offline_legs.py::offline_run` (:56–60) builds the walk alone, and a green
  check's output is printed nowhere (`gate.py` prints `r.out` for failed checks only, :167–168).
- Parent link 3 says "Decided, not asked". Repo `CLAUDE.md` `<one-budget>`: trading one axis for another is an
  increase, asked for. The operator's standing rule is a gate that gets cheaper. The parent's Proof holds a
  census table, never a bound.

## Census first (no commit)
1. Per parent link: built, stopped, or not reached (from its report and `git log`). Link 4's verdict above all.
2. **The wall bound's three readings, same box, same session** (name it: cores, OS). Checkout by
   `git checkout --detach <rev>` in this clone (a second worktree's gate may refuse its venv:
   `environment.py`). At each of `8b05fe366`, BASE, and later your tip: one discarded warm-up, then three runs of
   `echo "# wall probe <n>" >> promptpotter/shared/statistics.py && python scripts/gate.py --changed;
   git checkout promptpotter/shared/statistics.py`
   with a DIFFERENT `<n>` every run (an identical edit is answered from the last green and the leg store). Keep
   the final `gate[...]` line's wall, each check's verdict line (`began`, `secs`, cpu/wall), and which legs the
   pool built. Medians and min–max.
3. `python scripts/gate.py --only pytest` cold, three runs, at `8b05fe366` and at BASE: `secs`, `cpu_secs`.
4. A reading, no code: per straight leg, the share of the package's modules its process imports
   (`-X importtime` on one `offline_run.py --optimizer NAME --straight` child, modules under `promptpotter.`
   over the package's count). The suite's closure is filed at 88–91 %. File the five numbers under R30 in
   `docs/operations/gate-readings.md`. Only a share far below the suite's makes a narrower per-leg read key
   worth a link, and that link is not this chain's.

## Links (one commit each, in this order)
### 1. A changed gate reports each unbuilt entry and builds none beyond the walk (findings 1, 2, 3)
- **Wrong (if the parent built it):** under `--changed`, `offline-run` builds four straight entries and writes
  keys; `main`'s `keying` and `behaviour_keys` were reshaped to stand on straight entries and the walk; the
  ledger row's Re-test reads "rebuilds capo's straight entry". If parent link 4 STOPPED, that reshaping has
  nowhere to stand (the estimator is still read off the full entry's `potter/l4`, `behaviour_keys` :2101).
- **The decision:**
  - `offline-run` under `--changed` builds what it built at `8b05fe366`: the walk entry alone (potter's straight
    run and the nested L4 leg). Delete the four-leg half, whole.
  - The keys are written by the one door that builds every default entry (default flags, as `keying` :2719 at
    `8b05fe366`); a changed gate writes none. If parent link 4 landed, `behaviour_keys` reads the estimator off
    the walk entry, which the default build holds; if it stopped, `behaviour_keys` is as at `8b05fe366`.
  - Every gate that opens the green store prints, at its end where `cap reading owed:` lines print
    (`gate.py` ~:169 at `8b05fe366`), ONE line read in process off the engine-free plan: how many of the default
    plan's entries the store holds, and by name each whose key moved and whose entry is unbuilt, "unvouched
    until `gate.py --only offline-run`". An entry whose reach fact the store lacks is named `reach unknown`,
    never guessed. Quiet when every entry stands. It starts no interpreter and builds no leg; it does not call
    `Stored.used` (a report is not a read, and must not keep an entry alive).
  - "Decided at the key" means the STORE key (`reached_keys`): it already reads `shared/statistics.py`. Add no
    per-file rule and no leg for it.
  - A chain whose brief names a key that may move runs `python scripts/gate.py --only offline-run` at that
    link: one sentence in `docs/developer/offline-run.md` § The leg store.
  - The row **`shared/statistics.py` rebuilds no capo leg** closes on this Re-test: "an edit to
    `shared/statistics.py` alone under `gate.py --changed` names capo's entry moved and unbuilt; `gate.py --only
    offline-run` then builds it, `capo/seed-1` among its legs". Run it; delete the row.
- **If the parent never built the engine-free store** (its link 3's first half: `Stored`, `Plan`, `planned`,
  `unbuilt`, `reached_keys` beside `last_green.py`, the reach a filed fact): build that half first, exactly as
  the parent brief's link 3 "The decision" states it, in this commit. The line has nothing else to read.
- **Holders:** `offline_legs.py::offline_run`; `offline_run.py::main` (`keying`), `behaviour_keys`; the
  engine-free store module; `gate.py::main`'s end; `graph.py::query`; the row; `offline-run.md` § The leg store.
- **Probe:** census 2's edit at BASE → tip: legs the pool builds, parent's count → the walk's two · the gate's
  end names every full and controlled entry moved and unbuilt (absent → present) · interpreters importing `promptpotter` to
  print it: 0 · `git diff 8b05fe366 -- promptpotter/assets/behaviour_keys.json`: empty.

### 2. The leg pool reserves the cores its plan runs (finding 4)
- **Wrong:** `graph.py` `OFFLINE_RUN` row, `slots=0.84 * OFFLINE_RUN_WIDEST` (:380; `processes.py:587`
  `max(2, min(cpu_count, 8))`, so 3.36 of 4 on Linux, 6.72 of 16 on the desk) whatever the plan builds. A
  walk-alone build runs two processes one after the other, and nothing at all where the entry stands. The
  schedule starts no unit while running slots reach `CORES` (:730), so on 4 cores the walk build plus pytest
  close the box to eslint, tsc, vitest and the linters. The row **A cold gate on 4 cores is CPU-bound behind
  the leg pool** names this root; parent link 4 only shortens it by one leg.
- **The decision:** the schedule reads a store builder's cores off its plan when it places it: 0.84 × the
  processes the due entries run AT ONCE, capped at `OFFLINE_RUN_WIDEST`; 0 where nothing is unbuilt. `Check.slots`
  is typed as `Check.run` already is (a number, or a def of the `Selection` the check is handed, as
  `_read_products` hands it at :679); the constant on the row goes. ONE def answers "processes this plan runs at
  once", and `run_legs`' pool (`width`, :2856, into `RamBudget.offline_run_children`) reads the same def.
- **Not claimed:** the desk's doubling. 6.72 of 16 does not explain it; say so in the row you rewrite.
- **Holders:** `graph.py` (`Check.slots`, the `OFFLINE_RUN` row, the schedule's two reads of `.slots`
  :724, :730); `offline_run.py::run_legs` (`width`); `processes.py::RamBudget.offline_run_children`.
- **Probe:** census 2 on 4-core Linux, each web check's `began` at BASE → tip (earlier, or say why not) · a warm
  no-op gate: `offline-run` reserves 0 · cold full gate: the reservation is not above the old constant.

### 3. What keeps a landing check under `--changed` is a field; `--against` reads the walk's L4 leg (finding 7)
- **Wrong:** `graph.py::query` (:820–827) hard-codes `c.tier != "landing" or path.startswith("scripts/")`. The
  later R18 check (`step-proof`, a landing-tier row beside `equals-main`) must be kept under `--changed` by an
  edit to `application/maintenance/steps.py`; a test on a check's name there would need a twin.
  `offline_legs.py::moved_against` (:135) globs `home/<name>/…`; the walk entry's line is `leg walk <home>` and
  its traces stand under `<home>/potter/`, so it compares NOTHING for the walk and says nothing. After parent
  link 4 the estimator's leg stands only there: `--against` would stop proving it, silently.
- **The decision:** the path prefixes that keep a landing check under `--changed` are a field of `Check`
  (default: `scripts/`), read by `query`; `query` names no check and no tier-specific path. Every row carries
  the default at your tip; its first other value is R18's row, said in the field's comment. `moved_against`
  compares every trace an entry holds, the walk's `potter/l4` against the base's walk `potter/l4`; an entry that
  yields no trace is red, named. `base_entries` stays callable in process.
- **Kept, with the reason:** `offline_legs.py::stored` and the builder's `leg <name> <home>` lines. A base
  revision's entries are found by running ITS `offline_run.py` (`base_entries` :104–124), so the lines are the
  one interface between two revisions; `optimizer_plugin.py` (`r29`'s) reads them too. If the parent dropped
  either, restore it.
- **Holders:** `graph.py::Check`, `query`; `offline_legs.py::moved_against`, `equals_main`, `stored`,
  `base_entries`; the builder's `leg` lines (`offline_run.py::main`).
- **Probe:** `git grep -c 'startswith("scripts/")' -- scripts/gatehouse/graph.py` in `query` 1 → 0 ·
  `gate.py --against 8b05fe366` prints a `potter/l4` line for the walk, `UNMOVED` (no line → a line).

### 4. `legs` takes an entry by path; an entry is named once (findings 6, 11)
- **Wrong:** `r29` link 5 has its `optimizer-plugin` check "hand the fact its entry" because `legs` "cannot hold
  it": a second route from a leg to a journeys fact, beside the fixture you own.
- **The contract (the same sentence stands in `r29b`):** `tests/journeys/conftest.py` registers one pytest
  option, `--entry NAME=HOME` (repeatable). Given it, `legs` answers a `Legs` over the handed homes alone, kind
  `straight`, and reads no plan; without it, the default plan as today. `r30b` owns `legs`, `Legs` and the
  option. `r29b` reads them: its check spawns, in its scratch venv, ONE journeys file of its own, selected by
  path (`pytest tests/journeys/<its file> --entry example=<home>`), whose facts ask `legs(name,
  kind="straight")`. No second fixture, no second invariants runner (`otherwise_than_filed` runs over
  `Legs.roots()` either way).
- **Why it registers:** the journeys tier is run by path (`python_tools.py::pytest`, argv `tests/journeys`), so
  its conftest is loaded at startup and may add an option; a bare `pytest` (rules and edges) never sees it.
- **Also:** the engine-free module names ENTRIES, never a leg directory: a leg's name stays spelled in
  `leg_table` (`r29`'s) and is read off it by `_wall_name` and `Legs.__call__`.
- **Holders:** `tests/journeys/conftest.py` (`legs`, `Legs`, the option); the engine-free store module.
- **Probe:** a rule fact: `--entry x=<a copied straight home>` makes `legs.names("straight") == ["x"]` and
  builds no plan · `git grep -n "Legs(" -- tests scripts`: one construction site.

### 5. Three symptoms the parent brief listed are fixed, not filed (finding 10)
Each sits in a file you own and closes in one edit. Skip any the parent fixed; name which.
- `graph.py:794–795`: a `RuntimeError` at import if playwright pulls no engine check. A structural rule is a
  rule fact (`tests/`, a new file), never a module side effect.
- `offline_run.py:2325–2327`: `assert … == set(LEG_OUTPUTS)` at import (the two files `behaviour_keys` writes
  against `last_green.py`'s list). The same rule fact file holds it; the import assert goes.
- `python_tools.py::pytest` (:56–60): `metered.group` swapped by hand around `compileall`. `run` takes "not
  metered" as its own argument, or the compile is its own unmetered step.
- **Probe:** `git grep -c "raise RuntimeError" -- scripts/gatehouse/graph.py` at module scope 1 → 0 · the
  import assert 1 → 0 · `git grep -c "metered.group = " -- scripts/gatehouse/python_tools.py` 2 → 0.

## The order findings, re-read (findings 3, 12; no commit)
A run chain cannot be re-ordered and the squash erases its order. What the order protected is read again:
- Parent link 4 stopped → link 1 above already leaves nothing standing on it. Say which case you met.
- Parent link 7 read pytest's ratio with four extra engine processes beside it. Re-read it at your tip (census 2
  and 3). If the parent corrected any `slots` from the confounded reading, re-derive them from the new one.
- Parent link 1's edits to `processes.py` were moved by its link 2: nothing to do.

## Owns / Never touch
The parent's, unchanged, plus `docs/operations/gate-readings.md` (your `R30`-tagged lines only; finding 9).
`tests/journeys/conftest.py::legs`, `Legs` and its option are yours; `scripts/gatehouse/optimizer_plugin.py` and
`leg_table` are `r29`'s. `scripts/complexity_ledger.py::BASELINE`: no hand merge; the lander runs the parent
link 5's flag on each merged tree.

## Proof
- Per link: its probe and `python scripts/gate.py --changed`.
- **The wall bound (census 2):** the changed gate's median wall at your tip is not above its median at
  `8b05fe366`, same box, same session; pytest's `secs` inside it likewise. State the command and all three
  medians (`8b05fe366`, BASE, tip) with min–max. Above: the verdict lines name the check whose `secs` or `began`
  rose; fix it in a file you own and re-read once. Still above: stop, push `wip/`, and the report's first line
  is the two numbers and the check. Where the runs' own spread exceeds the difference, say so; do not call it met.
- At the tip, once: the full gate green on the combined arc; `python scripts/gate.py --against 8b05fe366`: every
  key, fingerprint, the estimator, `WORLD` and each leg's decisions and requests `UNMOVED`, the walk's
  `potter/l4` among the lines; `landing_key.json` unmoved; the surface ledger raises no row.
- A fact you add holds on Windows (`common.md`).

## Dropped
- Finding 12's re-ordering of the parent's links: not possible after the run; its probes are re-read above.
- Finding 10's CI reading (`gh run view --log` for `surface-ledger`'s wall): the lander's, at landing.
- Finding 11's unification of `tests/world.py::shared_run` with `Stored`: another cut, not R30's rows. Give the
  lander its measure only: `pytest --durations=0`, every `shared_run` fixture's setup row, summed.

## Symptoms (fix inside your files; else one line under its root; list every one you meet)
- `OFFLINE_RUN_CAP_MB` reserves the widest pool's memory for a walk-alone build as `slots` did its cores; `mb`
  is also Windows' red line, so it is read, not cut: does any unit wait on memory (`over`, `graph.py:728`)
  during census 2?
- `walk_world_of` and `served_values` spell `"potter"` as the walk's workspace beside `Stored.owner`.

## Push / Report
**Push:** `wip/r30b-gate-critique-amendments` after every link; at the end `arc/r30-gate-answers-2`, then
`out/r30b-gate-critique-amendments-report` (`report.md`, ≤300 words): first line, `ARC: <the arc branch you
pushed>` (`r29b` reads it and merges that branch) and the wall bound met or not with the three medians; a stop
pushes no arc and says `ARC: none`; per link the parent's state found (built / stopped / not reached), +added/−deleted, probe
before → after; legs per changed gate before → after; keys unmoved; gate and `--against`.
**Put to the operator, verbatim in the report, NOT built:**
Building entries on every product edit: 128.9 leg-s (desk) for four straight runs that never reach the
   settled path; the one leg that does is `capo/seed-1` (43.4 s, desk). Your measured walls beside these.
**DECIDED BY THE OPERATOR (2026-12-11): BUILD IT, as this chain's LAST link, one commit.** capo's fingerprint
   hashes its straight run alone (`behaviour_keys`: decisions, requests, `unrun`), so a move of the settled path
   shows at `--against` and never in `behaviour_keys.json`. The link: capo's behaviour key reads `capo/seed-1`
   too, by the mechanism every key already uses (no second mechanism, no capo-only branch: if the general rule is
   "a member's key reads every leg that reaches lines its straight run does not", write that rule and say which
   other members' keys it moves; if it moves potter's, STOP and report instead of landing it). capo's key moves
   ONCE: regenerate `behaviour_keys.json`, name old → new in the report, and say what it costs the changed gate
   (the leg is 43.4 s on the desk; the wall bound above still binds on a product edit that does not touch capo).
   Fact: an edit to the settled-race path alone moves capo's key.
**For the lander:** land `r30` (this arc) BEFORE `r29`: it moves no key, and a `WORLD` 6 landing breaks every
abreast chain's `--against 8b05fe366`. `r29b` is dispatched after this report and merges this arc's tip before
it proves anything, so `r29`'s landing commit is its tip's tree over landed `r30`, never a squash of its range. Then the parent
report's three desk commands, and census 2's command for the desk's own before → after.
