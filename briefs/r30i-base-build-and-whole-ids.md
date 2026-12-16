# r30i: the builder names its own tree to every process it starts, so a base builds under its own engine; the readout prints a whole cycle id and the canon's cut goes; `equals-main` compares every trace a leg filed and names a leg one side lacks; a change to the plugin example selects the plugin check

## House rules
**Model: Opus** (link A changes what every `--against` reads). **BASE: `<BASE>`** = `origin/release/next` after a
fresh fetch, holding r30h link 1 (WAITS-ON). Every `file:line` below was read on `origin/arc/r30h` (`f4cf286b0`):
recount each at your base. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **THE HOLDOUT IS YOURS here; `promptpotter/` is not, but for ONE line.** This is a JUDGE chain (`tests/CLAUDE.md`
   § The holdout). It edits `scripts/offline_run.py`, `scripts/gatehouse/offline_legs.py`,
   `scripts/gatehouse/graph.py` and two docs, only through the hunks the links name, each named in its commit
   body. The one line of `promptpotter/` it edits is `application/views/render/ansi.py:68` (link B1, its own
   commit, the lead's decision 2026-12-16). `git diff --stat <BASE> HEAD -- promptpotter webapp examples tests
   scripts/gate.py scripts/leg_store.py scripts/offline_world.py` names
   `promptpotter/application/views/render/ansi.py` alone, 1 line each way, at every commit from link B1 on, and
   nothing before it (a regenerated file apart). The throwaway edits the proofs name are made in scratch
   worktrees and never committed.
2. **No new test, no new leg, no new world door.**
3. **Never a mask.** The canon labels by lookup; a comparison names what it did not compare.
4. The co-author line names the model you run as.

**NOT LANDED:** `git log --oneline --grep "r30i" origin/release/next` prints nothing, `git grep -c
'environ\["PYTHONPATH"\]' origin/release/next -- scripts/offline_run.py` prints nothing and `git grep -c
"cycle_id\[:12\]" origin/release/next -- promptpotter` prints 1. Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r30i <BASE>`; if `origin/wip/r30i` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r30i`, `arc/r30i`,
`out/r30i-report`. Commit as soon as a link's first edit compiles, push `wip/r30i` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes
read, `python scripts/gate.py --changed` green but the designed red its section names, one commit `type(scope):
title` whose body names `r30i link X` and each judge hunk, house rule 1's diff as stated, `git push origin
HEAD:refs/heads/wip/r30i`.

**WAITS-ON (a content check on a fresh fetch):** r30h link 1 landed: `git grep -cw "_CUT" origin/release/next --
scripts/offline_run.py` prints a count and `git grep -c "_FORK_ID" origin/release/next -- scripts/offline_run.py`
prints nothing. False: stop. The four links wait on nothing else and never stop on another chain.
**Landing order (the lead's):** r30h → r30i → r02b → r16b → h16c/h16d → h02b → r30j.

**RUNS BESIDE (judges h16d, h10b; soon r24e and h24e). ONE named shared file: `scripts/offline_run.py`**, with
h16d, h10b and h24e each. Your hunks there, and no other existing line:
- link A: the own-tree comment and insert (`:52-56`);
- link B2: the cycle patterns' comment, `_CYCLE`, `_CUT` (`:2066-2071`), `Canon.cycle` (`:2114-2125`) and
  `_cycle_labels`' docstring (`:2171-2175`).
Theirs: h16d `run_one`'s knobs, `run_arms`, its two builders and its appended rows; h10b `main`'s guard and
`unreached`; h24e its leg's builder and rows. `scripts/gatehouse/offline_legs.py` and `scripts/gatehouse/graph.py`
are no running chain's. r24e (`webapp/**`, `application/views/**`) opens `views/render/ansi.py` in no link; it is
yours for one line. You edit nothing under `tests/` and not `scripts/offline_world.py`.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and every generated file you may
regenerate on your branch for your gates; the lander regenerates them and merges none of their hunks; a raise
names its reason in the report.

## ROOT IT CLOSES

**R30 · The gate and the suite cost only what they guard; a gate reads only what is true**
(`docs/specs/code-debt-cleanup.md` § R30). This chain's part of it: **a leg's key and its comparison name the tree
and the legs that produced them.** Today an entry is built partly by another tree's engine, the readout names a
fork by its root's cut, `equals-main` skips traces a leg filed and cannot tell a new leg from a missing one, and
`--changed` runs no plugin check for an edit to the one scenario only that check runs.

Rows, each in or out:
- **"A base build's lost child runs the gate tree's engine"** (r30h's report), **"A world's child process imports
  the venv's tree"** (r02b's report), r16b's report item 9 (its `--against` red) and **h10b's Symptom E** (a
  scratch worktree's run files an entry another tree's edit produced): one defect, measured four times, none
  filed. **IN, closed whole by link A; never file them.** h10b's suspected root is not it: the key hashes the
  working files (`last_green.py::LastGreen.key`, `file_digest` over `ls-files -co`), dirty ones included; what
  stood under the key was the engine of the tree the venv names.
- **`ansi.py:68`'s string cut** (r30h's report, Symptoms 1; never filed): **IN, closed by link B**, and with it the
  canon's cut path r30h link 1 added.
- **h16d's two symptoms in `offline_legs.py`** (`_traces` one level deep; any `no base` red): **IN, link C.**
- **h10b's Symptom D** (`gate.py --changed` on staged `examples/optimizer-plugin/**` did not select the
  `optimizer-plugin` check): **IN, link C2**, by its corrected root: `--changed` selects a landing-tier check only
  by its `changed_paths` (`graph.py:837`), and `optimizer-plugin`'s do not name `examples/optimizer-plugin/`,
  though its reads do. Never file it.
- **"No leg reports a moved root address"** (r30h's first row to file): **NOT FILED, the lead's decision
  (2026-12-16).** A root cycle id is a history-slot label: replay is by content, and no decision reads the id. A
  landing that moves `mint.py::root_cycle_id_of` moves nothing a leg decides, so no leg owes a report of it.
  r30h's brief (§ Lander's checks 3) and report expect a row here: there is none.
- **"The readout prints a root cycle id that `Canon` leaves unlabelled"** (r30g's): closed by r30h link 1; the
  lander strikes it at that landing, not here.
- **The desk's clean read of `equals-main`'s derived verdict** is the lander's desk check (R30's heading), no
  ledger row; link B changes what it reads once (§ Lander's checks 3).
- **r02b's holdouts (a), (d), (e)** (its brief, § Lander's checks 6): **OUT, to judge chain h02b** (root R02;
  WAITS-ON r02b landed; files `scripts/offline_run.py`, `tests/journeys/served_leg.py`,
  `tests/journeys/test_served_leg.py`; brief `briefs/h02b-fork-bill-and-mid-round-fork-judged.md`). (b) and (c)
  are out and not filed (the lead: nothing in them is a silent loss h02b's fork rule misses).
- **r30h's links 2, 3 and 4** (leg `a-a` and its world switch; the two spend clauses no leg feeds; the served
  presses as rules of `INVARIANTS`): **OUT, to judge chain r30j** (WAITS-ON h16d and h10b landed whole, h02b
  landed, and for link 4 r24e's presses and h24e's facts; files `scripts/offline_run.py`,
  `scripts/offline_world.py`, `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`,
  `tests/journeys/test_served_presses.py`; brief `briefs/r30j-served-leg-folds.md`).

**The file set (every file this chain may edit; any other is a cut):**
- link A: `scripts/offline_run.py` (`:52-56`), `docs/developer/offline-run.md` (the own-tree sentence, `:12`, and
  one clause of § Proving parity);
- link B: `promptpotter/application/views/render/ansi.py` (`:68`), `scripts/offline_run.py` (the hunks above),
  `docs/developer/offline-run.md` (§ Proving parity, r30h's clause on the cut), `docs/operations/gate-readings.md`
  (r30g's reading: r30h's last sentence on the cut);
- link C: `scripts/gatehouse/offline_legs.py`, `docs/developer/offline-run.md` (§ Proving parity, `no base`);
- link C2: `scripts/gatehouse/graph.py`.
Beside them `BASELINE` and regenerated files.

## Symptoms (read on `f4cf286b0`)

1. `scripts/gatehouse/offline_legs.py:32-33`: `_door(*flags, tree=REPO)` runs `offline_run.py` with the tree as its
   cwd and the gate's environment as it stands. `gatehouse/environment.py:123` re-execs the gate with
   `PYTHONPATH=<invoking tree>`, and the venv's editable install names the main clone. `base_entries` (`:124`)
   calls `_door(tree=<scratch worktree of the base>)`, so every process of the base build starts with the
   invoking tree first on its path. A run by hand in a side worktree starts with no path at all, and the venv's
   tree answers.
2. `scripts/offline_run.py:52-54` inserts its own tree at `sys.path[0]`, which mends the top process and every
   child that runs `offline_run.py` itself (`--worker`, `--child`). `offline_run.py::child_env` (`:2945`) copies
   `os.environ`, and `offline_world.py::child` (`:1350`) runs `offline_world.py` as the script, which imports
   `promptpotter` at `:33`: the lost-launch children (`lost_child`: legs `gate-lost` and `banked-arms`) import
   whichever tree `PYTHONPATH` or the venv names. So one entry is built by two engines.
3. What it costs, measured: a key-moving landing reads `equals-main` red at the base ("landing key …, which no
   step leaves": the tip's child stamped its key into the base's root; r02b, r16b), and an engine-moving landing
   reads `potter/gate-lost` falsely unmoved (r30h: the base entry's `gate-lost` cycle directory is the invoking
   tree's id, `cycle_f9d3f915521b`, while its parent-minted legs hold the base's, `cycle_a889dd04cd17`).
4. `docs/developer/offline-run.md:12` says the run "imports its own tree's `promptpotter`, whichever venv runs it":
   true of the top process alone.
5. `promptpotter/application/views/render/ansi.py:68` prints `cycle={v.cycle_id[:12]}`: `cycle_` and 6 hex, a
   string cut. A fork's `Initialized` line prints its root's 6 hex, so the readout cannot say which cycle
   initialized. No other render cuts a cycle id (`git grep -n "cycle_id\[:" -- promptpotter` prints this line
   alone), no test reads the line, the webapp does not render it.
6. `scripts/offline_run.py:2070-2071` and `:2121-2122`: `_CUT` and the branch of `Canon.cycle` that labels a 6-hex
   cut "as the shortest id it prefixes" exist for that one line, and label a fork's line as its root.
7. `scripts/gatehouse/offline_legs.py::_traces` (`:133-135`) globs `trace.json` at two depths, so a trace a leg
   filed deeper (`potter/criteria/halved`, a head-to-head leg's `arm-*`) never meets `equals-main`.
8. `moved_against` appends `None` (`:151-152`) both where the base has no such leg and where it holds the leg and
   no trace, and `equals_main`'s return (`:103`) reads every `None` red: a chain that adds a leg reads red at its
   own tip (h16d's `capo/dropped-replayed: no base`). A leg only the base holds prints no line: `moved_against`
   walks this tree's traces alone.
9. `scripts/gatehouse/graph.py:837`: under `--changed` a landing-tier check is kept only by a path under its
   `changed_paths`, default `("scripts/",)` (`:112-115`: "a script it reads … so a break there shows nowhere
   else"). `optimizer-plugin` (`:441-455`) reads `examples/optimizer-plugin/` and is the one check that installs
   and runs it, yet its `changed_paths` are the default: h10b staged edits there, 19 checks ran green, and
   `--only optimizer-plugin` was red.

## What the planner trialled (desk, scratch worktree of `f4cf286b0`, nothing committed)

- **The path, per door.** `offline_world.py` run as a child runs it, from a workspace cwd, printing
  `promptpotter.__file__`: with no `PYTHONPATH`, with the main clone's, and with a relative `.`, it imports the main
  clone's engine; with the worktree's absolute path, the worktree's.
- **The leg.** The worktree with one more constant hashed in `mint.py::root_cycle_id_of`, its `gate-lost` leg run as
  `offline_run.py --child potter --gate-lost` under `child_env() | leg_env(...)`: with `PYTHONPATH=<main clone>` its
  cycle directory is `cycle_a889dd04cd17` (the unedited tree's id, the one r30h's report names); with
  `PYTHONPATH=<the worktree>` it is `cycle_3f9d2c13ad96`. The leg exits 0 both times: nothing reports which
  engine minted it.
- **Link A's line.** The same worktree with its own tree put first in `os.environ["PYTHONPATH"]` beside the
  insert: the `gate-lost` leg mints `cycle_3f9d2c13ad96` under `PYTHONPATH=<main clone>` and under none.
- **Forks that print the line.** Over the desk's leg store (93 legs read), 4 legs hold a fork whose readout has an
  `Initialized` line: `capo/diverged` (3 forks), `potter/forked-drifted`, `potter/forked-origins` (2),
  `potter/rebased`. After link B each of those lines reads its fork's label, not `<cycle>`.
- **Not trialled:** a full `--against` pair for link A; links C and C2.

## Link A [store key: every entry rebuilds]. The builder names its own tree to every process it starts

**The decision.** The one place a build's processes get their path is the top of `offline_run.py`, which computes
the entry's key from its own tree's files: it owns which engine runs. Where it inserts its tree for itself
(`:54`) it also puts that tree first in `os.environ["PYTHONPATH"]`, absolute, beside the `RELEASE_CHECK` line that
"every leg's process inherits" (`:55-56`). `child_env` copies the environment, so every child of every door
imports that tree, a workspace-cwd child of `offline_world.py` among them. The comment says so in place of "a
relative PYTHONPATH falls through". **The insert does not go:** it is not only a patch of the gate's door, since a
run by hand in a side worktree (a runner's base build as `common.md` asks it, h10b's Symptom E) has no caller to
name its tree. No caller is edited: `offline_legs.py::_door` stays as it is, and the builder is no longer steered
by what its caller's environment held.
`offline-run.md:12` then reads true of every process (say "its every process"); § Proving parity gains one clause
(the base's every process imports the base's tree, since the base's own builder names it).
**Owns:** the module-top lines `:52-56` (no holder). Every starter and importer of `offline_run.py` is read, none
edited: `gatehouse/offline_legs.py::_door` (tip and base), `gatehouse/optimizer_plugin.py:46`, a run by hand, and
the 13 test modules that import it (`git grep -lE "(from|import) offline_run" -- tests`: `tests/world.py`,
`tests/edges/factories.py` and four `tests/edges/test_*.py`, `tests/journeys/leg_reads.py`, `served_leg.py` and
four `test_*.py`, `tests/rules/test_offline_run.py`), whose process the import now also names its tree to.
**Probes:** `git grep -c 'environ\["PYTHONPATH"\]' -- scripts/offline_run.py` nothing → 1; `git grep -c "whichever
venv" -- docs/developer/offline-run.md` 1 (the sentence, now of every process).
**Proof:**
1. Per door, the tree `promptpotter` was imported from, printed by a throwaway line in a scratch tree's
   `offline_world.py` (never committed), run in a scratch worktree of link A's commit beside a clone whose venv
   names another tree: the gate's own door; the base's door (`--against <link A's commit>`); the plugin check's;
   a journey's world child; a pytest process that imports `offline_run`, and a subprocess it spawns; and a run by
   hand with no `PYTHONPATH` and with `PYTHONPATH=<the other tree>`. Each prints the scratch tree.
2. `python scripts/gate.py --py --web --against <BASE>`: every leg `UNMOVED; derived UNMOVED` (the store key
   moved, so every entry rebuilt once). `--digests` equal both sides; `behaviour_keys.json`,
   `estimator_corpus.json` unchanged.
3. **The falsifier: two runs, each with a control and a treatment.** The control is a scratch worktree of `<BASE>`
   compared `--against <BASE>`; the treatment a scratch worktree of link A's commit compared `--against <link A's
   commit>`; the same uncommitted edit in both; the base's `full/potter` entry evicted from the leg store first;
   then `python scripts/gate.py --only offline-run,equals-main --against <that base>`.
   - **(i) The mint edit alone** (hash one more constant in `initialization/mint.py::root_cycle_id_of`). In the
     base's rebuilt entry, print the root cycle directory of `gate-lost`, which its lost child mints, and of
     `authored-arm`, which its parent mints. Control: they differ (`gate-lost` holds the scratch tree's id).
     Treatment: they are equal (the base's id). **Read the directory names, not the verdict:** since r30h link 1
     a moved root id reads as its label, so `derived` no longer shows it (r30h's proof-4 falsifier predates that).
   - **(ii) The stepless key move alone** (add one field to a keyed row shape and regenerate `landing_key.json`
     there, no step). Control: the base refuses ("landing key …, which no step leaves"), `equals-main` reads
     "filed no base". Treatment: the base builds with no refusal.
**Stop-if:** a door of proof 1 prints another tree (a starter that builds its children's environment from
nothing): name the starter in the report and stop the link; the root rule does not pick a second site.
**Keys:** L, T, P, B unmoved. The store key moves (`offline_run.py`): every entry rebuilds cold once. No leg's
decisions, requests or derived files move.
**What it does not mend, said in the report:** a base that predates this link is still built by its own, older
builder, so its lost children still import the invoking tree. Every landing after this one compares against a
base that holds it (§ Lander's checks 2).

## Link B [store key: every entry rebuilds]. The readout prints a whole cycle id; the canon's cut goes

**The decision (the lead, 2026-12-16).** Two commits, in this order.
- **B1, the one `promptpotter/` line:** `ansi.py:68` prints `cycle={v.cycle_id}`. Nothing else in that file.
- **B2, judge only:** `_CUT` and the 6-hex branch of `Canon.cycle` go; the docstrings of `Canon.cycle` and
  `_cycle_labels` and the patterns' comment lose the cut. A whole id the campaign holds reads its label, a whole
  id it does not hold `<other cycle>`, and **any cut is refused** ("the canon places no cycle at"), since no code
  prints one: `_CYCLE` keeps matching 6 to 12 hex so a cut is seen and refused, never passed unlabelled. The two
  docs say the readout prints the whole id.
**Owns:** `_render_init_exit` (one renderer of `InitClosed`); `_CUT` (holders `:2121`, `:2123`); `Canon.cycle`
(holder `Canon.s`).
**Probes:** `git grep -c "cycle_id\[:" -- promptpotter` 1 → nothing; `git grep -cw "_CUT" -- scripts/offline_run.py`
3 → nothing; `git grep -c "6-hex" -- scripts/offline_run.py` 2 → nothing. Canon calls, printed before B2 and
after: a held root id → `<cycle>` both; a held fork id → its fork label both; a held root id's `[:12]` →
`<cycle>` before, refused after; `cycle_fedcba987654` → `<other cycle>` both; `cycle_abcdef` and
`cycle_01234567` → refused both.
**Proof:**
1. **The fork-holding legs, listed before the gate runs** (the command and its output in the report): over each
   leg's filed `derived-values.json.gz` at link A's commit, the legs with a label key holding `/R` whose
   `readout.log` entries hold an `Initialized` line, each with those keys. On the planner's store: 4 legs
   (`capo/diverged`, `potter/forked-drifted`, `potter/forked-origins`, `potter/rebased`); recount.
2. B1, `python scripts/gate.py --py --web --against <link A's commit>`: every leg not on that list reads
   `UNMOVED; derived UNMOVED` (a root's whole id reads `<cycle>`, as its cut did). **One red is by design:** each
   listed leg reads `derived MOVED readout.log`, first moved entry that fork's `Initialized` line, `cycle=<cycle>`
   → `cycle=<its fork label>`. Its proof is byte-level, r30h's proof 3 turned round: per listed leg and fork, the
   label is the derived-values KEY the entries are filed under (never read off the tip's line); the base's
   `readout.log` entries under that key, with the `Initialized` entry's `cycle=<cycle>` rewritten to `cycle=<that
   key>` and the entry's words re-sorted as `_prose` files them (`:2519-2522`), equal this tree's as a multiset,
   residual 0; every other file equal. The script goes verbatim in the report. A residual above 0, or a moved leg
   not on the list, is a defect: stop.
3. B2, `--against <B1's commit>`: every leg `UNMOVED; derived UNMOVED`. `--digests` equal at both commits.
4. `python scripts/build_specs.py` prints the landing key unchanged; `gate.py --only served-values` green
   (regenerate if a served readout line moved; say so).
**Stop-if:** `git grep -n 'readout.log' -- promptpotter webapp/app webapp/lib` shows a reader that parses a line
(takes a field out of it, not shows or tails it): stop B, name it; a stored line's shape is then data and the root
rule does not decide it.
**Keys:** L, T, P, B unmoved. Store key moves at each commit. Legs: as proof 2 names, and no other.

## Link C [check key only]. `equals-main` compares every trace a leg filed, and names a leg one side lacks

**The file is `scripts/gatehouse/offline_legs.py`** and one sentence of `offline-run.md`.
**Wrong:** Symptoms 7 and 8.
**The decision.** A comparison names the legs both sides produced.
- `_traces` lists every `trace.json` under the workspace outside a data root (`offline_run.py::data_root`'s
  directory), at any depth.
- `moved_against` walks the union of both sides' traces. A trace only this tree holds reads `new leg`, and an
  entry the base lacks whole reads `new leg` per trace of it; a trace only the base holds reads `gone`; each is a
  printed line and neither is red, since a landing's brief names the legs it adds and removes and the line shows
  them. `no base` stays red and means only what it says: the base's entry holds that leg's directory and no
  trace, or no filed values.
- `_verdict`, the `equals_main` docstring and `offline-run.md` § Proving parity's sentence on `no base` say so.
**Owns:** `_traces` (holders: `equals_main`'s `untraced`, `moved_against`); `moved_against` (holder
`equals_main`); `_verdict`; `equals_main`'s return (`:103`).
**Probes:** `--against <link B2's commit>`: `potter/criteria/halved` prints no line before → `UNMOVED; derived
UNMOVED` after; lines printed before → after, counted, every earlier line unchanged.
**Proof:** `python scripts/gate.py --only offline-run,equals-main --against <link B2's commit>` green. Three
throwaways, uncommitted: delete one leg's row in a scratch tree (the base's leg reads `gone`, green); compare
against a base that lacks a leg this tree builds (`new leg`, green); remove one base leg's `trace.json` from the
store by hand (`no base`, red).
**Stop-if:** (1) at this chain's tip `--against <BASE>` prints a `gone` or a `new leg` line: this chain adds and
removes no leg, so it is a defect; stop. (2) The deeper walk lists a trace that is a copy inside another leg's
home: list traces by the directories the builder's `leg <name> <home>` lines and its leg rows name instead, and
say so.
**Keys:** none; no entry rebuilds (`gatehouse/` is no leg's source).

## Link C2 [check key only]. A change to the plugin example selects the plugin check

**The file is `scripts/gatehouse/graph.py`**, no running chain's.
**Wrong:** Symptoms 9.
**Read first, and say in the report:** the landing tier's exclusion is deliberate. `Check.tier`'s comment
(`:108-111`: "`landing` proves a landing: `--changed` leaves the product it reads to the landing, but for an edit
under `changed_paths`") and `query`'s (`:829-831`) state it, from the commit that made the gate answer from what
changed: a landing check reads the whole engine, and an engine edit under `--changed` must not rebuild every leg.
So the decision is NOT "a check's reads are its changed paths".
**The decision.** `changed_paths` names what only that check can break-test: its scripts, and for
`optimizer-plugin` the scenario it alone installs and runs. That check's row gains `changed_paths=("scripts/",
f"{EXAMPLE_PLUGIN_DIR}/")`; `Check.changed_paths`' comment says a script or scenario "it alone runs". Nothing else
in `query` moves. **The rule is general, so the census is too:** list every `tier="landing"` row and, for each,
any script or scenario directory it alone runs (in its reads) that its `changed_paths` does not name. Each one
found gets the same edit in this link; print the list (expected: `optimizer-plugin` alone).
**Owns:** the `optimizer-plugin` row (`:440-455`) and any landing row the census names; `Check.changed_paths` (holder `query`, `:837`).
**Probes:** with one file under `examples/optimizer-plugin/` staged in a scratch tree, the checks `gate.py
--changed` selects: `optimizer-plugin` absent → present, and `offline-run`, `journeys` absent → absent (h10b's
case). With one file under `promptpotter/` edited: `optimizer-plugin` absent → absent.
**Proof:** `python scripts/gate.py --changed` green on the link's own diff; the probes' selections printed.
**Stop-if:** selecting `optimizer-plugin` under `--changed` pulls `offline-run`'s default build through
`_with_builders` (the check reads the example's straight leg out of the store): print what it built and its wall.
If that is every default entry, stop: the root rule does not decide what `--changed` may cost, and the row goes
to r30j with this root and that figure.
**Keys:** none; no entry rebuilds.

## The tip's proof (once)

`python scripts/gate.py --py --web --against <BASE>` at the tip: green but link B1's designed red, read by its
proof 2; no `gone`, no `new leg`. `--digests` equal both sides. House rule 1's diff as stated.

## Lander's checks

1. `git diff --stat <BASE> arc/r30i` names only the file set. `scripts/offline_run.py` is the one file h16d, h10b
   and h24e also edit: this chain's hunks there are the five module-top lines and the cycle patterns with
   `Canon.cycle`.
2. **Entries built before link A, as a base or by hand in a side worktree, are suspect** in `gate-lost` and
   `banked-arms`: an entry's key is its own tree's, whoever's engine built it. At this landing remove every
   `full/potter` entry of the desk's leg store but the tip's (keep `walls.json`). Link A's own landing compares
   against a base without it: read that base's `gate-lost` by its cycle directory, as link A's proof 3 (i) does.
   Every later landing's base holds the link, so r02b's and r16b's key moves build their bases with no refusal.
   `common.md`'s by-hand base build is then sound as written.
3. Link B1 turns each fork-holding leg's `readout.log` once, by design: the landing's `--against <its base>` reads
   those legs `derived MOVED readout.log` and is read by proof 2's script (residual 0 per leg), re-run on the
   desk for one of them. The desk's clean read (twice, `derived UNMOVED`) runs on trees that both hold B. The next
   landing's base is the tip that holds B.
4. The ledger (R30): no row is filed for the base build, the cut, h10b's Symptoms D and E, h16d's two
   `offline_legs.py` symptoms, or "no leg reports a moved root address" (the lead's decision, § ROOT).
5. After link C a landing that adds a leg reads `new leg`, green: h16d's `capo/dropped-replayed` and its
   `arms-unread` arms read so at their landing, and h02b's new leg at its own.
6. r02b's holdouts go to **h02b**, r30h's links 2 to 4 to **r30j**; neither is this chain's `NOT BUILT`.

## Report (`report.md` on `out/r30i-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [A probes] [A proof 1: the
tree per door, seven doors] [A `--against <BASE>`: legs UNMOVED, count] [A falsifier (i): control's two directory
names, treatment's two] [A falsifier (ii): control's refusal line; treatment builds] [B probes and Canon calls,
before and after] [B fork-holding legs, the command's output] [B1: legs `derived MOVED readout.log`, each named;
residual per leg; legs moved off the list] [B2: legs UNMOVED] [landing key unchanged] [C: `potter/criteria/halved`
before → after; lines before → after; the `gone`, `new leg`, `no base` throwaways] [C2: the exclusion read as
deliberate; selections before → after; what `--changed` built] [house rule 1's diff]. Then per link: the commit,
+added/−deleted in `scripts/`, `docs/`, `promptpotter/`; `test_lines`, `test_facts`, `test_files` before → after
(each unchanged); each probe before → after; store and key moves; decided in-run.
Appendices: **CHANGELOG line** (a user's view: "`gate.py --against` builds the base revision with the base's own
code in every process", "the readout's `Initialized` line names its cycle by its whole id", "`equals-main` names a
leg only one side holds, and no longer fails on a new one"); **Proof scripts** (verbatim); **Rows closed** (bold
titles); **Rows to file** (full ledger text, each under its root; none is expected); **Symptoms** (`file:line`,
symptom, suspected root).
