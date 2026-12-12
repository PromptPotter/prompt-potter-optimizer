# r30d-slow-facts: the suite's wall is work. A leg keys on what it reads, a build runs in the builder's slot, the store keeps what it names, the judge reads each moment once, and a fact over its budget shares its run or states its cost

## House rules
**Model: Sonnet. BASE: `<BASE>` is the revision your chain's own brief (`briefs/r30d-<n>.md`) names**: `2a27988db`
(release/next after r30e) for chains 1 and 3, and the tip after the chain before yours landed for chains 2 and 4. The S2
scenario (`scn/r01f` @ `93168073f`: the leg `potter/banked-arms`, the invariant `served_leg.py::banked_answer_applied`)
lands with r01f, before or after this chain: § Owns counts it in either way.
- Every `file:line` below is at `2a27988db` (r30e landed); find each by name. Counts and readings were measured on the
  desk at `6e2eb83bb` (the suite cut) and, for the journeys, `55503e4ba` (r01c landed). Symbols are spelled in post-r30e names (`last_green.py::NESTED`, `leg_store.py::NESTED_ASKED`, `L4_SMOKE`,
  `offline_legs.py::NESTED_ENTRIES`, `graph.py::_NESTED_LEGS`, the store's `legs/nested/`). Find each by name at
  `<BASE>` and recount it in your census.
- **Runs in the cloud:** no browser, no paid call. The desk readings are the lander's (§ Proof).

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **This chain IS a holdout change.** It edits how the judge reaches the legs and what that costs: the gate
   (`scripts/gate.py`, `scripts/gatehouse/`), the leg store (`scripts/last_green.py`, `scripts/leg_store.py`, the
   builder's eviction in `scripts/offline_run.py::build`, `scripts/gate_upkeep.py::prune_caches`), one duplicate read
   in an invariant and two stated costs (link D), and the edge facts' setup. It never changes what a fact asserts, which scenario a
   leg runs, a knob's meaning, an invariant, or any `promptpotter/` source. Every hunk under `tests/journeys/`,
   `scripts/offline_run.py`, `scripts/gatehouse/` and `scripts/gate.py` is named in its link and in its commit body;
   the lander checks each link's `git diff --stat <from> <to> -- tests/journeys scripts/offline_run.py
   scripts/gatehouse scripts/gate.py` against those names.
2. **Link A's commit carries three ledger hunks, each named in its body:** R30's re-spelled row (§ ROOT, the first),
   R29's row from § Symptoms 1 (its table row reads `4 rows`), and R31's row from § Symptoms 7. It files no other row.
   R30's second row ("The judge misses losses an edge fact holds today") is not this chain's (§ ROOT).
3. **No test is added and none deleted** (census: none). Every `assert` line is byte-identical (`git diff -U0 <BASE>
   HEAD -- tests | grep -E "^[-+] *assert"` prints nothing).
4. No wipe and no landing step: no run data is reshaped (the leg store is a cache keyed by content). No xdist, no WSL
   gate (operator, 12-10). `gate.py --against` takes a revision. The co-author line names the model you run as.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r30d-<n> <BASE>` (chain 2 and 4: `<BASE>` is the tip after the chain
before it landed). If `origin/wip/r30d-<n>`
exists, continue from it (common.md § successor): its commits say which link landed.

**WAITS-ON (content checks on `<BASE>`; a false one stops you).** `git grep -c` prints `path:N` per file and nothing
for none.
- r30e landed: `git ls-files research/datasets/promptpotter-self/smoke` prints `README.md` and `dataset.yaml`;
  `git grep -c "NESTED_ASKED" -- scripts/leg_store.py` prints a line; `git grep -cw "WALK" -- scripts/last_green.py`
  prints nothing.
- r01c landed: `git grep -c "A read is filed as a command" -- docs/specs/code-debt-cleanup.md` prints nothing.
- your chain has not landed: `git log --oneline --grep "r30d-<n>" origin/release/next` prints nothing (every
  landing commit names its chain). For chain 1, also: `git grep -c "for rel in (\*self._INSTALLED, \*sources)" --
  scripts/last_green.py` prints `scripts/last_green.py:1`.
- chains 2 and 4: the chain before yours landed (`git log --oneline --grep "r30d-1"` resp. `"r30d-3"` on `<BASE>`
  prints its commit).
- **Dropped waits, each checked against `git log`:** the six chains the earlier draft held on all landed (`r01` links 1–2
  `ddc587ae1`, `0d74f3548`; `r13c`–`e` `38aee02b9`; `r20` `df6541a16`; `r23e` `d08c08388`; `r29c` `86dc817eb`; `r18b`
  `b664d6209`; the queue commits on `brief/wave-5`: `58cea59bd`, `4eae0370b`, `de04886ce`, `010a9c062`, `c12e61a5b`,
  `7aa75fe59`), and `r30c` landed at `b72ec71bf`. The operator's word on the root is given (§ ROOT).

**ROOT (R30, its heading unchanged):** the gate and the suite cost only what they guard. **The row this chain closes**
(operator, 2026-12-12: R30 owns "the suite's wall is work"; its Re-test can pass, and it fails if the wall grows
back). The row stands at `code-debt-cleanup.md:609–612`, but its Re-test exempts every shared run's first reader, so it
passes today with the journeys' session read at 68.2 s (the `journeys` check's last green wall reads 294.1 s, under
conditions no file records) and `forked` at twice its line: it cannot fail as the wall grows back. Link A's commit re-spells it to read,
verbatim:

> - **The suite's wall is work, not waiting** (operator, 2026-12-12: R30 owns it). Each tier's wall is its facts' work:
>   a fact stays within its budget ([`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § Budget per test), a phase past
>   it is a shared read whose own line states its cost, and the gate builds nothing twice and keeps no store entry
>   nothing names. **Re-test (the lander's; read on the cloud's 4-core Linux, the desk's reading beside it with its
>   `% Processor Performance`; never a rail in the gate or CI):** (1) `python -X utf8 -m pytest --durations=0 -p
>   no:cacheprovider` over the two tiers, then over `tests/journeys` on legs read once before: pytest's `passed in`
>   seconds are its phases' sum within 5 %, and every phase at 2 s or more is one whose own line states its cost (a
>   shared run's fixture, `tests/CLAUDE.md` § The world, `journeys/conftest.py::otherwise_than_filed`,
>   `journeys/test_landing.py`'s fact), within 1.25× of it; (2) `CI=1 python scripts/gate.py --only pytest` and
>   `--only journeys` each read at least 0.9 cpu/wall; (3) `python scripts/gate.py --py --against <a revision whose
>   entries the store lacks>`: `equals-main`'s line stays within its MB cap; (4) `.gate_cache/legs` holds only
>   `leg_store.py::STORE_HOMES`, and each owner directory only its `kept.json` homes, `kept.json`, its lock and the
>   build lock.

A freshly built leg carries its build's fold checkpoints (§ What the planner measured), so no first-read row is filed.

The chain closes it only where the lander's reading on the cloud's 4-core Linux passes (the desk's state moves a wall
3×, § What the planner measured, so its reading is filed beside, never decides); then the landing deletes the row and
R30's table row and heading read "1 row stands". Where it does not pass, the row stands with the reading beside it in
`docs/operations/gate-readings.md`, and the landing says so in its first line. Clause (1)'s 5 % is the "not waiting"
half and cannot fail on regrowth; the 1.25× of a stated cost is the half that does.

**Not this chain's:** R30's second row. Its items are new invariants and leg knobs, each "its own change, briefed, written
and reviewed apart" (`tests/CLAUDE.md` § The holdout), and half need `promptpotter/` or `webapp/` code (the
`dispatch/schemas.py` module check, GEPA's gate bar as a pure function, the `?? 0` lint). Its `equals-main` item ("the
landing proof always reads derived money") waits on R29's clock row (§ Symptoms: the `potter/l4-pin` derived digest
moves with load), so this chain leaves `--derived` as it stands.

**Keys that move:** no repo key: no behaviour key, no `WORLD`, no landing key, no estimator, no cell address. Said, not
a move:
- **the leg store's keys** move at links A and C. `last_green.py`, `leg_store.py`, `offline_run.py` and
  `gate_upkeep.py` are all in `last_green.py::OFFLINE_RUN_READS`, so every entry builds cold once per link, in the
  checkout and in each `--against` scratch worktree before link A;
- **every check's kept green** moves once at link A (`LastGreen.key`), so each check reruns once.

**Levers refuted or decided against; do not rebuild one:** per-test narrowing; a narrower or re-reserved leg pool, a
re-ordered schedule (r30, r30b); xdist, a WSL gate (operator, 12-10); a phase ceiling in `gate.py` or CI (`6089e67`,
taken back out: a rail); a test-only switch that skips an fsync, a stat or a lock (the world runs production's writes);
a timeout or cap of any kind (`pyproject.toml`'s `faulthandler_timeout = 300` stays: it names a hang, it budgets
nothing); the journeys' read spread over processes (the same work on more cores is not a cheaper run); a wider
`offline_run.py::_PROSE_CLOCK` (§ Symptoms). The operator's bound (11-26): **a cheaper run, not fewer runs; never
complexity for seconds.**

**THE BAR:** readability first; a check or a fact that got cheaper and harder to read is not done. Every decision is made
below; where the tree contradicts one, stop on the green prefix and say which. **FOREGROUND:** never end your turn on a
running background sub-agent or command.

## Chains
The runner is Sonnet and stops early on a long chain, so R30's four steps run as four chains of one or two links.
**A runner carries only its chain's links, pushes `arc/r30d-<n>` (and `wip/r30d-<n>` after each commit), writes its own
report (`out/r30d-<n>-report`), and stops.** Each chain's FRESH BUILD, WAITS-ON, Census, Proof and Report sections read
over its own links; the Re-test and the root's closing are the lander's.

| chain | links | Owns |
|---|---|---|
| r30d-1 | A, B | `scripts/last_green.py`; `scripts/gatehouse/graph.py` (`vendor-marks`' `reads`, `_leg_pool_slots`, `asked_kinds`, `query`); `scripts/gatehouse/offline_legs.py`; `scripts/gate.py`; `docs/specs/code-debt-cleanup.md` (R30's, R29's and R31's rows); `docs/developer/offline-run.md` (§ The leg store, `:74`) |
| r30d-2 | C, D | `scripts/leg_store.py`; `scripts/offline_run.py` (`build`'s eviction only); `scripts/gate_upkeep.py`; `docs/developer/offline-run.md` § The leg store; `tests/journeys/served_leg.py` (`nested_reads_as_top`'s one line); the docstrings of `tests/journeys/conftest.py::otherwise_than_filed` and `tests/journeys/test_landing.py`'s fact |
| r30d-3 | E1 (link E, shared runs) | `tests/edges/conftest.py`; the test files of `edges/test_fork_mint_step.py::forked`, `edges/conftest.py::line` + `origin_forks` + `displaced`, `edges/test_closed_rounds.py::refused_mid_walk`, `edges/test_campaign_ceiling.py`; `tests/CLAUDE.md` § The world and § Budget per test where a fixture it moves changes a sentence |
| r30d-4 | E2 (link E, stated costs) | `edges/test_landing_steps.py` (both facts), `edges/test_reaper.py`, the "Not worked" facts' files (cost line only); `tests/conftest.py` (the docstring); `tests/CLAUDE.md` (same sentences, after chain 3); `docs/operations/gate-readings.md` § The gate and the suite |

- **Order:** 1 before 2; 3 before 4. Chains 1 and 3 may run together (disjoint files), as may 2 and 3 or 2 and 4.
- **Shared files:** `docs/developer/offline-run.md` (1 then 2: both edit it, in different paragraphs; rebase 2 on 1);
  `tests/CLAUDE.md` (3 then 4); `scripts/offline_run.py`, `tests/journeys/served_leg.py` and `docs/developer/offline-run.md`
  with S2 (before or after: yours are the named hunks alone); `code-debt-cleanup.md` with r24 (rows apart). Chains 2 and
  3 rebuild the leg store once at the first key move (chain 1's link A re-keys it; chain 2's C re-keys it again).
- **How link E splits** (its decisions 1–5 and "Decided here from the code" apply to each chain's own phases):
  - **E1** takes the phases whose run is a shared fixture or a walk: `forked`, `line` + `origin_forks`, `displaced`,
    `refused_mid_walk` (5, "within its line: not worked") and `test_campaign_ceiling.py`'s launch fact (1, 2 or 5).
    Decisions 1, 2, 3 and 5 mostly.
  - **E2** takes the phases that stay or are restated: `test_landing_steps.py`'s manifest fact (4) and v0.9.1 fact (5),
    `test_reaper.py`'s fact (5), the "Not worked" facts (decision 5's cost line or 4's restatement), the
    `tests/conftest.py` docstring fix, `cold_start` (not worked), and the readings in `gate-readings.md`.
  - Each reports its half of link E's table; E2 gathers both halves' phases-at-2-s counts census → tip from the
    `--durations` run it ends on.

## The inputs, placed
The gate defects seen on 12-12, each on a link or with its owner named:
1. **`equals-main` builds an evicted base inside its 175 MB slot** (1861 MB peak; journeys' session read timed out
   beside it): this root's, **link B**. A build is sized and scheduled as a build.
2. **The leg store keeps what no writer names** (each evicted entry's lock, cut-short homes, a renamed kind's directory):
   this root's, **link C**. CI restores and saves the whole store (`.github/workflows/ci.yml:51–56`, `:114–119`), so what
   it keeps unnamed is paid on every CI run.
3. **A leg's key hashes the webapp install** (`last_green.py::LastGreen._INSTALLED`, `:86`, `:115`): R30's own heading,
   "a check keys on the blobs it reads". **Link A**, first: it is also why a scratch worktree rebuilds the base (input 1).
4. **`gate.py --changed --against <rev>` runs zero checks and exits 0**: in `graph.py::query`, a file link B owns, one
   edit each: **link B**.
5. **`potter/l4-pin`'s derived digest moves with load**: not this root's. **R29's** ("the offline world owns its clock"):
   the readout's `since HH:MM:SSZ` is the engine's wall clock (`domain/narration.py:485`), and the outer's ledger files
   a `cell_beat` per wall-clock interval, so the beat count itself moves (measured: three stored `l4-pin` homes read
   14, 21 and 21 `waiting` lines; ledgers 232, 239 and 239 lines). A wider `_PROSE_CLOCK` would mask the text and
   never the count. The row to file is in § Symptoms 1, link A's.

## What the planner measured (desk, at `6e2eb83bb` and `55503e4ba`; the lander re-reads on the cloud)
Desk: i5-1340P (4 fast cores, 8 slow, 16 threads, 28 W), Windows 11, on the mains. **The desk's state moves every
wall:** two runs of the same 190 facts 22 minutes apart read 72.5 s and 239.9 s of phases, each of the 42 phases at
0.3 s or more slower by a median 3.18× (2.10–4.61×), a pure-arithmetic rules fact included (`rules/test_race.py`'s
alpha fact, 1.83 → 7.22 s); the second ran right after a landing's leg build. So a desk reading names its state
(`Get-Counter '\Processor Information(_Total)\% Processor Performance'`, sampled every 10 s from 21:22 to 21:42
across every journeys reading below: 78–175 %, median 126 %), and the Re-test's budgets are read on the cloud's
4-core Linux.

- **The wall is the facts' work; nothing waits.** The planner's wrapper (`pytest.main` with a plugin
  marking each hook; not available to you: your reading is `pytest --durations=0`): interpreter start → session 8.6 s, collection 1.2 s, the loop 240.2 s against its phases' sum
  239.9 s, exit 4.4 s; total 254.4 s. `CI=1 python scripts/gate.py --only pytest`: 220.3 s and 216.3 s, 0.95 and 0.96
  cpu/wall, 405 and 406 of 660 MB. `CI=1 python scripts/gate.py --only journeys` at `55503e4ba`, once, right after
  another tree's landing gate: `offline-run` 52.1 s at 3.10 cpu/wall (it built; its line does not say which entry),
  then `journeys` 100.3 s, 0.92 cpu/wall, 721 of 1161 MB. The 12-10 reading "half the desk's wall is waiting" (0.52
  cpu/wall, `gate-readings.md`) no longer holds.
- **Rules and edges, `python -X utf8 -m pytest --durations=0 -p no:cacheprovider`:** 190 facts. Fast run: phases
  72.5 s (call 45.3, setup 26.2, teardown 0.9; rules 3.7, edges 68.7); 10 phases at 2 s or more, 34.2 s; 20 at 1 s or
  more, 48.3 s. Slow run: 239.9 s (rules 14.2); 23 phases at 2 s or more, 107.7 s; 39 at 1 s or more, 199.5 s. Both
  runs rank the same facts first (link E's table).
- **Journeys, `pytest tests/journeys --durations=0`** on `55503e4ba`'s own legs in the checkout, read once before by
  its landing's gate: 23 facts (24 with S2), 68 data roots, 13,964 files, 407 MB. (The runs on `6e2eb83bb`'s stored
  legs, from a worktree of that commit, read nothing: the worktree's pytest imported the checkout's engine, by then
  `55503e4ba`, and refused, "a read in place wrote its records".) 23 passed in 84.6 s, phases 84.5 s:
  `otherwise_than_filed`'s setup 68.2 s (its line says "~60 s once"), `test_landing.py`'s plan 12.5 s + 1.4 s setup,
  `test_resume.py`'s twin fact 1.9 s, every other fact under 0.2 s.
- **The session read, per root** (the planner's scratch script, not available to you: link D's cProfile is your reading; it ran what the fixture runs over the 68
  roots in one process, each on a scratch copy, whose copied ledgers void their checkpoints: a first read, then a
  second of the same copy). Unprofiled: first 106.6 s (the two `_records` walks 4.2 s, `ServedLeg.read` 72.4 s, the
  invariants 30.0 s), second 58.4 s (4.0, 16.6, 37.8 s). Of the invariants, `served_leg.py::nested_reads_as_top` is
  20.6 s first and 35.2 s second, `bench_counts_as_filed` 8.9 and 2.0 s, every other rule under 0.2 s. Two roots carry
  most of it: `potter/l4-pin` and the nested entry, each ~1,550 files, read 7.1–8.1 s first and 2.8–3.4 s second,
  their invariants 9.9–25.5 s. Under cProfile the same first read is 133.3 s; in it, 310 hierarchy reads over
  potter's 14 roots take 38.4 s (`hierarchy_subtree.py::hierarchy_subtree`, cumulative).
- **A fresh leg carries its build's checkpoints:** in every stored home, the fold checkpoints (`*.pickle` under the
  roots' `.cache/fold-checkpoints/`) predate its `built.json` (potter's full entry 1,386, the nested entry 528,
  controlled 264), and the in-place reads since filed none. The in-place session read (68.2 s) beats a copy's, whose
  checkpoints are void (106.6 s, another desk state): the build's checkpoints serve the first read in place, and
  nothing found makes it dearer than a later one. The `journeys` check's 294.1 s last green has no
  recorded conditions; the 12-12 sighting of journeys past the faulthandler was beside a base build (input 1).
- **The landing plan** (the planner's scratch script, not available to you: `plan_landing` over the 68 roots in one process, under cProfile):
  26.6 s, of it `data_root.py::load` 10.7 s (199k `validate_json` calls) and `data_root.py::classify` 4.3 s, 3.9 s of
  that in `pathlib`'s `relative_to` and `__getitem__`. The journey's child runs it in 12.5 s unprofiled.
- **The gate's last green walls** (`.gate_cache/legs/walls.json`, seconds): `offline-run` 529.4 (the cold pool),
  `journeys` 294.1 (the whole check, not its session read), `pytest` 216.3, `equals-main` 35.7, `served-values` 33.7;
  legs `controlled/` 480.7, `potter/l4-pin` 458.0, `controlled-bare/` 305.5, `potter/rebased` 228.3, `capo/diverged`
  221.9, `potter/banked-arms` 29.8 (S2's); `playwright` 223.8 is stale (the browser walk is gone; § Symptoms).
- **Which facts read which legs.** Every one of the 68 roots is read by `otherwise_than_filed` (each invariant runs
  over every root; its `fed_by` names only the legs that keep it from holding vacuously), by `test_landing.py` (the
  landing's plan over every root) and by `equals-main` (each leg's trace). Named by a fact besides: `test_resume.py`
  WARM, PRESSED and their `-resumed` twins, SKIPPED and its twin, every optimizer; potter's STEPPED, CROSSED and
  `crossed-resumed`, `bench-paused`, `bench-refused`, ARRIVED · `test_straight.py` the first optimizer's REPLICATED, GATED, DIVERGED,
  potter's REBASED, `controlled` · `test_spend.py` potter's CAPPED, UNPRICED · `test_potter_wire.py` potter's full
  legs and its L4 · `test_terminal.py` cli-host's interrupted legs · the invariants' `fed_by`: ARRIVED, CAPPED,
  PRESSED, `pressed-resumed`, CROSSED, `crossed-l2`, GATED, RESUMED, STEPPED, UNPRICED, `skipped-resumed`, WARM,
  `interrupted/new`, REBASED, `l4-pin`, the nested entry, `controlled`. Read only by the universal three:
  `every-adoption` (5 legs), `seed-1`, `a-a`, `unhealed` (4), `healed`; each also feeds the behaviour keys
  `offline_run.py` files. No leg is unread.
- **The leg store** (`.gate_cache/legs`, clone-wide, 1.9 GB): `full` 1.6 GB, `controlled` 145 MB, `straight` 103 MB,
  `walk` 90 MB, `keys` 13 MB (29 files), `reach` 216 KB (48 files); 49 homes in 13 owner directories beside 821
  lock files (808 per key, 13 `kept.json.lock`); four homes cut short, 385 MB.
- **Input 3, shown:** at `6e2eb83bb` the checkout (install present) holds 0 of the default plan's 8 entries
  (`leg_store.py::unvouched`), while a `git worktree add` of the same commit (no install) holds all 8, built by a
  landing's `equals-main` for that base.
- **Input 5, shown:** three stored `potter` homes' `l4-pin` readouts run 367 or 374 lines; their `waiting` lines 14,
  21, 21; their outer ledgers 232, 239, 239 lines.

## Census (first, at `<BASE>`, before any edit; each number into the report)
- `python -X utf8 -m pytest --collect-only -q -p no:cacheprovider | tail -1` over the two tiers, then over
  `tests/journeys`: facts collected (190 and 23 at `6e2eb83bb`; S2 adds one journey).
- `python -X utf8 -m pytest --durations=0 -p no:cacheprovider`, the two tiers, then `tests/journeys`, each under
  `time`: the wall, the phases' sum, every phase at 1 s or more. Three runs of `CI=1 python scripts/gate.py --only
  pytest` and of `--only journeys`, each with its cpu/wall: their medians and spread.
- `python scripts/gate.py --only offline-run` cold (`CI=1`), then `--only equals-main --against <BASE>~1` where the
  store lacks that revision's entries: equals-main's line (its seconds and MB).
- The store: `du -sh .gate_cache/legs/*`; `find .gate_cache/legs -mindepth 3 -maxdepth 3 -name "*.lock" | wc -l`;
  homes per owner with and without `built.json`; files in `keys/` and `reach/`.
- `git grep -cE "\.append\([^)]*Record\(" -- tests/edges` (does not rise); `python scripts/complexity_ledger.py`:
  `test_lines`, `test_facts`.
- Your Owns as an explicit file list (§ Owns), recounted.

## Link A [store keys move; no repo key]. A leg keys on what its legs read, never the webapp install
- **Wrong:** `last_green.py::LastGreen.key` hashes `_INSTALLED` (`webapp/node_modules/.package-lock.json`, `:86`) into
  every key (`:115`): every leg entry's (`leg_store.py::reached_keys`, `_reach_key`) and every check's green. No leg
  and no Python check reads the install. A `git worktree add` lacks it, and `file_digest` reads an absent file as
  `b""`, so the scratch worktree `offline_legs.py::base_entries` runs in keys every entry apart from the checkout's and
  builds it again (§ What the planner measured: the same commit holds 0 of 8 in the checkout, 8 of 8 without the
  install). **The gain is for revisions that contain this link:** `base_entries` runs the base revision's own
  `last_green.py`, so a revision older than this link keys its worktree without the install either way, and its first
  base build stays cold (the Re-test's (3) rev is one).
- **The decision:** `key` hashes an `_INSTALLED` path only where its prefixes read it (`reads(rel, prefixes)`, the
  function every other path goes through). One expression in `key`. No second key function, no flag, no parameter.
  Per check, as the planner listed them at `55503e4ba` (`reads(_INSTALLED[0], check.inputs())` over `graph.py::CHECKS`):
  the five web checks that read `webapp/` (`lockfile`, `eslint`, `vitest`, `vite-build`, `tsc`) and the whole-tree
  checks (`ruff-format`, `ruff-check`, `instruction-files`, `doc-claims`, `undiffable`) keep it; every leg key and
  every other Python check loses it. **One check reads the install its prefixes miss:** `vendor-marks` runs
  `scripts/build_vendor_marks.py`, which reads `webapp/node_modules/simple-icons/icons` (`:11`), and its `reads`
  name `webapp/package-lock.json` but no install path. Its `reads` gain `*LastGreen._INSTALLED`, one line in
  `graph.py`, so a lock moved before `npm ci` reran never keeps a green read off the old install. Re-list the table
  at your base; a check that reads the install and does not key it is this link's to name.
- **Dropped:** a key cache per revision; listing the install as a tracked path (it is gitignored).
- **Ledger:** this link's commit carries three hunks, each named in its body: the re-spelled R30 row (§ ROOT, the
  first), R29's row (§ Symptoms 1; R29's table row `3 rows` → `4 rows`) and R31's row (§ Symptoms 7).
- **Probe (red at its base):**
  1. In the checkout, `python scripts/offline_run.py --straight --optimizer=potter` (one entry, cold).
  2. `git worktree add --detach <dir> HEAD`, then, from `<dir>`, the checkout's interpreter on
     `<dir>/scripts/offline_run.py --straight --optimizer=potter`: its `leg potter <home>` line names the checkout's
     home, and its `wall clock` line reads the seconds of a run that built nothing. At the base it builds again, under a
     second key.
  3. In a scratch process: `LastGreen.of_tree().key(("webapp/",))` moves when one byte is appended to the install file
     (restored after), and `key(OFFLINE_RUN_READS)` does not.

## Link B [no key]. A build runs in the builder's slot; `equals-main` compares what the store holds
- **Wrong:**
  - `offline_legs.py::equals_main` calls `base_entries`, which runs the base revision's `offline_run.py` in a scratch
    worktree. That run builds every entry the store lacks, inside equals-main's metered group (`graph.py`'s
    `"equals-main"` check: `mb=175`, one slot). The schedule (`graph.py::schedule`) reserves 175 MB and one core for a
    pool build (1861 MB peak, the 12-12 sighting) and admits journeys beside it; journeys' session read then ran past
    the 300 s faulthandler. On Windows that peak also reads red (`graph.py::over_cap`).
  - `--against` asks the parity kind alone (`graph.py::asked_kinds`, `:808–811`), and `--changed` keeps a landing check
    only for a changed path under its `changed_paths`, `scripts/` (`graph.py::query`, `:826–838`). So `gate.py
    --changed --against <rev>` drops equals-main, selects nothing and prints `gate[parity/changed]: 0 checks green`.
- **The decision:**
  1. `offline_legs.py::offline_run`, under `sel.against`, builds the base's entries too, through the one door
     `base_entries` already is, after this tree's (its `stands` shortcut answers for this tree alone). Under
     `--against` its slots are the widest pool's (`graph.py::_leg_pool_slots`: the base's plan is unknown until its
     worktree is read, as a tree's is without its reach fact). Its cap is already a build's (`OFFLINE_RUN_CAP_MB`).
  2. `equals_main` reads the base through the same door. That door then finds every entry built and builds none, so
     equals-main keeps its 175 MB and one slot (measure its peak with the base standing in your census).
  3. `graph.py::query`: the parity kind is asked by naming its revision, so `--changed` never narrows it. `--changed
     --against <rev>` runs equals-main and, as its builder, offline-run.
  4. `gate.py::main`: a gate whose query selects no check prints `gate[<label>]: no check reads what changed (<n>
     paths)`, or `nothing changed` where `sel.changed == ()`, on its last line, and exits 1 either way. It binds
     `--staged` too: `.githooks/pre-commit` runs `gate.py --staged`, so an `--allow-empty` commit now refuses.
- **Dropped:** a second builder check for the base (a product path no reader names); equals-main's cap raised to a
  build's (a reservation for work a comparison does not do); a flag telling the base's `offline_run.py` to refuse a
  build (a base revision predates any flag added here).
- **Said, not guarded:** equals-main's door still builds where a base entry was evicted between the builder's run and
  its read. The gate's own builds are serial under the clone's lock (`gate_upkeep.py::queue_behind_siblings`), so only
  an `offline_run.py` run by hand beside a gate can evict one in between.
- **Probe (each red at its base):**
  1. Input 1's state, seeded: `python scripts/gate.py --only offline-run` first, so this tree's entries stand
     (offline-run keeps no green: `Check.stored`, so it reruns and its `stands` shortcut answers); then `python
     scripts/gate.py --py --against <rev>`, where the store holds none of `<rev>`'s entries (`<rev>` a commit no build
     in this clone has run: in a fresh cloud clone, any): offline-run's line carries the base's build, and
     equals-main's verdict line peaks within its 175 MB in a comparison's seconds. At the base, offline-run says
     "every entry and key this tree asks stands" and equals-main's line carries the build.
  2. `python scripts/gate.py --changed --against <BASE>` on the link's commit runs `equals-main` and `offline-run`. At
     the base it prints `0 checks green`.
  3. `python scripts/gate.py --changed --web` on a commit that moved only a Python file no web check reads (one under
     `tests/`; never `scripts/gatehouse/regenerators.py`, which `vendor-marks` reads) exits 1 and names `no check reads
     what changed`. At the base it exits 0 on `0 checks green`.

## Link C [store keys move; no repo key]. The store keeps only what it names
- **Wrong (the desk's store, 12-12, 1.9 GB):**
  - A build locks each entry by a file per key (`leg_store.py::Stored.lock`, `<owner>/<key>.lock`), and its eviction
    (`offline_run.py::build`, `:2756–2757`) removes the home, never its lock: 808 per-key lock files beside 49 homes in
    13 owner directories (`straight/potter/` 87, `walk/potter/` 77).
  - `Stored.used` returns only homes holding `built.json` (`:160`), so a build cut short is never evicted: four on the
    desk, 385 MB (`full/potter/15619d6b…` 128 MB and `c750abd3…` 129 MB; `full/capo/767aaa12…` and `fd471fdf…` 64 MB
    each).
  - `gate_upkeep.py::prune_caches` prunes the clone cache's top level alone (`CLONE_CACHE_HOMES` names `legs` whole), so
    a kind no layout names stays: `legs/walk/` (90 MB) after r30e, on the desk and in CI's restored store, which CI
    saves again.
- **The decision, one rule: every directory the store files into holds only what its own order names, and the builder
  removes the rest under the lock that orders it.**
  1. **The build lock is the owner's:** one file the owner directory names (`Stored.lock` reads
     `<kind>/<owner>/build.lock`), never one per key. One plan holds one entry per owner; the gate's builds are serial
     under the clone's lock; a straight entry's lock still drops as its straight run ends.
  2. **`Stored.file` returns, for removal, every name in its owner's directory but** the `STORE_KEPT` kept homes,
     `KEPT`, `KEPT`'s lock and the build lock: a built home past the keep, a home cut short (it lacks `BUILT`, and no
     build holds the owner's lock, since this one does), and each per-key lock the old layout left. `build` removes each
     (`rmtree_robust` for a home, `unlink` for a file) while it holds the owner's build lock. A name Windows refuses
     (another handle holds it) is left and printed, as `prune_caches` does (`gate_upkeep.py:85–86`).
  3. **The store's top level is pruned as the clone cache's is:** `gate_upkeep.py::prune_caches` already walks a
     `named` map of cache → names (`CLONE_CACHE_HOMES`, `TREE_CACHE_HOMES`); the store joins it, `clone_cache() /
     LEG_STORE` → `leg_store.py::STORE_HOMES` (each kind, `reach`, `keys`, `last_green.py::WALLS` and its
     `lock_name`), under the heavy lock it already holds. r30e's hand deletion of `legs/walk/` (its § Report) becomes
     the gate's: whichever runs first, the other finds nothing.
- **Dropped:** an order by mtime (a write time is no version, `common.md`); a lock deleted while held; a migration (the
  store is a cache, and the old per-key locks are names no writer files, so rule 2 removes them); **a bound on
  `keys/` and `reach/`** (29 and 48 files, 13 MB and 216 KB): each file is named by the tree whose key it carries, and
  evicting a live tree's costs it one `offline_run.py` process (`check_every_treatment`, the reach walk,
  `behaviour_keys` over every home) where `stands` would have answered in process. Eight worktrees share the desk's
  store today, beside each `--against` scratch tree, so a bound at `LastGreen._KEPT` (8) can evict a live one:
  complexity for megabytes.
- **Said, not guarded:** a revision before this link locks by key; its builder (a hand-run one, or a base door before
  link B) building an owner beside a new builder of the same owner can lose its unfinished home to rule 2, and builds
  it again.
- **Probe (each red at its base):** seed one owner directory by hand with a home lacking `built.json`, three stray
  `<hex>.lock` files and one surplus built home, and the store's top level with `legs/walk/`; then run
  `python scripts/gate.py --only offline-run` (or, for rule 2 alone, `python scripts/offline_run.py --straight
  --optimizer=potter`):
  1. `find .gate_cache/legs -mindepth 3 -maxdepth 3 -name "*.lock"` lists only `build.lock` and `kept.json.lock` per
     owner;
  2. each owner directory holds at most `STORE_KEPT` homes, each with `built.json`;
  3. `ls -a .gate_cache/legs` lists `STORE_HOMES` alone.

## Link D [no key]. The judge reads each moment once, and a whole-store read states its cost
- **Wrong:**
  - `served_leg.py::nested_reads_as_top` reads each host's head twice: `head = await read(held.campaign_id, None,
    None, None)` for its leaves, then its moments' first, `("head", None, None, None)`, the same read again.
  - The journeys' two phases past the budget state no cost or a stale one: `journeys/conftest.py::otherwise_than_filed`
    says "~60 s once" (68.2 s on read legs at `55503e4ba`), and `test_landing.py`'s fact states none (12.5 s).
- **The decision:**
  1. The head moment's top is the `head` read already made: `top = head if name == "head" else await read(...)`.
     The rule compares the same outlines at the same seven moments; its `compared` counts and its findings are equal.
  2. `otherwise_than_filed`'s docstring and `test_a_landing_plans_every_file_each_leg_wrote_and_drops_none`'s
     docstring state their cost as measured at your tip on your box ("~N s once").
- **Dropped:** `_records`' walk by `os.scandir` (3.3 s of the read: NTFS may serve a directory entry's size and time
  stale for a file a handle still holds, so the walk could miss the write it exists to catch); a fixture per root
  (the same reads in more phases); the landing plan joined to the session read (its own process is its fact: "a state
  kind only an optimizer's import registers is refused here"); a read the invariants share across roots (each root's
  stores are its own).
- **Not this chain's, named:** the rest of the session read's cost is the engine's served read (its `enter` share
  unmeasured until the reading below): an outline hanging
  every inner round (R31's first row, `_outline_cycle`), which `nested_reads_as_top` pays at each of its moments; the
  landing plan's is `data_root.py`'s classification (§ Symptoms 4).
- **A cost reading, not a change:** `cProfile` the session read once (`python -X utf8 -m cProfile -o <out> -m pytest
     tests/journeys -p no:cacheprovider`, the first reader of `otherwise_than_filed`) and report the share under
     `embedded_run.py::enter` (`land_at_entry` + `sweep`, which every `answer_read` of `served_leg.py:240,252,265,686`
     enters). A cost line for that share names R31 (§ Symptoms 7), not this root; this chain stays out of
     `promptpotter/`.
- **Probe (red at base):** the head moment's `answer_read` count per host (wrap `answer_read` in a scratch run, never
  committed) is 2 at `<BASE>` and 1 at the tip. **And** the rule's verdict unchanged and still able to fail. (a) In a scratch run on the tip's legs and on
  `<BASE>`'s (never committed), print `nested_reads_as_top`'s `compared` counter: equal, every moment above 0. **A
  scratch pytest from a worktree sets `PYTHONPATH=<worktree>` and prints `promptpotter.__file__` first** (the venv's
  editable install points at the checkout, and `pyproject.toml`'s `pythonpath` does not reach the worktree's
  `promptpotter/`): a read under another tree's engine lands a stored home in place (§ Symptoms 7).
  (b) In the same scratch run, wrap `served_leg.py::outline_of` to blank one field of what it returns: the rule names
  the head moment among its findings at the tip as at `<BASE>`.

## Link E [no key]. A fact over its budget shares the run it reads or walks only to where it reads; a shared run costs what its line states
- **Wrong:** the charter says it (`tests/CLAUDE.md` § Budget per test: at most 2 s, "share it through a fixture,
  never re-run it per fact"; § The world: a shared run's "fixture's line states the run's cost per module"), and the
  suite does not hold it. At `6e2eb83bb` on the desk, 10 phases run 2 s or more (34.2 s), and four shared runs cost
  twice the cost their lines state.
- **The work list** (the desk's fast run, `pytest --durations=0 -p no:cacheprovider` over the two tiers, on the
  mains; its slow run reads each 2.7–4.3× and ranks them alike; recount it in your census, and add any phase your box
  reads at 2 s or more):

  | phase | desk s | its line states | what it walks |
  |---|---|---|---|
  | setup `edges/test_fork_mint_step.py::forked` | 6.05 | ~3 s | seven forks off `line`: five at `Budget(rounds=0)`, two from round 2 at `Budget(rounds=2)` |
  | setup `edges/conftest.py::line` + `origin_forks` | 5.19 | ~1.5 + ~0.8 s | potter 2 rounds × 32 rows; two steers off round 1's crown |
  | call `edges/test_landing_steps.py::test_a_step_names_each_manifest_rows_member_on_lines_of_its_own_and_moves_no_other_byte` | 4.85 | — | no world: one `land` over seven manifests |
  | call `edges/test_landing_steps.py::test_a_landing_carries_a_root_v0_9_1_wrote_into_this_codes_shapes_dropping_nothing` | 2.95 | — | an origin, two copies of its home, three `land`s |
  | call `edges/test_campaign_ceiling.py::test_a_launch_sweeps_no_ceiling_its_cycle_declared` | 2.39 | — | three walks on 24 rows (stepped, resumed, capped at launch) |
  | call `edges/test_reaper.py::test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle` | 2.34 | — | one `World.vanished` child: its engine import |
  | setup `edges/conftest.py::displaced` | 2.31 | ~1.0 s | on `line`: a rewind fork at 2 walking rounds 2 and 3 |
  | setup `edges/test_closed_rounds.py::refused_mid_walk` | 2.11 | ~2.2 s | within its line: not worked |
  | session `conftest.py::cold_start` (paid by `rules/test_arms.py`'s first fact) | 1.36 | — | the process's cold start: not worked |

- **Not worked: facts a knob or a judge deletes** (`code-debt-cleanup.md` R29's third row and R30's second): the
  mixed-panel edit fact of `edges/test_inner_tasks.py` and its `l4_outer` (3.95 s setup, 2.09 s call; its line states
  ~1.8 s), `edges/test_job_worker.py`'s arm refused at mint (1.93), `edges/test_fork_steer.py`'s `steered_line` (1.73),
  `edges/test_optimizer_members.py`'s GEPA gate (1.51), `edges/test_measurement_log.py`'s two-criteria refusal (1.35).
  None has a setup line edited. Each that your box reads at 2 s or more gets decision 5's cost line, or its stated
  cost restated (decision 4's restatement), so the Re-test holds it until R29 or R30's second row deletes it; each is
  named in the report with its seconds.
- **The decision, per phase, the first that applies; write which in the report's table:**
  1. **Its run is a shape that already stands** (every knob equal after defaults: optimizer, `rounds`, `rows`,
     `step_rounds`, `knobs`, gates, `budget`; `line`, `displaced`, `origin_forks`, `ran_24`, or a `shared_run` in its
     file): it reads `world.adopt(<that run>)` and runs only what its fact adds.
  2. **Several facts of one file each build one shape:** one module-scoped `shared_run`, each adopting it.
  3. **Its run is longer than its fact** (it reads round 1 or the origin and walks more): it walks to where it reads,
     by the knobs `World.campaign` and `World.fork` take. A knob its comment or assertion names stays.
  4. **A shared run over the cost its line states:** profile it alone (`python -X utf8 -m cProfile -o <out> -m pytest
     <its first reader> -p no:cacheprovider`). Where its walk is longer than any reader reads, 3. Where the profile
     names an engine cost (a fold, an fsync per row, a copy per fork), the run stays and its line is restated at
     your box's measured cost (the cloud's, the box the Re-test reads), with the profile's top three entries in the
     report and the engine cost named to its root (§ Symptoms). A restated line is a reading, never a raise of
     budget.
  5. **None applies.** It stays, and its docstring's last line states its cost as your box reads it and what pays it
     ("~N s: <what its walk is made of>"), so the Re-test reads it as a phase whose own line states its cost; in the
     report's table with the three largest entries of its cProfile.
- **Decided here from the code:**
  - `test_reaper.py`'s fact (2.34): **5.** It is the last `World.vanished` fact (`git grep -n "vanished()" --
    tests/edges` prints one line), so "one shared dead run" (`gate-readings.md`, "A child's cold import") has no second
    reader; its price is the child's engine import, R31's and R20's ground.
  - `test_campaign_ceiling.py`'s launch fact (2.39): its two halves are two doors of one loss (a relaunch's flag sweep
    and a launch admitted below its cap), each on its own run. 1 or 2 only where a standing run has every knob equal;
    else **5**.
  - The two `test_landing_steps.py` calls, profiled alone by the planner (each fact in a process of its own under
    cProfile, which reads about 2–4× the fast run): the manifest fact's call 18.9 s, of it 17.5 s in
    `optimizer_manifest.py::behaviour_key` (12 calls from `landing.py::check_treatment`, 6 `import_walk.py::
    import_closure` walks, 3,622 `compile` calls): **4**, an engine cost, its line stated and the cost named
    (§ Symptoms 3). The v0.9.1 fact's call 13.1 s, of it three `land`s 9.2 s (`walk_steps` 6.4, `migration.py::
    translated` 5.8): its walk is its lands, **5**.
  - `forked`'s setup profiled 45.5 s: `line` 14.8, the seven forks 25.1 (`world.fork` 250 calls), the rest the
    session's cold start. cProfile follows the main thread alone: `io.py::rung_until` (18.0 s) is that thread waiting
    on the round's workers, which the gate's 0.95 cpu/wall shows busy. Never chase it as waiting.
- **The rule that binds every changed fact:** its diff touches only setup lines above its first assertion, a
  fixture's body, or the arguments of a `world.` call. **Every `assert` line is byte-identical.** Every guard a fact
  carries (`"vacuous: …"`, `"guard: …"`) still runs. A fact that goes red under a smaller knob or a shared run gets its
  knob or its own run back and is 5: never touch the assertion, never chase the red.
- **Never:** a fact deleted or added; an assertion weakened; two facts merged; a hand-seated record in place of a run
  (`git grep -cE "\.append\([^)]*Record\(" -- tests/edges` does not rise); a new door on `tests/world.py` (a door you
  lack is 5, named); a session fixture read by one file; a shared run a fact mutates.
- **Fixed here, one edit in an owned file:** `tests/conftest.py::pytest_terminal_summary`'s docstring names "the
  ones a phase ceiling exempts (that ceiling waits on `line`'s cost: debt §14)": the ceiling was taken out
  (`6089e67`) and § 14 is no ledger section. It reads what the line prints: the facts whose setup pays a session
  fixture.
- **Probe (per changed fact, the falsifying edit):** for each fact whose setup this link changes, revert the guard it
  holds (the production line its assertion names, in a scratch tree, never committed) and run that fact alone: it
  goes red at the tip as at the base. Name the reverted line per fact in the report. The work list's phases at 2 s
  or more, census → tip, and `pytest --collect-only -q` facts, census → tip: equal. **Red at base:** the count of
  phases at 2 s or more under `--durations=0` falls census → tip, each changed fact's own phase named.

## Owns
An explicit list, recounted at `<BASE>` and written in your census before any edit; a file not on it is not edited.
- **Link A:** `scripts/last_green.py` (`LastGreen.key`); `scripts/gatehouse/graph.py` (`vendor-marks`' `reads`, one
  line); `docs/specs/code-debt-cleanup.md` (R30's table row, heading status and its first row; R29's table row and the row of § Symptoms 1; R31's row of § Symptoms 7);
  `docs/developer/offline-run.md` § The leg store (what a leg's key reads).
- **Link B:** `scripts/gatehouse/offline_legs.py` (`offline_run`, `equals_main`, `base_entries`);
  `scripts/gatehouse/graph.py` (`_leg_pool_slots`, `asked_kinds`, `query`); `scripts/gate.py` (its last line on an
  empty query); `scripts/gatehouse/declared_extras.py::ci_restated` holds `LEG_STORE` and is read, not edited;
  `docs/developer/offline-run.md` (`:74`'s sentence on `equals-main`'s base).
- **Link C:** `scripts/leg_store.py` (`Stored.lock`, `Stored.file`, `Stored.used`, a new `STORE_HOMES`);
  `scripts/offline_run.py` (`build`'s eviction, `:2738–2757` at
  `2a27988db`, and nothing else in it); `scripts/gate_upkeep.py` (`prune_caches`); `docs/developer/offline-run.md`
  § The leg store.
- **Link D:** `tests/journeys/served_leg.py` (`nested_reads_as_top`'s loop, one line); the docstrings of
  `tests/journeys/conftest.py::otherwise_than_filed` and of `tests/journeys/test_landing.py`'s fact. Nothing else
  in `tests/journeys/`.
- **Link E:** the test file of every phase on its work list; `tests/edges/conftest.py` only where decisions 1–3 move
  a shape two files build; `tests/conftest.py` (the docstring); `tests/CLAUDE.md` § The world and § Budget
  per test where a restated cost or a moved fixture changes a sentence (same commit).
- **The readings:** `docs/operations/gate-readings.md` § The gate and the suite: the R30 lines this chain's readings
  replace (the 12-10 "half the desk's wall is waiting" line goes: 0.95 cpu/wall now).
- **Shared with r30e** (it lands first; rebase onto it, never re-do its renames): `scripts/last_green.py`,
  `scripts/leg_store.py`, `scripts/offline_run.py`, `scripts/gatehouse/offline_legs.py`, `scripts/gatehouse/graph.py`,
  `scripts/gate.py`, `tests/journeys/conftest.py`, `tests/journeys/served_leg.py` (r30e's `:15` import and `:735–736`
  `_L4` lines; yours is `nested_reads_as_top`'s one line), `docs/developer/offline-run.md`,
  `docs/operations/gate-readings.md`. r30e's hand deletion of `legs/walk/` is link C's rule 3 once it lands.
- **Shared with S2** (`scn/r01f`, lands with r01f, before or after you): `scripts/offline_run.py` (its leg row and
  knob; yours is `build` alone), `tests/journeys/served_leg.py` (its new invariant, +33; yours is link D's one line
  in `nested_reads_as_top`), `docs/developer/offline-run.md`. Its `test_served_leg.py` and `complexity_ledger.py`
  hunks are not yours to touch. Where S2 has landed at your base, its leg (`potter/banked-arms`) and fact are in every
  count, and link D's probe (a) runs over its legs too.
- **Shared with r24** (`r24-serve-then-delete`, queued beside r30e): `docs/specs/code-debt-cleanup.md`, its R24 rows
  against your R30 rows; and `scripts/complexity_ledger.py::BASELINE`, which this chain never raises.
- **Never touch:** every file under `promptpotter/` and `webapp/`; what any journey or invariant asserts
  (`served_leg.py::INVARIANTS` and every rule's body but link D's line, every `tests/journeys/test_*.py` but link D's
  docstring); `offline_run.py`'s `Leg` rows, knobs and `leg_table`; every `pipeline.yaml`;
  `promptpotter/assets/behaviour_keys.json`; `landing_key.json`; `tests/world.py` beyond what link D names.

## Proof
- **Per commit:** `python scripts/gate.py --changed` green alone (after link B, a selection of nothing says so and exits 1).
- **The holdout:** `git diff --stat <BASE> HEAD -- tests/journeys scripts/offline_run.py scripts/gatehouse
  scripts/gate.py` shows only the hunks the links name; `git diff --stat <BASE> HEAD -- promptpotter webapp` prints
  nothing; `git diff -U0 <BASE> HEAD -- tests | grep -E "^[-+] *assert"` prints nothing.
- **No fact loses what it holds:**
  - links A–C change no fact and no leg: at the tip, `python scripts/gate.py --against <BASE>` reads every leg
    `UNMOVED`, and the journeys tier is green on the tip's own legs;
  - link D: its probe (a) and (b), at the tip as at `<BASE>`;
  - link E: per changed fact, its falsifying edit (link E's probe), red at the tip as at `<BASE>`.
- **Cheaper overall, never dearer (the operator's bound):** on your box, three cold runs each, census → tip:
  `CI=1 python scripts/gate.py --only pytest` and `--only journeys` (medians, spread, cpu/wall); `--only offline-run`
  then `--only equals-main --against <BASE>~1` with that base unbuilt: equals-main's MB and seconds. Where a median
  does not fall by more than its spread, the report's first line says so.
- **At the tip, once:** the full gate, then `python scripts/gate.py --against <BASE>`.
- **Windows (`common.md`):** a lock is removed only by its holder's builder after its holder released it; no
  symlink; no mtime read as a version.

## Symptoms (in files that are not yours: report each with your number; fix none; items 1 and 7 are the two rows link A files)
1. **R29, the row this chain files** (link A's second ledger hunk, named in its commit body): "**`potter/l4-pin`'s derived digest moves
   with load** (r30d planner, 12-12): the outer ledger files a `cell_beat` per wall-clock interval and the readout
   prints `row N waiting — since HH:MM:SSZ` (`domain/narration.py:484–485`), so three stored homes read 14, 21 and
   21 waiting lines and ledgers of 232, 239 and 239 lines. Root: the offline world's clock drives the beat.
   **Re-test:** two `l4-pin` builds of one tree, one beside a loaded pool, file equal derived digests." Until it
   lands, `equals-main --derived` cannot read `l4-pin`, and R30's second row's `--derived` item waits on it.
2. **R31's first row, a second reading** (no new row): `nested_reads_as_top` reads seven moments per host through the
   outline that hangs every inner round (`hierarchy_subtree.py::_outline_cycle`), 20.6–35.2 s of the journeys'
   session read, nearly all of it on `potter/l4-pin` and the nested entry. The report hands R31's owner the reading;
   its Re-test closes it.
3. **A landing walks each optimizer's import closure** (`landing.py::check_treatment` →
   `optimizer_manifest.py::behaviour_key` → `import_walk.py::import_closure`): one `land` over seven manifests spends
   17.5 s of its fact's 18.9 s (profiled) in 12 behaviour keys over 6 closure walks, compiling 3,622 modules. **R18**
   ("a landing and a deploy wait on nothing they do not read") owns it: the report hands it to R18 with these numbers,
   beside item 4. No ledger hunk.
4. **R18 (`data_root.py`):** `plan_landing` over the 68 roots spends 4.3 s of 26.6 s in `data_root.py::classify`,
   3.9 s of it in `pathlib`'s `relative_to` and `__getitem__` (813,729 `file_kinds.py::matches` calls): a file is
   matched against every row by path parts. A § Nits line for the next owner of `data_root.py`.
5. `walls.json` keeps a check no graph names (`playwright` 223.8 s): `last_green.py`'s walls file is pruned by no
   one. Name it with its fix's file for the next owner of `last_green.py::Walls`; link C prunes entries, not a
   file's rows.
6. `tests/CLAUDE.md` § The world's stated costs (`line` ~1.5 s, `displaced` ~1.0, `origin_forks` ~0.8, `l4_outer`
   ~1.8, `forked` ~3 s in its fixture's line): the desk's fast run reads each at 2–3× its line; link E restates
   or cuts the ones it works.
7. **R31, the row to file** (link A's third ledger hunk, under R31, named in its commit body): "**A read door lands
   and sweeps** (r30d critique, 12-12): `embedded_run.py::answer_read` enters through `enter` (`:57–62`:
   `landing.land_at_entry` + `sweep`), so a journeys read of a stored home (`served_leg.py:240,252,265,686`) written at
   another landing key lands it in place, and an older rev's code then refuses it. `conftest.py::otherwise_than_filed`
   asserts after the write and hides `.cache`. Root: a code move is paid by a writer, never a read. **Re-test:**
   `answer_read` over a home stamped at another landing key leaves its `_tree_digest` equal." The chain's cost
   reading of `enter` (link D) goes in the report beside it.
8. List every further one you meet: a fixture that builds what no fact reads, a helper two files spell, a fact whose
   name no longer says what it asserts.

**Push:** `arc/r30d-<n>`, and `wip/r30d-<n>` after every commit (§ Chains; `<n>` is your chain's). **Report**
(`out/r30d-<n>-report`, `report.md`, your chain's links only, ≤400 words plus the tables): first line, pytest's and journeys' cold
medians census → tip with their spread and cpu/wall, and equals-main's MB with an unbuilt base, census → tip; per
link the probe's output; link E's table (node id, seconds census → tip, the decision taken, the lines changed, for 5
what its walk is made of); the `assert`-diff grep's empty output; facts collected census → tip (equal); the store
listing census → tip; keys: the store re-keyed at links A and C, no repo key; Symptoms with numbers. **For the
lander:** the Re-test on the cloud's 4-core Linux, which decides; the desk's reading beside it (on the mains,
`% Processor Performance` beside each), read against § What the planner measured.
