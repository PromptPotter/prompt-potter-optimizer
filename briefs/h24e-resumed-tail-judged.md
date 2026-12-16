# h24e-resumed-tail-judged: a tail resumed on a cursor serves exactly the lines past it; a cursor of another landing is answered a snapshot

## House rules
**Model: Opus.** A judge chain: you build a holdout and **never edit `promptpotter/`, `webapp/` or `examples/`**.
**BASE: <BASE>** = `origin/scn/r24d-bdn` as you fetch it (no fixed sha: the lander re-freezes it on release/next
after `arc/r24d` lands) = release/next plus h24d's two holdout commits. Your precedent lives only there:
`run_served_presses` and `tests/journeys/test_served_presses.py` are on no other ref
(`git grep -c SERVED_PRESSES origin/release/next -- scripts tests` prints nothing). **<REL>** is
`git merge-base origin/scn/r24d-bdn origin/release/next`. `briefs/common.md` and `briefs/RUNNER.md` bind you;
where they differ, this brief wins:
1. Form and precedent: judge chain h24d (`git show origin/out/h24d-report:report.md`), its leg builder
   (`git show origin/scn/r24d-bdn:scripts/offline_run.py`, `run_served_presses`) and its rules
   (`git show origin/scn/r24d-bdn:tests/journeys/test_served_presses.py`). Read all three before link 1.
2. **`scripts/offline_run.py` is the judges' shared file**, with r30h, h10b and h16c, each pairwise the one file
   you share. The judges' wave rule: an append to a registry (a leg's name, its builder def, its `Leg(` row, its
   flag) counts as no shared file; an edit to an existing def still counts. Yours are those four appends **and
   one edit to an existing def: your `elif` in `main`**, beside h24d's (`elif args.served_presses:`, `:3276-3277`
   on the scenario branch). Never another line of another def. Never `tests/journeys/conftest.py` or
   `tests/journeys/served_leg.py` (h10b's, r30h's), nor `scripts/gatehouse/*`.
3. `scripts/complexity_ledger.py::BASELINE` you raise on your branch for your gate (`test_facts`, `test_lines`,
   `test_files`); the report names the raise and its admitted loss. The lander regenerates it.
4. `docs/developer/offline-run.md`, `docs/specs/*.md` and `CHANGELOG.md` are the lander's: the report carries their
   lines verbatim.
5. No xdist, no WSL gate, no paid call. Save every ~20 minutes to `wip/h24e`. Push only `wip/h24e`, `arc/h24e`,
   `out/h24e-report`.
6. This h24e is not the START-half judge h24d's brief named (`briefs/h24d-served-presses-judged.md:223,336`);
   h24d's report closed that one ("h24e not needed").

**NOT LANDED:** `git grep -c "RESUMED_TAIL" -- scripts/offline_run.py` prints nothing.

**WAITS-ON (content checks on <BASE>; a false one stops you, named):**
- the freeze was redone on release/next: `git rev-list --count <REL>..origin/scn/r24d-bdn` prints 2,
  `git grep -c partial_panel -- promptpotter/domain/arm_reading.py` ≥ 1 and
  `git grep -cw SERVED_PRESSES -- scripts/offline_run.py` ≥ 1.
- none on r24e: the holdout is built at a base where the code it judges is absent, and reads red there by design.
  `git grep -c "since" -- promptpotter/infrastructure/projections/event_stream.py` prints nothing at <BASE>; if it
  prints, r24e's link 1 landed first: build the same holdout, and the facts must read green.

**What it judges.** Chain r24e link 1 (`briefs/r24e-browser-derives-nothing-2.md` § Link 1): the events read
(`application/read_params.py::CycleEventsParams`) takes a cursor, `since` and `landing` together; every frame
carries `sequence` (the offset of the last ledger line it stands on, a snapshot's too) and `landing` (the landing
the root stood under when the frame was read). The loss it admits (`tests/CLAUDE.md` § When a test exists): a
resumed chat that skips a frame keeps a stale activity with no later frame to correct it (a finished run that
reads running); silent, and no type, module check or existing leg reaches the tail
(`git grep -n "CycleEventsParams\|cycle_event_frames" -- tests scripts` names none).

**The two facts** (each a rule over the leg's filed asks, read off `read.json`; the ledger's lines are read raw off
its file, never through a fold):
1. **A resume is the lines past its cursor.** For a cycle whose ledger holds ≥ 20 lines, the read asked with no
   cursor answers one `stream_snapshot` whose `sequence` is the ledger's last offset (its line count less one) and
   whose `landing` is a string. Asked again with `(since=k, landing=<that landing>)` for every `k` in the last
   ten offsets below the head, it answers exactly the record frames `k+1 … head`, in order, each frame's `kind`
   the `record_type` of the ledger line at its `sequence`, none twice, and no snapshot. Asked with `since` but no
   `landing`, it is refused as input.
2. **A cursor of another landing is answered a snapshot.** The cursor `(head - 3, <any other landing>)` answers
   a `stream_snapshot` first, stamped the head; no record frame precedes it.

**Not held here, by decision:** a root landed again. A landing of a root already at this key rewrites no ledger,
so the old cursor would still name true lines and a fact on it would read red on a right answer; it would pin
"the stamp moved", never the loss. The loss (another history's lines after a real step shortens a ledger under a
kept id) is successor judge chain **h24f**'s (WAITS-ON h10b's committed step home and r24e link 1 landed).

## Census (no commit; opens the report)
1. How a stream read is asked off a leg: the events read's answer is an async iterator that idles on ticks
   (`application/cycle_reads.py::cycle_event_frames`). The builder takes frames until the head's `sequence` arrives
   or, where the fact expects none, the first frame; it never waits a tick for a frame that must not come (bound
   the ask with the frames already due; say how). The leg's caller must stay signed across ticks
   (`cycle_reads.py::_signed_ticks`, `_still_reads`): if the generator ends after its first frame on the leg's
   caller, stop and report the door.
2. `PARAMS_FOR_READ`'s row for the events read at <BASE> and the fields it takes (none of the cursor's): the body
   each ask posts is filed beside its answer or its refusal's first line, as h24d's `served_answer` files them.
3. `gate.py --against <REL>` before any edit: every leg `UNMOVED; derived UNMOVED`, `potter/served-presses`
   `no base`.

## Link 1: the leg
`potter/resumed-tail` (`RESUMED_TAIL = "resumed-tail"`, flag `--resumed-tail`): potter's one-round campaign, as
`run_served_presses` opens its; then reads only. Filed in the leg's `read.json`: the addressed cycle, its ledger's
line count, each ask's body and its answer (the frames, in order) or refusal. Nothing is asserted in the builder,
and nothing is landed, deleted or minted after the run.

**Probe.** `git grep -cw RESUMED_TAIL -- scripts/offline_run.py` nothing → ≥ 3. The leg's wall time in the report.

## Link 2: the two rules
`tests/journeys/test_resumed_tail.py`, two facts as stated above, in `test_served_presses.py`'s form: each clause
appends one line to `wrong`, a refused ask reads as one line and skips its other clauses, and a rule that held
nothing says so ("held vacuously").

**Proof.** At <BASE> both facts read red by design, each by its asks' refusals (the read takes no `since`): quote
the lines in the report. **Echoes** (scratch worktree, nothing committed; the cursor crosses four files:
`read_params.py`, `cycle_reads.py::cycle_event_frames`, `event_stream.py`, and the frame's field on the strict
model in `domain/projection_envelope.py`), so every clause is seen red for its own reason: (i) the cursor ignored
(every ask answers a snapshot); (ii) the cursor honoured off by one (the tail starts at `since`, not `since + 1`);
(iii) the landing ignored (fact 2 answers record frames); (iv) the snapshot stamped the next line, as at base.
Report which clause each echo trips; a clause no echo trips is deleted or sharpened.

## Lander's checks
1. Freeze: `scn/r24e` is the re-frozen `scn/r24d-bdn` with `arc/h24e` picked on it; its `Leg(` row, flag and
   `elif` sit beside h24d's, hunks resolved by keeping both. r24e's link 1 lands after it and must turn both
   facts green.
2. `docs/developer/offline-run.md`: the leg's row (the report carries it verbatim, in the table's form).
3. r30h's link 4 folds h24d's two rules into `served_leg.py::INVARIANTS`; its successor r30i folds these two the
   same way once r24e's link 1 has landed. Say so under R24.
4. File, verbatim: "a ledger shortened by a real step under a kept id is held by no leg; judge chain h24f
   (WAITS-ON h10b's committed step home and r24e link 1 landed) reads a cursor of the home's pre-landing stamp
   against the walked ledger".

## Report (`report.md`, pushed to `out/h24e-report`, in h24d's form)
The checklist, each `done` or `NOT RUN: <why>`; both facts' lines at base; the echoes; per link the commit,
`scripts/` and `tests/` lines +/−, `test_facts`, `test_lines`, `test_files` before → after; `--against <REL>`
(every existing leg `UNMOVED`, the new leg `no base`); `--digests` unmoved; `git diff --stat <BASE> HEAD --
promptpotter webapp examples` empty. Then: Lander's lines (verbatim, check 4's included); Not in this chain (the
browser's reopen; a root landed again, h24f's); Rows closed (none); Rows to file; Symptoms (owed even if empty).
