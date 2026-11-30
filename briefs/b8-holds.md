# b8-holds: a line's end releases its hold; money is counted once per send (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `2e7c212c8`. It holds `53bbfd785` (`CycleHolds.stopped`, read at `holds.py::_share` and
`_live_on`), which is a reader-side fix this chain moves to the writer.

**The design is decided.** Read `origin/brief/wave-5:briefs/recon8-out.md` § B. A cycle's stop is not the release,
because a rebase records the parent's stop and runs the fork under the same job hold. The release belongs to the line's
end. A late bill is drawn safely (`money_fold.py::_bill`), and a new send on a released hold is a `KeyError`.

**Links.** Each link is one commit.
1. **The line's end releases.**
   - In `runner/entry.py::close_cycle`, inside `if not rebasing:` and before `declare_run_stop`, call
     `release_run(session.store, <the claim's hold_id>)`. The release comes first, so a reader that sees the stop finds
     the hold closed.
   - Where the cycle holds no claim, nothing is released there.
   - The set-aside's Release stays after the stop (`entry.py:351–353`).
   - `release_run` appends only where the hold is open, as `release_aside` does, so each job files one Release.
     `Opening.__exit__`'s `release_run` stays for every job with no line end: a scoring pass, a paid call, a raise
     before `running_on`, and an inner seat.
   - The link's first test pins the stop's `StopSpend` unchanged, because `spend_counts` builds a book on the released
     hold (`entry.py:99`).
2. **The readers read the book, and `CycleHolds.stopped` goes.**
   - `holds.py:134` and `:166` read the hold's openness in the charge book (`money_on(stores.charges.path).open`)
     through one helper.
   - `CycleHolds.stopped` and its fold lines go (`cycle_state.py`, about 8 lines). That brings `cycle_state.py` back
     under its ≤ 1,395 bound.
   - Verify first that every admitted job `_live_on` lists holds an open hold in the book. `hold_job` has two callers;
     `slotless_opening` shows only `hold_on`. If one does not, the reader keeps its form for that job kind, and you
     name it.
   - **The account's coupon** (§05, "The account's coupon hold outlives a recorded stop"): it closes with link 1, since
     `held_back` reads the released hold. Its test: a launch admitted between a sibling's recorded end and its job's
     exit is held back none of the sibling's coupon.
3. **A judge stage says who answers it.** `domain/judges.py::JudgeStage` gains the `answered_by()` that
   `pipeline_params.py:138` has. `isinstance(…JudgeStage)` goes at `free_tier.py:189`, `:190` and `holds.py:631`. Done
   when `git grep -nE "isinstance\([^)]*JudgeStage" -- promptpotter` is empty.
4. **The spend book counts once per send.**
   - `spend_book.py::_left` / `_count` re-read the money on every call: in `tests/test_archive.py::line`'s build that is
     197 sends, 1,129 `_left` calls and 1,940 `money_on` calls.
   - Each send reads the money once, and its checks share that read, inside `spend_book.py`. `read_model.py` is
     b8-home's, so this link never touches it.
   - Done when a cProfile of `line` reads at most one `money_on` call per send.

**Done when:**
- `git grep -n "\.stopped" -- promptpotter/application/jobs/holds.py` is empty.
- The JudgeStage grep is empty, and the per-send count holds.
- `tests/test_spend.py::test_a_sibling_whose_run_recorded_its_stop_holds_none_of_the_ceiling_while_its_job_exits` still
  passes. Rename it if its subject is now the line's end.
- The cold e2e `webapp/e2e/cold/launch.spec.ts` steered fork passes.
- The full gate is green.

**Owns:**
- `application/jobs/holds.py`, `application/jobs/launcher/opening.py` and `runner/entry.py::close_cycle`;
- `domain/money_fold.py` and `infrastructure/llm/spend_book.py`;
- `domain/judges.py`, `pipeline_params.py:138`'s neighbour and `free_tier.py:189–190`;
- `CycleHolds` in `domain/cycle_state.py`;
- the test lines that name these.

**Shared by line:** `runner/entry.py` and `free_tier.py` with b8-home, which owns their home lines.

**Not yours:** `infrastructure/store/*` and `config/paths.py`, which are b8-home's.

**Data.** No SURVIVOR shape changes. A run's ledger gains its Release earlier; name it if a behaviour key or digest
moves, old → new. Every leg must read UNMOVED on decisions and requests.
