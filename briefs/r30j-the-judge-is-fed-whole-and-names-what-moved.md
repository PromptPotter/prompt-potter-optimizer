# r30j: the judge is fed whole, keyed on what it reads, and names only what moved

Root **R30** (`docs/specs/code-debt-cleanup.md` § R30): *the gate and the suite cost only what they guard: a check keys
on the blobs it reads, and a test exists only where the charter admits one.*

This chain closes R30's rows 2 to 10 (row 8 to its open half), and the R29 row that is the same as row 9.
- Row 1, the served cap's unreported part, rides with R29's next chain. It closes here only if link 5's census finds
  a leg that already serves the part; the desk's stored legs keep no served cap's parts, so nothing here settles it.
- **Decisions (12-17):**
  1. The step-homes walk keeps r18e's load, and becomes its own check keyed on the homes and the engine.
  2. The repo names that no format check runs. No prettier dependency is added.

## House rules

`briefs/common.md` and `briefs/RUNNER.md` on `origin/brief/wave-5` bind, with these differences.

1. **This is a judge chain: you are the holdout's author.**
   - You edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py` and `scripts/gatehouse/`. Each
     judge change is its own link, titled `[judge]`. Its commit body names what the judge now asserts or runs that it
     did not.
   - You commit no hunk under `promptpotter/`, and you change no engine behaviour.
   - A rule you add that reads red on the code as it stands is a finding, never something you fix. Leave that leg out
     of the rule's row and report the red as a row to file.
2. **Every link is landable alone, in link order.** The lander lands whatever green prefix exists when r10f lands;
   the rest follows after main. So each link's commit is whole on its own:
   - its probes and docs;
   - its own ledger hunk: it deletes the row it closes whole, or cuts a row it closes in part to its open half, named
     in the commit body (common.md allows it). Header counts are the lander's.
   - No link leans on a later one.
3. **Link 1 stands alone, and its failure stops link 1 alone.**
   - If its proof fails twice, or its event needs an engine hook, ship nothing of it, keep row 9, and go on with
     link 2.
   - Every later link then reads `potter/l4-forked-in-walk` as R29's known flake, outside its UNMOVED requirement,
     and the tip's union says so.
4. **Prove each link with `gate.py --against <the previous link's sha>`.**
   - `equals-main` finds that commit's entries in the clone's leg store, where its own proof filed them, and builds
     only what is missing (`offline-run.md` § Proving parity).
   - The tip's proof is `gate.py --against <BASE>`: `base_entries` builds the base's entries in its own worktree.
     This replaces common.md's home form.
5. **The store key.** Editing `scripts/offline_run.py` or `scripts/offline_world.py` rebuilds every entry: links 1,
   3, 6, 7, 8, 11 and 12. Links 2, 4, 5, 9 and 10 rebuild none.
   - A rebuild took ~140 s on the desk (`gate-readings.md`, 12-16), so about 20 minutes across the chain, plus link
     1's ten forced builds (~25 minutes).
   - Builds cost time, never money.
6. **BASE is green first.** Run `python scripts/gate.py --only offline-run`, then `python -m pytest tests/journeys -q`,
   both at `<BASE>` before link 1. A red there stops the chain: a red base judges nothing.
7. **Push `wip/r30j` every ~20 minutes** of work, as `RUNNER.md` says.

**Data (operator, 2026-12-17):** "its fine if any data is gone. we want a clean beautiful codebase." This chain moves
no landing key and writes no step.

## Sequencing

- **BASE: `origin/release/next`** at or after `e18698ae4`, where r16g, r18e and r13g have all landed.
- **WAITS-ON, by content** (any false: stop, build nothing). `git grep -c <pat> <rev> -- <path>` prints
  `<rev>:<path>:N`; read N.
  - `git grep -c "def parts_sum" <BASE> -- promptpotter/domain/spend.py` prints 1 (r16g).
  - `git grep -c "parts at no known price" <BASE> -- tests/journeys/served_leg.py` prints 1 (r16g's judge hunk).
  - `git grep -c "def walked_and_read" <BASE> -- promptpotter/application/maintenance/landing.py` prints 1 (r18e).
  - `git ls-tree --name-only <BASE> tests/edges/step_homes/b0e83590be3fab42` prints the path (r13g's home).
- **Not landed** (any true: stop):
  - `git grep -c "POBB_RACES" <BASE> -- scripts/offline_run.py` prints nothing;
  - `git ls-tree --name-only <BASE> tests/journeys/test_served_presses.py` prints nothing.
- **Runs beside r10f.**
  - r10f's base is `origin/scn/r10f` (`e80a8ae5a`): release/next `e18698ae4` plus h10f's one-line hunk, which drops
    the `"candidate_idx"` pick in `LEDGER["llm_call"]` (`scripts/offline_run.py:3003`).
  - No def you edit holds that line.
- **The stop names live ids only.** If any of r10f's `origin/wip/r10f`, `origin/arc/r10f`, `origin/arc/r10f-2` or
  `origin/scn/r10f` holds a hunk in a def § Owns names, stop. Check each by def:
  `git diff <BASE>...origin/<b> -- <judge paths>`, then read which def each hunk sits in. h10f's `LEDGER` line is the
  one exception.
  - Never sweep every branch: landed chains are squashed, so their old branches still show judge hunks.
- **A chain landing after a prefix of yours** reads its `--against` on this chain's comparer, which names each hash by
  its content (link 11). Each one's lander re-reads its tip there.

## The rows (R30 at `e18698ae4`; each re-test as you will run it)

| # | row (bold title in the ledger) | link | re-test |
|---|---|---|---|
| 9 | A leg's pause lands on a timer (with R29's "Where `potter/l4-forked-in-walk` pauses is timing") | 1 | under the gate's own load, five forced builds at `<BASE>` differ (desk: 118 and 120 inner requests), and five at link 1 agree; `git grep -c "asyncio.sleep(0)" -- scripts/offline_run.py` falls by the watcher's count |
| 6 | equals-main prints a moved entry's first 300 characters | 2 | a request and a derived entry moved past their 300th character print the differing span |
| 2 | A judge's cost has no guard: a leg kept for a world switch, two spend clauses no leg feeds, the served presses outside `INVARIANTS` | 3, 4, 5 | each link's probes |
| 3 | `banked` holds three engine verdicts as builder raises (a fourth, `_rounds_are_the_folds`, joins it) | 6 | `banked` raises only on its three script checks; `git grep -cE "_rounds_are_the_folds\|def outside_the_fence" -- scripts/offline_run.py` prints nothing |
| 4 | The grader's call is answered beside `ByCallIdentity`, uncaptured | 7, 8 | `potter/capped-graded/requests/` holds the grader's requests, named by content, and `--against` reads them; `run_one` holds no knob's branch |
| 7 | A web file can drift from prettier and no check says so | 9 | `gate.py --only doc-claims` reds on a `"prettier"` key added to `webapp/package.json` |
| 8 | The step-homes walk grows with every home and step | 10 | narrowed, not closed: an edit outside the walk's key keeps its green, and an edit to a home or the engine reruns it |
| 5 | A canon's hash label is its order of first appearance | 11 | a 16-hex value added early in a derived file moves only its own entry under `--against` |
| 10 | equals-main leaves a leg's export out of its trace | 12 | a value moved in a capo leg's `export.json` reads moved under `--against`: `dropped-replayed`'s second campaign and `interrupted-twice` included |
| 1, if fed | The judge holds no served cap's unreported or set-aside part (R29's next chain's) | 5 | the edge fact deleted; the invariant red on a falsifying edit of the unreported part |

## Owns (the file set)

- **Judge, `scripts/offline_run.py`:**
  - `pausing_inside_l4_round`, `run_l4_forked`, and a new `says` wrapper beside `dropped_once` (link 1);
  - `run_one`, `RUN_KNOBS`, `leg_flags`, `run_child_leg`, `EVEN`, `POBB_RACES`, `leg_table`;
  - `banked`, `outside_the_fence`, `_rounds_are_the_folds`, the engine raises of `run_dropped_replayed`;
  - `Canon`, `extract`, `derived_files`, `BehaviourTrace.derived`, `file_derived`.
- **Judge, `scripts/offline_world.py`:** `graded_correct`, `ByCallIdentity`, and `FakeBackend`'s `even`, `formless`
  and `_said`. `_acted` and `_asker` are read unchanged.
- **Judge, `tests/journeys/`:**
  - `served_leg.py`: `ServedLeg`, `round_bills_as_filed`, `row_spend_is_its_own_filed_bill`, `FiledSends`,
    `arm_bills_as_filed`, `served_cap_is_its_books_count` (row 1 only), `INVARIANTS` and the new rules;
  - `test_served_leg.py`, which gains `_held` facts;
  - `test_served_presses.py` and `test_resumed_tail.py`, both deleted.
- **Judge, `scripts/gatehouse/`:** `offline_legs.py` (`_first`, `_legs`, `_traces` at its callers `:99` and `:157`,
  `moved_against`), `graph.py` (`CHECKS`), and `python_tools.py` (`pytest`, `moved_tests`).
- **Suite:**
  - `tests/edges/test_step_homes.py`, run by its own check;
  - `tests/edges/test_admission_holds.py::test_the_served_spend_cap_reads_the_count_its_books_stop_reads`, deleted
    only if link 5 feeds row 1.
- **Holders by grep at `e18698ae4`, so none is missed:**
  - `run_one`: `offline_run.py:2412, 2418, 3882-3895, 3987`, and `tests/CLAUDE.md:98`, which names "`run_one`'s
    knobs" as the place a missing scenario goes. That line takes the new shape.
  - `graded_correct`: `offline_run.py:108, 338, 862, 883`, and `offline-run.md:58`.
  - `outside_the_fence`: `offline_run.py:1215`, and `offline-run.md:84`.
  - `_rounds_are_the_folds`: its one caller, `offline_run.py:1218`.
  - `Canon`: `offline_run.py:2750, 2850, 3087, 3140, 3195, 3289, 3299`, `offline-run.md:90`, and
    `gate-readings.md:192-193`.
  - `file_derived` and `derived_files`: `offline_run.py:1240, 1262, 1272, 3988`, `offline-run.md:90`, and
    `last_green.py:41-44`, whose "beside its run" comment link 12 rewords.
  - `pausing_inside_l4_round`: `offline_run.py:2026`; and `offline-run.md:78`, the leg's pause wording.
  - `ByCallIdentity`'s call identity: `offline-run.md:105`, which link 7 extends to the grader.
  - `moved_tests`: `tests/CLAUDE.md:134`.
  - `pending_steps`: `tests/CLAUDE.md:142`, and `test_step_homes.py`.
- **Docs:**
  - `docs/developer/offline-run.md`: `:50`, `:58`, `:78`, `:84`, `:90` and `:105`;
  - `docs/methods/candidate-elimination.md:33`;
  - `tests/CLAUDE.md`: `:98`, `:134`, § Step homes, and § Budget per test;
  - `webapp/CLAUDE.md` § Build + run;
  - `docs/operations/gate-readings.md`: `:192-193`, and the step-homes check's wall and `mb`;
  - `scripts/last_green.py`: the `:41-44` comment only.
- **Read-only:** all of `promptpotter/`, every step home, and `webapp/` code. Also the roadmap, the CHANGELOG and the
  ledger's header counts, which are the lander's.

## Symptoms (read at `cc3603e8f`; the files they cite are unchanged at `e18698ae4`)

1. `pausing_inside_l4_round` (`offline_run.py:1954`) polls with `asyncio.sleep(0)` and reads the disk.
   - On the desk, `potter/l4-forked-in-walk` moved 2 of 118 and 2 of 120 inner requests on trees that differ only in
     `steps.py`, which no leg reads.
   - r10c, r02c, r14b and r21b saw the same (R29's row). r21b found isolated builds stable: the flake shows under
     the gate's pool.
2. `_first` (`offline_legs.py:298-300`) prints `entry[:300]`. A trace's moved `requests` print only `requests (k of
   n)` (`trace_moved`), never a file or a span.
3. `FakeBackend.even` (`offline_world.py:874-876, 973`) is set only for `capo-pobb/a-a`. `FakeBackend.formless`
   (`:877-879, 992`) is set by nothing in `scripts/` or `tests/`: its last setter went with the suite cut
   `6e2eb83bb`. So `_said`'s `buried` branch (`:883-889`) is dead.
4. `served_leg.py` spells `leg.stores.root.projects_root.parent.parent` 21 times. `test_served_presses.py` holds 2
   facts in 116 lines, and `test_resumed_tail.py` 2 facts in 67 lines. Both legs hold a data root in the store.
5. Both `≥` clauses read `read == "unread"` (`served_leg.py:411, 446`).
   - r16g counted unread bills at 35 on `potter/capped-unmeasured` (zero-token lines), 56 plus 39 with tokens on
     `potter/arms-unread`, and 1 on `capo/interrupted-twice`. None of these legs is in `_BILLED`.
   - Rules already run on every data root (`INVARIANTS` rows only say who must be stored), so the `≥` may already
     be fed. The comments at `:1708` and `:1711` still say "No leg feeds".
   - `FiledSends.unknown`'s one writer is `steps.py::_arm_unknown`.
6. `banked` (`:1142-1227`) raises seven ways.
   - Script checks: an end its leg did not declare (`:1154`); an arm searched beside its prompt (`:1163`); and
     inner campaigns sharing a cell (`:1201`), which is the trace's own precondition, since `decisions["inner"]`
     and the estimator key's `inner_half` are keyed by cell.
   - Engine verdicts: a manual launch that sent or serves bench cells (`:1189-1194`); a bank row outside the fence
     (`:1215`); and `_rounds_are_the_folds` (`:1217`, `:3318`), which reads the engine's fold against the
     engine-written round files.
   - Across the file, `offline_run.py` holds 64 `raise SystemExit`. `run_dropped_replayed` raises engine verdicts
     too: "the replaying campaign sent an optimizer call" (`:2214`) and "ended {reason}" (`:2216`).
7. `graded_correct` (`offline_world.py:259-273`) answers the grader before `ByCallIdentity` sees the call, so nothing
   captures it and `llm_calls` never counts it. The rubric carries the row's question unfenced on purpose:
   `simpleqa.py:9` says "Verbatim `openai/simple-evals/simpleqa_eval.py::GRADER_TEMPLATE`, quirks included: never fix
   it", and `:127` is `rubric.format(question=question, …)`.
8. Judges send no seed, so a text call's name would be `asker.turn`, which counts arrivals.
9. `run_one` scores C901 23 against `max-complexity = 23`, with 32 knobs besides `out` laid inline. `run_child_leg`
   scores 21 and `run_legs` 18.
10. Hash labels on `potter/forked-drifted`, by field:
    - content: `sample_key` (14 per cycle), `demo_pool.keys[]` (10), `sp_hash`, `cell_set.id`, an arm's `key`/`arm`;
    - digests of code: `treatment.manifest`, `treatment.behaviour`, `treatment.prompt_hashes.*` (4).
    One `Canon` per cycle labels them across `dashboard.json`, `export.json`, `index.json` and the round files, so a
    new value in one file renumbers the others.
    - r10f's brief files a different R29 row: `Canon` masks every 32-hex value as `<id>`, because `llm_call` mints
      uuid4 call ids. Its root is the world minting its own ids. Link 11 leaves that masking alone.
11. `file_derived` (`:3991-4000`) files derived values only beside a `trace.json`, and `BehaviourTrace.derived` reads
    only the trace's served campaign. In the desk's store:
    - several data roots hold more than one campaign: `capo/dropped-replayed`, `potter/criteria`,
      `potter/l4-replayed`, `potter/rebased`, `potter/arms-unread`, `capo/gated`, `controlled/data` (5),
      `controlled-bare` (3) and `controlled-refused` (2);
    - some hold no trace: `capo/interrupted`, `capo/interrupted-twice` and `capo/gated`;
    - some traces sit beside a data root they do not hold: `potter/criteria/halved`, `potter/arms-unread/arm-*` and
      `controlled/arm-*`.
12. The step-homes walk, measured on the desk (Windows, one cold process, nine homes then, two walks each): steps
    5.19 s, plan 1.29 s, copy 0.18 s, imports 2.1 s.
    - There are ten homes at `e18698ae4` (r13g added `b0e83590be3fab42`).
    - `landing.py` imports 350 of the package's 440 modules.
    - The ledger's 1.67 s is r18e's in-suite figure.
13. Prettier is no dependency: it is not in `webapp/package.json`, the lockfile or the eslint config, and there is no
    config file.

## The links

### Link 1 [judge: scenario; store key; designed move on one leg]. A leg's pause lands on an event the world orders (row 9)

- **The re-test first, at `<BASE>`, under the gate's own load.** Run this five times, each a forced rebuild of every
  leg in the gate's one pool, so this leg builds beside all the others:
  `rm -rf .gate_cache/legs && python scripts/gate.py --only offline-run`
  - After each run, print `len(inner_requests)`, `len(requests)` and `stable_hash(inner_requests)` from
    `.gate_cache/legs/full/potter/<entry>/potter/l4-forked-in-walk/trace.json`.
  - The re-test fails at base when two of the five differ. Stop at the first spread.
  - If all five agree, say so: the structural probe below then carries the row.
- **The mechanism: no engine hook.** A `says` wrapper in `offline_run.py`, beside `dropped_once` and of its kind, laid
  by `run_l4_forked` when `pause_in_walk` is set.
  - The world answers every LLM send through `says` (`FakeLLM.reply`, `offline_world.py:204-219`), and an awaitable
    answer holds its sender.
  - The wrapper runs the press through `offline_world.py::_acted` inside an answer, so the run's loop waits while it
    acts.
- **The event, by identity, never arrival.**
  - Round N's inner cells are known from what the outer filed for that round, as `inner_cell` keys each (seat
    benchmark, `run_seed`, overlay), never from how many sends arrive.
  - The wrapper holds each of those cells' first send (asker by `_asker()`, node and turn named) until every one has
    arrived, then presses the pause once, then answers each.
  - So when the press lands, no sibling is in flight: each is parked inside a named answer.
  - If a round-N cell can wait on a sibling's end (a seat pool narrower than the round), this barrier would never
    open. Choose instead an event at which no sibling of round N is in flight, and say what bounds the others.
- **Where it files.**
  - The press files on the outer hop, with the outer's stores, never on the inner `RunScope` that `_acted`'s copied
    context carries. Print the outer ledger line it wrote.
  - Confirm the held send is answered on the run's loop thread (the async transport, `offline_world.py:1278`), so
    `_acted` holds that loop.
- **Deleted:** `pausing_inside_l4_round`'s loop. `inside_walk`, the builder's own check, stays. `offline-run.md:78`
  names the event.
- **Proof:**
  - The same five forced builds at the link read one count and one hash.
  - `git grep -c "asyncio.sleep(0)" -- scripts/offline_run.py` falls by the watcher's count.
  - `--against <BASE>`: only `potter/l4-forked-in-walk` may move, in any trace field and any derived file, printed.
    Every other leg reads `UNMOVED; derived UNMOVED`.
  - `--digests` are equal and `behaviour_keys.json` is unchanged: the leg is no key's input.
- **Link-scoped stop** (house rule 3): the five link builds differ, or the event needs a hook in `promptpotter/`.
  Ship nothing of this link, keep the row, and go on.

### Link 2 [judge: gatehouse; check key only]. equals-main prints the span that differs (row 6)

- **One printer, for a moved derived entry and for a moved request file.**
  - It trims the head and tail the two sides share, keeping a stated few characters of context. It prints the
    differing middle with its offset, cut at a stated bound.
  - `_first`'s `[:300]` goes.
  - Under a trace whose `requests` or `inner_requests` moved, it prints each moved file's span. It reads both sides'
    `requests/`: this tree's leg and the base's store entry. It names the first few, then counts the rest.
- **Proof:** on a copy of one stored entry, edit one request file's body past its 400th character, and one derived
  value's long leaf past its 300th. `moved_against` prints both spans with their offsets.
- **Keys:** none. No entry rebuilds: `offline_legs.py` is no leg's source.

### Link 3 [judge: world; store key]. A world switch no leg sets goes, and with it the leg kept for one (row 2, its first clause)

- **Census first (printed).** List every attribute `FakeBackend`, `ByCallIdentity` and `Router` set to a default and
  read in a branch, with its setters outside `scripts/offline_world.py`.
  - At writing, two have no leg: `even` (set only for `capo-pobb/a-a`) and `formless` (set by nothing).
  - Any other switch the census finds with no setter goes in this link, named.
- **Deleted:**
  - In `offline_run.py`: `EVEN`, `POBB_RACES` and their comment (`:519-522`), `run_one`'s `even` (`:840`),
    `harness.backend.even = even` (`:892`), and the `leg_table` row with its `if` (`:3678-3679`).
  - In `offline_world.py`: `self.even`, `self.formless` and their comments. `:973` reads
    `self.SKILL.get(tag, 1 + draw("skill", tag) % 9)`. `:992`'s `buried`, and `_said`'s `buried` branch and
    parameter.
  - In `offline-run.md`: the `a-a/` row (`:50`).
  - In `candidate-elimination.md:33`: the backticked `capo-pobb/a-a` becomes plain words. The finding and its date
    stay.
- **Probes:**
  - `git grep -nwE "EVEN|POBB_RACES|even|formless|buried" -- scripts tests docs/developer docs/methods
    ':!tests/edges/step_homes'` prints only other meanings. Print them (r30h counted `scripts/build_ts_types.py`,
    now `:149`, and `tests/rules/test_estimator.py`).
  - `git grep -cw "a-a" -- scripts docs/developer docs/methods` prints nothing.
  - `git grep -cE '"--even"|even: bool' -- scripts/offline_run.py` prints nothing.
  - Print `[f for f, _ in leg_flags()]` before and after: only `--even` is gone.
- **Proof:**
  - `--against <link 2>`: `capo-pobb/a-a` reads `gone`, and every other leg `UNMOVED; derived UNMOVED`.
  - `--digests` are equal, and `behaviour_keys.json` is unchanged.
  - Stop-if: any other leg's decisions or requests move. The switch was read by more than its leg.

### Link 4 [judge: rules; no rebuild]. The served presses and the resumed tail are rules of `INVARIANTS`; both modules go (row 2, its third clause)

- **One leg directory.** `ServedLeg` names its leg's directory once, as one property: the workspace its data root
  stands in. The 21 sites that spell `leg.stores.root.projects_root.parent.parent` read it.
- **The rules.**
  - h24d's two facts in `test_served_presses.py` and h24e's two in `test_resumed_tail.py` become four rules in
    `served_leg.py`, each `(leg: ServedLeg) -> Iterator[str]`.
  - Each reads `offline_run.py::leg_read` off the leg directory, yields its module's `wrong` lines clause for clause,
    and yields nothing on any other leg.
  - Their helpers move with them. Each module's "held vacuously" line stays its first rule's guard.
  - Each rule gets its `INVARIANTS` row and its `_held` fact in `test_served_leg.py`, named as its module named it.
- **Nothing in the clauses changes:** none is added, dropped or reworded.
- **Probes:**
  - `git ls-files tests/journeys/test_served_presses.py tests/journeys/test_resumed_tail.py` lists two files before,
    none after.
  - `git grep -c "projects_root.parent.parent" -- tests/journeys/served_leg.py`: 21 → 1.
  - `test_facts` is unchanged, and `test_lines` falls.
- **Proof:**
  - `gate.py --only journeys` is green.
  - Two throwaways, uncommitted, each turn its rule's `_held` red with the module's own line: h24d's falsifier (the
    fork press returns the ask's `start` uncut), and one of h24e's.
- **Stop-if:** `Legs.roots()` yields no data root for either leg.

### Link 5 [judge: clauses; no rebuild]. Each clause no leg fed is fed and named, or names its one writer (row 2, its second clause; row 1 if fed)

- **Census first (printed, no commit).**
  - Over every data root (`journeys/conftest.py::Legs.roots`, as `otherwise_than_filed` reads each), print per root:
    - the bills that read `unread`, split into a token sent or not;
    - the cycles whose `spend_metered` `billed_usd_text` starts `≥`;
    - the rows whose Spend reads `≥`;
    - the rounds in `FiledSends.unknown`;
    - the served usd cap's `count.unreported` and `count.set_aside`, read as `served_cap_is_its_books_count` reads
      them (row 1).
  - Expected: `potter/capped-unmeasured` and `potter/arms-unread` feed the `≥`, and nothing feeds `unknown`. R16
    reads `capped-unmeasured` as "up to $0.675 more unreported" on its tree row.
- **`≥`, in both clauses (`round_bills_as_filed`, `row_spend_is_its_own_filed_bill`).**
  - Each leg the census names joins both rules' rows as its own entry, never in `_BILLED`, which other rules share.
  - Each rule yields a `held vacuously` line where that leg files no unread bill.
  - The comment at `:1708` goes.
  - Proof: a throwaway inverting the clause's test turns each fact red on that leg, by name.
  - Stop-if: a joined leg reds on another clause of the rule. It leaves that row, and the red is a row to file.
- **`unknown` (`FiledSends.unknown`): KEEP.**
  - Its one writer is a landing step, `steps.py::_arm_unknown`. A leg runs today's code, so no leg feeds it.
  - The comment at `:1711` names that writer instead of "none sends one".
  - Stop-if: the census finds a root that feeds it. That leg joins `arm_bills_as_filed`'s row, and the report names
    the writer.
- **Row 1, closed here only if fed.**
  - Where a one-cycle root serves a nonzero `unreported` or `set_aside`, that leg joins
    `served_cap_is_its_books_count`'s row as its own entry, with a `held vacuously` guard. The edge fact
    `test_admission_holds.py::test_the_served_spend_cap_reads_the_count_its_books_stop_reads` is deleted.
  - Proof: a throwaway that drops the unreported part from the rule's sum turns its `_held` red.
  - Where no root serves either part, row 1 stays R29's next chain's, with the census figure added to its text.
- **Probes:** `git grep -c "No leg feeds" -- tests/journeys/served_leg.py`: 2 → 0.
- **Proof:** `gate.py --only journeys` is green.

### Link 6 [judge: rules + builder; store key]. A builder checks its script; a rule judges the engine (row 3)

- **Census first (printed).** List every `raise`/`assert` in `offline_run.py` (64 `raise SystemExit` at writing) and
  class each:
  - *script*: it fires on what the leg's script laid, or on what the builder cannot build on;
  - *engine*: it fires on what the engine filed or served.
- **What this link takes.** Every engine verdict that reads only filed facts:
  - in `banked`: a manual launch's bench cells (`:1189-1194`), the fence (`:1215`) and `_rounds_are_the_folds`;
  - in `run_dropped_replayed`: `:2214` and `:2216`, if they read filed facts;
  - any other the census finds.
  An engine verdict reading a value no filed fact holds (for example, the bench state a manual launch served before
  its held-out command) stays where it is, and the report names what would file it, as a row under R30.
- **What stays in `banked`:** its three script checks: the end, the arm beside its prompt, and the inner-share
  raise. The trace cannot be built on a shared cell, and moving that check would reshape the trace and move B.
- **Each verdict taken becomes a rule** in `served_leg.py`.
  - It reads filed facts only: ledgers read raw, the capture under the leg directory's `requests/` (link 4's
    property), and the bank rows (`synthetic_rows`, or the leg's archive).
  - The folds rule compares each cycle's `round_closed` lines, read raw, with its `rounds/*.json` `at_offset`, never
    `read_line`: an invariant never compares two folds (`offline-run.md:86`).
  - The fence rule reads the optimizers' requests, as `outside_the_fence`'s docstring says ("wherever an optimizer
    quotes it").
  - Its `INVARIANTS` row names who must be stored:
    - the manual launch: the manual-launch legs, `rebased` among them (`run_rebasing:1294`);
    - the fence and the folds: every leg.
  - A leg that never passed through `banked` (interrupted, gated, terminal) and reds a widened rule is left out by
    house rule 1, and reported.
  - Each rule gets a `_held` fact. `test_facts` rises by the rules added, and the commit body names each one's loss.
  - `outside_the_fence` moves into the rule that calls it. `offline-run.md:84` points at the rule.
- **Proof:**
  - `gate.py --only journeys` is green.
  - One throwaway falsifier per rule turns its `_held` red. For example, quote a bank row outside the fence in a
    copied request, or stamp a round file at an offset no `round_closed` line holds.
  - `--against <link 5>`: every leg `UNMOVED; derived UNMOVED`.
- **Re-test:**
  - Print the count of `raise SystemExit` in `banked`'s body (expected 3).
  - `git grep -cE "_rounds_are_the_folds|def outside_the_fence" -- scripts/offline_run.py` prints nothing.

### Link 7 [judge: world door; store key; designed move on one leg]. The grader is a row of `ByCallIdentity`, captured as every call is (row 4, its first half)

- **The change.**
  - `graded_correct` goes, and so does `run_one`'s `says = graded_correct(...)` line.
  - `ByCallIdentity` tells a `simpleqa` grader's call by its prompt's head, the rubric up to `{question}`, as
    `prefixes` tells a node's template.
  - There is one "whose call is this", `_text_node`, and no second.
  - The grader's row is laid only where the run lays the judge.
- **Named by content.** Judges send no seed, so the grader's call is keyed by its question (a stable hash of it),
  never by its turn, which counts arrivals.
- **Answered as before.** The answer is the rubric's CORRECT letter, in the reply shape `graded_correct` gave (bare
  text, `completion`'s default id). It is counted and captured as every call. If a filed line carries the reply's id,
  name it in the designed move.
- **The fence exempts the grader, by name.** The SimpleQA rubric carries the row's question unfenced on purpose: it is
  the published template, verbatim and never edited (`simpleqa.py:9`, `:127`). A judge is a measurement, not an
  optimizer quoting a row. So link 6's fence rule skips the grader's node, named in its docstring.
- **Docs:** `offline-run.md:58` and `:105`, and the comment at `offline_run.py:338`, name the grader's row.
- **Designed move:**
  - `--against <link 6>`: `potter/capped-graded` alone moves. It gains the grader's node in
    `decisions.harness.llm_calls`, and `requests (k of n)`, k being the grader's requests (print k).
  - Its served invariants stay green, the fence included, and its derived reads UNMOVED.
  - `behaviour_keys.json` is unchanged.
- **Proof:** two cold builds of the leg at the link read it UNMOVED, request names included.
- **Re-test:** list the grader's request files in `potter/capped-graded/requests/`, and print the line `--against`
  names.
- **Stop-if:** any other leg's requests move.

### Link 8 [judge: builder; store key; no move]. Each of `run_one`'s knobs lays itself (row 4, its second half)

- **The shape.**
  - The knobs are one frozen dataclass: each field holds its default and its docstring line. `framing`, which
    `run_controlled` passes (`:2412`), is a field like the rest.
  - Its lays are methods by target: the campaign config, the world (`Harness`: llm, backend, router), the acts pressed
    during the run, and the resume's own (`edit_definition`, `refuse_in_bench`, `diverge`).
  - The two cross-knob refusals (`--heal` with `--heal-cut`; `--edit-definition` without `--pause-after`) move to its
    `__post_init__`.
  - `run_one(optimizer, workspace, *, rounds, rows, out, knobs)` calls each lay. `RUN_KNOBS`, `leg_flags` and
    `run_child_leg` read the dataclass's fields, its one spelling.
  - The pause-and-resume sequence stays in `run_one`: it is the run's order, not a knob's lay.
- **Proof:**
  - `--against <link 7>`: every leg `UNMOVED; derived UNMOVED`.
  - Print `leg_flags()` (each flag and its kwargs) and each `leg_table()` row's argv before and after: identical.
  - Print `ruff check --select C901 --config 'lint.mccabe.max-complexity=10' scripts/offline_run.py` before and
    after: `run_one`'s score falls, and it holds no knob's `if`.
- **Stop-if:** a knob whose lay needs the run's mid-flight state outside these targets stays in `run_one`, named with
  its reason.

### Link 9 [doc]. The repo names that no format check runs (row 7)

- `webapp/CLAUDE.md` § Build + run gains one line. The gate checks no format: eslint's rules are the only style
  `--web` holds, prettier is no dependency, and a chain reflows no line it does not own.
- Beside it goes the probe `<!-- probe: git grep -cE "prettier" -- webapp/package.json == 0 -->`. doc-claims reads
  every `*.md`, and `webapp/CLAUDE.md` already carries such probes.
- `EvidenceDetail.tsx` is untouched.
- **Re-test:** `gate.py --only doc-claims` is green, and a throwaway `"prettier"` key in `webapp/package.json` turns it
  red.

### Link 10 [judge: suite + gatehouse; no rebuild]. The step-homes walk is a check keyed on what it reads (row 8, narrowed)

- **Why narrowed, not closed.**
  - The fact proves the translators: no refusal, a second walk that counts nothing and moves no byte, and every
    translator biting.
  - It also proves the walked root loads (`walked_and_read` → `plan_landing`). That half reads the engine:
    `landing.py` imports 350 of the package's 440 modules.
  - r18e landed the load on purpose ("a home lands by the plan land-data runs"), and decision 1 keeps it. So an
    engine edit still reruns the walk, and the row's root ("redone only when its bytes or a step it walks moves")
    stays open.
- **The check.** `graph.py` gains `step-homes`.
  - It runs `pytest tests/edges/test_step_homes.py` through the suite's runner in `python_tools.py`.
  - It takes `platform_job="suite"`, so Windows CI still walks it: its long-form copy exists for MAX_PATH.
  - It takes `tier="edit"`, and an `mb` measured with `gate.py --only step-homes` and recorded in `gate-readings.md`.
  - Its cache is the gate's own: `last_green.py::LastGreen`, under its key in `greens.json`. No second cache.
- **Its key, narrowest first.**
  - **First try:** run it with `pytest -p no:cacheprovider --noconftest`, the fact entering its own home (it asks
    only for `tmp_path`). If the walk passes so, its reads are `tests/edges/step_homes/`, `*ENGINE_RUNTIME`, the test
    file and `python_tools.py`.
  - **Otherwise:** its reads are `tests/edges/step_homes/`, `*ENGINE_RUNTIME`, and `code()` of the test file, both
    conftests above it and `python_tools.py`. At `cc3603e8f` that closure was 25 files, `offline_run.py`,
    `offline_world.py`, `tests/world.py`, `tests/factories.py` and four `tests/edges/*_world.py` among them.
  - Print the closure you ship.
- **The suite's check leaves the walk out:**
  - its reads gain `-tests/edges/step_homes/` and `-tests/edges/test_step_homes.py`;
  - its run passes `--ignore=tests/edges/test_step_homes.py`;
  - `moved_tests` never selects it, and `tests/CLAUDE.md:134` says so.
- **`tests/CLAUDE.md`:**
  - § Step homes: the walk runs as the gate's `step-homes` check.
  - § Budget per test exempts it: its wall is `gate-readings.md`'s, not the 2 s per test.
- **The gain, stated as the key gives it:** an edit outside the printed reads keeps the walk's green: docs, webapp,
  other tests, and scripts outside the closure. An edit to a home or the engine reruns it, as today, and so do this
  chain's own links that edit a file in the closure.
- **Proof:**
  - At `<BASE>`: `python -m pytest tests/edges/test_step_homes.py -q --durations=1`, and the gate's total wall for
    one engine edit, `gate.py --changed` after a one-line engine docstring edit. Print both.
  - At the tip, each printed:
    - `gate.py --only step-homes` runs, then reads kept on a second run;
    - an uncommitted edit to a file outside the printed reads, named, keeps it;
    - an edit to one home's byte reruns it;
    - a throwaway translator that writes on its second walk turns it red;
    - `gate.py --only pytest` collects one fact fewer than at `<BASE>`;
    - the gate's total wall for the same engine edit.
  - `--against <link 9>`: every leg `UNMOVED; derived UNMOVED`.

### Link 11 [judge: canon; store key; designed derived move]. A hash in a derived file reads as its content (row 5)

- **Census first (printed, no commit).** Over one stored entry's legs, list each derived field holding a 16-hex
  value, with the def that computes it, and class it:
  - (i) a hash of filed decided content (symptom 10's content fields);
  - (ii) a digest of code or of a key: the treatment digests, a behaviour key, an optimizer prompt's hash, or the cell
    estimator inside an instrument id;
  - (iii) a hash over material two builds of one tree do not share.
- **The decision.**
  - `derived_files`' canon reads a class-(i) hash as itself.
  - It reads a class-(ii) digest by the name this tree's own table gives it: `digests()`' `treatment:<name>` and
    `estimator`, `BehaviourKeys.held()`'s keys, and each optimizer prompt's hash by its node. Those moves are
    `--digests`' and the behaviour keys' to report.
  - `Canon` keeps ids and cycles. The 32-hex `<id>` masking (symptom 10) stays as it is.
  - The trace's hash labels stay by first appearance, byte for byte. They move out of `Canon` into `extract`'s own
    pass, because the behaviour keys hash the trace and are read across platforms.
- **Proof:**
  1. `--digests` are equal, `behaviour_keys.json` is unchanged, and every trace verdict reads `UNMOVED`.
  2. `--against <link 10>`: derived moves only in entries whose base side reads `<hash N>`. Check this with a
     throwaway residual script over `moved_entries`' output, and print the counts per leg.
  3. Two cold builds of one tree read every leg's derived UNMOVED.
  4. A throwaway that moves a hashed default no decision reads (T moves) leaves every derived file UNMOVED.
  5. The row's re-test, on a copied entry.
- **Stop-if:** a class-(iii) value, or a class-(ii) digest no table here computes. Report it by field and def; never
  relabel it by order.

### Link 12 [judge: builder + gatehouse; store key; designed derived move]. Every campaign a leg ran is filed once and compared (row 10)

- **Filed once.**
  - A campaign a trace serves keeps its derived values beside that trace, as today. This includes the traces beside a
    data root they do not hold (`potter/criteria/halved`, `potter/arms-unread/arm-*`, `controlled/arm-*`).
  - A campaign no trace serves is filed under the leg directory that holds its data root, labelled by its mint order
    among that root's unserved campaigns.
  - So each campaign is compared exactly once. `BehaviourTrace.derived` folds into `file_derived`, which walks every
    data root at any depth, outside a run's data root.
- **Compared.**
  - `offline_legs.py::_legs`/`_traces` and `moved_against` list a leg by `DERIVED` as well as `TRACE`.
  - A leg holding derived values and no trace reads its derived verdict alone. Trace verdicts are unchanged.
  - The `(trace.parent / DERIVED)` read is guarded on both sides.
  - `offline-run.md:90` and `last_green.py:41-44` say so.
- **Designed move, at `--against <link 11>`:**
  - each data root with no trace at base reads `no base`, which is red. Print the list: at writing
    `capo/interrupted`, `capo/interrupted-twice` and `capo/gated`.
  - each leg whose data root holds a campaign no trace serves reads those campaigns as cycles one side lacks. Print
    the list: symptom 11's multi-campaign roots.
  - every other leg reads `derived UNMOVED`.
- **Re-test:** a throwaway, uncommitted, moves one value in a capo `export.json`. `--against` this link's commit reads
  it moved on `capo/dropped-replayed`'s second campaign and on `capo/interrupted-twice`.
- **Stop-if:** a leg's label set differs between two cold builds of one tree.

## The keys

- **L, T, P, B: none.** No step, no hashed default, no served shape. `behaviour_keys.json` is unchanged (proven at
  links 1, 3, 7 and 11).
- **The store key** moves at links 1, 3, 6, 7, 8, 11 and 12.
- **The tip, `--against <BASE>`, is red by design and nothing else:**
  - `potter/l4-forked-in-walk`: any trace field and any derived file (link 1; also the known flake if link 1 shipped
    nothing);
  - `capo-pobb/a-a`: `gone` (link 3);
  - `potter/capped-graded`: `decisions.harness.llm_calls` and `requests (k of n)` (link 7);
  - derived, on every leg holding a hash: entries that read `<hash N>` at base (link 11);
  - `no base` on each data root untraced at base, and the unserved campaigns of each multi-campaign root (link 12).
  - Print a residual script's count per class. An entry in no class is a failed proof.
- **A shorter prefix** lands with the classes of its own links only.

## Lander's checks

- `git diff --stat <BASE> <arc> -- promptpotter` prints nothing.
- The tip's union is exactly § The keys' classes, for the prefix being landed.
- **The prefix.** Land the green prefix that exists when r10f lands, alone in its compared range: no other landing
  shares that `--against` range. The rest follows after main. A chain landing after it has its tip re-read on the new
  comparer.
- `CHANGELOG.md`: no line. Nothing a user sees moves.
- **`docs/specs/code-debt-cleanup.md`.** Each link deleted or cut its own row. The lander:
  - checks each hunk against the link that made it;
  - sets R30's header: "r30j, 12-1x: a judge part is fed and listed once, a check keys on what it reads, equals-main
    names only what moved". It states the rows left standing: row 8's open half, row 1 unless link 5 fed it, and any
    the report files. `test_lines`, `test_facts` and the dashboard table's D 1 R30 line follow;
  - checks row 8's open half reads: "the step-homes walk reruns on every engine edit (it is the gate's own
    `step-homes` check, out of the suite's key and budget, r30j); root: a home's walk is redone only when its bytes or
    a step it walks moves, which needs the load out of the walk (kept 12-17)";
  - checks row 3's closing names four verdicts, `_rounds_are_the_folds` among them;
  - **R29:** only if link 1 shipped, deletes the row "Where `potter/l4-forked-in-walk` pauses is timing" (count 5 →
    4), and reads R29's stale "next: r29c" as "next: none briefed". Its dashboard line follows.
- **Generated files:** regenerate `BASELINE` (`complexity_ledger.py`) and any other generated file named in the report.

## Report (`out/r30j-report`, common.md's form)

- Per link: the commit, +added/−deleted under `promptpotter/` and in test code, and `test_lines`/`test_facts` before →
  after.
- The censuses (links 3, 5, 6 and 11) in appendices.
- Link 1's ten trace readings.
- Link 10's closure, walls and `mb`.
- The residual per class at the tip.
- Rows closed; rows to file, each with its root; and Symptoms (`file:line`, symptom, suspected root), including every
  smell you met in an owned file and fixed.
