# pa1: a pause reaches everything it names

You are chain **pa1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus.** Your files: `presentation/cli/commands/launch.py`, `application/commands/launching.py`, `application/jobs/`, `application/bench/fork.py`, the run's inbox
  (`settle_inbox`, `onto_fork`, `arm_run_controls`), `docs/operations/persistence-and-state.md`. `ln22` lands wr2's and ev2's edits in `launch.py` beside you.
- One commit a finding. After them, sweep once for the same mistake: a press, a cancel or a limit that is accepted and then reaches fewer jobs or cycles than
  its own words name.

## 1. `new ... --root A --root B`: Ctrl+C says it pauses every root, but a root with no cycle yet is skipped without a word and runs to its full budget
`promptpotter/presentation/cli/commands/launch.py:350` · important, worse

**What happens.** State: `promptpotter new <dataset | FILE | --draft ID> --root A --root B`; root A holds its cycle, root B does not yet. Each root runs in its own detached process (launch.py:339, jobs/spawning.py:12-17) and does not mint until every earlier root of the act has STARTed or ended (commands/launching.py:806-818). So a later root has no cycle for the whole opening of the roots before it. I did not measure how long that lasts.

Path: the first Ctrl+C calls `pauses()` once, and it keeps only jobs whose `hop` is not None (launch.py:350). Root B is dropped. Nothing is printed, because this watcher does not pass `unheld=True` as the one-root watcher does (launch.py:102, 357). Pressed before any root holds a cycle, it pauses nothing at all. Root B then mints and searches. The second Ctrl+C only raises KeyboardInterrupt in the watching terminal, which prints "Paused. Completed work is saved." and exits 130 (cli/main.py:861-866) while B runs on in its own process. `cancel` of the start is refused in the same window (launching.py:430), though that refusal does say so.

Wrong outcome: the operator stopped the whole start and was told "Paused", but every root that had not minted spends up to its admitted budget.

Origin: the base's `head-to-head` verb had the same `pauses()` and the same promise ("Ctrl+C pauses every arm"). The base's `new` and check-in always ran one root in the terminal's own process, where this cannot happen. The diff brings it to `new` by name, by file and by draft. No row of code-debt-cleanup.md covers it.

**What the second reader found.** Traced end to end, and the terminal's half run. A start with two or more roots runs each root in its own detached process (`_started` passes here=False; `jobs/spawning.py:15-17`: new process group on Windows, `start_new_session` on Linux). So a terminal Ctrl+C reaches no root, and nothing ends one when the terminal exits. `_watch_all` prints `Ctrl+C pauses every root` (line 347, INFO, shown), but its press sends a pause only for jobs whose `hop` is set (line 350). `hop` stays None until that root's own mint lands it (`initialization/mint.py::_minted`), and a later root waits in `launching.py::_root_turn` until every earlier one has STARTed or ended. `_ctrl_c` is called here without `unheld=True`, which the one-root `_watch` passes, so a skipped root is never mentioned. A second press only raises KeyboardInterrupt.

Runs:
- My snippet used the real `_watch_all`, `_ctrl_c`, `_root_turn` and box log on a private data root. One Ctrl+C with A landed and B waiting sent only A's pause. A ended, B's turn came and B went to RUNNING. The second Ctrl+C quit the terminal with B still RUNNING; there `main.py` prints `Paused. Completed work is saved.`
- The first reviewer's snippet, rerun, shows the worse case: a press before any root has landed sends nothing and says nothing.
- That B then spends up to its admitted budget is by trace; no paid run was made.

Guards looked for: roots asked together never queue, and `cancel` of the start refuses out loud (`launch_cancels`). No row of code-debt-cleanup.md covers this.

Window: the opening only, which is each worker's start-up (about 5 s of imports in my snippet runs) plus the earlier roots' openings. In the desk's real logs, 36 single starts took 1.3 s median, 10 s p90 and 428 s max from ask to START. Those logs hold no multi-root start.

Origin: the same lines stood in the base's `cmd_head_to_head` (`Ctrl+C pauses every arm`) and `_arm_turn`, so a comparison started by dataset name already had the defect. The diff widens it to `new FILE` and `new --draft` with several roots, which in the base ran one job under `_watch`.

**A fix it proposes.** Let a `cancel` of the start's command stand for every job of that start: `launch_cancels` accepts it while a job holds no cycle yet, and each root's job reads it in `_root_turn` and again before its mint, ending `command_cancelled`. `_watch_all`'s Ctrl+C then sends that one `cancel` of `answer.command_id` instead of its own list of hops.

**Ruled:** one stop for the whole start, at every door that starts several roots (terminal, page, API, embedded run), not a terminal list. A root that never opened a cycle ends as cancelled, having spent nothing.

## 2. A pause or `cancel` accepted while L2/L3 writes the reply that forks the line is voided at the cut, and the same run goes on spending on the fork; a standing Max speed is lost the same way
`promptpotter/application/bench/fork.py:194` · minor, pre_existing

**What happens.** State: a potter run (it ships `rebase_capability: true`, assets/optimizers/potter/pipeline.yaml:197) whose L2 or L3 reply proposes a rebase. Someone pauses the run or cancels its launch while that call is out.

Path: the loop polls for a pause at runner/loop.py:67 and then enters the round. The L2/L3 call (optimizers/potter/members.py:572) is not cut by a pause; the polls inside sends cover only waits for room, pacing or an outage. Its reply raises StopLoop(REBASED) (members.py:619). `cut_run_fork` moves the same job onto the fork and files the parent's stop (fork.py:193-194), and that stop's `settle_inbox` voids the untaken pause (store/campaign_store.py:198, 204). The run's control is re-armed on the fork (initialization/open_cycle.py:176) and reads only the fork's presses (run_phase_control.py:114), so it never sees the pause.

Wrong outcome: the run keeps spending under the same job until someone presses again or its budget ends. A `cancel` of the launch files this same pause and itself ends `applied` (cycle_acts.py:59, launching.py:435, dispatcher.py:130), so an unattended caller has been told it is done. In a terminal the first Ctrl+C is used up, so the next one force-quits. The window is narrow: only the layer calls of a round that forks.

The look-ahead loss needs no timing. An `auto` Max speed press is served as standing "every round, until pressed off" (command_payloads.py:203), but it stays on the parent, so after any in-run fork the run walks one cell at a time. `resume --on-divergence fork --lookahead max` on a line that diverges presses the parent (launching.py:920-922), and the fork, cut by the same function (bench/resume.py:200-209), starts unarmed.

The base has the same code. persistence-and-state.md:88 defines `voided` as "its run ended untaken", which is untrue here because the run goes on. No row of code-debt-cleanup.md covers it.

**What the second reader found.** Both halves hold by trace, and the first reviewer's snippet, rerun on the real command log and `RunControl`, agrees. Under one job, the parent reads pause=True and Max speed, while the fork reads pause=False and one sample at a time. After the boundary the pause is `voided`.

Path: the last pause poll before a round is `runner/loop.py:67`. `open_round` then runs the critique, L2 and possibly L3 with no poll while a request is out; the polls in `send_pacing.py` and `spend_book.py` sit in held waits only. `potter/members.py:619` raises REBASED, and `entry.py::_run_line` cuts the fork without asking again. `cut_run_fork` lands the same job on the fork, then `declare_stop(parent)` calls `settle_inbox` sparing nothing, which voids the pause. REBASED counts as a success, so `take_pause` never runs at the cut, and `arm_run_controls` reads only the fork's own inbox. A `cancel` of the launch files that same pause, so it is lost too, while the cancel itself reads `applied`.

Not deliberate: the job's hold is still live, whereas `persistence-and-state.md:88` defines `voided` as `its run ended untaken`. `onto_fork` even re-asks a task cancel on the fork. No row of code-debt-cleanup.md covers it.

One correction to the title: a standing (`auto`) Max speed is not voided. It stays `accepted` on the parent and the fork never reads it. That happens at every in-run cut, including the fork a resume cuts at run init, not only inside the window.

Severity lowered from important:
- The window from the last poll to the cut was 3 to 6 s on the five real rebases in the desk's ledgers. All five were inner cycles, where an operator's pause stands on the enclosing run and survives.
- Account-cycle evidence is thin: no rebase, 9 critiques (max 3.8 s) and 2 L2 calls (max 24.5 s).
- The spend stays within the admitted budget, the parent's page names the fork that runs on, and a pause on the fork is taken.
- Losing Max speed costs time, not money.

Origin: `cut_run_fork`'s order, `settle_inbox`, `onto_fork`, `open_round`, the run-init divergence cut and the look-ahead reads are the same at 60157bdea.

**A fix it proposes.** A press stands for its job's hold, so the cut should carry it: in `cut_run_fork`'s gated step, after `land_job` and before `declare_stop(parent)`, hand that hold's untaken presses and the standing `auto` look-ahead to the fork's subject. The parent's boundary then has nothing of a live job to void, for a rebase and a divergence fork alike.

**Ruled:** the press belongs to the job, so the cut carries it to the cycle the job goes on in; the same for a standing Max speed.
