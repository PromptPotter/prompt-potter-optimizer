# r01g-gate-lost-resume: a run lost while holding for the operator is owed its end, so its resume starts at the round it held

## House rules
**Model: Sonnet.** **BASE: `<BASE>`**, release/next's tip at dispatch (the stub fills it). Every `file:line` below was read at
`1cd8bcf56`; recount each at your base.
`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs:**
1. Link 0 lands the scenario (leg and rule) that the holdout would otherwise freeze: it is the one place you edit `scripts/offline_run.py`, `tests/journeys/` and `scripts/complexity_ledger.py`'s test rows. After link 0, link 1 touches none of them.
2. You file NO ledger row. What you cannot close stops that link on a pushed green prefix and is said in the report.
3. `gate.py --against` takes a REVISION: your base. No xdist, no WSL gate.
4. The co-author line is `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`, then the `Claude-Session:` line your session gives.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r01g-gate-lost-resume <BASE>`. If `origin/wip/r01g-gate-lost-resume` exists, continue from it (common.md § successor).

**WAITS-ON (content checks on your base; a false one stops you).** `git grep -c` prints `path:N`; "nothing" is no output.
- r30e landed (the leg store's entry is `nested`; the scenario below is written in those names):
  - `git grep -c "WALK" -- scripts/last_green.py scripts/leg_store.py tests/journeys/served_leg.py` prints nothing;
  - `git grep -c "NESTED" -- scripts/last_green.py` prints `scripts/last_green.py:1`.
- r01g has not landed:
  - `git log --oneline --grep "r01g" origin/release/next` prints nothing;
  - `git grep -c "def run_gate_lost" -- scripts/offline_run.py` prints nothing;
  - `git grep -c "owed = declared is RunPhase.RUNNING" -- promptpotter/infrastructure/run_state.py` prints `promptpotter/infrastructure/run_state.py:1`.
- The scenario is there: `git cat-file -e 9eeb24f81` succeeds after `git fetch origin scn/r01g`.

**ROOT (R01):** a run that vanished is owed its end, wherever it vanished. The reaper is the one mechanism that ends a dead launch, and
the ended launch is what lets the next one read where to start. A launch lost at the arms gate was never owed, so its resume reads
the dead launch's first entry as its own start.

**ROWS IT CLOSES:** none by title. `git grep -ci "gate-lost\|r01g\|lost at the gate" -- docs/specs/code-debt-cleanup.md` prints nothing: the bug
came out of scenario S5, which found it. R01's row (`## R01 · A command is decided by its handler`) is untouched; its `needs: r01f` stands.
**What this leaves true for `r01f`** (which WAITS-ON this chain): a cycle whose first launch is lost at an arms gate is ended
`producer_vanished` at the next `enter` (`embedded_run.py::enter`) or launch sweep, and its resume's `resumed_from_round` is its last closed
round + 1, the gate's round. So the resume enters the gate's round once, never re-enters a closed one, and a banked answer for that round
(`standing.submitted`) meets a cycle that is entering exactly the round it answers; r01f's "applied at cycle entry" is exact only then.

**THE BAR:** readability first. Every decision is made below. Where the tree contradicts one, stop on the green prefix and say which. **No paid call:** the offline world is zero spend.

## The decision point (read at `1cd8bcf56`)
The round a resume starts at is decided in ONE place, `domain/cycle_state.py::CycleState.resumed_from_round` (`:740-743`):
`_launch_entered` (the standing launch's first entry), else the last closed round + 1. Everything reads it: `runner/loop.py::_rounds` `:51`,
`bench/resume.py::resume_with_divergence_check` `:164`, `initialization/open_cycle.py::close_init` `:291`, `runner/entry.py` `:108`, `:218`.
Its rule is right while every dead launch has been ended: `_launch_entered` is set at the launch's first `_enter` (`:711-712`) and cleared only by a
stop the ledger declares (`CycleState._audit` `:590-592`, `RunPhaseRecord(state=Paused() | Ended())`). A launch that dies writes no stop; the reaper
writes it (`jobs/reaper.py::_reap` `:67-68` → `store/campaign_store.py::declare_ended` `:194-203`), and `declare_ended` ends a vanished producer
only where its run is owed (`:200`, `producer.state is SILENT`). Owed is decided at `infrastructure/run_state.py::read_run_state` `:61`:
`owed = declared is RunPhase.RUNNING`. A gate's declared phase is `RunPhase.GATE` (`records/run_phase.py::ArmsGate`), so a producer lost at the
gate reads `ABSENT`, `declare_ended` refuses, no stop is written, `_launch_entered` keeps the dead launch's first entry (r0), and the resume
starts at r0, which the ledger closed. `domain/phases.py:194` documents the exclusion ("or lost at the gate"); nothing else depends on it (a lost gate is
`DETACHED` either way: `RunState(RUNNING if producer.attached else DETACHED)`, `:77`; and a press at a gate needs a held producer, `phases.py::arms_refusal`).
Checked at base: `read_run_state(last=RunPhaseRecord(state=Running()), producing=False, ...)` reads `detached`/`silent`; `ArmsGate()` reads `detached`/`absent`.

**Why here, and what is refused.** The start-round rule is sound; the reaper's one mechanism is the cure for every dead launch; the gate was the one
declared phase it skipped (`DeclaredPhase` is `Running | Paused | Ended | ArmsGate`: Paused and Ended end themselves, so Running and ArmsGate are the only
phases a launch can die in). Refused, each a patch over that upstream gap: clearing `_launch_entered` at a launch's own `Running` (`open_cycle.py:124`; a second ender beside the reaper, and
`round.py:128` writes `Running` after a gate answer inside one launch); clamping `resumed_from_round` to last closed + 1 (a relabel: a rewind or fork cut enters a closed round by design).

## Link 0. The scenario lands on the base, and its leg refuses a rewound re-entry
- **Do:** `git fetch origin scn/r01g && git cherry-pick --no-commit 9eeb24f81`, then the three edits below. It applied with no conflict at `1cd8bcf56`
  (auto-merged `offline-run.md`, `complexity_ledger.py`, `offline_run.py`, `served_leg.py`); a conflict at your base is a base that moved: resolve to the base's names (`nested`, never `walk`) and say so.
- **Edit 1: `gate_lost_world` is named `reviewed_world`.** It is potter under `arm_gate: review` and its world, byte-for-byte what scenario S2 (`origin/scn/r01f`, `reviewed_world`)
  also lays; the name says what it is, so r01f's re-point is a deletion. Rename its def and its two call sites (`lost_launch`, `run_gate_lost`); docstring: "A potter campaign under `arm_gate: review` and its world, laid alike in a lost launch's process and in the leg's."
- **Edit 2 (the door this brief closes): the leg refuses a rewound re-entry.** `served_leg.py::no_closed_round_reentered` skips every `round_entered` with `rewound: true`, so a wrong fix that wrote the resume's entry of r0 as a rewind
  would pass the rule and the leg's one-gate check while re-running r0. In `offline_run.py::run_gate_lost`, after the `if len(gates) != 1:` refusal and before `await banked(...)`, add exactly:
  ```python
      ledger = leg_ledger(workspace)
      gate_round = next(line["round"] for line in reversed(ledger[:lost_lines]) if line["record_type"] == "round_entered")
      if below := [line["round"] for line in ledger[lost_lines:] if line["record_type"] == "round_entered" and line["round"] < gate_round]:
          raise SystemExit(f"offline run: the resume entered round {below[0]}, below the gate's round {gate_round}")
  ```
  It reads no `rewound` flag, so a rewind passes no better than a plain entry. (`lost_lines` is the lost launch's ledger length, set earlier in the leg.) Line length: format as the file's `ruff` does.
- **Edit 3: the ledger.** After the rebase `python scripts/gate.py --only surface-ledger` prints `test_lines` and `test_facts`; set them in `scripts/complexity_ledger.py::BASELINE` from the printed values
  (the scenario measured 17739 → 17764 and 224 → 225 at `55503e4ba`; the check passed on those values unchanged at `1cd8bcf56`, so expect them again). The admitted loss (`tests/CLAUDE.md` § When a test exists): a resume that re-enters and re-closes a closed round buys its cells twice and re-gates the operator, silently; no type, check or other leg holds it.
- **Proof (red at base, owed):** link 0's tip is the base's engine plus the scenario, so it must be red, and only here: `python scripts/gate.py --only offline-run` fails on `potter/gate-lost` alone, naming `the resume entered round 0, below the gate's round 1` (the base's resume enters r0 at its ledger line `round_entered 0` after the gate's `running`); every other leg of that run builds. Report that line. Then `python scripts/gate.py --changed` on link 0 reads red on `offline-run` only.
- **Commit:** `test(journeys): a gate-lost first launch is a leg; a resume enters no round below its gate's`. It is red by design; push it on `wip/` and `arc/` as the prefix the fix turns green.

## Link 1. A run lost at the arms gate is owed its end
- **Wrong (at base):** `run_state.py::read_run_state` `:56`, `:61`: only a declared `RUNNING` run is owed.
- **The decision:** `owed = declared in (RunPhase.RUNNING, RunPhase.GATE)`, and its comment (`:56`) reads "with none holding the cycle, a RUNNING or GATE one is owed (SILENT)". No other code edit.
  The reaper, `declare_ended`, `_audit` and `resumed_from_round` are unedited: the fix is that the one mechanism reaches the gate. A cycle lost at the gate now reads `Run went silent` (`phases.py::PRODUCER_STATE_INFO[SILENT]`: "its producer is gone — Start relaunches from the last closed round"), as one lost mid-round does; that sentence is already true of it.
- **Docs, same commit:**
  - `domain/phases.py`: the `SILENT` comment (`:190`) reads "…and its last word was that it was running or holding for the operator: it died where it stood"; the `ABSENT` comment (`:194`) drops "or lost at the gate";
  - `docs/operations/persistence-and-state.md:96`: "The reaper stamps `producer_vanished` only on a `running` cycle no job holds" reads "a `running` or gate-holding cycle";
  - `CHANGELOG.md` `[Unreleased]`, one plain line: "A run lost while it waited on your arms answer reads as silent, and starting it again resumes at the round it was holding, not an earlier one."
- **Holders** (`git grep` at `1cd8bcf56`): `ProducerState.SILENT` is read by `campaign_store.py::declare_ended` `:200` and worded by `PRODUCER_STATE_INFO`; `ABSENT` by `run_state.py:62` alone; `read_run_state` by `derive_run_state` `:119`.
  `tests/edges/test_reaper.py` holds the running case (`:37`, `:52`, `:75`) and none pins a gate as `ABSENT` (`git grep -n "ABSENT" -- tests scripts` prints no gate line). No served model, key or generated file moves (the enums and their `Worded` texts are unedited): `landing_key.json`, `SERVED_CONTRACT` and every generated file are byte-equal.
- **Probes (each red at base):**
  - `git grep -c "owed = declared is RunPhase.RUNNING" -- promptpotter/infrastructure/run_state.py`: `…:1` → nothing;
  - `git grep -c "lost at the gate" -- promptpotter docs/operations`: `promptpotter/domain/phases.py:1` → nothing.
- **Proof (green after, owed):** `python scripts/gate.py --only offline-run` builds `potter/gate-lost`; its leg's own checks hold (one gate on the resume, none below the gate's round); `python scripts/gate.py --only journeys` is green, `test_a_resume_enters_no_round_its_ledger_closed` included.
  In the leg's ledger, report the resume's lines in order: an `Ended` `producer_vanished` run phase, `round_entered 1` (not 0), the gate once, `round_closed 1`, and no `round_closed 0` after the first. Report the leg's `resumed_from_round` as `close_init` filed it (`InitClosed.resumed_from_round`): `1`.
  Scratch check, not committed: `read_run_state(last=RunPhaseRecord(state=ArmsGate()), raised_in=None, claimed=None, asked=None, producing=False, scoring=False, graded=None)` reads `detached`/`silent`.
- **Commit:** `fix(run-state): a run lost at the arms gate is owed its end, so its resume enters the gate's round`.

## Proof at the tip (owed, not optional)
- Per link: `python scripts/gate.py --changed`.
- Once, at the tip: `python scripts/gate.py --py --web --against <BASE>`, read per leg. `potter/gate-lost` reads `no base` (the base has no such leg); **every other leg is UNMOVED** (derived served files, round decisions, requests, behaviour keys, treatment digests, `WORLD`), as is `landing_key.json`. No other leg parks a launch at an arms gate (the `gated` leg is the origin gate). A leg that moves stops the chain on the green prefix; say which and what moved.
- `python scripts/offline_run.py --digests` at your base and at your tip: equal.
- The shrink: link 1 removes more than it adds under `promptpotter/` (one expression and comments). Report +added/-deleted per link and the two ledger rows before → after.

## Owns
By def, wherever it lies; every holder found by `git grep` at `1cd8bcf56`.
- Link 0: `scripts/offline_run.py` (`GATE_LOST`, `reviewed_world`, `at_gate`, `world_half`, `counted_in`, `lost_launch`, `lost_child`, `run_gate_lost`, the `Leg` row and `--gate-lost` flag, `run_child_leg`'s branch); `tests/journeys/served_leg.py` (`no_closed_round_reentered`, its `INVARIANTS` row, the `GATE_LOST` import); `tests/journeys/test_served_leg.py` (its one fact); `docs/developer/offline-run.md` (the `potter/gate-lost/` row); `scripts/complexity_ledger.py::BASELINE` (`test_lines`, `test_facts`).
- Link 1: `infrastructure/run_state.py::read_run_state`; `domain/phases.py` (two comments); `docs/operations/persistence-and-state.md:96`; `CHANGELOG.md`.

**The S2 helpers (decided: r01f re-points, r01g does not).** S2's duplicates (`origin/scn/r01f`: `reviewed_world`, `_world_half`, `_carried`, `_appended`, `lost_at_the_bank`, `run_banked_arms`'s spawn / kill / `await_lock` / holder / carry block) live only on that unlanded branch, not at this base; r01g can re-point nothing it cannot read, and a re-point from here would edit a file r01f's link 0 rebases anyway. This chain leaves the helper whole and named: `reviewed_world`, `at_gate`, `world_half`, `counted_in`, `lost_launch`, `lost_child` (its `parks_when` takes `at_gate` or a bank predicate). r01f's link 0 deletes its copies and re-points `lost_at_the_bank` → `lost_launch`, `_carried` → `counted_in`, `_world_half` → `world_half`, `run_banked_arms`' block → one `lost_child` call.

**Never touch:** `domain/cycle_state.py` (`resumed_from_round`, `_launch_entered`, `_audit`), `application/jobs/reaper.py`, `store/campaign_store.py::declare_ended`: they are right and the fix is that they are reached; `scripts/gate.py`, `scripts/gatehouse/`, equals-main; every other `Leg` row and invariant; `landing_key.json`, `STEPS`; `docs/specs/code-debt-cleanup.md` (no row to strike, none to file); the live box.

## Symptoms (each assigned; list every other you meet, fixed in its link where one edit in an owned file closes it)
1. `domain/phases.py:194`'s "or lost at the gate" is the exclusion's own comment: fixed in link 1.
2. `persistence-and-state.md:96` says the reaper ends a `running` cycle only: fixed in link 1.
3. The S5 report's second reading, `resumed_from_round` 0 where the gate's round is 1: the same cause, closed by link 1 and shown in its proof.
4. `dashboard.json::declared_phase` says `running` after a killed run (`persistence-and-state.md:96`): said, not this chain's.
5. S5's `rewound` door: closed in the leg (link 0, edit 2), not in the generic rule, which stays as scenario S5 wrote it.
6. Linux unverified: the leg's kill and token handover (`await_lock`) passed on Windows only; say what your runner's platform did.

**Push:** `arc/r01g-gate-lost-resume`, and `wip/r01g-gate-lost-resume` after every commit.
**Report** (common.md § FINAL REPORT; `out/r01g-gate-lost-resume-report`), and beside it: link 0's red line; link 1's ledger lines of the resume; each leg's equals-main reading; the two ledger rows before → after.
