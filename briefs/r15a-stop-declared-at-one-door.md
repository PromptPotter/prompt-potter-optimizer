# r15a-stop-declared-at-one-door: a pass hands back one stop channel, and a launch's refusal has one home, its job's END line, whole, the cycle's stop keeping its words only

## House rules
**Model: Sonnet.** **BASE: <BASE>**, the release/next tip after r22 landed. Every `file:line` and count below was read at
`20fab4728`: recount each at your base, and cite ledger rows by their bold title. `briefs/common.md` binds you; where it
differs, this brief wins. **It differs:** you file NO ledger row and no "rows to file": what you cannot close stops that
link on a pushed green prefix and is said in the report, under R15.
**NOT LANDED:** `git log --oneline --grep "r15a" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r15a-stop-declared-at-one-door <BASE>`; if
`origin/wip/r15a-stop-declared-at-one-door` exists, continue from it (common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you, saying which):**
- r22 landed: `git log --oneline --grep "r22" origin/release/next` prints its landing commit.
- `git grep -c "elif isinstance(ended, PotterError)" -- promptpotter/application/jobs/registry.py` prints 1 and
  `git grep -c "refusal=jobs.refusal(job)" -- promptpotter/application/command_reading.py` prints 1 (both stay 1: this
  chain deletes neither, see link 2).
- **No landing key moves in this chain** (no filed shape changes; the stop's new words are a string): `landing_key.json`'s
  `key` at your tip equals your base's. `SERVED_CONTRACT` moves once, at link 5 (a served field's description).

**ROOT (R15):** a stop is declared at one door and owns its cut (ledger § R15, `code-debt-cleanup.md:229-263`).
**ROWS IT DISSOLVES:** (1) **A pass's kept cut is said in two places and can be dropped** (links 1 and 4, whole).
(2) **A spend halt after a round's arms are measured closes no election** (link 4, struck as closed at base or landed,
by the legs of link 3). (3) **"Rounds budget reached" beside "2 of 8"** (link 5). (4) **A declared stop's refusal is
filed twice**: DECIDED the other way than the row's root (link 2: the END line owns the refusal's code whole, the stop its
words; no stop line carries a job or command id, so the stop cannot own the code without a time join); the row is MOVED,
not struck: one sentence added to R01's bullet **A job's ending holds Control's refusal**. (5) the fork note under §
Forks left to the operator ("R15, a run's budget is read live") loses its owed re-test: an existing fact already is it
(§ Proof).
**ROWS THAT STAND (R15 stays OPEN), each with its reason in § Not in this chain:** **`StopOutcome.SUCCESS` names two
facts** and **A ceiling stop cannot name the raise that lets a resume send**.
**FILE SET (every file the chain may edit; any other holder is cut, one line under "rows to file"; three cuts stop it):**
link 1: `promptpotter/application/scoring/search_point_scorer.py`, `promptpotter/application/runner/measure.py`,
`promptpotter/application/bench/line.py`, `promptpotter/application/bench/held_out.py`,
`promptpotter/application/initialization/scoring_scope.py`.
link 2 (words only, no code def changes): `promptpotter/domain/records/box.py` (the `JobEnded` docstring only; R01's open
row "A job's ending holds Control's refusal" owns the file's typing, this chain touches that one docstring, and on a
conflict takes R01's file and re-says the sentence), `promptpotter/application/jobs/registry.py` (docstrings of `release`
and `_end` only), `promptpotter/application/command_reading.py` (the `LaunchStanding` and `_on_cycle` docstrings only),
`promptpotter/application/CLAUDE.md` (line 64); docs: `docs/specs/code-debt-cleanup.md` (§ R15, and R01's one bullet
named above), `docs/specs/roadmap.md` (the R15 fork's Re-test line only).
link 3 (two legs): `scripts/offline_run.py` (`leg_table` rows, and the levi/gepa constant beside `CAPPED`),
`tests/journeys/served_leg.py` (the two legs added to `_PRESSED`, `_BILLED` and `stop_as_declared`'s rows),
`docs/developer/offline-run.md` (the table row beside `potter/capped/`, line 54).
link 4 (one keep input, `elects_partial` deleted): `promptpotter/domain/pass_kinds.py` (PANEL's row),
`promptpotter/application/scoring/search_point_scorer.py`, `promptpotter/application/scoring/turns.py` (only if (a)'s held
fix lands), `promptpotter/application/runner/measure.py`, `promptpotter/application/bench/node_context.py`,
`promptpotter/application/bench/held_out.py`, `promptpotter/application/optimizer_contract.py`,
`promptpotter/application/origin.py`, `promptpotter/application/optimizers/{capo,gepa,levi,potter}/members.py`,
`examples/optimizer-plugin/example_optimizer/members.py`, `tests/rules/test_election.py` (line 151's stub attribute
only), `docs/methods/candidate-elimination.md` (line 176's `Selector.elects_partial` clause).
link 5 ("2 of 8"): `promptpotter/application/runner/loop.py`, `promptpotter/domain/dashboard_rows.py` (`CapReading.armed`'s
description), generated: `promptpotter/presentation/api/served_contract.py`, `webapp/lib/api/types.generated.ts`,
`docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json` (and any other file
`scripts/build_specs.py` / `scripts/build_ts_types.py` rewrite).
**THE BAR:** readability first; where the tree contradicts a decision below, stop that link on the green prefix and say
which, never redesign. **No paid call, nothing that calls a provider.**

## Proof, tests and legs
- **No link adds a test function.** Link 1 is a pure type move, proven by its probes and `gate.py --changed`. Link 2
  moves no code and no data: it is proven by its probes (words) and `gate.py --against <BASE>` showing nothing moved.
  Links 3-5 are proven by the two new legs and `test_campaign_ceiling.py:42-46` (see each). The charter
  (`tests/CLAUDE.md` § When a test exists) admits no fact for any: nothing is lost silently, a leg is no test function.
- **Comparison points for `gate.py --against`:** link 3's tip is the point link 4 and link 5 are compared against (the new
  legs exist there; they have no counterpart at `<BASE>`, so they read as ADDED at link 3 and nothing else moves).
- **R15's owed re-test (a budget raised mid-round, and which round reads it) is met by a fact that stands:**
  `tests/edges/test_campaign_ceiling.py::test_a_mid_run_ceiling_reaches_the_running_book_and_the_loop` raises and lifts
  each cap mid-run and asserts the running book, `pause_round` and `session.run_budget().rounds` read it (lines 52-90);
  the loop reads the round cap at every iteration (`runner/loop.py:61`, `cap = cycle.session.run_budget().rounds`, before
  each `enter_round`), so a raise binds at the next round's entry, and the money axes bind at the next send (the book reads
  its share live). `potter/capped` proves the lowering inside a round. The chain adds no raise leg. Edit the roadmap's R15
  fork bullet: replace "**Re-test:** a fact that raises the budget mid-round and states which round reads the new value."
  with that fact's name and "the next round's entry reads the round cap, the next send the money caps".
- **Re-tests run at `20fab4728` (state again at your base):** (1) one keep input: prints TWO
  (`search_point_scorer.py:77` `keep_cut=keep_cut or row.keeps`; `measure.py:171`'s `keep_cut=selector.elects_partial`);
  no caller discards `.end`: `git grep -nE "\)\.end$" -- promptpotter/application/runner/measure.py` prints 1
  (`measure.py:334`, the one reader) and the two callers that read neither channel are `node_context.py:184` and
  `held_out.py:311`, both on kinds whose row has `keeps` False (`pass_kinds.py:66-69,91-100`), where a cut raises.
  (2) a capped levi/gepa round's election line: by the OFFLINE legs of link 3 (no paid run). (3) `git grep -n "is
  StopReason.NOTHING_KEPT" -- promptpotter` prints 1 (`domain/phases.py:820`). (4) a resume raised by the amount a stop
  names: no leg resumes a capped run (only `potter`'s `CAPPED` at `:2691`, resumed by none), so not runnable. (5) the
  card's count and its stop reason: link 5. (6) `_end`'s `elif isinstance(ended, PotterError)` branch (`registry.py:357`)
  prints 1 and STAYS: the row's re-test is replaced by the decision of link 2.
- **At the tip:** the full gate, then `gate.py --against <BASE>`: the landing key, every behaviour key, built-in
  fingerprint, estimator, `WORLD` and treatment digest UNMOVED; `SERVED_CONTRACT` moved (old → new, named); every
  existing leg's round decisions and requests UNMOVED except what links 4 and 5 name; the two new legs ADDED. Say each
  leg's verdict in the report.

## Symptoms (at `20fab4728`)
1. **Two stop channels on one pass.** `search_point_scorer.py:28-34`: `DrivenPass(walks, end: PhaseEnd, halt: BaseException
   | None)`; a kept cut is `end.stop` and also the returned `halt` (`:87` `DrivenPass(walks, end, end.stop)`), a caught
   stop is `halt` alone with `end` an empty `PhaseEnd(None, {})` (`:86`). One caller reads `.end`
   (`measure.py:324-334`, `).end` unpacked to `cut, caught`), three read `.halt` (`bench/line.py:467`,
   `bench/held_out.py:236`, `initialization/scoring_scope.py:106`), three read neither (`node_context.py:184`,
   `held_out.py:311`, `line.py` through `OnePass.drive` for non-keeping kinds). A reader picks the channel it remembers.
2. **Four docs say the opposite of the code on who files a launch's refusal.** `opening.py:63-70`: `Opening._end`
   declares the cycle's stop from `run_end(exc)` as words only, `RunPhaseRecord.stop(end.reason, cause=end.cause,
   detail=end.detail)`; then `registry.py:357-359`
   ```
   elif isinstance(ended, PotterError):
       # The refusal that stamped its cycle's stop: the stop keeps its words, this line its code and details.
       said = Refusal.of(ended)
   ```
   files the code, details, acts and notes on `JobEnded.refusal`, and `command_reading.py:117`
   (`refusal=jobs.refusal(job))` beside the stop it just read) serves THAT, with `RunState.refused_with`
   (`run_state.py:119`, `holders.py::unsaid_ending`) and `machine_status.py:198`, `quota.py:148`: one home, read from one
   place by every reader. The words say otherwise: `JobEnded`'s docstring "*refusal* is the ending no run of it declared"
   (`domain/records/box.py:85`), `LaunchStanding`'s "where it ended on no stop of its cycle" (`command_reading.py:74-76`),
   `release`'s "A raise no cycle's stop declares ... is filed on its ended line" (`registry.py:339`) and
   `application/CLAUDE.md:64` "every ending its run does not declare is filed there". The ledger row calls the
   code the defect ("filed twice", root "the stop owns its refusal whole"); the tree is read the other way in § Link 2.
3. **The stop carries no key to pair with its job.** `Ended`/`Paused` (`domain/records/run_phase.py:30-44`) carry
   `detail: str` only and `RunPhaseRecord` (`:63`) no job or command id (`git grep -n "job_id\|command_id" --
   promptpotter/domain/records/run_phase.py` prints nothing); `run_stop_record(session, end, job_id=...)`
   (`session.py:220`) takes the job's id only to read its claim's share and never files it. The only pairing a reader has
   is time (`command_reading.py:114`, `stop.at >= job.created_at`).

## Owns (def, every holder counted at `20fab4728`)
- `DrivenPass` (`search_point_scorer.py:28`): holders `drive_pass` (`:54`), `line.py:15,101` (`OnePass.drive`),
  `scoring_scope.py:28,99` (`diagnostic_pass`): 4 files; fields `.walks`, `.end` (1 reader: `measure.py:334`), `.halt` (3
  readers), `.only` (4 callers: `held_out.py:234,311`, `node_context.py:184`, `line.py:467`). `PhaseEnd`
  (`turns.py:96`): holders `turns.py` (def, `run_walks` `:139`, `phase_exit` `:182,193,198`) and `search_point_scorer.py:10,33,86`;
  it STAYS, `run_walks`' own return, and is not edited.
- Link 2 edits no def, only words. The refusal's one home, with every reader of it (all unedited): `JobEnded.refusal`
  (`box.py:84`, filed by `JobRegistry._end`, `registry.py:347`, whose callers are `release` `:344` and `:226`, `:263`,
  `:478`; `release` is called at `:234`); `Job.refusal` folded from it by `box.py::moved`; `holders.py::unsaid_ending`
  (`:90`, read by `JobRegistry.refusal` `registry.py:362` and `run_state.py:119`, which fills `RunState.refused_with`, read at `domain/hierarchy.py:145` and the
  webapp's `useRunControl.ts:77`); `jobs.refusal(` readers `command_reading.py:117,118,207`, `machine_status.py:198`,
  `quota.py:148`. The stop's words: `RunPhaseRecord.stop` (`run_phase.py:63`), `Opening._end` (`opening.py:63-70`),
  `run_stop_record` (`session.py:220`): unedited.

## Link 1 · One stop channel on a pass
**Wrong (at base):** Symptom 1.
**The decision:** `DrivenPass` becomes `DrivenPass(walks: dict[K, Walk | None], caught: Mapping[ArmKey, Sequence[GradedCell]],
stop: BaseException | None)`. `stop` is what `halt` was (the cut a keeping pass kept, or the run stop it ended short on,
which its caller raises or grades); `caught` is `end.caught`. DELETE the `end` and `halt` fields (and `PhaseEnd` as a field
type there); `drive_pass` builds `DrivenPass(walks, end.caught, end.stop)` on the normal return and
`DrivenPass(walks, {}, halt)` in the `except` (so `:86`'s empty `PhaseEnd(None, {})` goes). `run_walks` and `PhaseEnd` are
unchanged. Readers re-point: `measure.py:324-334` becomes `driven = await drive_pass(...)` then
`cut, caught = driven.stop, driven.caught`; if the type checker rejects `BaseException | None` where
`_walk_population`/`MeasuredRound.cut` say `StopLoop | None`, narrow at that one reader with `assert cut is None or
isinstance(cut, StopLoop)` (the PANEL row keeps only a budget cut, a `StopLoop`); never add a second field; `line.py:467`, `held_out.py:236`,
`scoring_scope.py:106` read `.stop` where they read `.halt`. `DrivenPass`'s docstring says: its walks, the cells its race
caught, and the stop it ended on. Delete `search_point_scorer.py:10`'s `PhaseEnd` import where it is no longer used
there (`drive_pass` reads `end.stop` and `end.caught` off `run_walks`' return without naming the type). Delete nothing else; `keep_cut` and `row.keeps` are untouched (§ Not in this chain).
**Holders:** the 5 files above; run `git grep -nw "DrivenPass" -- promptpotter docs tests scripts` at your base, count it,
and name each hit in the commit.
**Probes (before → after):** `git grep -nE "\.halt\b|halt: BaseException" -- promptpotter` 4 → 0; `git grep -nE "\)\.end$"
-- promptpotter/application/runner/measure.py` 1 → 0; `git grep -n "PhaseEnd(None, {})" -- promptpotter` 1 → 0;
`git grep -nE "driven\.stop|\.stop, driven|driven\.caught" -- promptpotter` 0 → the re-pointed readers.
**Parity:** engine-internal: CLI, `/potter-run`, `embedded_run.py`, REST and webapp all reach a pass through the one
`drive_pass`; none touches the type.
**Keys:** none moves (no filed shape; `gate.py --against` shows every leg's decisions and requests unmoved).
**Ledger:** strike nothing yet; link 4 strikes the kept-cut row. Its first half (two channels, a dropped `.end`) is closed
here by `DrivenPass(walks, caught, stop)`.

## Link 2 · A launch's refusal has one home, its job's END line, whole; the cycle's stop keeps its words
**Wrong (at base):** Symptoms 2, 3. The ledger row's root ("the stop owns its refusal whole, the END line names only what
no stop declared") is REFUSED, for the reasons read at `20fab4728`: (a) the stop line carries no job or command id
(Symptom 3), so an old END line's refusal cannot be moved onto its exact stop without pairing the box log and the ledger
by time, a join; (b) without that move an old stop reads `refusal: null` and old END copies stand, so any reader of the
new home needs `stop.refusal or jobs.refusal(job)`, a fallback chain reading two shapes (`CLAUDE.md` § Non-negotiables);
(c) a typed discriminator on the END line is a new `JobEnded` shape in R01's file, whose open row ("A job's ending holds
Control's refusal") already plans that line to carry the refusal's code; a stop typed by Control's `Refusal` would put
Control's module in the cycle ledger, the Host-side file, the opposite way. The END home needs no join, no step, and
loses nothing: every reader already reads it (Owns).
**The decision:** the END line is the ONE home of a launch's refusal (code, details, acts, notes), for every ending its
job's own raise was a `PotterError`, a declared stop's included; the cycle's stop keeps the words only (`detail`, which
`stop_as_declared` compares). NO code def moves: `registry.py::_end`'s `elif isinstance(ended, PotterError)` branch,
`command_reading.py:117`'s `refusal=jobs.refusal(job)` and `opening.py`'s `RunPhaseRecord.stop(...)` STAY as filed. The
four sentences of Symptom 2 become true, each edited in place:
- `box.py:85`, `JobEnded`'s docstring: "Its release; *refusal* is the refusal its job's raise was, whole, a run's declared
  stop (which keeps its words) included, and the ending no run of it declared, *undone* what its exit could not do ..."
  (keep the rest of the sentence).
- `command_reading.py:74-76`, `LaunchStanding`'s docstring: "... and the refusal its END line filed, whole
  (`JobEnded.refusal`), where it was one: a stop of its cycle files its words only." Its `_on_cycle` docstring
  (`:99-103`): "its end filed or not, it reads as its cycle's stop since its launch, the refusal beside it that its END line
  filed, else ..." (the existing comment at `:116`, "as its END line filed it: the stop's words keep no code", stays).
- `registry.py:339`, `release`'s docstring: "A raise past its START and while its job holds (an interrupt there a launch
  stopped on request, `_withdrawn`, is none) is a refusal filed whole on its ended line beside the stop its cycle declares
  (`stops`); one no cycle's stop declares (before its START, past its producer) is its ended line's alone ...", so no reader
  finds it released unsaid (`run_state.py::derive_run_state`), beside what its exit could not do (*undone*)." Keep the
  docstring's final clause. `_end`'s own comment (`:358`) already states this and stays.
- `application/CLAUDE.md:64`: replace the clause "every ending its run does not declare is filed there" with "every refusal
  that ended a launch is filed there whole, a declared stop's included (its cycle's stop keeps its words)".
Symptom 4 is no defect under this home (the END line keeps the raise a failed declare would have lost) and is dropped.
**Holders:** the four files above (one docstring or sentence each), by `git grep -nw "refusal" -- <file>` at your base.
Nothing served, filed or hashed moves.
**Probes (before → after):** `git grep -c "the ending no run of it declared" -- promptpotter/domain/records/box.py` 1 → 0;
`git grep -c "where it ended on no stop of its cycle" -- promptpotter/application/command_reading.py` 1 → 0;
`git grep -c "every ending its run does not declare" -- promptpotter/application/CLAUDE.md` 1 → 0;
`git grep -c "elif isinstance(ended, PotterError)" -- promptpotter/application/jobs/registry.py` 1 → 1 and
`git grep -c "refusal=jobs.refusal(job)" -- promptpotter/application/command_reading.py` 1 → 1 (the code stands);
`gate.py --against <BASE>` reports every key, `SERVED_CONTRACT` and every leg unmoved (the proof no code moved).
**Parity:** every entry point already reads a launch's ending through `command_reading.py::read_command` (CLI `task`,
`/potter-run`, REST `GET .../commands/{id}`, the host's task, the webapp's task card) and `RunState.refused_with`; none
spells the rule.
**Keys:** none moves, no step.
**Ledger:** MOVE **A declared stop's refusal is filed twice** out of R15 into R01's bullet **A job's ending holds
Control's refusal** as one added sentence: "The stop keeps the words that serve the cycle's readers; the refusal's code is
the END line's alone (no stop line carries a job or command id, so the stop cannot own the code without a time join);
this root removes the doubled words." Delete the R15 bullet. Edit the fork note's re-test line in `roadmap.md` (§ Proof).
The R15 heading's row count is set by link 5's ledger line, once.

## Link 3 · The strict electors' capped legs
**Wrong (at base):** no leg caps levi or gepa: the one `CAPPED` row is `Leg("potter", CAPPED, capped, ...)`
(`scripts/offline_run.py:2691`, built at `:2674` inside `potter_legs`, after `if not potter: return table`), so link 4's
claims about a strict elector's cut have no proof. `CAPPED_AFTER_ARMS = "capped-after-arms"` is a new constant beside
`CAPPED` (`git grep -nw CAPPED_AFTER_ARMS` prints nothing at base).
**The decision:** `capping` (`:848`) reaches any optimizer's walk: it reads `backend.sent`, `current_round()`, the leg's
ledger and `require_spend_book`, never a potter name; `--cap-in-walk` sets `harness.backend.lag` and `--cell-usd` bills
any backend cell (`:660,668`); `run_one` takes both for every optimizer. So add, in `leg_table`'s per-`name` loop, for
`name in STRICT_ELECTORS` (a new tuple `("levi", "gepa")` beside `CAPPED`; `git grep -nw STRICT_ELECTORS` prints nothing at
base): `Leg(name, CAPPED, (*warmly, "--press", f"--cell-usd={CELL_USD}", f"--cap-in-walk={pause_after + 1}"), "a cap lowered
under calls out")`, the same knobs as `:2674`. The cap lands inside a walk of round 2 (the unwound-strict-round shape, link
4 (b)). For link 4 (a), a second row `Leg(name, CAPPED_AFTER_ARMS, (...), "a cap landed after a round's last arm is measured")`
whose knob `--cap-after-arms=N` makes `capping` ask on the first answer of round N from which every arm of that round has
its decided `ArmRecord` in `leg_ledger` (`record_type == "arm"`, the round's `proposed` count from its `round_entered`
line): read both record shapes in the ledger before writing it; if the ledger does not name a round's proposed arms before
its close, STOP this row and say exactly what is missing (link 4 (a) then lands its held fix unproven by that leg, said in
the report). Rows in `served_leg.py`: add `(name, CAPPED)` for both optimizers to `_PRESSED`, `_BILLED` and
`stop_as_declared`'s legs, spelled as the file spells `FULL` (import the optimizer constants where it imports them, else
the strings), and `docs/developer/offline-run.md` gets one table row for each new directory beside line 54.
**Holders:** `git grep -nw "CAPPED" -- scripts tests docs` (the row table, `_PRESSED`, `_BILLED`, the `stop_as_declared`
row, `tests/journeys/test_spend.py:8,25` which reads potter's alone and is NOT edited), counted at your base.
**Probes:** `Leg(name, CAPPED` rows 1 → 3; the two legs RUN green under `gate.py` (their `INVARIANTS` rows: a rule none of
whose legs the store holds fails, so a mis-spelled row reds).
**Parity:** offline legs only.
**Keys:** no existing leg moves; no key.
**Ledger:** none. **Gate time:** name each new leg's build seconds from the gate's own per-leg timing, beside
`potter/capped`'s at the same run (the report states the gate's added wall seconds as that measured sum, no estimate).

## Link 4 · One keep input: the pass kind owns "keeps a cut"; a spend halt after the arms closes its election
**Wrong (at base):** `search_point_scorer.py:77` `keep_cut=keep_cut or row.keeps` and `measure.py:171`
`keep_cut=selector.elects_partial` (two inputs for one fact); `Selector.elects_partial` (`optimizer_contract.py:883`) is
read at that one site (`git grep -nw elects_partial` hits: the def, `origin.py:65`, four `members.py`, the example plugin,
`tests/rules/test_election.py:151`, one doc sentence).
**The decision:** PANEL's row in `pass_kinds.py:67` gains `keeps=True`. DELETE `drive_pass`'s `keep_cut` parameter, its
docstring clause, `_walk_population`'s `keep_cut` parameter (`measure.py:259,328`) and `measure.py:171`'s argument;
`drive_pass` passes `keep_cut=row.keeps`. DELETE `Selector.elects_partial` from `optimizer_contract.py:883`, `origin.py:65`,
`{capo,gepa,levi,potter}/members.py`, the example plugin, `tests/rules/test_election.py:151`'s stub attribute and the
clause in `docs/methods/candidate-elimination.md:176` (the panel gate alone says whether a cut round is elected on).
A kept cut on a PANEL pass is read by `measure_population` as `MeasuredRound.cut`, as for a partial elector today; for a
strict elector `panel_gate` strict then unwinds it, so read `measure_population`'s `cut` consumers and the gate before
you edit and stop the link on the green prefix, saying which line, if a strict elector's kept cut is read as a closed
round (it must unwind). `node_context.py:184` and `held_out.py:311` read neither channel; where their role can be PANEL a
kept stop would be dropped: each raises it, `if (stop := driven.stop) is not None: raise stop`, after link 1's field.
**The move is intended:** an unwound strict round files different lines (`turns.py::keep_cut` closes each undecided walk
`BUDGET`, where an unkept cut filed none). The legs whose decisions move are `levi/capped` and `gepa/capped` (and
`.../capped-after-arms` where link 3 added it), compared with link 3's tip; every other leg is UNMOVED. Equals-main (the
tip of main with these legs) reads RED on exactly those legs, no other: say each in the report; any other leg red stops
the link.
**(a) A spend halt after a round's arms are measured closes no election.** Read the `capped-after-arms` legs' ledger for the
round the cap landed after: if its `round_closed` record (with its SELECTED or HELD ending, `optimizer_contract.py:942`,
`optimizers/potter/election.py:111`) is filed at the tip of link 3 (BEFORE this link's edit), the bullet is closed at
base: strike it, naming the leg as the proof. If it is NOT filed, land the row's held fix in `turns.py::run_walks` (a
cut kept once every walk is decided, `phase_exit`'s `stop` returned with the walks' decisions whole), proven by the same
leg now filing the round's election line; the leg is RED at link 3's tip for that reason and green after. If link 3 could
not build that leg, the bullet stands, named so in the report.
**Holders:** `git grep -nw "keep_cut\|elects_partial\|drive_pass" -- promptpotter tests examples docs` at your base, each
named in the commit.
**Probes (before → after):** `git grep -n "keep_cut or row.keeps"` 1 → 0; `git grep -n "keep_cut=selector.elects_partial"`
1 → 0; `git grep -nw "elects_partial" -- promptpotter tests examples docs` 10 → 0 (recount at base); `git grep -n "keeps=True"
-- promptpotter/domain/pass_kinds.py` 2 → 3.
**Parity:** engine-internal: every entry point's round runs through `measure_population`.
**Keys:** none (a ledger line's shape does not move; its presence on a cut round does, named above).
**Ledger:** strike **A pass's kept cut is said in two places and can be dropped** (the first half closed by link 1);
strike **A spend halt after a round's arms are measured closes no election** (closed at base, or landed, by the rule above).
**CHANGELOG (owed, `### Changed`, plain words for a plugin author):** an optimizer plugin's selector no longer
declares `elects_partial`; whether a pass keeps a cut is its pass kind's (`domain/pass_kinds.py`), so a plugin that set
it removes the line. The example plugin (`examples/optimizer-plugin/example_optimizer/members.py:87`) is edited in this
link. If (a) landed the `run_walks` fix, add one line a user reads: a run halted on its spend cap after a round's arms were
measured now closes that round's election.

## Link 5 · The stop names the cap it hit; the card's cap is the next launch's
**Wrong (at base):** `runner/loop.py:61-63` ends `RunEnd(StopReason.ROUNDS_BUDGET)` on `clean_rounds >= cap` with
`cap = cycle.session.run_budget().rounds`, the cap the run was admitted at, and no words; the card reads the next launch's
cap (`served_dashboard.py:790` through `bench/fork.py::next_launch_limits`, `"the caps as they bind now"`), served as
`CapReading.armed` ("The cap that binds", `dashboard_rows.py`). One stopped cycle reads "Rounds budget reached" beside
the card's "1 of 3" (`tests/edges/test_campaign_ceiling.py:42-46`: admitted at 1, config 3).
**The decision:** the admitted cap is already on disk (`RUN_LIMITS`, the folded wiring `session.run_budget()` reads), so
the words DERIVE from it: no new field, no key, no step. `loop.py:63` becomes `return RunEnd(StopReason.ROUNDS_BUDGET,
detail=f"{clean_rounds} of {cap} rounds, the cap this run was admitted at")` (both numbers are what the loop
compared; `kept_end` keeps a detail it wraps). The card's count stays the next launch's cap (12-11: a budget binds as it
stands now): `CapReading.armed`'s `Field(description=...)` says "The cap the NEXT launch binds at (the running launch's own
while one runs); null is no cap." and `used`'s unchanged. Run `python scripts/build_specs.py` and `python
scripts/build_ts_types.py`: `SERVED_CONTRACT` moves (the schema text), the landing key does not (`git diff <BASE> --
promptpotter/infrastructure/landing_key.json` empty).
**Holders:** `git grep -nw "ROUNDS_BUDGET" -- promptpotter tests scripts` at your base (the loop's one `RunEnd`, the info
row, `tests/edges/test_campaign_ceiling.py:36,46`, `tests/factories.py:610`: a detail the tests do not compare); every
leg whose run ends on its rounds cap now files a stop detail where it filed none: named in the report as the only move.
**Probes:** `git grep -n "RunEnd(StopReason.ROUNDS_BUDGET)" -- promptpotter` 1 → 0; the existing
`test_campaign_ceiling.py:42-46` case reads the stop's detail `1 of 1 rounds, ...` beside `limits.budget.rounds == 1`
(read it by hand in the report; no new test); `gate.py --against` names each moved leg's stop detail.
**Parity:** every entry point reads the stop through `run_state` and the card through `served_dashboard`.
**Keys:** `SERVED_CONTRACT` moves (old → new, named); no landing key, no step.
**Ledger:** strike **"Rounds budget reached" beside "2 of 8"**; re-count the R15 heading: 6 → 2 rows stand (`StopOutcome.
SUCCESS`, the ceiling stop); the heading's `keys:` cell stays.
**CHANGELOG (owed, `### Changed`):** a run that stops on its rounds cap now says which cap it hit ("1 of 1 rounds, the
cap this run was admitted at"), and the run-limits card's rounds cap is the one the next launch binds at.

## Not in this chain (each with its reason)
- **`StopOutcome.SUCCESS` names two facts**: its Re-test prints 1 and its own trigger ("once a second stop needs that
  shape") is unmet: `git grep -n "NOTHING_KEPT" -- promptpotter` lists only `domain/phases.py` (the enum, its row `:524`, the
  one tone exception `:820`) and `application/run_stop.py::kept_end` (`:106`), the only constructor. Standing, no link.
- **A ceiling stop cannot name the raise that lets a resume send**: the number to name is a prediction (what a resumed
  round's first sends HOLD, `l1_critique` and `l1_generate` bounds before any cell), which `run_end`'s own docstring
  (`run_stop.py:67-72`) already declines to file ("a ceiling stop names no raise"), and the unobserved is unknown, never a
  bound. No offline leg resumes a capped run and raises it. Stands, owner [U]; the design question is what an honest stop
  files here, not a missing field.
- `JobEnded`/`Job.refusal`'s typing by a Control module (§ R01 row "A job's ending holds Control's refusal"): R01's chain
  owns `domain/records/box.py`, `domain/job.py`, `infrastructure/holders.py`; this chain edits one docstring of the first
  (link 2) and nothing else of them.
- `machine_status.py:198` and `quota.py:148` read `jobs.refusal(job)`, the END line's home: they read what they read at
  base (a job ended on a declared refusal still lists), no edit.

## Shared with running chains
Filled by the orchestrator.

## Report
First line, a checklist answering each owed proof: links 1-5's probes ran / not; `gate.py --changed` per link ran / not;
`gate.py --against` (link 3's tip for links 4-5, `<BASE>` for 1-3) ran / not; link 4 (a): which branch (struck as closed
at base, or the held fix landed, or stands) and the leg's election line; link 4 (b): the legs red against link 3's tip;
and any owed proof not run, with why (Re-test (4), a resume raised by a stop's amount, is named not runnable). Then, each
with its command: `git grep` before/after for every probe above; the landing key (equal) and `SERVED_CONTRACT` old → new;
`gate.py --against`'s verdict per leg; the two new legs' build seconds beside `potter/capped`'s; lines as +added /
−deleted per link; the rows to file, if any (none expected).
