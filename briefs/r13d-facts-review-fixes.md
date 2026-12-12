# r13d-facts-review-fixes: the review's findings on r13c, fixed on its arc (R13)

## House rules
**Model: Opus.** `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** no wipe, no step,
no key move; **no xdist, no WSL gate**; the co-author line names the model you run as.
**BASE:** `origin/arc/r13c-facts-close` (tip `bf816fc77`) **rebased onto `origin/release/next`**: first
`git checkout -B work origin/arc/r13c-facts-close && git rebase origin/release/next`. Never merge a generated
hunk: on a conflict in `types.generated.ts`, `served_contract.py`, `docs/specs/*.generated.json` or
`complexity_ledger.py::BASELINE`, take release/next's side and regenerate after the rebase
(`PYTHONPATH=. python scripts/build_specs.py`, `scripts/build_ts_types.py`,
`scripts/complexity_ledger.py --rebaseline`). Push to `arc/r13d-facts-review-fixes`: r13c's three commits
rebased, each fix folded into the commit whose link it belongs to (rebuild the commits in order with
`git reset --soft`; no interactive rebase). No fix-of-fix commit reaches the arc.
**WAITS-ON (each false one stops you):** `git grep -q "def arm_bill" -- promptpotter` on your rebased tree;
`git grep -q "def holding_a_landing_to" -- promptpotter/application/jobs/registry.py` (r18b is in your base);
`git grep -c "opened_bank\|partition_bank" -- promptpotter/application/inner/` prints nothing (r23e is in it).
**ROOT (R13):** a served fact is what was filed. **Honest traces binds every fix:** an arm's empty bill is a
MEASURED $0; where the arm may have paid and no line says how much, it serves null.
**Owns:** r13c's file set (`git diff --name-only origin/main...origin/arc/r13c-facts-close`), plus
`promptpotter/connectors/protocol.py:236–237` (one clause) and `CHANGELOG.md` (two lines). Nothing else.

## The fixes (r13c's brief still binds; these are where its arc fell short of the root)

1. **`domain/arm_reading.py` (link 1): no $0 where the arm's own cycles filed the answers it replays.**
   Scenario: an arm sends its whole walk ahead of its first take; a pause, budget stop, crash or refusal lands
   those calls and files their answers (link 2 makes every stop do so); the resume reads each cell back from the
   archive, so every scored line is `cached`, the walk is whole, and where the replies reported no cost no call
   line names the arm. It paid an unknown amount and the arc serves $0. The empty bill is served only where no
   replayed cell's answer was filed by this line's own cycles; read that off the record that already ties an
   answer to its filer (find it: the archive row's filing cycle, or the launch lines the fold holds for the arm;
   name which in the commit body). No new field on disk: if the fact is on no filed line today, stop on the
   green prefix and report it, serving null for that case.
2. **Same def: the verify/bench clause keys on a pass having SENT for the arm**, off the pass's launch lines
   (role verify or bench) the fold already holds, never on a graded reading. A replayed arm whose verify or
   bench pass is in flight, orphaned, or read where `standing is None` serves null, not $0.
3. **One predicate, read by everyone.** Export it from `arm_reading.py` (a property on the reading, or one def);
   `arm_bill` and `tests/journeys/served_leg.py::arm_bills_as_filed` both read it; `replayed()` in
   `served_leg.py:363–367` goes. r29c will read the same def: name it in your report.
4. **`tests/rules/test_arms.py`: the table covers every arm of the predicate.** Verify and bench are two rows;
   rows for `scored == 0`, for `expected` None, for a fresh caught-up cell, for stop-and-resume (fix 1), for a
   pass in flight (fix 2); one row is driven through `ArmReading.served`. Mutation: dropping any one clause of
   the predicate turns a row red; say which row per clause.
5. **`tests/edges/test_closed_rounds.py:156`: the guard `answered[_REFUSED_AFTER - 1] > 0` cannot fail**
   (`scripts/offline_world.py::answered` counts the cell being answered). It reads `> 1`. Add one edge for
   fix 1: stop with calls out, resume, the arm serves null (or its filed bill), never the empty bill.
6. **`application/scoring/turns.py:163–175` (link 2):** a raise from `land` or `bank`, or a second cancel, keeps
   the held stop as its `__context__` (the original pause, refusal or crash stays in the traceback).
   `GeneratorExit` is re-raised before `land` (a coroutine closed with calls out must not await). The comment at
   `:682` says what reaches it now (any raise from `land` or `bank`, not only a second cancel). One rule fact
   per path.
7. **Ledger (`docs/specs/code-debt-cleanup.md`, link 4):** link 3 built nothing, so the moved R29 row's claim 1
   is narrowed to seated walks, as r13c's brief required for that case; its Re-test is reworded to the four
   readings its body names (it cannot go green as "its ledger names it untaken" while the body says
   `UntakenBoughtRecord` has none to name); "Rides with: wave 6 (L4)" is restored. R13 stays DONE at 0 rows
   only if the decided-walk state is unreachable: put the census that shows it (command, count) in the commit
   body, not only "unreachable".
8. **Words:** `connectors/protocol.py:236–237` ("a sent cell is left to land") says what holds now on a cancel
   and in `discard`. `CHANGELOG.md` § Unreleased › Changed gets two plain lines: a round or candidate answered
   wholly from the archive reads $0.00 where it read "no call filed"; a crash or refusal on a connector that
   cannot cancel waits for its open calls before it surfaces.

## Proof
`python scripts/gate.py` whole at your tip; `python scripts/gate.py --against origin/release/next` (say every
leg's verdict; a trace move the fixes cause is named with its reason). `SERVED_CONTRACT` old → new.
`landing_key.json` byte-equal to release/next's (`f07af957b0466967`). Behaviour keys unmoved or named.

## Report (`out/r13d-facts-review-fixes-report`)
First line: done or where you stopped. Then each numbered fix → file, def, fact name, red-before/green-after;
the exported predicate's name; where fix 1 reads the filer from; whether any shipped connector's reply can
report no cost on a paid send (which, by def); +added / −deleted per link; Symptoms.
