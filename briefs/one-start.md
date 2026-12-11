# one-start: a job's hold closes where its job ends; START is the exit's one act, a paid call's too

**VERDICT: build now, small.** Two links, no key, disjoint from every running chain by def. Row 3 (the
interrupt reported nowhere) is NOT built: see Next pass 1.
**BASE:** `aea1aa00c` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote; a file it
cannot translate refuses the landing, named; NEVER a wipe (operator, 12-04). This chain ships none.
`gate.py --against` takes a revision.
**Keys:** NO behaviour key moves: no file under `optimizers/**`, the toolkit or `variation/` is yours. At BASE:
potter `8a4054bdd07e414c`, capo `a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi
`0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`. **Landing key `973c27ee2973b68d` stays** (a merge
chain is moving it now): no box line, no field on one (`domain/records/box.py`), no charge line kind. A link that
needs one stops and is named; never regenerate a key.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- opening-exit (`520f064d6`) made the exit a release by job id and filed three rows on what it left
  (`code-debt-cleanup.md:482–489`). Each is a state told twice or told nowhere.
- `backbone-v2.md:83`: holds are leases, every holder a job. `:56`: one book, a hold then a release. The job's
  end and its hold's close are one ending with two writers in two orders.
- Root CLAUDE.md § Working: a state the system can enter but not report is the costliest bug here: a paid call
  that ran and reads "refused" (link 2). Row 3 is the same class and waits (Next pass 1).

## Where the plan is wrong
- **Row 2's re-test cannot hold as worded.** `git grep -c "LaunchMove.START" -- promptpotter` is 4 lines in 4
  files at BASE, two of them the move's own definition (`registry.py:264`, `domain/job.py:90`). The fact is the
  call sites: `git grep -cE "move\(.*LaunchMove\.START" -- promptpotter` 2 in 2.
- **Two sites is not the wrongness; three jobs start three ways.** `JobRegistry.move` is already the one writer.
  A run STARTs, then enters (`entry.py:355–356`). A pass takes its boundary, voids, closes the dead bench, opens
  its book, then STARTs (`admission.py:410–417, 439–450`). A paid call never STARTs (`admission.py:355–366`),
  so any raise inside its call reads `started_at is None` and is filed as a refusal on its END line
  (`registry.py:322–327`), which `command_reading.py:84`, `machine_status.py:187` and `quota.py:149` read.
  PLAUSIBLE, read not run.
- **Row 1's "the release writes both" names the wrong def.** `JobRegistry` holds no book; `release` has 11 bare
  test callers in 4 files and three in-registry enders (`registry.py:220, 243`, the sweep) that close no hold and lean on
  the lease (`wallet_store.py:195–199`, `holders.py::hold_released`). The one ender that holds a book is the
  exit. The second closer is `close_cycle` (`entry.py:133`), in the opposite order: stop, hold, then END at the
  exit; the exit closes the hold, ENDs, then stamps (`opening.py:53–62`).
- **The Release line stays.** `ChargeBook.money()` already drops a hold whose job ended, but only by asking the
  box per open root (`money_fold.py:163–183`); with no Release every ended job stays in `Money.open` for good.
  PLAUSIBLE. Do not delete the line to get "one write".
- **Row 3 is dropped from this chain.** Its root as filed is a box line: a landing key move and a step in the
  fenced `steps.py`, while a merge chain moves that key. A keyless form may exist (Next pass 1) but is PLAUSIBLE,
  read not run, and its window is two `asyncio.to_thread` awaits (`entry.py:355–356`): a cancel lands at the
  await while the thread runs on. Build neither form here.

## Links (one commit each)
**Doors:** every job is asked at `admission.py::request_jobs` and run at `entry.py::run_job`, `paid_pass` or
`paid_call`, from all five entry points; each link lands below them once. No route, served shape or generated
file moves: regenerate types and specs and expect no diff.

### 1. A hold closes at its job's end, in the exit [no key; named value move]
- **Wrong:** `opening.py::release_run` (:96–100) is called by the exit (:53) and by `close_cycle`
  (`entry.py:133`); its guard reads the whole account's money (`money().open`) at every exit to survive the
  double call.
- **The decision:** the exit is the one closer: it ends the job and closes its hold, in one order, for every job
  it holds. `close_cycle`'s call and `release_run` go. Whether the job has a hold is read off its own lines
  (`Job.granted`, `registry.py::known`), not off the book.
- **Named move:** a run's hold closes at its END, after `drain_cycle`, not before it. Prove no reader sits in
  between: `declare_run_stop` (:131) and the inbox void stay before the close.
- **The traps:** a rebase's cut never closed the hold (`entry.py:128–129`, `close_cycle(…, rebasing=True)`
  :172) and must not start to. A hold can be filed before its ADMIT line (`registry.py:61`): "has a hold" read
  off `Job.granted` misses it, and the lease alone frees it today; say which read you take. An exit that
  does not hold its job (`JobRegistry.holds`, `opening.py:51`) closes nothing, as today. Nine reads fold the book
  unleased (`git grep -n "money_on(" -- promptpotter`, less `wallet_store.py:199`): none may read a job hold's
  openness; name any that does.
- **Callers (measured):** `close_cycle` is called in `entry.py` alone (:172 rebasing, :280, :310);
  `run_optimization` by `run_job` (:357), inside the exit, and by `tests/edges/test_open_cycle.py:177`, outside
  one: that fact's hold loses its closer, so it opens the exit or says why it holds none.
- **Holders:** `opening.py:49–54, 96–100`; `entry.py:33, 130–133`; `tests/edges/test_account_spend.py:49, 522`,
  `test_admission_holds.py:41, 528`, `test_admission_races.py:34, 388`, `test_ceiling_admission.py:39, 117`.
- **Probe:** `git grep -c release_run -- promptpotter tests` 12 lines in 6 files → 0; `git grep -cE
  "charges\.release\(" -- promptpotter` 3 in 2 → 3 in 2 (the exit's, and `spend_book.py`'s two).

### 2. START is the exit's act, for every job [no key; named value move]
- **Wrong:** the three starts above; `_start` (`entry.py:332–337`) re-reads the job to raise "gone before its
  START", `_pass_started` drops `move`'s answer, `paid_call` files nothing.
- **The decision:** `Opening.start()` files the move and answers the started `Job`, raising where it is gone.
  `run_job`, `paid_pass` and `paid_call` call it; the clock stays the START line's (`LaunchClock`, :337), the
  order at each site stays (a run before `enter_cycle`, a pass after its book).
- **First, prove for a paid call:** what its END line reads today on a raise, an interrupt and a clean end, and
  which served surface reads that refusal. **Named move:** a paid call's job reads RUNNING while its call is
  out (`machine-status` serves `started_at`, `machine_status.py:33, 48`: a call newly lists as started), and a
  raise in the call ends it unrefused. If a served surface needs the refusal, the call keeps no START,
  said, and the link is the two sites.
- **The traps:** `LAUNCH_MOVES[START]` takes ADMITTED or HELD (`job.py:90`): prove a paid call is ADMITTED at
  :355. A STARTed slotless job must not read as a cycle's producer (`holders.py::CycleHolder.producing`) or take
  a slot (`registry.py::has_room`).
- **Holders:** `admission.py:355–366, 417, 439–450`; `entry.py:332–337, 355`; `opening.py` (the new def).
  The 6 test sites in 5 files that file START on a bare registry stay: they build registry facts.
- **Probe:** `git grep -cE "move\(.*LaunchMove\.START" -- promptpotter` 2 in 2 → 1 in 1 (`opening.py`); jobs
  that run with no START line: 1 kind (`PaidCall`) → 0.

## Owns
The defs and holders above. **Shared files** (edit only your defs):
- `runner/entry.py` (357 lines): yours `close_cycle` (:67–136, the :130–133 lines), `_start` and `run_job`
  (:332–357). `run_optimization` (:296–319) stands. The merge chain has `_cut_rebase_fork` (:191–216): never touch.
- `jobs/launcher/opening.py`: yours `Opening.__exit__`, the new `start`, `release_run`. `land_job` (:103–108)
  stands: `bench/fork.py` calls it.
- `jobs/launcher/admission.py`: yours `paid_call`, `paid_pass`, `_pass_started` (:346–450).
- `docs/specs/code-debt-cleanup.md`: § 06 rows :482–489 only. `draft-refuses` edits § 07 (:580–583).
**Never touch:** `application/optimizers/**`, potter's package, `domain/pipeline_manifest.py`,
`domain/pipeline_schema.py`, `maintenance/steps.py`, `landing_key.json`, `bench/fork.py`, `cycle_state.py`,
`tests/edges/test_landing_steps.py`, `scripts/complexity_ledger.py` BASELINE, generated key files;
`scripts/processes.py`, `scripts/gatehouse/**` (`gate-hubs`); `domain/records/box.py`'s lines, `domain/job.py`,
`wallet_store.py`, `money_fold.py`; `initialization/mint.py`, `stages.py`, `commands/launching.py`,
`LaunchRequest`, `Launched` (the operator's pending call). No file is shared with `draft-refuses` but the ledger.

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, no row raised (`package_lines` baseline
  103246; this chain is expected net negative; a raise is reported as a number, never edited in).
- **At the tip:** the full gate, then `gate.py --against aea1aa00c`: every key, fingerprint, the estimator,
  `WORLD` and each leg's decisions and LLM requests UNMOVED. A leg's charge lines may reorder against its box
  lines (link 1): named by leg if a digest reads it. `scripts/offline_run.py` names no paid call or pass
  (`git grep -cE "paid_call|PaidCall|paid_pass"` is 0), so link 2's move reaches no leg by that door.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing.
- **Docs, same commit:** `opening.py`'s docstrings; `entry.py:347–348`; `application/CLAUDE.md:60–61` where it
  words the exit; ledger rows :482–489 closed per link. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- A pass's entry (`void_inbox`, `close_dead_bench`, `admission.py:444–445`) repeats two of `enter_cycle`'s acts
  (`open_cycle.py:132, 138`): one cycle entry, two spellings.
- `Opening.granted` raises on a job read before its admission (`opening.py:82–86`).
- `registry.py::_end` decides "refused" off three unrelated facts in one expression (:322–326).
- `tests/edges/test_reset.py:30` defines its own `_pass_started` beside the production def's name.

## Next pass (by def)
1. **An interrupt after START and before the entry is a pause** (row :487–489). Two forms, weigh first:
   (a) [no key] the runner's declaring scope opens at START: `enter_cycle` inside the `try` whose `except`
   closes the cycle (`entry.py:304–310`), which makes `run_job`'s comment (:347–348) and `release`'s rule
   (`registry.py:331`) true; it must survive a cancel at a `to_thread` await and file no `CycleFinal` for a
   run that never ran. (b) [landing key: one step in `STEPS`] the entry is a box line, after the merge chain's
   key move lands. A pass has no such window: it STARTs last.
2. **One cycle entry for a run and a pass** [no key]: the first Symptom, once 1 settles what entry is.
3. **The request goes: every mint runs in its job's process** [operator's decision]: opening-exit § Next pass 1.

**Push:** `arc/one-start`. **Report** (`out/one-start-report`, ≤400 words): links +added/−deleted; probes before
→ after; link 1's reader sort and the hold's moved instant; link 2's paid-call cells and whether it STARTs; every key and digest unmoved (or named); the landing key; gate and
`--against`; Rows; Symptoms.
