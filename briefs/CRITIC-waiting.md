# CRITIC-waiting: build slice A alone, with six repairs; drop the shape of B

Read at `d2137b2f11` (`pp-fold`, clean) and at `982d75b170`, where the two patches were made. All work was in scratch copies under
`S` = `critic-waiting/`. Paths below are under `promptpotter/` unless they say otherwise.
"Ran" means a script or tool gave it. "Read" means I read the code and ran nothing.

## 1. Verdict

- **Build A.** It repairs the word the operator met on air: the header says "Paused" while calls still run.
- **Drop B.** Its own stop rule is met (section 4), and it shows untrue sentences in ordinary cases (section 5).
- **Two of the three faults behind B need no new object.** "Run wedged" over a healthy call and "heartbeats only" over a run that stopped beating are one bad rule in
  `infrastructure/run_state.py::_graded`. Deleting the rule closes both: +23/−52 (section 3).
- What then stays open of B: why a pause takes long (the provider) is said in the speed panel and the chat, not at the top. See item 5 in section 6.

## 2. The counts

`git diff --shortstat` in the scratch copy, after `ruff check` and `ruff format`; mypy is `python -m mypy promptpotter scripts tests`. Generated files are in no count.

| What | Tree | Files | + | − | Net | mypy |
|---|---|---|---|---|---|---|
| A as drafted | 982d75b170 | 7 | 45 | 102 | −57 | clean |
| Whole as drafted | 982d75b170 | 29 | 382 | 507 | −125 | **5 errors in 4 files** |
| A carried over | d2137b2f11 | 7 | 45 | 102 | −57 | clean |
| Whole carried over, errors fixed | d2137b2f11 | 30 | 387 | 506 | −119 | clean |
| **A with the repairs of section 3** | d2137b2f11 | 12 | 55 | 110 | **−55** | clean |
| **The wedge rule deleted, on top** | d2137b2f11 | 7 | 23 | 52 | **−29** | clean |
| Both of these | d2137b2f11 | 15 | 77 | 161 | −84 | clean |

- **Neither patch applies at the new tip** (`git apply --check`). A: 5 hunks fail, on context only. Whole: 30 hunks fail, and `CycleState.waits` calls two narration
  methods that are gone; it must read `StandingRounds.at(live).arms`.
- **Whole ends below zero, but thin:** −76 in the package, −38 in the browser, −5 elsewhere. So B is −62 over A, not −68.
- **Types.** Whole: 6 go, 4 come, as the design says. A: none go, none come; one word table goes, two phases come. Wedge rule: `Liveness` goes.
- **The type errors were real.** `domain/open_waits.py:68` matches on `Concluded`, a union: it raises `TypeError` on the first arm record, so no run with a round could be
  read (ran). The others: `application/command_reading.py:116`, `scripts/offline_run.py` (reads `state.producer`), `tests/rules/test_narration.py:32` (old tip only).

## 3. Slice A now, and its musts

Ready to apply at `d2137b2f11`: `S/slice-a-with-musts.patch`, then `S/wedge-only.patch`; or `S/slice-a-and-wedge.patch` for both. Scratch, may be cleared.
The ladder ran old against new over 60 cases (`S/ladder.py`). Only the phase, its label and the stop's sentence differ. Producer state, all refusals and the offered verb are equal.

1. **`unstarted` is taken.** `domain/campaign.py::ListingLifecycle` and `domain/hierarchy.py::UnstartedCampaign` use it for an open check-in with no cycle. A cycle that never
   ran is another thing. The patch names the phase `minted`, which no phase, lifecycle or key uses. Label: "Not started".
2. **The stop's sentence still lies.** While the run reads Pausing, `domain/phases.py::stop_said` says "Paused by command". The patch says "Pause asked by command" until the
   run declares its stop.
3. **`domain/bench.py`, `PassRefusal.SELECTING`** says "The run is still selecting. Pause it or let it end first." to a person who has pressed Pause. That is the third half of
   EVIDENCE 4.4 and neither slice names it. The patch: "The run is still selecting. Ask again once it has paused or ended."
4. **`shared/errors.py`: `run_detached` loses its only raiser.** That file's rule: the code moves to `Retired409`.
5. **Sentences that go stale:** the comment at `application/bench/line.py:831`; the `stop` field's description in `application/served_dashboard.py`;
   `docs/operations/persistence-and-state.md:97`; `.claude/skills/potter-run/SKILL.md:31`. The last two name the deleted `declared_phase`.
6. **Generated files:** openapi, events, data-root, `types.generated.ts`, `served-values.generated.ts`, the landing key. Not built. The key moves, so A goes into a release that resets.

**The wedge rule** (`run_state.py::_graded`). It reads "wedged" after 300 s without progress when no cell is waited on. A beat is written only while something is open: `git grep`
finds five `heartbeat(` sites, and each wraps a call, a cell or the arms gate. So past 30 s without any line the run is stuck, and the 300 s rule can add only false alarms. An
optimizer's call may take 540 s (`bench/llm_call.py`: 180 s × 3). Delete the 300 s clock, `idle`, `silent_for_s` and `Liveness`; keep the 30 s test. It then says
"Run wedged, no heartbeat for over 30s".
- What is lost: a call that hangs for ever while it beats would read Running. An optimizer's call has a deadline. I did not check the deadline of every backend call.

**Small, left as is:** on Resume the page reads "Pausing" between the job's start and the run's own declaration (`runner/entry.py` to `open_cycle.py`, read; I did not time it).
Today it reads "Paused" there.

**One fact in the design is off.** The page does say something after the press today: "Stopping at its next checkpoint." (EVIDENCE 1.9). What is wrong is the word beside it.

## 4. Who must ask which kind of wait it is

The design says: a third reader that must ask, and only A stands. These ask:

1. `run_state.py::_waits`: is it the gate? A gate is never wedged.
2. `webapp/components/chat/HardSamplesPreview.tsx`: `w.key === "wait_cell"`, a string on the wire.
3. **The pause.** Once a pause is asked, three kinds say something untrue (5b to 5d). Whoever shows waits beside "Pausing" must drop or reword them by kind.
4. **The viewer.** The gate's line must be worded by who reads it (5e). `domain/activity.py::_arms_gate(answers=False)` does that today.

And `RunWait.said` switches over all six kinds itself. Every other reader of `OpenWaits` takes one of its parts (`held`, `beats`, `rows`, `cells`, `calls`, `gate`), never a wait.
So it is six facts in one list, not one fact.

## 5. Trying to break it

| Case | What B shows | True? |
|---|---|---|
| a. Throttled provider and a held call | both lines | yes; of two throttled providers only one, of two calls only the oldest |
| b. Pause asked, provider throttled | "It sends again by itself once the provider answers" | **no**: `send_pacing.py::_held` drops the send once a pause is asked (read) |
| c. Pause asked, waiting for spend room | "It sends once a call out returns what it holds" | **no**: `spend_book.py::room` raises instead (read) |
| d. Pause asked at the arms gate | "answer it with its arms" | **no**: the phase is Pausing, and `arms_refusal` refuses them |
| e. A viewer at the arms gate | the same sentence | **no**: they may not answer |
| f. Pause asked, two calls out | names the first cell after it has answered; "holds every call behind it" | **no**: rows are written after all calls land (`turns.py::land`), and nothing goes out behind it (read) |
| g. A refused wait for room | still shown at 700 s, and it switches the wedge test off | **no**: nothing files its end before the round closes |
| h. A wait begun by a dead run, then Resume | cleared by the new run's first declaration | yes |
| i. A wait begun by a dead scoring pass | "rate-limited 2h", pinned at the top through the next pass | **no**: a pass declares nothing. Today the same, but only in the speed panel |
| j. Outer L4 run, inner run waits | "held 40m (C1.2, sample #003)", names the inner run | yes, but every healthy inner run reads "held"; the inner's own wait is not said. Same as today |
| k. Another machine's clock | the producer's stamp against the server's clock, never below zero | off by the difference of the clocks. Same as today; not tested |
| l. A page opened in the middle | the whole list | yes |

Two more, seen in the output: words are doubled ("Round 2 holds for your arms (Round 2 holds for your arms)"), and the terminal prints a pinned wait twice.

## 6. The eight questions for the operator

| # | New sentence | True where it shows? | Ask instead |
|---|---|---|---|
| 1 | "Pausing" | yes | **yes, in A** |
| 2 | "held 35s · C1.2, sample #013" beside Pausing | no (5b, 5c, 5d, 5f) | keep "Stopping at its next checkpoint." **In A** |
| 3 | "held 7m · l1_generate" | yes, for the oldest call | drop with B; deleting the wedge rule removes the false alarm |
| 4 | "Run wedged" only where nothing is open | no (5g hides a stuck run) | "Run wedged, no heartbeat for over 30s". **With the wedge rule** |
| 5 | the throttled provider pinned at the top | while running yes; not in 5b, 5i | "openrouter throttles us, next send in 12s", only while the phase is Running. `run_said` already pins lines and the hold is already served, so it needs no new type. Not drafted, not counted. Case 5i must be closed first |
| 6 | "Went silent" and "Not started" | yes; a run killed on purpose also reads "Went silent" | **yes, in A** |
| 7 | "Round 2 holds for your arms" | no for a viewer (5e), no once a pause is asked (5d) | "Round 2 waits for its arms": true for every reader. A wording change alone |
| 8 | the terminal prints the waits | twice for a pinned one | drop with B |

**B changes three more things the design does not ask about:** the speed panel's "Walk" and "Provider" rows both become "Waiting"; that panel would also show the gate, the wedge,
the spend room and the optimizer's call; the sidebar's card pins "Run went silent" (`application/hierarchy_listing.py`), though section 3 says it shows the phase alone.

## 7. What the design does not name

- Code: `scripts/offline_run.py`, `shared/errors.py`, `domain/bench.py`, the `UnstartedCampaign` family, `application/hierarchy_listing.py`.
- Text: `application/CLAUDE.md:39` ("or it is served `wedged`"; still true after A and the wedge rule), `.claude/skills/potter-run/SKILL.md:31`.
- Ledger (`docs/specs/code-debt-cleanup.md`): I found no row for this. I grepped its words for wait, hold, pause and heartbeat and did not read the file whole. Nearest roots:
  R13 "a fact is filed once; state is its fold" (the stored `declared_phase`) and R15 "a stop is declared at one door".
- Fields nobody reads, which B removed: `FlightRecord.backpressure` (no writer), `LiveDashboard.waiting_since`. If B is dropped they need a home; they fit R13. Not in my patches.

## 8. Not checked

No test, gate, offline leg or landing key ran. The browser part was not compiled (no packages in the scratch copy). Generated files were not built. The rows marked "read" in
section 5 were not run. I did not check which other patches of this folder touch the same files after `d2137b2f11`.
