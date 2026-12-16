# r13f: a launch displaces nothing its ledger still files, so the dashboard's round in flight is the narration's and only an entry reopens it

## House rules
**Model: Opus** (one link, one file; it moves what a dashboard serves, so its proof is read with care). **BASE:
`<BASE>`** = the sha `git rev-parse origin/scn/r13f` prints after a fresh fetch: release/next as it stood at the
freeze plus judge chain h02b's link 2 (the leg `potter/l4-forked-in-walk` and its rule) plus one clause the
lander added to `cells_as_filed` (an arm of the round a dashboard stands in serves one sample row for each cell
it serves scored). Record it and use the sha everywhere. Every `file:line` here was read at `d416abca2`;
`promptpotter/domain/dashboard_fold.py` is unmoved from there to `23e4db010`: recount at your base.
`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test, no step, no judge hunk.** The proof is the frozen leg under the frozen rule
   `tests/journeys/served_leg.py::cells_as_filed`, the probes, `gate.py --changed` and the tip's `--against`.
2. **One check reads red at `<BASE>` on purpose:** `journeys`, by the rule `cells_as_filed`, on leg
   `potter/l4-forked-in-walk`: two lines of the form `dashboard <campaign>::<cycle>/r1/<arm> files ((cells,
   replayed), verdicts) ((1, 0), 0), served None` and `... ((None, None), 0), served None`, both naming the
   PARENT cycle (the one with no `_fork_` in its id). Your link turns them green. The rule's sample-row clause
   prints nothing at base (the parent serves no arm there): it is what tells the link whole from its half
   (§ The link). Any other red at base stops you, named, a third line on that leg included.
3. **You file no ledger row and edit no lander file:** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim.
4. The co-author line names the model you run as.
5. **`--against <REV>` builds the base's legs itself** (`scripts/gate.py`): no `/tmp/base` worktree and no
   `/tmp/hb` run, whatever `common.md` § Proof says. The leg store keeps three entries per kind and owner
   (`scripts/leg_store.py::STORE_KEPT`): between `--against`'s build and its read, start no other build (no
   second gate, no `offline_run.py` with other flags), or the base's entry is evicted and the read names it
   missing.
6. **Your base is a frozen scenario branch:** it is not an ancestor of release/next, and `common.md`'s ancestor
   check does not apply. `git cat-file -e <BASE>` must succeed.

**NOT LANDED:** `git grep -c "_announced" origin/release/next -- promptpotter/domain/dashboard_fold.py` prints 3.
Prints nothing: stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r13f <BASE>`; if `origin/wip/r13f` exists, continue
from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r13f`, `arc/r13f`,
`out/r13f-report`. Commit as soon as your first edit compiles, push `wip/r13f` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **The link ends:** its probes read,
`python scripts/gate.py --changed` green, one commit `fix(dashboard): <title>` whose body names `r13f`, `git push
origin HEAD:refs/heads/wip/r13f`.

**WAITS-ON (content checks at `<BASE>`; either false: stop, build nothing):**
- **h02b link 2 frozen** (a fix with no judge is its author's own): `git grep -c "forked-in-walk" <BASE> --
  scripts` prints a count, and `git grep -c "a_fork_leaves_its_parent_and_replays_its_cells" <BASE> --
  tests/journeys/served_leg.py` prints >= 2.
- **The sample-row clause frozen:** `git grep -c "sample rows" <BASE> -- tests/journeys/served_leg.py` prints a
  count.

**RUNS BESIDE r16e** (`inner/spawn.py`, `proxies.py`, `domain/spend.py`, `views/render/sample.py`,
`views/measurement_log.py`, `sample_measurement.py`, the landing key table), **r21b**
(`optimizer_manifest.py::select_optimizer`, `mint.py`, `spawn.py`) **and r19c** (`optimizer_manifest.py`,
`campaign_store.py`). **No shared file.** The judge files (`scripts/offline_run.py`, `scripts/offline_world.py`,
`scripts/leg_store.py`, `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`) are never yours: the lander
checks you left them byte-for-byte.

## ROOT IT CLOSES

**R13 · A fact is filed once, on the run that made it; state is its fold** (`docs/specs/code-debt-cleanup.md`
§ R13). This chain's part: **a round's arms and cells leave a fold only when the ledger files the fact that
displaces them, an entry** (`round_entered`, or a fork's `cycle_minted` at its cut). A launch being wired is no
such fact.

What is wrong, found on the code and reproduced offline (not h02b's suspicion: REBASED drops nothing, and the
cycle that reads red is the PARENT, never the fork):
- `domain/cycle_state.py::CycleState._enter` is the one entry: it calls `narration.enter` and
  `DashboardFold.enter`, and every part reopens the round entered and those past it. The narration, the standing
  rounds, the tree and the judge's own reading of the ledger (`served_leg.py::filed_arms`, which displaces on
  `round_entered` and `cycle_minted` alone) all follow it.
- `domain/dashboard_fold.py::DashboardFold` keeps a SECOND roster of the round's arms, `_announced`
  (`:313-314`), and its walked cells, `_samples` (`:315`), and builds both inside `_launch` (`:312`), which
  `_wiring` (`:391-399`) runs on every `RunWiringRecord`. So a launch being wired empties the round in flight,
  ahead of and apart from any entry. `composed` (`:549-562`) serves `current_round.candidates` through
  `_live_arms` (`:497-498`), the narration's arms filtered by that roster.
- A launch that proceeds enters its round next (`round_entered`), so the two rules agree by the time anyone
  reads. **A launch that is wired and enters no round leaves them apart for good:** the narration, the tree and
  the ledger hold the round's arms and cells, and the dashboard holds none. That is a resume that diverges at run
  init and ends `rebased_to_fork` (the parent's ledger ends `run_wiring`, `phase init enter`, `run_phase
  terminal`, with no `round_entered` between), and equally any wiring with no entry after it: a held-out pass
  launched on a finished run, a resume stopped inside init.

Rows, each in or out:
- **A cycle forked at run init from a pause inside a round serves none of that round's arms** (h02b's report,
  "Rows to file"): **IN, closed whole.** The report carries its title under "Rows closed"; the ledger is the
  lander's, filed or not (house rule 3). Re-test: `cells_as_filed` green on `potter/l4-forked-in-walk`.
- **The dashboard holds a second copy of the walk** (this brief's census): `DashboardFold._samples` beside the
  narration's rows. **OUT, to chain r13g**, with open design questions no brief has decided (§ Report, "Rows to
  file", verbatim). Here `_samples` only stops being rebuilt by a launch: after this link it and the narration's
  rows are displaced by the same fact, an entry. Do not fold the two.
- The three rows standing under R13 at `23e4db010` (**A seat files its spawn line again** and **An active
  session pointer outlives a moved campaign**, r02b's; **A round no rollup covers is served as nothing spent**,
  r16's, `evidence/read.py`): OUT, other files, other parts of the same heading. R13 stays PARTLY with them.
- h02b's row **No rule reads an L4 fork's inner tree**: the lander's, closed by the freeze of link 2, not by you.

**The census (recount each; a hit outside § File set is a cut):**
1. every holder of the second roster: `git grep -n "_announced\|_live_arms" -- promptpotter tests scripts docs`
   prints six lines, all in `promptpotter/domain/dashboard_fold.py` (`:314`, `:459`, `:497`, `:498`, `:501`,
   `:555`: recount). No test, script or doc names either.
2. every reader of what it filtered, `current_round.candidates`, all fed by the one `composed` and so all fixed
   by it, none edited: `application/cycle_reads.py::served_round` (the round no file holds yet, at REST, the
   webapp, the CLI and a host's read), `application/served_dashboard.py::_observed`, `::_walk`, `::_ahead` and
   its `current_round.served(...)`, `application/views/render/answers.py` (the readout's spend lines), and the
   written `dashboard.json`. `export.json`, the round files and `readout.log` read the standing rounds, never
   this roster: the planner's builds show them equal but for the judge's hash numbering (§ Keys).
3. every other part `_launch` rebuilds or `_wiring` clears, each read and LEFT: `_open_samples`, `_ended`,
   `_pass_rows`, `_flight`, `_affordable`, `_cell_reserve_usd`, `_waiting`, `_open_calls`, `_open_phases`,
   `_inner` and `ArmSends.wired` describe calls and cells OUT under a launch, which die with it;
   `state.verification` drops a mark left `running`. `_rows_ran` and `_sends` already outlive a launch, by their
   own comments. `CycleState._launch_entered` names the round a launch entered and serves no arm.

**The file set (every file this chain may edit; any other is a cut):** `promptpotter/domain/dashboard_fold.py`.
Beside it only what a script regenerates (`scripts/complexity_ledger.py::BASELINE` where a row FALLS, a served
values file if `served-values` names one moved), by its script. Read, never edited:
`promptpotter/domain/cycle_state.py`, `promptpotter/domain/narration.py`, `promptpotter/domain/dashboard_rows.py`.

## Symptoms (read at `d416abca2`)

1. `domain/dashboard_fold.py:312-315`: `_launch` builds `_announced` and `_samples`, so a `RunWiringRecord`
   displaces the round in flight: a second displacement rule beside the ledger's (an entry).
2. `dashboard_fold.py:497-498`: `_live_arms` filters `narration.announced(live)` by `_announced`: two rosters of
   one round's arms, the fold's and a launch-scoped copy. The comment at `:313` ("a launch shows none its own
   records never named") states the copy's rule as if it were a fact of the ledger.
3. `dashboard_fold.py:407-411`: `enter` displaces `_samples` and `_rows_ran` and never `_announced`, so the
   launch is the only thing that ever emptied that roster: the entry already did the narration's half.
4. The parent of a fork cut at run init reads two ways at once: its tree door serves the paused round's arm with
   its cell (`served_leg.py::ServedCycle.arms`, the `tree` lines, green), its dashboard door none.
5. `dashboard_fold.py:315`, `:488`: `_samples` is a second holding of the walk beside the narration's rows
   (`narration.py::_Announced.own` / `.catch_ups`). r13g's (§ Report, "Rows to file").
6. Judge side, not yours: `scripts/offline_run.py::Canon.s` numbers a hash by first appearance, so a value that
   newly appears in `dashboard.json` renumbers every later `<hash N>` in `export.json`, which then reads moved
   with no value of its own changed (§ Keys).
7. Not yours, r16f's (§ Report, "Rows to file"): a fork's served `spend_metered` sums read
   `0.0035999999999999995` on one home and `0.0036` on a cold copy of the same ledger, under either code and
   any hash seed. Compare two engines over COLD copies of a home, never one home read by both; it is no mover
   of yours.

## What the planner trialled (desk, scratch worktrees of `c0db383aa` = `d416abca2` + h02b's two links; nothing committed, no leg-store entry written: each leg ran as one `--child` process in a scratch home)

- **The repros at base.** `--child potter --l4-forked=smoke --pause-in-walk=1` (the frozen leg): `cells_as_filed`
  red, two lines, `cycle_c3703e035671/r1/26abe4a1a7df36b9 ... ((1, 0), 0), served None` and
  `.../r1/cdae32f2f9f8672d ... ((None, None), 0), served None`. `--child potter --hardness=4 --pause-in-walk=2
  --diverge`: red, three lines on `cycle_6b83e281b839/r2` (two `((None, None), 0)`, one `((1, 0), 1)`), each
  `served None`. In both the cycle named is the parent; its ledger ends `sample_scored`, `run_phase paused`,
  `run_phase running`, `run_wiring`, `phase init enter`, `run_phase terminal rebased_to_fork`. Every other rule
  of `INVARIANTS` (29) green on both.
- **The link, sketched whole** (+4 / −9 in the one file; `ruff check` and `ruff format --check` clean): both
  repros rebuilt fresh under it read 29 rules, 0 red. A plain resume inside a walk (`--hardness=4
  --pause-in-walk=2`, no fork) is green at base and under the sketch, `trace.json` byte-equal and every derived
  value equal.
- **A home built at base, read by the sketch in place** (its fold checkpoints kept): green. A checkpoint is
  refolded where other code pickled it (`infrastructure/store/read_model.py::_code_key`), so no stored fold
  holds the old roster.
- **Which legs move, as the planner measured at `c0db383aa`** (the lander measured again at the freeze: the
  stub's list is the one that binds). A scan of every stored leg's ledgers (197 cycles, every optimizer's
  newest entries) for a cycle whose last `run_wiring` has no `round_entered` after it while its round holds
  proposal arms found four: `capo/diverged`, `potter/bench-paused`, `potter/bench-refused`,
  `potter/l4-forked-resumed`. Each was built at base and under the sketch: `trace.json` byte-equal on all four
  and on both repros (decisions and requests unmoved); the derived values that moved are, on the one cycle the
  scan named, `dashboard.json`'s `current_round/candidates` (`[]` → the arms of the round it stands in, a
  closed round's as narrated) and `export.json` entries differing only in a `<hash N>` number (Symptom 6:
  between 1 and 8 paths a leg, every one printed). All 29 rules green on all four, at base and under the
  sketch.
- **On release/next:** `69cd76b51` merged with `c0db383aa`, the frozen leg built with and without the sketch:
  two red lines of `cells_as_filed` (`cycle_48ba98ef2631/r1/...`), then none; `trace.json` byte-equal. Later
  landings (r10d, r16b, r16b2) were not on that tree.
- **The sample-row clause** (the lander's, frozen in `cells_as_filed`; trialled against `c0db383aa`). Without
  it, the link's half (`_announced` gone, `_samples` left in `_launch`) read 0 red on both repros while the
  parent served an arm with 1 cell scored and an empty `samples` list. With it: at base the two repros read
  their two and three lines and the clause adds none; under the half it reads the one red `... serves 1 cells
  scored, 0 sample rows` on each; under the link whole, 0 red on ten homes. At base it prints nothing on eight
  more base-built homes (the plain resume, the four movers, `--unhealed`, `--heal-cut`, a cell stepped inside a
  pause).
- **Why the roster was added is not on record:** it arrived with `6dabfedf6` ("one CycleState fold; the dashboard
  writes at its closes"), whose body names no case for it, and no test, doc or rule reads it. The stop-ifs
  carry that.
- **Not trialled:** `gate.py` in any form, `--against` included (its store is the desk's); `served-values`; the
  behaviour keys and `--digests`; the other legs' fresh builds (the scan stands for them); a divergence that
  HALTS at run init and an init error after a pause inside a round (the same ledger tail, no leg builds
  either).

## The link [no key]. The dashboard's round in flight is the narration's; `_announced` goes

**The decision (taken; its form settled by the sketch).**
- **`_announced` and `_live_arms` are deleted**, with `_arm`'s first line that fed the roster.
  `composed` hands `build_candidate_rows` `narration.announced(live)`, and `_label` asks the same list. No set,
  flag or filter of "this launch's arms" takes their place.
- **`_samples` is built once, in `__init__`**, beside `_rows_ran` and `_sends`, and `enter` stays its one
  displacement. `_launch` builds neither. Its comment says what displaces it; the `:313` comment goes with its
  roster.
- Nothing else in `_launch` or `_wiring` moves (census class 3).
- **Not the fix, each a patch:** the runner or the fork's cut filing a `round_entered`, an `arm` line or any
  other record for the parent before its stop; `_wiring` carrying the roster over or re-seeding it from the
  narration; a branch on `StopReason.REBASED`, on a fork or on the run phase anywhere in the fold;
  `served_round` or `served_dashboard.py` reading the narration around the dashboard; any edit to the rule or
  the leg.
- **Whole, not half:** with `_announced` gone and `_samples` still built in `_launch`, the parent serves its
  paused arm with a cell scored and no sample row. The rule's sample-row clause reads red on exactly that.
**Owns:** `DashboardFold._launch`, `.__init__`, `._arm`, `._live_arms`, `._label`, `.composed` (holders of
`_live_arms`: `:501`, `:555`; of `_announced`: `:314`, `:459`, `:498`; of `_samples`: `:315`, `:410`, `:488`,
`:557`).
**Probes (before → after):** `git grep -c "_announced" -- promptpotter` 1 file (3) → nothing; `git grep -c
"_live_arms" -- promptpotter` 1 file (3) → nothing; `git grep -c "narration.announced(live)" --
promptpotter/domain/dashboard_fold.py` 1 → 2; `git grep -c "self._samples: dict" --
promptpotter/domain/dashboard_fold.py` 1 → 1, and that line sits in `__init__`, above `self._launch()` (print
it with `git grep -n`); `git grep -cE "REBASED|rebased" -- promptpotter/domain/dashboard_fold.py` nothing →
nothing.
**Proof.**
1. The frozen rule on the frozen leg: `python scripts/gate.py --only offline-run`, then `--only journeys`:
   `cells_as_filed` red (two lines) → green, its sample-row clause silent. Print the rule's lines both sides.
   Every other journey green.
2. The class beyond L4, printed once (a throwaway, never committed; `<BASE>` reads red on it, your tip green):
   one process `python scripts/offline_run.py --child potter --hardness=4 --pause-in-walk=2 --diverge`, started
   in a NEW EMPTY directory as its working directory (a home that already ran answers "never paused" and exits
   1), under the env a parent hands a child (`scripts/offline_run.py::child_env` and `::leg_env`: every `*_KEY`
   / `*_TOKEN` emptied, the four provider keys `offline-run-not-a-key`, `PYTHONUTF8=1`,
   `PROMPTPOTTER_HOME=<dir>/data`, `BOX_KEY_FILE=<dir>/data.box.key`, `PYTHONPATH` your tree). Then, with
   `PROMPTPOTTER_HOME` on that `data`: `ServedLeg.read(build_stores(default_identity(), root=Root.from_env()))`
   as `tests/journeys/conftest.py::otherwise_than_filed` reads a root, `cells_as_filed` over it, and for the
   parent cycle each `dashboard.current_round.candidates` row as `(reading.samples.scored, len(samples))`. Base:
   three red lines, no candidate. Tip: no line, and the rows `(1, 1)`, `(None, 0)`, `(None, 0)`.
3. `python scripts/gate.py --py --web --against <BASE>` at the tip. **Decisions and requests: every leg
   UNMOVED.** **Derived values move on exactly the legs your stub lists**, which the lander measured on the
   frozen base: on each, on the one cycle whose ledger ends in a `run_wiring` with no `round_entered` after it,
   the first moved entry is `dashboard.json`'s `current_round` candidates, from none to the arms of the round
   the cycle stands in, and its `export.json` moves only in `<hash N>` numbers. Report each mover with the line
   `--against` prints for it and that ledger tail. **Any mover the stub does not list is a stop**, whatever its
   tail: print its first moved entry and its cycle's last twelve ledger kinds.
4. `git diff --shortstat <BASE> HEAD -- promptpotter` reads about +4 / −9; `package_lines` falls; no ledger row
   rises.
**Stop-if.**
- The frozen leg stays red on a line once the roster is gone, the clause's line included: print the line and
  the parent's last twelve ledger kinds, and stop. Do not reach for the records.
- Any leg's decisions or requests move, or a derived file moves on a leg the stub does not list or on another
  cycle of a listed one: stop, named.
- A journey other than `cells_as_filed` turns red (a rule that read "a wired launch serves no arms" as a fact):
  stop with its line; the rule is the lander's.
- `served-values` reads red: regenerate by its script only if the moved value is a `current_round` candidate
  list of a cycle with that ledger tail, and name it; any other moved served value stops the chain. A
  `spend_metered` sum differing in its last digit alone is Symptom 7: compare again over cold copies.
- The fix needs a line outside `domain/dashboard_fold.py`: stop, name the line and why.
**Keys.**
- **L: none.** No stored shape moves, so no step: `dashboard.json` keeps its model, and a home written before
  this link is refolded on its first read (the planner read one in place). `python scripts/build_specs.py`
  prints the landing key unchanged. A `dashboard.json` FILE of a cycle that already ended keeps its empty list
  on disk until its cycle writes again; the file is a checkout nothing reads back
  (`infrastructure/projections/live_dashboard.py::DashboardCheckout`), and every served read folds the ledger
  and is right at once. Say so in the report.
- **T: none. B: none.** No member file, prompt or decision is touched; `--digests` at base and at the tip print
  equal, and the regenerated behaviour keys are unchanged. A moved fingerprint or digest is a stop.
- **P: none.** `served_contract.py`, `docs/specs/openapi.generated.json` and the generated TS types stay
  byte-equal: a field's values move, no field.

## Lander's checks

1. **The freeze, before the dispatch:** `scn/r13f` = `origin/release/next` + h02b's link 2 (the three `wip:`
   commits `3f8f2d3e7..c0db383aa` on `wip/h02b`; `3f8f2d3e7` is tree-equal to link 1, `c93066504` on
   `arc/h02b`) + the sample-row clause in `cells_as_filed`. It merges onto `23e4db010` with four append
   collisions (`complexity_ledger.py::BASELINE`: regenerate; `offline_run.py` leg rows, `served_leg.py` new def
   + `INVARIANTS`, `test_served_leg.py` tail: keep both sides). Build every leg on the frozen base: the two
   lines of house rule 2 are its one red; a line of the clause on any leg at base is a finding of its own (a
   cell scored by two lines inside one entry serves two rows), r13g's. **Measure the movers there** (every
   cycle whose last `run_wiring` has no `round_entered` after it while its round holds proposal arms) and write
   the list into the stub: the runner stops on any mover outside it.
2. `git diff --stat <BASE> arc/r13f` names `promptpotter/domain/dashboard_fold.py` and regenerated files only;
   `git diff --stat <BASE> arc/r13f -- tests scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py` is empty but `BASELINE`.
3. `--against`: the stub's movers and no other; regenerate, never merge, any generated hunk.
4. The ledger: h02b's row "A cycle forked at run init from a pause inside a round serves none of that round's
   arms" is not filed (or is deleted) with this landing; the report's two rows are filed, under R13 (r13g) and
   R16 (r16f); R13 stays PARTLY on its three rows and that one, and its `files:` list gains
   `domain/dashboard_fold.py` and `domain/narration.py`. `docs/developer/offline-run.md` takes h02b's row for
   `potter/l4-forked-in-walk` with the freeze.
5. `CHANGELOG.md` takes the report's line.

## Report (`report.md` on `out/r13f-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha] [census: classes
1 to 3, counts, new hits] [probes, five] [the rule's lines on the frozen leg at base and at the tip] [the plain
potter repro's lines at base and at the tip, and the parent's `(scored, sample rows)` per candidate]
[`--against`: decisions and requests UNMOVED, count; each derived mover with its line and its ledger tail, and
that the list equals the stub's] [`served-values`] [behaviour keys and `--digests`: unchanged] [landing key
unchanged] [the tip's diff]. Then: the commit, +added/−deleted under `promptpotter/` and in test code (none);
`test_lines`, `test_facts` before → after (each unchanged); decided in-run.
Appendices: **CHANGELOG line** (a user's view: "a run that was resumed and stopped before its next round, such
as a resume that continued on a fork or a held-out pass on a finished run, keeps showing the arms and cells of
the round it stood in; before, its dashboard showed that round empty"); **Rows closed** (**A cycle forked at run
init from a pause inside a round serves none of that round's arms**, with the def that closed it); **Rows to
file**, these two verbatim and any cut:
- Under R13: **The dashboard holds a second copy of the walk** (r13f, 12-16):
  `domain/dashboard_fold.py::DashboardFold` holds each live arm's scored cells in `_samples`
  (`dashboard_fold.py::WalkedSample`, one row a scored line, read by `dashboard_fold.py::build_candidate_rows`
  through `dashboard_fold.py::sample_row`) beside the narration's rows of the same lines
  (`domain/narration.py::Narration.take`, one row a cell by the walk fill), both displaced by
  `domain/cycle_state.py::CycleState._enter`. Root: the narration holds the one walk and the dashboard reads its
  tape. Chain **r13g**, WAITS-ON r13f landed and a judge for each question below; files
  `domain/dashboard_fold.py`, `domain/narration.py` (both exist; `Narration` gains one read),
  `domain/dashboard_rows.py::served_rounds` where `outer` goes. Open, each decided in r13g's brief and never
  in-run: (1) the dashboard serves the tape of the round it stands in after that round closes, where
  `Narration.close` empties the rows today, so kept rows either stay for the run's life in every checkpoint or
  are dropped at the next entry; (2) kept rows make `Narration.outer` a second holding, deleted as their
  derivation or kept as the one holding past the entry; (3) a line or a re-announce landing on a closed arm
  with no entry between must start from no rows, as today, and how the file tells a closed arm is stated
  (count such lines over every stored leg first); (4) the tape's order is the walk fill's (own cells, then
  catch-up-only cells), where `_samples` is line order: slot order, or a named move with its leg; (5) a stale
  answer shown while its cell is measured again is a `_samples` row and no narration row; (6) a served sample
  row needs its bank slot, which a `GradedCell` does not carry. r13f's planner sketched it with rows kept past
  the close and read 82 cycles' served trees and dashboards equal on seven homes; no leg there raced a
  catch-up between own lines. **Re-test:** `git grep -c "self._samples" --
  promptpotter/domain/dashboard_fold.py` prints nothing, and every leg reads unmoved against its base but the
  moves r13g's brief names.
- Under R16: **A served USD sum depends on how its parts were grouped** (r13f, 12-16): a fork's served
  `spend_metered` sums (`billed_usd`, `incurred_usd`, `metered_usd`, and its `optimizer` kind's) read
  `0.0035999999999999995` on one home and `0.0036` on a cold copy of the same ledger, under two codes and three
  hash seeds each. `domain/spend_rollup.py::SpendBucket` keeps running pairwise sums and
  `spend_rollup.py::SpendBucket.absorb` and `spend_rollup.py::SpendRollup.absorb` sum sums, then
  `SpendRollup` re-sums its buckets, so the figure depends on how parts were grouped before they were merged
  (suspected: where a fold checkpoint cut; not reproduced on purpose); `domain/spend.py::usd_sum` is exact only
  over the parts of one call. Root: a served sum is `usd_sum` over its parts, never a sum of sums. Chain
  **r16f**, WAITS-ON r16e landed; files `domain/spend_rollup.py`, `application/served_dashboard.py`.
  **Re-test:** one ledger read cold and read over checkpoints another read wrote serves equal `spend_metered`
  digits.

Then **Symptoms** (`file:line`, symptom, suspected root), Symptom 6 above among them with what you saw.
