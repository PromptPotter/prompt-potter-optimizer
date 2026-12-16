# r30h: the canon labels a cycle id, whole or in the one cut the code prints, so an id that moved reads as a label; the A/A leg nothing reads goes; the two spend clauses no leg feeds are counted; the served presses become rules

## House rules
**Model: Opus** (link 1 changes what every landing's `equals-main` reads; links 3 and 4 each turn on a count the
runner takes). **BASE: `<BASE>`** = `origin/release/next` after a fresh fetch, holding r30g (WAITS-ON). Every
`file:line` below was read on `222b9bce7` with r30g's four commits (`838b8db73..643a2293e`) applied: recount each at
your base. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **THE HOLDOUT IS YOURS here, `promptpotter/` is not.** This is a JUDGE chain (`tests/CLAUDE.md` § The holdout).
   It edits `scripts/offline_run.py`, `scripts/offline_world.py`, `tests/journeys/` and two docs, only through the
   hunks the links name, each named in its commit body. No commit touches `promptpotter/`, `webapp/`, `examples/`,
   `scripts/gate.py`, `scripts/gatehouse/` or `scripts/leg_store.py`: `git diff --stat <BASE> HEAD -- promptpotter
   webapp examples scripts/gate.py scripts/gatehouse scripts/leg_store.py` is empty at every commit (a regenerated
   file apart). The three throwaway edits under `promptpotter/` that the proofs name (link 1's control, link 4's
   two falsifiers) are made in a scratch worktree and never committed.
2. **No new test function, no new leg, no new world door.** Link 4 moves two facts; it adds none.
3. **Never a mask** (r30g's rule, kept). The canon labels an id the campaign is known to hold, by lookup. It cuts
   no count, no order, no word, and it never labels by a pattern alone what it can look up. A whole id of another
   campaign, which it cannot look up, gets a label of its own, never the campaign's root's.
4. The co-author line names the model you run as.

**NOT LANDED:** `git log --oneline --grep "r30h" origin/release/next` prints nothing, and `git grep -c "_FORK_ID" --
scripts/offline_run.py` prints 2. Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r30h <BASE>`; if `origin/wip/r30h` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r30h`, `arc/r30h`,
`out/r30h-report` (r30i, building links 2 to 4, pushes `arc/r30h-2` too). Commit as soon as a link's first edit compiles, push `wip/r30h` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes
read, `python scripts/gate.py --changed` green but the one designed red link 1 names, one commit `type(scope): title`
whose body names `r30h link N` and each judge hunk, house rule 1's holdout diff printing nothing, `git push origin
HEAD:refs/heads/wip/r30h`.

**THIS DISPATCH (chain r30h) BUILDS LINK 1 ONLY.** Links 2 to 4 are the successor **r30i**'s: as r30h, do not
fetch for their waits, do not cut `arc/r30h-2`, and mark each `NOT BUILT: r30i's` in the report. Their sections
below are r30i's brief.

**WAITS-ON (content checks on a fresh fetch; a false one stops what it names, never the links before it):**
- **the chain** waits on r30g landed: `git grep -c DERIVED_VALUES origin/release/next -- scripts` prints 2 or more
  files' counts, and `git grep -n "\-\-derived" origin/release/next -- scripts` prints nothing. False: stop.
- **link 1** waits on nothing else.
- **links 2, 3 and 4** wait on h16c landed whole (a landing is one commit, so read content, never the arc's
  log): `git grep -cw "CAPPED_ROOM" origin/release/next -- scripts/offline_run.py`, and the same for
  `DROPPED_REPLAYED` and `ARMS_UNREAD`, each print a count. A name that prints nothing is waived only where
  `git show origin/out/h16c-report:report.md` marks its link stopped; with no such report, the wait is false.
- **links 3 and 4** wait also on h10b landed whole: `git grep -c "renamed_rows" origin/release/next --
  scripts/offline_run.py` prints a count (its link 5's knob; waived as above by `origin/out/h10b-report`).
- **link 4** waits also on r24e's two served presses landed with their frozen judge: `git ls-tree
  origin/release/next tests/journeys/test_served_presses.py` prints a line, `git grep -c "start-preview"
  origin/release/next -- promptpotter` prints a count, and at that tip `python scripts/gate.py --only journeys`
  reads both facts of that module green (they are red by design until both presses are served). Read the content,
  never r24e's link numbers.
- h16c and h10b are frozen for their code chains (r16b, r10b) and land with them, so at this chain's dispatch none
  of the three waits is expected to hold.
- **A link whose wait is false is NOT BUILT.** It is the successor **r30i**'s: this same brief, run again from
  `wip/r30h` once its wait holds, building only the links the report marks `NOT BUILT`. Say so in the report's
  first line, per link. r30i also folds judge chain h24e's two facts (its own module, leg `RESUMED_TAIL`) into
  `INVARIANTS` as link 4 folds these, once r24e has turned them green.

**Where the links land.** Link 1 is one commit on `arc/r30h`, off `<BASE>`. Links 2 to 4 are built on a tip that
holds other chains' landings and link 1 as the lander landed it, so they go on `arc/r30h-2` (r30i): where a wait holds,
`git checkout -B arc/r30h-2 origin/release/next`, cherry-pick link 1's commit if that tip lacks it (`git grep -c
"_FORK_ID" -- scripts/offline_run.py` still prints 2), and build the waiting links there, one commit each, in order.

**RUNS BESIDE, one named file each:** **h16c**, **h10b** and **h24e** (judges) each share `scripts/offline_run.py`
with link 1 and nothing else. Link 1's hunks there are the canon alone: `_CYCLE_ID`, `_FORK_ID` (`:2063-2064`),
`Canon.__init__` and `Canon.s` (`:2072-2097`), `_fork_labels` (`:2152`) with its three callers (`:1163-1168`,
`:2443`, `:2595` with `:2617`), and the `BehaviourTrace` docstring (`:1065-1070`). Theirs are `run_one`'s knobs, `capping`, the
`Leg` rows, `leg_flags()`, `run_child_leg`, `main`'s guard and `unreached`. Touch no other line of it in link 1.
`scripts/offline_world.py` is h16c's and `tests/journeys/served_leg.py` h16c's and h10b's while they run: that is
why links 2 to 4 wait. Code chains r16b, r02b, r10b and r24e edit no judge file.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md`: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and every generated file you may
regenerate on your branch for your gates; the lander regenerates them and merges none of their hunks.

## ROOT IT CLOSES

**R30 · The gate and the suite cost only what they guard** (`docs/specs/code-debt-cleanup.md` § R30): the gate answers
from what changed. With r30g landed a moved derived file names its first moved entry; what is left is that the
judge still reads one thing that did not change as motion, and still carries code that guards nothing.

Rows, each in or staying:
- **"The readout prints a root cycle id that `Canon` leaves unlabelled"** (r30g's row): **IN, closed whole by link 1.**
  Decided by the lead (2026-12-16): the canon labels a whole cycle id, or exactly the 6-hex cut the code prints
  (`ansi.py:68`), by lookup, so `equals-main` reads an id move as a label, never as derived motion; a run of 7 to
  11 hex is not labelled and stays visible; the readout line stays as it prints.
- **"`equals-main`'s derived verdict waits on the desk's clean read"** (r30g's reworded row): **STAYS.** Its re-test
  is the lander's desk check, on the desk. Link 1 changes what that check reads once: § Lander's checks 2.
- **"The judge holds no served cap's unreported or set-aside part"**: **STAYS.** It is a spend rule's (R16's judges,
  h16b and h16c): its edge fact still stands (`tests/edges/test_admission_holds.py:147`) and this chain owns no
  spend rule's leg.
- Beside the rows, three leftovers in judge files, each cost with no guard: leg `a-a` and its world switch (link 2),
  two clauses of the spend rules no leg feeds (link 3), a journeys module standing beside `INVARIANTS` (link 4).

**The file set (every file this chain may edit; any other is a cut):** link 1: `scripts/offline_run.py`,
`docs/developer/offline-run.md` (§ Proving parity), `docs/operations/gate-readings.md` (r30g's reading, its last
sentence). Link 2: `scripts/offline_run.py`, `scripts/offline_world.py`, `docs/developer/offline-run.md` (row `a-a/`),
`docs/methods/candidate-elimination.md` (one backticked name). Link 3: `tests/journeys/served_leg.py`. Link 4:
`tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`, `tests/journeys/test_served_presses.py`
(deleted). Beside them `BASELINE` and regenerated files.

## Symptoms (read on `222b9bce7` + r30g)

1. `promptpotter/application/views/render/ansi.py:68` prints `cycle={v.cycle_id[:12]}`: `cycle_` and 6 hex. No rule
   of `Canon.s` reaches it: `_CYCLE_ID` (`:2063`) asks 8 hex or more, and `_SHORT_HEX` (`:2062`) needs a word
   boundary that `_` does not give. A root cycle's id is content-addressed
   (`initialization/mint.py::root_cycle_id_of`, `:95-97`: its origin and measured knobs), so a landing that moves
   either moves this entry; the id names the directory an identical `new` mints, and no decision reads it.
   The slice cuts a string: a fork's `Initialized` line prints its root's 6 hex, so the readout cannot say which
   cycle initialized (a code chain's, r24e owning `application/views/**`; suspected root: the line prints the
   whole id or a named cut. Had it printed the whole id, today's two patterns would label it with no judge edit;
   the lead's "the readout line stays as it prints" is why this is a judge link). r10's report reads `derived MOVED readout.log` on five potter
   legs (`banked-arms`, `gate-lost`, `l4-authored`, `l4-pin`, `nested/potter/l4`) and r30g's reading names the entry
   on the L4 legs. **This brief does not claim the label explains all five:** `gate-lost` also moved
   `dashboard.json`, `export.json` and its round files (a cell's answer reference), which link 1's control reads.
2. The canon labels a cycle three ways: a fork by lookup (`self.forks[...]`, `:2094`, a `KeyError` for a fork it
   does not know), a whole id by pattern (`:2095`), a cut not at all. `_fork_labels` (`:2152`) already walks every
   cycle of the campaign and returns only its forks.
3. `scripts/offline_run.py:1068` (`BehaviourTrace` docstring) says campaign and cycle ids "are minted at random".
   A root cycle's is content-addressed, and so is an inner campaign's
   (`promptpotter/application/inner/spawn.py::inner_campaign_id`); a fork's hashes a clock
   (`promptpotter/application/bench/fork.py:59`, `_sibling_id`).
4. Leg `a-a` (`offline_run.py:401-404`, `:700`, `:741`, `:2981-2982`; `offline_world.py:851-853`, `:950`) builds
   in every full run and nothing reads it: no journey, no key (`straight_draws`, `:2657`, takes `""` and `SEEDED`),
   no check. Its doc row says so itself (`offline-run.md:50`: "the reading decides nothing").
5. `tests/journeys/served_leg.py:1292` and `:1295` each admit a clause no leg feeds: `round_bills_as_filed`'s `≥`
   (`:383-390`, `:406-407`) and `FiledSends.unknown` (`:447`, `:457-458`, `:526-529`, `:549-552`).
   - Every rule runs on every data root (`journeys/conftest.py:113-114`); an `Invariant`'s legs only name who must
     be in the store (`:115-117`). So "fed" is counted over every root, and the row names the feeder.
   - `≥` is fed by a send that sent tokens and whose bill reads `unread`. h16c's leg `arms-unread` is built to file
     exactly those; no other door does.
   - `unknown` is fed by a send of an arm's pass that names no arm. The engine reads that state
     (`domain/spend_rollup.py:169-170`, `dashboard_rows.py:461`), and its one writer is a landing step:
     `application/maintenance/steps.py::_arm_unknown` (`:1107`), which mends a ledger filed before sends named their
     arm. No run of today's code files one.
6. `tests/journeys/test_served_presses.py` (frozen on `origin/scn/r24d-bdn`, 116 lines, 2 facts) reads leg
   `potter/served-presses` through `offline_run.py::leg_read`, beside `INVARIANTS`: its author's brief says it
   stands apart only because `served_leg.py` was another chain's that wave.
7. `served_leg.py` spells a leg's directory `leg.stores.root.projects_root.parent.parent` at 13 sites (`git grep -c
   "projects_root.parent.parent" -- tests/journeys/served_leg.py`). The fold would add two more.

## What the planner trialled (desk, scratch worktree of `222b9bce7` + r30g, nothing committed)

- **The mechanics.** Seven stored legs of the desk's leg store (`nested/potter/l4`, `potter/l4-pin`, `rebased`,
  `forked-origins`, `gate-lost`, `banked-arms`, `warm`; 11 cycles) re-derived by `BehaviourTrace.derived`: each
  equals its filed `derived.json`. Then with `Canon.s` patched to link 1's one lookup: the only values that move are
  `readout.log`'s `Initialized …` entries, one per time the line printed (1 to 3 a cycle), each `cycle=cycle_<6 hex>`
  → `cycle=<cycle>`, a fork's too. No other file and no other readout entry moved.
- **The census.** Over every home the store holds (all kinds, about 43,000 lines of `index.json`,
  `dashboard.json`, `export.json`, `rounds/*.json` and ledgers holding a cycle id, and 277 `served.json`): every token is
  a known cycle of its own campaign, but 57 whole ids of another campaign's cycle in `origin_bench_paired` ledger
  lines. The only cut anywhere is the readout's `Initialized` line. The one lookup and today's two rules give equal
  text on every one of those lines; they differ on the readout's `Initialized` lines alone.
- **A trap.** `cycle_[0-9a-f]+` matches `cycle_f` in `cycle_final` (and `cycle_e…`, `cycle_d…`, `cycle_a…`): the
  lookup's pattern needs its lower bound of 6 hex and both boundaries.
- **The two clauses.** Counted over every data root of the newest entry of every kind and optimizer (41 roots read;
  the plugin example's straight entry would not open on the desk's long path):
  sends with tokens and an `unread` bill 0, cycles served `≥` 0, rounds with an unnamed arm-pass send 0, rounds
  served `remainder.unknown` 0. (`capo/interrupted-twice/new`, which r30g's brief suspected, reads 0 too.)
- **The trial predates two decisions:** it labelled any 6 to 12 hex prefix and read another campaign's whole id as
  `<cycle>`. The store holds no 7 to 11 hex cut, so the narrowing moves nothing there; the `<other cycle>` label
  moves the 76 `origin_bench_paired` ledger lines (three controlled workspaces and `potter/criteria`), which no
  derived file quotes.
- **Not trialled:** the positive control and its falsifier (link 1's proof 4), links 2 and 4.

## Link 1 [store key: every entry rebuilds]. The canon labels a cycle id by lookup: a whole id, or the one cut the code prints

**The decision.** `Canon` knows every cycle of its campaign by its label, and one pattern finds a cycle id or a cut
of one:
- `_fork_labels` becomes `_cycle_labels`: every cycle of the campaign by its label, the root `<cycle>`, a fork as
  today. Its three callers follow: `extract` (`:2443`), `derived_files` (`:2595`, and `:2617` reads the label off
  it, the `.get(..., "<cycle>")` gone), and the rebase trace (`:1163-1168`), which keeps only the forks.
- `Canon(ids, cycles)`: the field `forks` is renamed for what it holds.
- `_CYCLE_ID` and `_FORK_ID` become one pattern: `cycle_`, 6 to 12 hex, an optional `_fork_` and 8 hex, bounded on
  both sides by a character that is no lower-case letter, digit or `_`. `Canon.s` substitutes it through one def,
  `Canon.cycle(token, line)` (lead, 2026-12-16, narrowing the earlier "every prefix of a known id"):
  1. the token is a whole id the campaign holds: that cycle's label;
  2. the token is exactly `cycle_` and 6 hex, and prefixes a cycle the campaign holds: the label of the shortest
     such id. This is the one cut the code prints (`views/render/ansi.py::_render_init_exit`'s `cycle_id[:12]`; the
     comment names that slice). A root's cut reads `<cycle>`, from a fork's readout too: the cut holds the root's
     part alone;
  3. the token is a whole id (12 hex, with or without a fork's 8) the campaign does not hold: `<other cycle>`,
     another campaign's cycle (a head-to-head's paired origin), a label of its own, never the campaign's root's;
  4. anything else, a run of 7 to 11 hex among them, or a 6-hex cut of a cycle the campaign does not hold:
     `SystemExit("offline run: the canon places no cycle at …")`, as `Canon.minted` refuses a short id no run
     minted. A cut no code prints stays visible; a later render that cuts elsewhere refuses here until its rule
     is named.
- Words: the `BehaviourTrace` docstring (`:1068`) states which ids are content addresses and which are not, each
  read off its mint and cited there: a root cycle's (`initialization/mint.py::root_cycle_id_of`) and an inner
  campaign's (`application/inner/spawn.py::inner_campaign_id`) are content addresses; a fork's hashes a clock
  (`application/bench/fork.py::_sibling_id`); a root campaign's is claimed
  (`infrastructure/store/campaign_store.py::claim_campaign_id`: read how, and say it). The trace names none of
  them. The comment above `_CAMPAIGN_ID`
  (`:2065-2066`) and `_cycle_labels`' docstring name the cut. `docs/developer/offline-run.md` § Proving parity gains
  one clause where it lists what a derived file is read through: a cycle id, whole or in the readout's 6-hex cut,
  reads as its cycle's label, so a landing that moves an origin or a measured knob moves no derived file by its id.
  `docs/operations/gate-readings.md` (r30g's reading): its last sentence ("where `Canon` labels no id … No fix")
  becomes what holds now.

**Owns:** `scripts/offline_run.py::{_CYCLE_ID, _FORK_ID, Canon, _fork_labels}` and their holders: `git grep -n
"_fork_labels\|_CYCLE_ID\|_FORK_ID\|\.forks\b\|Canon(" -- scripts tests` (10 lines, all in `offline_run.py`).
**Probes:** `git grep -c "_FORK_ID\|_CYCLE_ID\|_fork_labels" -- scripts` 1 file, 8 → nothing; `git grep -c "minted at
random" -- scripts` 1 → 0; `git grep -c "def cycle" -- scripts/offline_run.py` 0 → 1; and, in the built tree,
`python -c "import sys; sys.path.insert(0,'scripts'); import offline_run as o; print(o.Canon({}, {'cycle_0123456789ab': '<cycle>'}).s('cycle=cycle_012345 cycle_final cycle_0123456789ab'))"`
prints `cycle=<cycle> cycle_final <cycle>` (at base the constructor's second argument is the forks and the first
token prints unlabelled); the same call on `'cycle_fedcba987654'` (a whole id it does not hold) prints `<other cycle>`; and on `'cycle_abcdef'` and on `'cycle_01234567'` it exits with
`the canon places no cycle at`.
**Proof.**
1. `python scripts/offline_run.py --digests` at base and here: equal. After the full run `git diff <BASE> --
   promptpotter/assets/behaviour_keys.json promptpotter/assets/estimator_corpus.json` is empty: `extract` reads
   through the same canon, and no decision or request may move.
2. `python scripts/gate.py --py --web --against <BASE>`: every check green but `equals-main`, **red by design**:
   every leg reads `UNMOVED; derived MOVED readout.log`, its first moved entry the `Initialized` line, this tree
   `cycle=<cycle>`, the base `cycle=cycle_<6 hex>`. Print how many legs read so, and name each leg whose derived
   verdict reads `UNMOVED`, with why (its readout never printed the line). Any other moved file is a defect of
   the pattern: fix it here. **The first verdict** reads `UNMOVED` on every leg, with one named exception: a leg
   whose ledger holds another campaign's cycle (on the planner's store: the three controlled workspaces and
   `potter/criteria`, 76 lines, all `origin_bench_paired`'s `reading.a.address.path[].cycle_id`) may read `MOVED
   decisions.ledger…` where the trace carries that field, `<cycle>` → `<other cycle>` and nothing else. Print each
   such leg and its moved fields; a first verdict that moved any other way is a defect. **Stop-if:** a leg dies in
   `Canon.cycle` on a cut of a cycle its campaign does not hold (an inner run's line read through the outer's
   canon): report the leg, the file and the line, and never widen rule 3 to label it by pattern.
3. **Nothing hides behind the first entry, to the byte.** For every leg and cycle label, off the two homes'
   `derived-values.json.gz`: the base's `readout.log` entries with `re.sub(r'cycle=cycle_[0-9a-f]{6}(?![0-9a-z_])',
   'cycle=<cycle>', entry)` applied equal this tree's entries as a multiset (`Counter`); print the residual per leg
   (0) and the total of rewritten entries; every other file's value is equal. A residual above 0 is a defect: fix
   it in link 1. The script (stdlib, at most 20 lines, two leg-home paths as arguments) goes verbatim in the
   report's appendix **Proof 3 script**, for the lander to re-run.
4. **The positive control (the row's re-test), and its falsifier.** In a scratch worktree of this commit, with the
   tree left dirty, make `mint.py::root_cycle_id_of` hash one more constant, so every root cycle's id moves and
   nothing else does. There, `python scripts/gate.py --only offline-run,equals-main --against <this commit>`:
   every leg `UNMOVED; derived UNMOVED`. Print the block.
   - **It took:** print one leg's root cycle directory name from each home; they differ. Equal names void the
     control (a cached entry, the wrong tree).
   - **It can fail:** the same edit in a scratch worktree of `<BASE>`, `--against <BASE>`: every leg whose readout
     prints the line reads `derived MOVED readout.log`. Print the count. A control that reads `UNMOVED` there too
     proves nothing: say so and stop the link.
   - Both scratch trees are thrown away; no commit of this chain holds a `promptpotter/` hunk.
   - A leg that reads otherwise under the control names an id's second escape: where its first moved entry is a
     whole cycle id or the 6-hex cut, the lookup is fixed here and the control run again; where it is anything
     else (a request that quotes the id, a cell's answer reference, a campaign id), **stop-if**: report the leg,
     the file and both entries, and leave it. That is the engine's or another label's, and no mask is written.
**Keys:** L none; T none; P none; B none (proof 1). The store key moves (`offline_run.py` is every leg's source):
every entry rebuilds cold, once. **Legs:** no request moves, and no decision but the one label proof 2 names on the
legs that hold another campaign's cycle (none is a straight draw, so no behaviour key reads it); every leg's
`readout.log` digest moves once, as proof 2 names.

## Link 2 [store key: every entry rebuilds]. Leg `a-a` goes with its world switch

**WAITS-ON h16c landed whole** (`scripts/offline_world.py` is its file while it runs). Built on `arc/r30h-2`.
**The decision.** One commit deletes the leg and the switch that exists for it:
- `scripts/offline_run.py`: the comment and `EVEN`, `POBB_RACES` (`:401-404`), `run_one`'s `even` knob (`:700`),
  `harness.backend.even = even` (`:741`), the `Leg` row and its `if` (`:2981-2982`). `RUN_KNOBS` makes the flag
  from the knob, so `--even` goes with it.
- `scripts/offline_world.py`: `self.even` and its comment (`:851-853`), and `:950` reads the skill as every other
  leg already does (`self.SKILL.get(tag, …)`). Never the first without the second: a switch nothing sets is dead.
- `docs/developer/offline-run.md`: the `a-a/` row (`:50`). `docs/methods/candidate-elimination.md:33`: the finding
  stays with its date (5 of 25 arms cut at ε 0.05 in an A/A world, x14-world, 12-02); the backticked leg name
  `capo-pobb/a-a` becomes plain words, since `doc-claims` reads a backticked path.
**Probes:** `git grep -nwE "EVEN|POBB_RACES|even" -- scripts tests docs/developer` prints exactly
`scripts/build_ts_types.py:141` and `tests/rules/test_estimator.py:155-163` (6 lines there); `git grep -c "a-a" --
scripts docs/developer docs/methods` → nothing; `python scripts/offline_run.py --help | grep -c even` → 0.
**Proof:** `python scripts/gate.py --py --web --against <the tip it is built on>`: every leg `UNMOVED; derived
UNMOVED`, and `capo-pobb/a-a` prints no line (`equals_main` walks this tree's legs). `--digests` equal;
`behaviour_keys.json` unchanged (no key hashes the leg). **Stop-if:** any leg's decisions or requests move: the
switch was read by more than its leg; report the leg and stop the link.
**Keys:** none. The store key moves again (`offline_world.py`): every entry rebuilds once.

## Link 3 [check key only]. The two clauses no leg feeds are counted, and each is fed, named or deleted

**WAITS-ON h16c and h10b landed whole** (the census is taken once, on the tree that has every leg, and
`served_leg.py` is theirs while they run). Built on `arc/r30h-2`.
**First step, the census (printed in the report, no commit).** Over every data root the journeys read
(`journeys/conftest.py::Legs.roots`, each read as `otherwise_than_filed` reads it), print per root: sends that sent
tokens and whose bill reads `unread`; cycles whose `spend_metered.bill` starts `≥`; rounds in `FiledSends.unknown`
(closed and at each pause); rounds served a `remainder.unknown`. The planner's count on the tree before h16c: 0 in
every column on every root.
**The decision, per clause:**
- **`≥` (`round_bills_as_filed`).**
  - *Fed on a root* (expected: h16c's `arms-unread`): that leg joins the rule's `Invariant` row (its own row, not
    `_BILLED`, which three other rules share); the rule yields a `held vacuously` line where that leg files no such
    send, as its neighbours guard themselves; the comment at `:1292` goes. Proof: a throwaway that inverts the
    clause's test reads the fact red on that leg, naming it.
  - *Fed nowhere* (h16c's door stopped): the clause stays and its comment names what would feed it (a send no rate
    prices: h16c's stopped link 3, by its report). Nothing is filed; the report says it.
- **`unknown` (`FiledSends.unknown`).** r30g's hand-off said "feed the branch with a leg, or keep the clause".
  This brief's finding is new to it: the state's one known writer is a landing step, so no leg, which is a run of
  today's code, can feed it. **The default is therefore KEEP:** the clause stays and its comment (`:1295`) names
  the writer in place of "none sends one" (only a ledger `steps.py::_arm_unknown` mended holds such a send; a leg
  is a run of today's code). **The deletion is the lead's to say** (the stub carries the answer): where the stub
  says delete, the census reads 0, and you can name, by reading the token row's two writers
  (`infrastructure/llm/telemetry.py` and the root filing), why a run's send of an arm's pass always names its
  arm, then the field, its two lines in `FiledSends.of`, both branches in `arm_bills_as_filed`, the docstring's
  two clauses and the comment go. The engine's branch stays either way, read off mended data. **Stop-if:** the
  census reads a root that feeds it: the clause stays, that leg joins the row, the comment goes, and the report
  names the writer.
**Probes:** `git grep -c "No leg feeds" -- tests/journeys/served_leg.py` 2 → 0 (each comment says what feeds its
clause, or is gone); under the deletion alone, `git grep -c "unknown" -- tests/journeys/served_leg.py` 5 → 1
(`:652`'s prose).
**Proof:** `python scripts/gate.py --only journeys` green; `scripts/complexity_ledger.py` rows `test_lines` falls,
`test_facts` unchanged. **Keys:** none; no entry rebuilds (`tests/journeys/` is no leg's source).

## Link 4 [check key only]. The served presses are two rules of `INVARIANTS`; the module goes

**WAITS-ON h16c, h10b and r24e's two presses landed** (the header's checks). Built last, on `arc/r30h-2`.
**The decision.**
- `ServedLeg` names its leg's directory once (one property, the workspace its data root stands in); the 13 sites
  that spell `leg.stores.root.projects_root.parent.parent` read it, and so do the two new rules.
- The module's two facts become two rules in `served_leg.py`, each `(leg: ServedLeg) -> Iterator[str]`: they read
  `offline_run.py::leg_read` off the leg's directory, yield the module's `wrong` lines unchanged, clause for
  clause, and yield nothing on any other leg. `_pressed` and `_start` move with them. Each gets its `INVARIANTS`
  row, fed by `((FULL, SERVED_PRESSES),)`, and the module's "held vacuously: the leg moved nothing" line stays the
  first rule's guard.
- `tests/journeys/test_served_leg.py` gains the two `_held` facts, named as the module named them;
  `tests/journeys/test_served_presses.py` is deleted. No clause is added, dropped or reworded: h24d wrote this
  judge, and this link only moves it.
**Probes:** `git ls-files tests/journeys/test_served_presses.py` 1 → 0; `git grep -c "projects_root.parent.parent" --
tests/journeys/served_leg.py` 13 (recount) → 1; `git grep -c "SERVED_PRESSES" -- tests/journeys/served_leg.py`
0 → 3 or more; `test_facts` unchanged, `test_files` −1, `test_lines` falls.
**Proof:** `python scripts/gate.py --only journeys` green. Then two throwaways, uncommitted, one per rule: make the
fork press return the ask's `start` uncut, and make the start preview price `plan.heads()` in place of the press's
head (h24d's own falsifiers): each reads its `_held` fact red with the module's line. **Stop-if:**
`Legs.roots()` yields no data root for `potter/served-presses` (the leg ran in no home of its own, so no
`ServedLeg` is read for it): the rules cannot be fed, the module stays, and the report says so.
**Keys:** none; no entry rebuilds.

## The tip's proof (once per arc)

1. `arc/r30h` (link 1): link 1's proofs 1 to 4 are the tip's, and `git diff --stat <BASE> HEAD -- promptpotter
   webapp examples scripts/gate.py scripts/gatehouse scripts/leg_store.py` prints nothing.
2. `arc/r30h-2` (r30i's; links 2 to 4, where built): `python scripts/gate.py --py --web --against <the release/next tip it
   was cut from, with link 1>`: green, every leg `UNMOVED; derived UNMOVED`; `--digests` equal;
   `git diff --stat <that tip> HEAD -- promptpotter webapp examples scripts/gate.py scripts/gatehouse
   scripts/leg_store.py`: empty.

## Lander's checks

1. `git diff --stat <BASE> arc/r30h` names only link 1's three files; `arc/r30h-2`'s diff only the later links'
   files. `scripts/offline_run.py` is the one file h16c, h10b and h24e also edit: link 1's hunks are the canon's
   and one docstring.
2. **Link 1 turns every leg's `readout.log` digest once.** At its own landing `gate.py --against <its base>` reads
   every leg `derived MOVED readout.log`, by design, and the first-moved-entry print then shows only the
   `Initialized` line, so it would hide any other readout move behind it. Therefore: **run r30g's desk check (twice,
   the tip's entries removed between, every leg `derived UNMOVED`) before this landing, or on a pair of trees that
   both hold link 1**; and read this landing by the report's proof 3 (per leg, the base's entries with the cut
   rewritten equal the tip's as a multiset, residual 0), re-run on the desk for the two L4 legs with the script in
   the report's appendix **Proof 3 script**. **Link 1 lands alone in its compared range:** it is cherry-picked and
   read by `--against` as one commit on its own, between two other landings; no other chain's commit sits in the
   same compared range, and the next landing's base is the tip that holds link 1. Every landing after it compares
   two trees that both label the cut.
3. A landing that moves an origin or a measured knob now reads `derived UNMOVED` on the id alone. **No leg reports
   a moved root address after this** (the cut was the one place a leg showed `root_cycle_id_of` moved); whether
   one must is the lead's call, named in the report's Rows to file (root R30) with proof 4's control as its
   re-test. r10's five legs: re-read `gate-lost` after link 1; what still moves there (a cell's answer reference)
   is named by its first moved entry and is not this root's.
4. The ledger (R30): delete the row "The readout prints a root cycle id that `Canon` leaves unlabelled" with link 1,
   or never file it if r30g's ledger lines are still unfiled (it stands in `origin/out/r30g-report:report.md`, not
   yet on the ledger). The row "`equals-main`'s derived verdict waits on the desk's clean read" and the served
   cap's row stay.
5. `offline-run.md`'s table rows from h16c, h10b and h24e are filed at their landings; link 2 removes one row
   (`a-a/`), link 1 edits § Proving parity alone.
6. Links marked `NOT BUILT` go to **r30i**: dispatch it with this brief once the named waits hold.

## Report (`report.md` on `out/r30h-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `NOT BUILT: <the wait that was false>`: [link 1 probes]
[`--digests` and key files equal] [`--against <BASE>`: legs `derived MOVED readout.log`, count; legs whose first
verdict moved by `<other cycle>` alone] [proof 3: residual per leg 0, entries rewritten in all] [positive control:
legs `derived UNMOVED`, count, the two directory names, or the leg and entry it stopped on] [its falsifier at
`<BASE>`: legs `derived MOVED`, count] [holdout diff empty] [link 2] [link 3 census, per column] [`≥`: fed by / fed nowhere] [`unknown`: deleted / kept, why]
[link 4] [falsifiers red]. Then per link: the commit, +added/−deleted in `scripts/`, `tests/`, `docs/`; `test_lines`,
`test_facts`, `test_files` before → after; each probe before → after; store and key moves; decided in-run.
Appendices: **CHANGELOG line** (a user's view: "`gate.py --against` no longer reads a cycle id that moved as a
moved derived file"); **Proof 3 script** (verbatim); **Rows closed** (bold titles); **Rows to file** (full ledger
text, each under its root; one is expected unless the lead waives it: "No leg reports a moved root address", root
R30, its re-test proof 4's control); **Symptoms** (`file:line`, symptom, suspected root), among them `ansi.py:68`'s
string cut (§ Symptoms 1) and whatever the positive control named.
