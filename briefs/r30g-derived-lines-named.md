# r30g: a moved derived file names its first moved entry, and the landing proof always reads derived files

**Model: Opus** (link 3 is a diagnosis, not a sweep). **BASE: `<BASE>`** = `origin/release/next` `838b8db73`. Every
`file:line` below was read there: recount each at your base. `briefs/common.md` binds you; where this brief differs,
this brief wins. **It differs in four places:**
1. **THE HOLDOUT IS YOURS here, `promptpotter/` is not.** This is a JUDGE chain: it edits `scripts/offline_run.py`,
   `scripts/gatehouse/`, `scripts/gate.py` and `scripts/last_green.py`, only through the hunks the links name, each
   named in its commit body. It never edits `promptpotter/`, `webapp/`, `examples/`, `scripts/offline_world.py` or
   `tests/`: `git diff --stat <BASE> HEAD -- promptpotter webapp examples tests scripts/offline_world.py` is
   empty at every commit (a regenerated file apart). A cause found there stops the link and is reported (link 3's stop-if).
2. **No new test function, no new leg, no new invariant.** Each link proves itself by its probes, the trial its
   proof names, `gate.py --changed` and the tip's `--against`.
3. **Never a mask.** A derived line that moves between two builds of one tree is fixed where it is decided. The
   canon (`offline_run.py::Canon`, `_prose`, `_shared`, `_UNSHARED_KEYS`) may cut only what two runs of one tree
   cannot share by construction: a wall clock, a duration, an id minted at random, and the one order the tree
   already admits, the arrival order of concurrent arms inside one round. A count, any other order, a label or a
   line that prints on one run and not the next is never cut: its decider is fixed, or the link stops.
4. The co-author line names the model you run as.

**FRESH BUILD:** `git fetch origin && git checkout -B arc/r30g 838b8db73`; if `origin/wip/r30g` exists, continue from
it (read `git log` and `git show` on it first). **NOT LANDED:** `git log --oneline --grep "r30g" origin/release/next`
prints nothing, and `git grep -n "\-\-derived" origin/release/next -- scripts docs` prints lines. Otherwise stop.
ENV as `common.md` (uv pin, `npm ci` in `webapp/`). Push only `wip/r30g`, `arc/r30g`, `out/r30g-report`. Commit as
soon as a link's first edit compiles, push `wip/r30g` after every commit, and a `wip:` commit at least every ~20
minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes read, `python
scripts/gate.py --changed` green, one commit `type(scope): title` whose body names `r30g link N` and each judge hunk,
`git push origin HEAD:refs/heads/wip/r30g`.

**WAITS-ON:** nothing. **RUNS BESIDE h16b** (a judge chain based on `origin/scn/r16`): the ONE file you share is
`scripts/offline_run.py`. Your hunks there are the derived-file machinery (`BehaviourTrace.derived` `:1070`,
`derived_files` `:2518`, `file_derived` `:3148`, and in link 3 only `_inner_ids` `:2354`, `_prose` `:2427`,
`_PROSE_CLOCK`, `_UNSHARED_KEYS` `:2402` with its comment `:2398-2401`, and the `:2531` merge) and the `seed-1`
comment (`:380-381`). Touch no other line of it. `docs/developer/offline-run.md` is yours alone (row `:49` and
§ Proving parity): h16b does not edit it, its lander files h16b's table rows there.

**NOT THIS CHAIN, a later judge chain `r30h`** (WAITS-ON h16b and r16 landed, based on that tip): leg `a-a` deleted
with `FakeBackend.even` in one commit, and the census of the two unfed clauses of `tests/journeys/served_leg.py`,
taken once on the tree that has every leg. Edit none of `EVEN`, `POBB_RACES`, `run_one`'s `even` knob,
`scripts/offline_world.py` or `tests/journeys/`. What this brief's planning found for it is the last section.

**LANDER FILES this wave:** `CHANGELOG.md` and `docs/specs/code-debt-cleanup.md`: never edit them; the report
carries each CHANGELOG line and each ledger row closed or reworded, verbatim. `scripts/complexity_ledger.py::BASELINE`
and every generated file you may regenerate on your branch for your gates: the lander regenerates them after the
cherry-pick and never merges their hunks, so they count as no shared file. A `BASELINE` raise names its reason in
the report.

## ROOT IT CLOSES

**R30 · The gate and the suite cost only what they guard** (`docs/specs/code-debt-cleanup.md` § R30). Two rows stand
at `<BASE>`:
- **"`equals-main` leaves derived files out unless `--derived`"**: IN, closed whole by links 1-4. The leg keeps only
  each derived file's digest, so a moved derived file cannot be named, so the lander backed `--derived` out twice.
- **"The judge holds no served cap's unreported or set-aside part"**: STAYS. Its root is a leg whose world reports no
  usage for a call: a world knob in `scripts/offline_world.py`, which this chain does not own, and
  `origin/scn/r16` already adds one (`FakeBackend.unmeasured_cost`, leg `potter/capped-unmeasured`) that r16 lands.
  The row closes with that landing, never here.

Beside the row, one leftover of the suite cut of 2026-12-12 in a file link 1 already owns: leg `seed-1` is kept and
named for what reads it (link 1, step 5).

**The file set (every file this chain may edit):** `scripts/last_green.py` (one constant and its comment),
`scripts/offline_run.py` (the hunks named above), `scripts/gatehouse/offline_legs.py`, `scripts/gatehouse/selection.py`,
`scripts/gate.py`, `docs/developer/offline-run.md`, `docs/operations/gate-readings.md` (link 3's reading); beside
them only `scripts/complexity_ledger.py::BASELINE` and regenerated files, as the header's wave rule allows.
`CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md` are the lander's: the report carries
their lines.

## Symptoms (at `838b8db73`)

1. `offline_run.py:2546` files `{n: stable_hash(v) for n, v in files.items()}`: the canonical value of each derived
   file is computed and thrown away. `derived.json` on the desk's store is 363 bytes a leg.
2. `gatehouse/offline_legs.py:196` `derived_moved` can say only `MOVED readout.log`. The ledger row records two
   landings (r30f's and r15b's, 12-13) where the two L4 legs' `readout.log` read `MOVED` and nobody could say which
   line; `docs/operations/gate-readings.md` (R30's readings, r30f) records `derived MOVED` on `potter/banked-arms`,
   `potter/gate-lost`, `potter/l4-pin` and `nested/potter/l4`, "left as read".
3. `gate.py:79` `--derived`, `:132-133` its refusal without `--against`, `:170` `derived=args.derived`;
   `gatehouse/selection.py:18-19` `Selection.derived`; `offline_legs.py:82` and `:98`
   (`judged = [verdicts[: 1 + sel.derived] ...]`); `docs/developer/offline-run.md:80` and `:84`. A landing proves
   decisions and requests and reads its derived files only on request.
4. **What is already ruled out (desk trial, three stored homes of the nested entry and one `l4-pin`, re-derived by
   this tree's `BehaviourTrace.derived`, each replay equal to its filed digests):** shuffling the readout's raw lines
   before `_prose` moves no digest (the readout labels no new `<hash N>`: 22 labelled before it, 22 after; 26 and 26
   on `l4-pin`), and walking `_inner_runs` backwards moves none (36 and 61 inner ids, none shared across cells). So
   print order and walk order inside one home are not the cause. **The ledger's "the move is in the labels `Canon`
   gives" is a hypothesis, unproven: do not build on it.** The three desk homes, built from three trees, hold equal
   inner campaign ids and equal digests. r30f's brief names an earlier row, "`potter/l4-pin`'s derived digest moves
   with load", closed by r29d and r29e (a cell's seconds are the world's): the leading suspect left is a readout
   line or count that a wall-clock span still decides. The comment at `:2398-2401` CLAIMS a cut of "which calls a
   phase bracket missed" that no code makes (`git grep -n "unbracketed\|outside every" -- scripts/offline_run.py`
   prints nothing; `_prose` only substitutes `_PROSE_CLOCK` and `_RULE` and sorts words), and
   `offline-run.md` § Proving parity repeats the claim. The line is `calls outside every phase: <node> <dur> · …`,
   appended by `promptpotter/application/views/render/phase.py:311-312` only where `clock.unbracketed_call_s` is
   non-empty, which wall spans decide (`promptpotter/domain/cycle_state.py::_unbracketed_call_seconds`, `:1204`,
   `:1326`): its node names and its presence survive the canon.
5. `offline_run.py:2909` runs leg `seed-1` (`capo`, `--run-seed=1`). It HAS a reader: `straight_draws` (`:2586`)
   feeds both draws into CAPO's behaviour key (`behaviour_keys` `:2621`, `draws_material` `:2592`). On the desk's
   store the straight draw's trace holds 0 non-null `locked_at`, `seed-1`'s holds 12: it is the one draw that walks a
   `locked_in` arm. Its comment (`:380-381`) and doc row (`offline-run.md:49`) name the bench, not the key.

## Decisions made once

- **The values live beside the digest, in a file of their own.** `derived.json` keeps its shape and its digests,
  byte for byte: `<BASE>`'s homes hold that shape, so this chain's own `--against <BASE>` still compares digests,
  and no reader reads two shapes. The filed value is the exact object `stable_hash` reads, so `derived.json` is a
  recomputable index of it: one source, and a values file that disagrees with its digest is a state the compare
  reports. The values are read only when a digest moved.
- **The entry rendering lives at the compare** (`gatehouse/offline_legs.py`), never in the leg: a later change to the
  print re-keys no leg. A JSON file's entries are one `path: value` per leaf
  (`rounds[0].candidates[2].reading.spend: 0.001`), keys sorted; the readout's are its `_prose` lines, each the
  line's sorted words, so an entry names no line number of `readout.log`.
- **The file is gzipped** (`derived-values.json.gz`, stdlib `gzip`). Its size is unmeasured: link 1's proof reports
  it. A leaf-per-line rendering of the same values measured 0.8-1.75 MB plain and 90-190 KB gzipped a leg on the
  desk's nested entry; a generation holds about 86 traces and the store keeps three (`leg_store.py::STORE_KEPT`).
- **`no base` stays red.** `equals_main` is red unless each verdict reads `UNMOVED` (`moved != []`, `None` included):
  a leg whose base filed no trace, or no `derived.json`, is named and red, as its first verdict is today.

## Link 1 [store key: every entry rebuilds]. The leg keeps each derived file's canonical value

**The decision.**
1. `scripts/last_green.py:43`: `TRACE, DERIVED, DERIVED_VALUES = "trace.json", "derived.json", "derived-values.json.gz"`;
   the comment above it says what each holds. (Grep the new name for collisions first.)
2. `offline_run.py::derived_files` returns the canonical values, `dict[str, dict[str, Any]]` (label → file →
   value): line `:2546` becomes `out[...] = files`. Its docstring loses "the digest of".
3. `offline_run.py::file_derived` writes both files from the one value: `DERIVED` as today
   (`{label: {name: stable_hash(value)}}`, `indent=1, sort_keys=True`, so its bytes equal `<BASE>`'s), and
   `DERIVED_VALUES` as `{label: {name: value}}`, the exact object `stable_hash` reads, its JSON bytes through
   `gzip.compress(..., mtime=0)` (`gzip.open` stamps a clock into the file: two builds must file equal bytes).
   `BehaviourTrace.derived` (`:1070`) only changes its return type and docstring.
4. No rendering in `offline_run.py`: no `canonical_lines`, no second form of the value. Link 2 renders at the compare.
5. **`seed-1` is named for what reads it** (this commit, which already moves the store key). The comment at
   `:380-381` says: CAPO's behaviour key hashes both straight draws (`straight_draws`, `draws_material`), and
   `seed-1` is the draw whose race settles an arm `locked_in`. The doc row (`offline-run.md:49`) says the same in
   place of "its bench graded as its straight run's is". `SEEDED` keeps its four holders in `offline_run.py`;
   `tests/rules/test_offline_run.py` is untouched. Before either edit, confirm symptom 5 on entries built from
   `<BASE>`'s tree, before your first edit to `offline_run.py` (so the check costs no second key move): count
   non-null `locked_at` in `capo/trace.json` and `capo/seed-1/trace.json` and report both. **STOP-IF** `seed-1`'s
   count is 0 too: then no draw walks a locked arm and the claim is false; report it, change no comment.
**Owns / holders:** `derived_files` is called at `:1081` alone; `BehaviourTrace.derived` at `:3152` alone; `DERIVED` is
imported at `offline_run.py:60` and `gatehouse/offline_legs.py:14`. `git grep -nE "derived_files|\.derived\(|DERIVED" -- scripts tests`.
**Probes:** `git grep -c "DERIVED_VALUES" -- scripts/last_green.py scripts/offline_run.py` 0 → 2 files;
`git grep -c "canonical_lines" -- scripts` 0 → 0; `git grep -c "SEEDED" -- scripts/offline_run.py` 4 → 4.
**Proof:** `python scripts/gate.py --only offline-run`, then: every `derived.json` under `.gate_cache/legs` has a
`derived-values.json.gz` beside it (count both with `find`); and `python scripts/gate.py --only equals-main --against
838b8db73` reads every leg `UNMOVED; derived UNMOVED` (it builds `<BASE>`'s entries, whose digests are the old
writer's: equal digests prove the value hashed did not change). **A derived `MOVED` here is link 3's first
sighting:** keep both homes whole, do not rebuild to green, go on to link 2 and read it there. Report the store's
size before and after (`du -s .gate_cache/legs/full` on one generation) and one leg's `derived-values.json.gz` size.
**Keys:** L none, T none (`--digests` equal), P none, B none (`behaviour_keys.json` reads `unchanged`). **Store:**
`scripts/offline_run.py` and `scripts/last_green.py` are in `last_green.py::OFFLINE_RUN_READS`, so every entry's key
moves and every entry rebuilds, once, cold. No decision, request or derived digest moves.

## Link 2 [check key only]. `equals-main` prints the first moved entry of each moved derived file

**The decision.** In `gatehouse/offline_legs.py`: where a leg's `derived_moved` names a file (both labels present),
`moved_against` (or `equals_main`, your call, one place) opens both sides' `DERIVED_VALUES`, only then. Per moved
file of a label it first checks `stable_hash(value) == digest` on each side that kept values and prints
`values disagree with the digest` red where one does not; then it renders both values as entries (one pure function
here: a list of strings as it is, the readout; anything else its leaves, `path: json.dumps(leaf)`, dict keys sorted,
an empty dict or list one entry) and adds below the leg's verdict line the multiset difference of the two:
```
potter/l4: against 838b8db73: UNMOVED; derived MOVED readout.log
  <cycle> readout.log: 3 entries only in the base, 2 only in this tree (an entry is a line's sorted words):
    - <the first base-only entry, cut at 300 chars>
    + <the first tip-only entry, cut at 300 chars>
```
`-` or `+` reads `(no entry)` where that side holds none; a side whose home filed no `DERIVED_VALUES` (a base before
this chain) reads `(the base kept no values)` once per leg. It says "entry", never "line"; the parenthesis prints
for `readout.log` alone. Where the digests differ and no entry does, it says so, red: the rendering lost the move.
The verdict strings `UNMOVED`, `no base`, `MOVED <names>` do not change.
**Owns / holders:** `derived_moved` is called at `offline_legs.py:152` alone; `moved_against` at `:94` alone
(`git grep -nE "derived_moved|moved_against" -- scripts tests`).
**Probes:** `git grep -c "DERIVED_VALUES" -- scripts/gatehouse/offline_legs.py` 0 → at least 1.
**Proof (a trial, run, never committed):** copy one built leg's directory twice under `/tmp`; in the second, change
one character of one readout entry in `derived-values.json.gz` and set the matching digest in `derived.json` to the
changed value's `stable_hash`; call `moved_against({name: copy2}, {name: copy1's home})` from a scratch script and
paste the printed block: it names the file, both counts and both entries. Then the same with the digest set
to a third value (it moved, and matches neither side's values): `values disagree with the digest`. Then with the second copy's values file deleted: `(… kept no values)`.
**Keys:** none. `offline_legs.py` is no member of `OFFLINE_RUN_READS`: no entry rebuilds.

## Link 3 [store key: its comment correction moves `offline_run.py`]. The move is reproduced, named and fixed where it is decided

This link is the chain's reason. **Its readings are owed**: the report's first line carries its checklist.

**3a. Cold builds of one tree.** A second run on one tree finds its entries standing and runs no engine
(`offline_legs.py::offline_run`, `leg_store.py::stands`), so "twice running" must be two COLD builds. Six times:
`rm -rf .gate_cache/legs` (the wipe `gate-readings.md`'s R30 reading ran three times), `python scripts/offline_run.py`.
Move build 1's whole store aside (`/tmp/legs-1`) and keep it until the six are compared. Compare each later build
against it BEFORE the next wipe: the keys are the tree's, so both hold the same relative paths; pair each
`**/derived.json` and run link 2's comparison over each pair (a scratch script calling `derived_moved` and link 2's
entry reader; never committed). On a moved leg, copy that leg's whole data root out of BOTH builds, keeping paths
(ledgers, round files, readout: 3c's raw diff reads them); of an unmoved build keep nothing. Builds 4-6 run under
load: one busy-loop `python -c "while True: pass"` per core beside the build, killed after. Every default entry,
not only the L4 legs: after link 4 every leg's derived verdict judges a landing.
**Prior art, read it first:** `git show origin/brief/wave-5:briefs/r29d-world-clock-drives-the-beat.md` closed the
row "`potter/l4-pin`'s derived digest moves with load": a progress beat was filed per WALL interval
(`domain/narration.py::_progress`, "says a wait again"), so a loaded build's readout and ledger offsets held more
lines. r29e then made a cell's seconds the world's (`lat=`). The move seen since is what those two left: as r29d did,
also count `grep -c "waiting —"` and `grep -c "calls outside every phase"` per `readout.log` across the six builds
(symptom 4's line), and any other line whose COUNT differs.
**3b. The sightings replayed.** `git log --oneline --grep "r15b" origin/release/next` and `--grep "r30f"` name the two
landings. For each, build `python scripts/offline_run.py --straight --l4` and `--straight --l4=pin` at the landing's
commit and at its first parent, each in a scratch worktree (its own `offline_run.py`; copy each home out before the
next build, the store keeps three), then read each copied leg with THIS tree's `BehaviourTrace.read(ws).derived(ws)`
under `PROMPTPOTTER_HOME=<the copy's data root>` and compare the two sides' values with link 2's entry reader. Build the landing's
commit twice, cold, and compare those two with each other first: one build a commit cannot tell a flake from that
landing's own real move. Where this tree's reader refuses an older home (a landing key, a missing field), write
`NOT TAKEN: <the refusal>` and go on: 3a decides.
**3c. Classify the first moved entry of every file that moved in 3a, by its first moved token, and fix it there.**
**Before any judge fix, diff the two builds' RAW files for the moved leg** (ledgers, round files, readout). A judge
fix is allowed only where the raw sides hold the same records and differ in a random id's value, a clock, or the
arrival order of concurrent arms inside one round (the one order the tree already admits, `offline_run.py:2328`).
Records present on one side, a count, or any other order: class 3, STOP, name `path::symbol`. After a fix both
sides hold equal entry COUNTS per file.
- **Class 1, an id label** (`C1.2`, `parent@R1`, `<hash N>`, a cell's 8 hex, `<id>`) whose raw sides differ only in
  a random id's value: the label followed the id's sort order. Fix the rule in `_inner_ids` or the `:2531` merge so
  the label is a function of the run's content (a position, a cut, a seat). Where the raw sides differ only in the
  arrival order of concurrent arms inside one round, the fix compares the SET per round, as `:2328` does for the
  trace. A label that follows any other
  differing order, or a dict's last writer, is class 3: a label rule that hides it is a patch over its decider.
- **Class 2, a clock rendering `_PROSE_CLOCK` misses** (an exponent duration, a rate over wall seconds, a width): the
  clock is unshared by construction, so the cut is the fix. Extend the one regex or `_UNSHARED_KEYS`, and say in the
  comment at `:2398` which rendering, found how.
- **Class 3, anything else** (a count, an entry present on one side, an order, a word): a wall clock or a race
  decided content. Its decider is the world (`scripts/offline_world.py`) or the engine (`promptpotter/`). The
  `calls outside every phase` line, or a phase absent from the `wall clock:` line, is class 3: decider
  `cycle_state.py::_unbracketed_call_seconds`, a wall span beside the world's cell seconds; never a prefix cut.
  **STOP-IF:** neither is yours. Stop link 3 there and name it: links 1-2 stay the landable prefix, link 4 is NOT
  built (an always-on verdict that flakes blocks every landing). The report names the leg, the file, both entries,
  the builds it moved on (`n of 5`, loaded or not) and the decider you traced it to (`path::symbol`), as a row to
  file under R29 or the engine's root.
**The `:2398-2401` comment is corrected whichever way link 3 ends** (its own commit where no fix moves
`offline_run.py`; that commit moves the store key, so make it before the tip's proof): it names only what the code
cuts, and `offline-run.md` § Proving parity loses "and its line of calls outside every phase (their clock spans
decide it)" with it.
**3d. Nothing moved in six builds.** Then the two sightings were real moves nobody could name (3b says which entries,
if it could be taken), or a rate below one in five. Go on to link 4: see the operator's decision in the stub. Record
the reading either way.
**The reading (edit `docs/operations/gate-readings.md`, § Flakes and unreproduced sightings, one bullet):** the
command, the box (cores, OS), six builds, which pairs moved and their first moved entries, 3b's result, the fix or
the stop. No prose beyond that.
**Owns (only if 3c's first or second class applies):** a judge fix edits `_inner_ids` (`:2526`), `_prose` (`:2545`),
`_PROSE_CLOCK`, `_UNSHARED_KEYS` (`_shared`) or the `:2531` merge only. `extract` (`:2371-2372`) builds the TRACE
through `Canon` and `_id_map`: **a fix that needs `Canon` or `_id_map` to answer differently for derived files than
for the trace is a STOP** (a second labelling beside the first); report both diffs. **STOP-IF** your fix moves any
leg's `trace.json` (`--against <BASE>` reads a decision `MOVED`, or `behaviour_keys.json` reads `wrote`): a label
rule that re-keys an optimizer is the operator's call, named before it lands.
**Proof:** after a fix, 3a again, three cold builds (one loaded): every pair `UNMOVED`.
**Keys:** L, T, P none. B none (stop-if above). Store: every entry rebuilds, once (the comment correction and
any fix are one commit where there is a fix). Derived
digests of the legs you fixed move against `<BASE>`, once: name each leg and file in the report.

## Link 4 [check key only]. `--derived` and `Selection.derived` go; the landing proof always reads derived files

**Built only if link 3 ended in a fix proven by its three builds, or in 3d.**
**The decision.** Delete `gate.py`'s `--derived` argument (`:78-80`), its refusal (`:132-133`) and `derived=args.derived` (`:170`);
`gatehouse/selection.py:18-19`; in `offline_legs.py::equals_main` the `judged` slice (`:98`) so both verdicts of every
leg judge, and "under `--derived`" from its docstring (`:82`). `docs/developer/offline-run.md` § Proving parity: the
second command line (`:84`) goes, "and its second too under `--derived`" becomes the plain rule, the sentence "It is
no fingerprint's input, so a landing that moves a served shape on purpose still proves its decisions and requests
unmoved" gains its consequence (such a landing reads red on its derived verdict, each moved file named by its first
moved entry, which the landing's brief names beforehand), and the paragraph says what link 1 files and link 2 prints.
**Probes:** `git grep -n "\-\-derived" -- scripts docs` lines → nothing (the row's re-test; the ledger's own row is
the lander's to delete, so read the probe over `scripts docs ':!docs/specs/code-debt-cleanup.md'`);
`git grep -c "derived" -- scripts/gatehouse/selection.py` 2 → 0; `python scripts/gate.py --help | grep -c derived` 3 → 0.
**Proof:** the tip's proof below. **Keys:** none; no entry rebuilds (`gate.py`, `gatehouse/` are no leg's source).

## The tip's proof (once, after the last link built)

1. `python scripts/gate.py --py --web --against 838b8db73`: green, or exactly what is red and why. Every leg's first
   verdict `UNMOVED`; every derived verdict `UNMOVED` (link 1 keeps the digests) except the legs link 3 fixed, each
   named and reading `(the base kept no values)`.
2. **The row's re-test, twice running:** remove this tree's four entry kinds from the store (3a's `rm`), then
   `python scripts/gate.py --only offline-run,equals-main --against 838b8db73`: a second cold build of the tip, the
   same verdicts, every derived `UNMOVED`. Paste both runs' `equals-main` blocks.
3. `python scripts/offline_run.py --digests` at base and tip: equal.
   `git diff --stat 838b8db73 HEAD -- promptpotter webapp examples tests scripts/offline_world.py`: empty.
4. `git grep -n "\-\-derived" -- scripts docs ':!docs/specs/code-debt-cleanup.md'`: nothing.

## Lander's checks

1. `git diff --stat 838b8db73 arc/r30g` names only the file set; `-- promptpotter webapp examples tests
   scripts/offline_world.py` is empty but for regenerated files, which you regenerate after the cherry-pick and
   never merge (a `BASELINE` raise is named in the report).
2. `scripts/offline_run.py` is the one file h16b also edits; h16b's table rows for `docs/developer/offline-run.md`
   are filed at its landing.
3. **The desk check.** `python scripts/gate.py --against <the landing's base>` twice, the tip's entries removed
   between (`.gate_cache/legs/{straight,full,nested,controlled}`): every leg's derived files `UNMOVED` both times. A
   `MOVED` now prints its first moved entry: read it against link 3's reading before backing anything out.
4. Every chain landing after this one is judged on its derived files: its brief names the derived files it moves on
   purpose (r24d's served fields, r16's bills), and its red `equals-main` is read against that list.
5. The ledger: R30's row "`equals-main` leaves derived files out unless `--derived`" is deleted (header: 1 row
   standing) only where link 3 ended in a fix proven by its three builds. Under 3d, or a STOP, it stays, reworded
   to what is left (the reading, the decider), until the desk check (3) reads clean: six clean builds on a Linux
   runner do not explain two sightings on the desk. File link 3's row where the report carries one.

## Report (`report.md` on `out/r30g-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `NOT TAKEN: why`: [3a six cold builds, pairs moved]
[3b r15b replay] [3b r30f replay] [first moved entry of each moved file] [fix proven by three builds, or STOP at
`path::symbol`] [`:2398` comment corrected] [link 4 built or held, why] [tip `--against` twice]
[`seed-1` `locked_at` counts]. Then per link: the commit, +added/-deleted in `scripts/`, `docs/`; the store's
size before and after link 1 and one leg's values file; each probe before → after; key and store
moves; decided in-run. Appendices: **CHANGELOG line**, verbatim for the lander (a user's view: "`gate.py --against`
now always checks the files a run derives and names the first entry that moved; `--derived` is gone"); **Rows
closed or reworded** (the ledger's text, verbatim: under 3d or a STOP, the reworded R30 row); **Rows to file** (full
ledger text, each under its root); **Symptoms** (`file:line`, symptom, suspected root), among them anything in
`Canon` or the readout you read as wrong and did not own.

## Owed to r30h (the one place this brief points forward; edit none of it here)

r30h deletes leg `a-a` (`offline_run.py:383-386`, `:681`, `:721`, `:2910-2911`; doc row `offline-run.md:50`; the
backticked leg name at `docs/methods/candidate-elimination.md:33`) with `FakeBackend.even`
(`scripts/offline_world.py:845-847`, `:944`) in one commit, and takes the census of
`tests/journeys/served_leg.py`'s two unfed clauses (`round_bills_as_filed`'s `≥`, `:404`; `FiledSends.unknown`,
`:455-456`, `:524-527`, `:547-550`). Its planner inherits:
1. **A missed holder.** The comment at `served_leg.py:1210` ("No leg feeds its `≥` …") goes or is corrected on every
   outcome, beside the one at `:1213` ("No leg feeds its `sends.unknown` branch").
2. **Count per rule over its registered legs.** `round_bills_as_filed` runs only on `_BILLED` = `(FULL, ARRIVED)`,
   `(FULL, CAPPED)`, `(FULL, UNPRICED)` (`:1200`, `:1211`), `arm_bills_as_filed` on its own row (`:1214-1217`). A leg
   outside both (`capo/interrupted-twice/new`, whose book shows `"read": "unread"` bills) feeds a rule that never
   runs there: report such legs apart.
3. **"Fed nowhere" may not spawn a row.** The engine still serves `RoundRemainder.unknown`
   (`promptpotter/domain/dashboard_rows.py:410`): feed the `sends.unknown` branch with a leg, or keep the clause.
4. **The `a-a` probe names its survivors.** After the deletion `git grep -nwE "EVEN|POBB_RACES|even" -- scripts tests
   docs/developer` prints exactly `scripts/build_ts_types.py:141` and `tests/rules/test_estimator.py:155-163`.
   `--even` stands only at `offline_run.py:2911`; nothing in `tests/journeys`, `.github` or any `CLAUDE.md` names
   the leg.
5. **The overlap.** `origin/scn/r16` inserts `harness.backend.unmeasured_cost` directly after `:721` and a `run_one`
   knob between `:679` and `:680`: the deletion is written on the tip that holds both.
