# r25c-refusal-reaches-the-pane: r25b merged with r04 loses a refused launch's word on its pane

**BASE:** `git fetch origin`; branch from the tip of `origin/release/next` (`8bf920ffc` or later: it holds r04's
landing, `git grep -cwE "MintAsk|LaunchRequest" origin/release/next -- promptpotter` prints nothing) and make ONE
commit that is `git merge --squash origin/arc/r25b-ray-page-past-the-bound` (it merges clean; message "r25b as
built"). Push that at once to `wip/r25c-refusal-reaches-the-pane`. Everything below is found and fixed on top.
`git show origin/brief/wave-5:briefs/common.md` binds you; where it differs, this brief wins (no wipe; `gate.py
--against` takes a revision). **Read first:** `git show origin/out/r25b-ray-page-past-the-bound-report:report.md`
and `git show origin/brief/wave-5:briefs/r25b-ray-page-past-the-bound.md`.

**ROOT (R25, the same root r25b closed):** a served value is its aggregate plus the live round, and a reader
holding a stream learns of every fact that moves what it is served. r25b was built on `d67c6d0f9`, before r04
landed; r04 files a launch's refusal on its job's box END line and serves it as the cycle's last claim
(`run_state.py::derive_run_state` → `RunState.refused_with`), read by the webapp's one launch hook. On the merge,
that word never reaches the pane.

**THE FACT (reproduced by the lander, twice, on the merge; green on `8bf920ffc` alone in its landing gate):**
`cd webapp && node e2e/start.mjs e2e/cold/launch.spec.ts --project=cold` → the test at `:108` ("a resume, an
applied lens and a steered fork refused at their money admission say so on their pane") fails at `:125`:
`getByText(/This campaign's ceiling .* is used up/)` stays at 0 for 120 s after the resume's ack was OK. The
spec's first test passes. Run it yourself first on your base commit (red expected) and on `origin/release/next`
(green expected); if both are green or both red, say so and find out why before touching code.

**Find the root, do not patch the pane or the spec.** Suspects, in the order r25b's own report offers them:
- r25b link 2: `CycleLedgerTail` keeps one line cursor and opens no file; a restarted index sends one
  `stream_snapshot`. Does a job's END line (a box-log line, not a cycle-ledger line) still move the stream the
  pane holds, and does the frame that follows carry what the hook re-reads?
- r25b's symptom, in its own words: "`application/cycle_reads.py::cycle_event_frames`: every frame after the
  first gets `payload=None`, a restart's snapshot too; root: the dashboard belongs to whoever makes a snapshot
  frame". If the pane's read of the last claim rode a payload that is now null, that is the root: fix it where
  the frame is made, for every reader.
- r25's stamp (landed `aad7e9f7c`): "a series version is a stamp". Is the cycle's last claim inside the stamp by
  value? A refusal filed on the box log that does not move the stamp is never re-served.
State which it was, with the red → green fact at the layer where it is decided (an edge or rule fact on the read
or the frame, red on your base), BESIDE the e2e. Parity: the same refused resume read at REST
(`/commands/{id}` and the cycle's run state), the host task and the terminal says the code
`campaign_ceiling_held`; if a door other than the webapp also lost it on the merge, it is the same root.

**WHAT STAYS OPEN OF R25 AFTER YOU:** nothing; § R25 stays DONE as r25b wrote it. Nothing is filed as a row. A
smell in a file you own is fixed. A fact you cannot make green stops the chain with its reason, on a pushed
green prefix.
**Owns:** r25b's Owns, plus `application/cycle_reads.py::cycle_event_frames` and the one def that stamps or
frames the cycle's last claim, wherever the root is. **Never touch:** chains abreast: r17 (bare raises and
refusal codes in `jobs/`, `commands/`, `shared/errors.py`), r23d (`pipeline_resolve.py`, `mint.py`,
`views/measurement_log.py`), r27 (`potter/**`, `bench/cycle.py`), r30b/r29 (`scripts/`, `tests/world.py`, test
helpers, `conftest.py`), the webapp's launch hook and `e2e/cold/launch.spec.ts` (r04's: they are right; if you
conclude one is wrong, stop and say why with the evidence).
**Also yours, since r25b named it and it is the same spec:** `e2e/cold/launch.spec.ts:34` red 2 of 5 under a
loaded gate ("the steered fork is refused `campaign_ceiling_held`"; r25b's suspected root: the spec forks before
the paused parent's hold is released). After your fix run the whole cold project 5 times beside four CPU
burners: 5 of 5 green, or name the product race (an ack before the hold is released is a state the system
enters and cannot report) and fix it at the release, not with a wait in the spec.

**Proof:** per fix `gate.py --changed`; at the tip the full gate green (playwright included);
`gate.py --against origin/release/next --derived`: decisions, requests and derived files UNMOVED or named;
behaviour keys and the landing key UNMOVED (a move is a stop); `package_lines` not raised unsaid.
**FOREGROUND:** never end your turn on a running background sub-agent or command.
**Push:** `HEAD:refs/heads/wip/r25c-refusal-reaches-the-pane` after every commit;
`HEAD:refs/heads/arc/r25c-refusal-reaches-the-pane` at the green tip (the only arc you may push). Report to
`out/r25c-refusal-reaches-the-pane-report` (`report.md`, ≤250 words), first line
`ARC: arc/r25c-refusal-reaches-the-pane on <base>`: the root in one sentence, red → green at both layers, the
5-run count, keys, gate. No "Rows to file" section.
