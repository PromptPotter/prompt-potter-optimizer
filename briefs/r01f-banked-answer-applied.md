# r01f-banked-answer-applied: a banked round names the press it answers, and the run boundary files that press `applied`; a press whose arms the run took never reads `voided`

## House rules
**Model: Sonnet.** **BASE: `b88508637`**, the release/next tip after r01g, r30e, r24 link 1, r24a, r30d-1, r30d-3, r30d-4,
r24c and r24b. Every `file:line` and count below was read at `3648fd804`, the same tree but for r24b's hierarchy and
webapp files and `BASELINE`: recount each at your base, and cite ledger rows by
their bold title. `briefs/s2-report.md` is the scenario's report (its Symptoms are cited below as "s2-report"). `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO ledger row
and no "rows to file": what you cannot close stops that link on a pushed green prefix and is said in the report, under
R01; (2) you delete only the facts a link's census lists, never one you meet; (3) `gate.py --against` takes a REVISION,
your base; (4) no xdist, no WSL gate; the co-author line names the model you run as.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r01f-banked-answer-applied <BASE>`; if
`origin/wip/r01f-banked-answer-applied` exists, continue from it instead (common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you):**
- r01c landed: `git grep -c "_listings_are_reads" -- promptpotter/application/maintenance/steps.py` prints 2, and `STEPS`'
  last `Step`'s `enters` (`steps.py:2340`) equals `promptpotter/infrastructure/landing_key.json`'s `key`
  (`094c51294fe855fd` at `b88508637`; no chain since moved it). The key you leave is THAT key moved once; if `STEPS`' last
  `enters` moved on `origin/release/next` since your base, stop and say so;
- **`r01g` landed** (a run lost at an arms gate is owed, so its reap ends it and its resume enters the gate's round, never
  the lost launch's first; commit `f6ddba577`). Content checks: `git grep -c "owed = declared in (RunPhase.RUNNING, RunPhase.GATE)" -- promptpotter/infrastructure/run_state.py`
  prints 1 (`run_state.py:61`); `git grep -c 'GATE_LOST = "gate-lost"' -- scripts/offline_run.py` prints 1 (S5's leg
  `potter/gate-lost`); `git grep -c "no_closed_round_reentered" -- tests/journeys/served_leg.py` prints 2 (its rule and
  its registration). **Why this order (exactness):** `settle_inbox` at `open_cycle.py:127` runs BEFORE the replay. If a
  resume could drop a bank at `round.py:109` (the digest moved because the resume re-closed rounds), the entry would file
  `applied` for arms the run then discards, where base reads `voided` correctly: a regression. After `r01g` a resume
  never re-closes a round and so never drops a bank; the only other drop is a rewind displacing the round, whose arms are
  then taken-and-superseded, not discarded unseen (the take stands, § Link 2). So the boundary's `applied` is exact only
  after `r01g`. **Stop-if:** in any leg a bank dropped at `round.py:109` after `settle_inbox` filed its press `applied` (a
  banked round's `round_proposed` standing at the entry whose `consumed` no longer matches
  `round_document_digest(rounds[-1])` when `operator_arms` runs, and no rewind in the cycle) stops the link on the green
  prefix, and you report the leg;
- this chain not landed: `git log --oneline --grep "r01f" origin/release/next` prints nothing (checked at
  `origin/release/next` and at `b88508637`: both print nothing, so no landed message names r01f yet; the lander's
  commit for this chain will, which is what makes the check stop a re-run), `git grep -c "A banked answer reads" -- docs/specs/code-debt-cleanup.md`
  prints 1, and `git grep -c "submitted=True" -- promptpotter/application/runner/round.py` prints 1;
- the scenario exists: `git rev-parse origin/scn/r01f` prints `93168073f…` (fetch it: `git fetch origin scn/r01f`), one
  commit on `6e2eb83bb`.

**ROOT (R01):** a command is decided by its handler; an answer the run took is filed as taken, by the id the run took it
by. **ROW IT CLOSES** (ledger § R01, `code-debt-cleanup.md:80–85`): **A banked answer reads `voided`**, whole. R01 stays
PARTLY: its table row (`:31`) and status (`:70`) drop `r01f`'s clause, keep `r01e`'s and the skip's searchpoint (held on
S3); recount the Keys cell.
**THE BAR:** readability first. Every design decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign. **No paid call.**

## Decisions the operator owes (recommendation first)
1. **Symptom 1 is NOT a link here: it was `r01g`, landed (`f6ddba577`) BEFORE this chain** (decided by the operator's
   coordinator), judged by scenario S5 (leg `potter/gate-lost`). r01f's `applied` is exact only after r01g (§ WAITS-ON).
   Decided; nothing is owed.
2. **An old answered round's press stays unknown (null).** Recommend yes. Deriving it pairs the log and the ledger by
   time, the very join this root deletes, and `SubmitArmsPayload` (`command_payloads.py:257`) names no round.
Decision 2 is decided below as recommended.

## Proof, tests and the holdout
- **No link adds a test function.** The scenario is the test: leg `potter/banked-arms`, invariant `banked_answer_applied`
  (`tests/journeys/served_leg.py`, registered in `INVARIANTS` on `(FULL, BANKED_ARMS)`), red at base. A link proves itself
  by its probes, `gate.py --changed`, the legs and equals-main (`tests/CLAUDE.md` § When a test exists).
- **The holdout is not yours, beyond link 0's hunks.** You never edit the leg (`scripts/offline_run.py`:
  `BANKED_ARMS`, `run_banked_arms`, `lost_at_the_bank`, `banked_answer`, its `Leg` row and knob), its invariant, a journey,
  `scripts/gatehouse/`, `scripts/gate.py`, `equals-main`, or any file the scenario commit touches, but for link 0's
  resolution and re-point (§ Link 0). The lander checks that `git diff 93168073f <arc> -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py docs/developer/offline-run.md`
  shows only the hunks § Link 0 names, and that link 1 and 2 add none. A call there that your code renames is re-pointed in a hunk
  the commit body names (none is expected: no def the leg calls is renamed; `void_inbox` is called by no leg, test or script:
  `git grep -n "void_inbox" -- tests scripts` is empty).
- **`complexity_ledger.py::BASELINE`:** the scenario commit adds 38 test lines and 1 fact (its admitted loss: a wrong status
  on the command log; at `6e2eb83bb` `17742 → 17780`, `224 → 225`). At `b88508637` the BASELINE reads `test_lines 17548`,
  `test_facts 223` (each ceiling equals its count there), so the cherry-pick conflicts on those two lines: set them to
  the counts `python scripts/complexity_ledger.py --rebaseline` writes after link 0 (about `17586` and `224`; a rise is
  held only by a ceiling raised above the base's, `complexity_ledger.py::check`), and `--rebaseline` again in your LAST
  commit only.
- **A cherry-pick that conflicts is resolved exactly as § Link 0 says**; a conflict it does not name, or a hunk it names that
  no longer reads as written, stops you on the base, saying which hunk. Never resolve one any other way in a judge file.
- **Census:** none. `git grep -n "bank_proposals\|RoundProposedRecord\|submitted=" -- tests scripts` prints nothing at
  `b88508637`, and nothing after link 0 (the scenario reads `line["submitted"]`, a ledger line's key).
- **At the tip:** the full gate, then `gate.py --against b88508637`: the landing key MOVED as § The keys says and nothing
  else of it; every behaviour key, built-in fingerprint, estimator, `WORLD`, treatment digest and every leg's round
  decisions and requests UNMOVED; `potter/banked-arms` moves from red to green (the scenario's own `no base` at
  `6e2eb83bb`; at `b88508637` it is a new leg, so say its first verdict). `potter/l4-pin`'s `derived` readout digest may
  move on `row N waiting — since …` lines: noise, named in the report (s2-report Symptom 2), never fixed here.
- **Docs in the commit of the code they describe**; every ledger hunk named in its commit body.

## Order
Link 0, then 1, then 2 (`r01g` is landed, § WAITS-ON). Link 0 is red by design (the invariant fails at base), so no gate runs
between 0 and 2 beyond `--changed`; the tip is green or you stop.

## The keys (one step; link 1)
- **Landing key: `094c51294fe855fd` → `build_specs.py`'s output.** `RoundProposedRecord` is a ledger record, so its schema
  sits in the `cycle_events.jsonl` row's digest (`scripts/build_specs.py::landing_key_table`; precedent
  `_arm_unknown`, `steps.py:1105`, a `token_usage` field). Run `build_specs.py` after link 1's code and BEFORE you write
  the step; `git diff <base> -- promptpotter/infrastructure/landing_key.json` moves `key` and EVERY ledger row the record
  sits in: the cycle ledger (`cycle_events.jsonl`), and the draft and workspace ledger rows if `landing_key_table` digests
  them as separate `LEDGER` kinds (`data_root.py::KINDS`). Name each moved row in the report with its old and new digest.
  Any non-ledger row that moves (the command log's, the box log's, a round file's) stops the link on the green prefix:
  `command_events.py`, `records/box.py` are not edited.
- **The step** (link 1): `Step("094c51294fe855fd", <the key build_specs.py wrote>, "r01f: a banked round names its press",
  _rounds_name_their_press)`, appended after r01c's `Step` at the end of `STEPS` (`steps.py:2340`), the translator
  defined beside `_listings_are_reads` (`:2180`). It is no survivor-file step (`docs/decisions.md` § 0011): it reads
  ledgers only.
- **`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`; `edc5f7b466b0f344` at `b88508637`) moves in link 1 (the
  served `RoundProposedRecord` gains a field: `types.generated.ts`, `openapi.generated.json`,
  `events-asyncapi.generated.json`, one `round_proposed` hit each at base). Name it old → new. Link 2 moves no key.
- **Never moved:** every behaviour key, `WORLD`, treatment digest, cell address, decision, request.

## The shape (read before any link)
The mechanism, traced at `b88508637`:
1. The gate: `runner/round.py::operator_arms` (`:103–130`) first reads a banked answer (`:107–110`:
   `standing.submitted.get(round)` taken when its `consumed` digest still equals the last closed round's) and returns its
   arms with no gate. Otherwise it files `ArmsGate` (`:111`), holds, and `_take` (`:113–123`) reads the press
   (`run_control().standing_submission(gate.timestamp)`, `run_phase_control.py:159`, a time-paired read: an ask filed
   before the gate opened is voided as stale), authors the arms, stamps `session.act(ArmAct.SUBMIT_ARMS)` (`:120`), **banks
   them** (`bank_proposals(ctx, arms, submitted=True)`, `:121`, a `RoundProposedRecord` on the cycle ledger) and **then acks
   the press** (`take_submission`, `:122`, `CommandLog.ack(…, "applied")` on the account's command log). Two files, so no
   one write holds both; the order is deliberate (`:119`): bank first, so a producer lost between them loses neither the
   answer nor the press.
2. A producer lost between `:121` and `:122` leaves the bank on the ledger and the press `accepted`. Its hold is released,
   so `CommandBook.status` reads it `voided` at once (`command_log.py:344–352`, `void_cause` `hold_released`, `:354–368`).
3. A run boundary follows, and since `r01g` the first one is usually the reaper's: a producer lost at the gate (the last
   `RunPhaseRecord` still `ArmsGate`, `run_state.py:61`) reads owed, so `jobs/reaper.py:64–68`'s sweep (and `embedded_run.py:62`'s,
   at every run's entry) ends the cycle `producer_vanished` through `declare_stop`, whose boundary is `void_inbox`
   (`campaign_store.py:189–193`). Or the resume's own `enter_cycle` (`initialization/open_cycle.py:105–135`) calls
   `store.campaigns.void_inbox(hop, sparing=hold.control.hold)` (`:127`). Either way `CommandBook.untaken`
   (`command_log.py:406–421`) lists every accepted loop press whose hold is not the new launch's, and `CommandLog.void`
   (`:520–525`) ends each `voided`. That press is the banked answer's. Then the round runs and takes the bank
   (`round.py:108–110`): **the run used arms whose press reads `voided`**, and no later ack mends it
   (`COMMAND_TRANSITIONS`, `command_events.py:160–162`).
4. Every run boundary reads the same `void_inbox`: `declare_stop` (`campaign_store.py:189–193`, so the reaper's
   `declare_ended` too), `RunBoundary.release` (`run_phase_control.py:211–212`) and `admission.py:476`.
5. Nothing on disk joins a bank to its press: `RoundProposedRecord` (`domain/records/rounds.py:105–116`) names no command,
   and `standing_submission` pairs a press to its gate by timestamp.

**The root, not a join:** the run took an answer by one id (`command_id`, `round.py:117`) and filed it under none. The
record that holds the taking must name what it took; the boundary then reads the take off the ledger and files it, instead
of any read pairing a press to a bank by time. A join (a read of `void_cause` or `status` that looks the ledger up) would
make the command log read the cycle ledger across a layer; dropped.

## Link 0 [no key]. The holdout
`git cherry-pick 93168073f` first (`--no-commit`, then commit it as link 0). It adds leg `potter/banked-arms`
(`--banked-arms=leg`), the invariant `banked_answer_applied` (`tests/journeys/served_leg.py`) with its one fact in
`tests/journeys/test_served_leg.py` (+5), one row in `docs/developer/offline-run.md`, and the two `BASELINE` numbers. It
lands WITH the fix, never apart. **It does not apply cleanly at `b88508637`** (r01g's leg `potter/gate-lost` and rule
`no_closed_round_reentered` landed beside it in the same five files): four files conflict, `docs/developer/offline-run.md`
merges clean. Resolve exactly so, and nothing else; a hunk that reads otherwise stops you on the base, saying which:
- `scripts/complexity_ledger.py` (`BASELINE`): take the base's two lines, then set `test_lines` and `test_facts` from
  `python scripts/gate.py --only surface-ledger` (§ Proof; the scenario adds 38 lines and 1 fact to the base's `17548`, `223`).
- `tests/journeys/test_served_leg.py`: keep both facts, base's `test_a_resume_enters_no_round_its_ledger_closed` first,
  then the scenario's `test_a_round_closed_on_a_banked_answer_reads_its_press_applied`, two blank lines between.
- `tests/journeys/served_leg.py`: keep both, in three places: the `from offline_run import (...)` list (keep `BANKED_ARMS`
  and `GATE_LOST`, alphabetical); the rule defs (base's `no_closed_round_reentered`, then the scenario's `banked_answer_applied`);
  `INVARIANTS` (`Invariant(no_closed_round_reentered, ((FULL, GATE_LOST),))`, then `Invariant(banked_answer_applied, ((FULL, BANKED_ARMS),))`,
  before `bench_counts_as_filed`). The scenario's `from datetime import UTC, datetime` and `owned_command` imports merge unaided.
- `scripts/offline_run.py`: nine conflict hunks. The three leg-registration hunks keep both sides, base's first (the `Leg(...)`
  row `GATE_LOST` then `BANKED_ARMS`; the `leg_flags()` rows `--gate-lost` then `--banked-arms`; the `run_child_leg`
  dispatch `elif args.gate_lost:` then `elif args.banked_arms == "lost":` / `elif args.banked_arms:`). The six helper hunks
  take the BASE side whole, and the scenario's leg is then re-pointed onto the helpers S5 landed (below): the scenario
  duplicates three of them.
- **The re-point (what goes, what changes).** S5's `reviewed_world` (`offline_run.py:1213`), `at_gate` (`:1225`),
  `world_half` (`:1230`), `counted_in` (`:1238`) and `run_gate_lost` stay unedited; `lost_launch` and `lost_child` gain
  what the scenario's launch needs (below), so the clone has ONE lost-child mechanism.
  - **Deleted, as duplicates:** the scenario's `reviewed_world` (identical to S5's but its docstring), `_world_half`
    (= `world_half`), `_carried` (= `counted_in`) and `_appended` (replaced below). Its `BANKED_ARMS` constant and comment
    stay, beside `GATE_LOST`'s. `import threading`, `await_lock` and `SubmitArmsPayload` merge unaided; keep each once.
  - **Added, beside `at_gate`:** `def banked_answer(last: dict[str, Any]) -> bool:` ("Whether a ledger line *last* banks
    the operator's answer: a round proposed on arms a press submitted."): `return bool(last["record_type"] == "round_proposed" and last["submitted"])`.
  - **Calls that change:** in `lost_at_the_bank`, `reviewed_world(workspace, rows)` stays (S5's); its sink reads
    `last = json.loads(leg_ledger_path(workspace).read_bytes().splitlines()[-1])` once, tells `gate` where `at_gate(last)`
    (the `told` guard stays) and parks where `banked_answer(last)`, with `world_half(harness)` in place of `_world_half`
    (the scenario's `_appended(workspace) == "gate"` / `"banked"` strings go). In `run_banked_arms`, `_carried(harness, …)`
    becomes `counted_in(harness, …)`, and `gate_shut` tests `at_gate(json.loads(leg_ledger_path(workspace).read_bytes().splitlines()[-1]))`
    in place of `_appended(workspace) == "gate"`.
  - **`lost_child` hosts the scenario too (DECIDED by the coordinator: one mechanism, never two).** Today
    `lost_launch`/`lost_child` start a FIRST launch (`run_campaign(DATASET, stated(config), …)`) and speak only once, at
    the park; the scenario's launch RESUMES the paused origin and must say `gate` BEFORE the park, because a press filed
    before the gate opened is voided as stale (`run_phase_control.py:164–165`) and the leg's press must land between the
    gate and the bank. So both gain, with defaults that leave S5's call as it is:
    - `resumes: bool = False`: the child resumes the campaign's paused cycle (the scenario's own resume call, moved from
      `lost_at_the_bank`) in place of a first launch;
    - `tells` (a predicate of this module, named across the process line like *parks_when*, default none) and
      `on_told` (an async callable, default none): the child writes `told` once at the first line satisfying `tells` and
      runs on; `lost_child` awaits that line and runs `on_told` (the scenario's press) before it awaits the park.
    Then `lost_at_the_bank` and `run_banked_arms`' spawn, press, kill, `await_lock` and holder-check block are DELETED;
    `run_banked_arms` calls `lost_child(workspace, banked_answer, rows=…, harness=…, stores=…, resumes=True,
    tells=at_gate, on_told=<its press>)`.
  - **Proof of the fold (owed, in link 0's report):** S5's leg `potter/gate-lost` builds three times with `trace.json`
    and `derived.json` byte-equal to the same leg built at your base (before the fold); the scenario's leg reads its red
    line at your base as below. A fold that moves S5's leg by a byte stops link 0: say which byte.
  - Equal after the re-point: the leg's three builds give equal `trace.json` and `derived.json` (it was built and passed
    so before the re-point; a re-point that moves a byte stops you).
- **The scenario's "Departure" is out of date and stays out of the leg:** it says a lost FIRST launch re-entered round 0 and
  opened a second gate; `r01g` mended that (S5's leg judges it). The leg's resume-from-a-paused-origin shape is kept as
  written: it needs no first-launch variant.
- **`git diff 93168073f <link 0's commit>`** then shows exactly the above (the lander's check, § Proof).

Report its red at your base verbatim (`…/r1 closed on a banked answer, its presses [('<id>', 'voided')]`), its
Windows-only note (the kill and token handover on Linux are unverified), and which conflict hunks you resolved.

## Link 1 [KEY: the one step; SERVED_CONTRACT]. A banked round names the press it answers
- **Wrong (at base):** `RoundProposedRecord` names no press (§ shape, 5).
- **The decision:**
  - **The field.** `RoundProposedRecord.command_id: str | None`, required, no default, described: "The `submit-arms` press
    these arms answer; null on a proposer's round, and on an answer banked before a round named its press (unknown)."
    `submitted: bool` stays, required-with-default as today: an old answered round's press is unknown, and a null
    `command_id` alone would fold it as a proposer's drafts (`domain/cycle_state.py:662–665`). A model validator refuses a
    `command_id` on a round whose `submitted` is false.
    *Dropped:* `command_id` in place of `submitted` (an old answer would fold as drafts); a default `None` (a reader of two
    shapes: data migrates at the landing, `docs/decisions.md` § 0011); recovering an old answer's press in the step (the
    log and the ledger would be paired by time).
  - **The writer.** `bench/node_context.py::bank_proposals` (`:114–135`) takes `command_id: str | None` in place of
    `submitted: bool` and files `submitted=command_id is not None, command_id=command_id` (`:133`). `round.py:121` passes
    the press's id (bound at `:117`); `round.py:350` (`bank_walk`) passes `None`.
  - **The step, `_rounds_name_their_press`:** each `round_proposed` line lacking `command_id` gains `"command_id": null`,
    through `_mend_lines(tree, _LEDGER, …)` (`steps.py:148–150`; `_LEDGER` `:1759`; every cycle's and draft's ledger by
    `_ledgers :43–48`, both workspace roots `_WORKSPACES :37`, inner trees included), written only where a line moved. A
    line already naming `command_id` is left, so a second walk counts nothing. A line of that kind it cannot read as an
    object refuses the landing, named (`StepRefusedError`, as `_listings_are_reads` does). Count
    `tree.did["round(s) filed before a round named its press"]`. The unknown is null, never a default; `submitted` keeps
    what was known.
  - **The comment at `round.py:119`** keeps its truth and names the rest: "a producer lost between them re-reads the
    answer, and the run boundary files the press it names applied" (link 2).
- **Holders (every def and holder, `git grep -n "RoundProposedRecord\|bank_proposals\|submitted"` at base):**
  `domain/records/rounds.py:105–116` (the field, the validator); `application/bench/node_context.py:114–135`
  (`bank_proposals`, its two callers `round.py:121`, `:350`); `application/maintenance/steps.py` (the translator, its
  `Step`). Readers that stay unedited: `domain/cycle_state.py:223, :249, :662–665`, `domain/narration.py:290–291`,
  `application/views/readout.py:116`, `application/bench/cycle.py:297`. Generated, by their scripts:
  `webapp/lib/api/types.generated.ts`, `docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`,
  `landing_key.json`, `served_contract.py`.
- **The step on a home:** home `437e5045d3700d5a` is r23's `enters` key (`steps.py:2324`'s leaves), reached by
  `steps_from` walking every later step over it; `tests/edges/step_homes/437e5045d3700d5a/` already holds three `round_proposed` lines
  (`"submitted": false`: two in `cycle_c9e360bb9c49`, one in its `_fork_0f8308be`), so `tests/edges/test_step_homes.py`
  (unedited) walks it through this step and the step counts `3 round(s) filed before a round named its press`. **No new
  home, no test edit.** Report that `said` line, and that a second walk counts nothing and moves no byte. No home holds
  a `submitted: true` line: its null is covered by the validator and the step's shape, not by a bite; say so.
- **Probes (red at base):** `git grep -c "submitted: bool" -- promptpotter/application/bench/node_context.py` 1 → 0;
  `git grep -c "submitted=True" -- promptpotter/application/runner/round.py` 1 → 0;
  `git grep -c "command_id: str | None" -- promptpotter/domain/records/rounds.py` 0 → 1; the type, once in a scratch
  process: a `RoundProposedRecord` naming a `command_id` with `submitted` false refuses (report the message).
- **Ledger:** none yet (link 2 closes the row).
- **Parity:** below every door: the bank is the run's, filed through `append_record`; the five entry points (CLI,
  `/potter-run`, `embedded_run.py`, REST, webapp) all bank here, and every door that reads the ledger reads the new field
  through the generated contract. No door changes. The webapp renders none of it (`submitted` stays its only reader).

## Link 2 [no key]. The run boundary files the take
- **Wrong (at base):** § shape, 3: the boundary voids a press whose arms the run took.
- **The decision: the run boundary acks what the bank took.** `CampaignStore.void_inbox` (`campaign_store.py:182–187`)
  reads `untaken` (`command_log.py:406`) first; ONLY where it is non-empty does it read the cycle's banked answers,
  `self.standing_rounds(hop, moment=None).submitted` (`:488`, round → record), taking their `command_id`s (non-null), so
  the common boundary (nothing untaken) pays no ledger fold. Of `untaken`, it files `applied` each press a banked round names
  (`CommandLog.ack`, `:517`), detail "its arms were banked before its run ended", and voids the rest as today. The bank IS
  the take: the arms were stamped (`session.act(ArmAct.SUBMIT_ARMS)`, `round.py:120`) and banked before the ack, and
  `applied` is the status the producer would have filed. `applied` from `accepted` is a legal move
  (`COMMAND_TRANSITIONS`); one filed after the producer's own ack is dropped by the fold, so a producer that DID ack is
  never moved. A rewind that later drops the banked round (`round.py:109`'s digest) does not undo the take.
  - **The rename:** it no longer only voids. `void_inbox` → `settle_inbox` ("what the cycle's loop was asked and never
    took is settled: an answer the run banked is applied, the rest voided"). Holders, all of them
    (`git grep -n "void_inbox" -- promptpotter` prints 5 lines at base: `open_cycle.py:127`, `admission.py:476`,
    `run_phase_control.py:212`, and `campaign_store.py:182`, `:193`); docstrings that name it:
    `RunBoundary` (`run_phase_control.py:196–199`: "voids what the producer never took"), `CommandBook.untaken`
    (`command_log.py:406–409`), `CommandLog.void` (`:520–523`); `infrastructure/store/CLAUDE.md`, the bullet "A cycle's
    own facts are ledger records" (add: a run boundary files the take of a banked answer). A name that stopped describing
    its contents is renamed with its doc in the same commit.
  - **Every boundary reads it, none edited beyond the rename:** the resume's entry (`open_cycle.py:127`, before the round
    runs, so the round reads its press `applied`), a cycle's stop (`declare_stop :189–193`, the reaper's included),
    `RunBoundary.release` (`run_phase_control.py:211`) and `admission.py:476`.
  - **No void reaches a banked press, by construction:** `settle_inbox` is the one door to `CommandLog.void` for the
    boundary; `standing_submission`'s stale void (`run_phase_control.py:164–165`) and `void_submissions`
    (`:171–175`) run inside a live gate, which a banked answer never opens (`round.py:107–110` returns first). After the ack,
    `CommandBook.void_cause` cannot name it (it reads only `status="accepted"`, `command_log.py:359`).
  - *Dropped:* the resumed round's banked path acking the press (the entry boundary voided it first, and `voided → applied`
    is refused); sparing the banked press at the entry (`sparing` names one hold, and a reaper's stop with no resume would
    still void it); a `status`/`void_cause` read that looks the ledger up (the command log reading a cycle ledger: a join
    across a layer, and the same fact read twice).
- **Said, for the report and the docs (`CHANGELOG.md`, `docs/developer/stable-api.md` if it words command statuses):** a press
  whose arms were banked reads `voided` after its producer's death and flips to `applied` at the next boundary, across a
  resume. A client must not treat `voided` on a loop press as final until a boundary has run. Name it in the report.
- **Said, not closed (the interim read):** between a producer's death and the next run boundary the press reads `voided`
  (`hold_released`) with its arms banked: no boundary has run. Since `r01g` (in your base) a cycle lost at a gate is owed
  (`run_state.py:61`), so the reaper's sweep (`reaper.py:64–68`, and the sweep at every run's entry, `embedded_run.py:62`)
  ends it `producer_vanished` and runs the boundary: the window is death to the next sweep or resume, no longer to a
  resume alone. The reap is a run boundary like the resume's: a press the dead producer took and banked turns `applied`
  there, a press it never took stays `voided`. It is the command log's honest read of a dead hold, and the scenario
  judges the state after the resume. Say it in the report; build nothing.
- **Holders:** `infrastructure/store/campaign_store.py` (`void_inbox`, `declare_stop`), `infrastructure/store/command_log.py`
  (docstrings only; `ack`, `void` unedited), the three callers above, `infrastructure/store/CLAUDE.md`.
- **Probes (red at base):** `git grep -c "void_inbox" -- promptpotter` 5 → 0 and `git grep -c "settle_inbox" -- promptpotter`
  0 → 5; `python scripts/gate.py --only journeys` (through the clone's lock, `scripts/queue_then.py`, where it is not the gate itself) reds `potter/banked-arms` at base on `banked_answer_applied` and passes after; three builds of
  the leg give equal `trace.json` and `derived.json`; `gate_shut` holds (the resume opens no second gate).
- **Parity:** `settle_inbox` is called below all five entry points: a run's `enter_cycle` (every door that resumes, from
  CLI, `/potter-run`, `embedded_run.py`'s `run_campaign`, REST and the webapp), `declare_stop` (the reaper and every stop),
  and admission. Every door reads a press through `command_reading.py::owned_command`/`read_command`: no door changes.
- **Ledger:** the row **A banked answer reads `voided`** (`code-debt-cleanup.md:80–85`) goes, named in the commit body; the
  R01 table row (`:31`) and status (`:70`) lose `r01f`'s clause; `CHANGELOG.md` one plain line (a user's view: an arms
  answer taken across a crash reads applied, no longer voided).

## Shrink
`package_lines` rises by the step, the field with its validator and the partition in `settle_inbox`: the fix's substance,
named in the report. Deletions: the `submitted: bool` parameter, the `submitted=True` call, nothing else. Hunt a deletion
wherever a link grows past those (link 0 deletes the scenario's three duplicated helpers, § Link 0). Measure `git diff --shortstat b88508637 HEAD -- promptpotter tests webapp scripts` per
link, as +added / −deleted, and the two test rows (`complexity_ledger.py`): `test_facts` rises by 1 and `test_lines` by the
scenario's 38, both link 0's, and nothing else.

## Owns
By def, wherever it lies; nothing else.
- **Link 0:** the scenario commit's files, resolved and re-pointed as § Link 0 says and untouched afterward:
  `scripts/offline_run.py` (the scenario's `BANKED_ARMS`, `banked_answer`, `lost_at_the_bank`, `run_banked_arms`, its `Leg`
  row, `--banked-arms` knob and dispatch; S5's `reviewed_world`, `at_gate`, `world_half`, `counted_in` are read, not edited),
  `tests/journeys/served_leg.py` (`banked_answer_applied`, its import and registration), `tests/journeys/test_served_leg.py`
  (+5), `docs/developer/offline-run.md`, `scripts/complexity_ledger.py` (`BASELINE`).
- **Link 1:** `domain/records/rounds.py` (`RoundProposedRecord` alone), `application/bench/node_context.py`
  (`bank_proposals`), `application/runner/round.py` (`:119–121`, `:350`), `application/maintenance/steps.py`
  (`_rounds_name_their_press`, one `Step`), the generated files.
- **Link 2:** `infrastructure/store/campaign_store.py` (`void_inbox`/`declare_stop`'s call), `infrastructure/store/command_log.py`
  (docstrings at `:406–409`, `:520–523`), `application/initialization/open_cycle.py:127`,
  `application/jobs/launcher/admission.py:476`, `application/run_phase_control.py` (`:196–199`, `:212`),
  `infrastructure/store/CLAUDE.md` (one bullet).
- **Every link:** `docs/specs/code-debt-cleanup.md` (R01's lines alone: `:31`, `:70`, the row `:80–85`), `CHANGELOG.md`,
  `scripts/complexity_ledger.py::BASELINE` (`--rebaseline`, last commit), the generated files (regenerated, never
  hand-edited).
**Never touch:** the holdout; `domain/command_events.py`, `domain/records/box.py` (filed command/box models: their
digests stay); `application/runner/round.py`'s gate logic beyond the lines above; `domain/cycle_state.py`
(`_launch_entered`, `resumed_from_round`), `infrastructure/run_state.py`, `domain/phases.py`,
`infrastructure/store/campaign_store.py::declare_ended` (all r01g's, landed); `application/jobs/reaper.py`;
`infrastructure/store/stores.py` (R06); `tests/edges/test_step_homes.py`;
every existing step home; `optimizers/**`; **the live box**.

## Shared with running chains
Landed before your base, so not shared any more: r30e, r24 link 1, r24a, r30d-1, r30d-3, r30d-4, r24c, r01g, r24b.
The generated files, `served_contract.py`, `CHANGELOG.md`, the ledger and `BASELINE` are re-made or regenerated by
whichever lands second, by their scripts. **`landing_key.json` and `STEPS` are never shared:** a chain abreast that
moves the landing key SEQUENCES with this one (r24's brief names a future "chain C" that makes the key hash the
recorded command payload shapes; it sequences after this one or before, never abreast). Only these run:
- **r24 link 5** (not dispatched): `CandidateFacts.fate`, `hierarchy_subtree.py::_Build._candidate`, `lineage-tree.ts`:
  the same generated files and `SERVED_CONTRACT` again, if it ever lands beside this chain: regenerate, never hand-merge.
- **r30d-2** (`r30d-slow-facts.md`, the gate and test-suite links): its brief lists `scripts/offline_run.py` (`build`'s eviction
  alone), `tests/journeys/served_leg.py` (`nested_reads_as_top`'s one line), `docs/developer/offline-run.md`,
  `scripts/complexity_ledger.py::BASELINE` (which it never raises), and `docs/specs/code-debt-cleanup.md`'s R29/R30 rows. Same
  files as link 0, disjoint defs and lines: whichever pushes second re-picks the other's hunks, re-counts line numbers and
  `BASELINE`, and a conflict outside § Link 0's named hunks stops it. A leg-store entry re-keys on this chain's
  landing-key move: name it in the report.
- `docs/specs/code-debt-cleanup.md`: R01's lines only (`:31`, `:70`, the row `:80–85`); R24's and R29/R30's rows are theirs.

## Symptoms (each assigned; list every other one you meet, fixed in the link where one edit in an owned file closes it)
- **Landed, NOT built here: s2-report Symptom 1, a launch lost at an arms gate resumes from its first round.** It was
  `r01g`'s (`f6ddba577`, judged by S5's leg `potter/gate-lost`): `run_state.py:61` reads a producer-less run lost at a gate
  owed (`SILENT`), so `declare_ended(PRODUCER_VANISHED)` (`campaign_store.py:201`) ends it, its `Ended` record clears
  `domain/cycle_state.py::_launch_entered` (`:523`, cleared `:592`) and `resumed_from_round` (`:740`) names the gate's round.
  Do NOT edit those files; the exactness argument of § WAITS-ON rests on them.
- **Said:** the reap of a gate-lost launch is a run boundary: `declare_stop`'s `void_inbox` (`campaign_store.py:189–193`)
  voids a press filed but never taken. A press taken and banked stands (`StandingRounds.submitted`) and `operator_arms`
  applies it; after this chain the boundary files that one `applied`, the never-taken press stays `voided`. Say in the
  report which one your boundary's `applied` meets.
- **Said:** `standing_submission` still pairs a press to its gate by time (an ask filed before a gate opened answers none).
  That pairs an ask to a gate that has no id, not a bank to a press; it stays.
- **Said, NOT built (not this chain's files):** s2-report Symptom 2, `offline_run.py::_PROSE_CLOCK` / `derived_files`: `potter/l4-pin`'s
  derived digest reads wall-clock `row N waiting — since HH:MM:SSZ` lines. A holdout file; a scenario change of its own.
- **Said:** the scenario is Windows-only (a kill and a token handover); Linux CI runs the leg only if it can, else skips it:
  report what the gate printed.

**Push:** `arc/r01f-banked-answer-applied` (and `wip/r01f-banked-answer-applied` after every commit). **Report**
(common.md § FINAL REPORT; `out/r01f-banked-answer-applied-report`), and beside it: the landing key old → new and the ledger
row's digest, each shown moved before the step was written, `command log` and `box log` digests unmoved;
`SERVED_CONTRACT` old → new; the step's `said` line on home `437e5045d3700d5a` and the byte-equal second walk; the leg's red at
base (verbatim) and green at the tip, three equal builds; every behaviour key unmoved; the interim read said; link 0's nine
conflict hunks and the re-point as resolved, and the fold onto `lost_child` with S5's leg byte-equal (§ Link 0); **for the lander:**
`land-data --dry-run` on the desk names this step's line with its count (`N round(s) filed before a round named its
press`), or refuses, named, before the restart; and the r30d-2 and r24 link 5 rebases.
