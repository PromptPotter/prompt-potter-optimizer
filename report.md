# x25-boxlog report

Base `93006d946`. Arc `arc/x25-boxlog` @ `3e5321bda`, one commit (links 1–4). `wip/x25-boxlog` holds the pre-squash wip commit `26e929d23`. It was not force-updated; ignore it.

**Links, by area.** `promptpotter`: +472 / −301, 14 files.
- New: `domain/records/box.py` +229, holding the typed lines and `BoxFold`.
- `jobs/registry.py` +330/−, split ±.
- Net shrink:
  - `holders.py`: −5 path/read functions, plus `BoxLog`.
  - `paths.py`: −6 consts.
  - `job.py`: −3 adapters.
  - `interlock.py`: −landing state.
  - `data_root.py`: −7 rows, +1.
- Why it grows: it is the fold's own substance. A typed line model replaces untyped per-job files. `package_lines` goes 99958→100129, raised in the commit body.

**Red at base.** `test_security.py::test_what_a_queued_launch_did_is_its_lines_in_the_box_log_in_order_and_no_file_of_its_own` fails at base with FileNotFoundError `box.jsonl`.

**Link 3: each state and its test** (all in `test_security.py`):
- **Unfolded line.** It is named in `machine-status` and holds a slot: `test_a_box_log_line_no_fold_takes_is_named_in_machine_status_and_holds_a_slot`.
- **Hold with no admit line.** The job ends refused and holds no money: `test_a_job_dead_between_its_book_hold_and_its_admit_line_ends_refused_and_holds_no_money`.
- **Promoted launch gets its log.** A launch that dies before it takes its job is refused with its stderr tail: `test_a_promoted_launch_dying_before_it_takes_its_job_is_refused_with_its_last_words`.
- **History stays.** `test_an_ended_jobs_history_outlives_every_sweep`. The log is never cut. Its one append rule: `record_pass` appends only when the faults change.

**Wipe.** One new `_RETIRED` row, `jobs/**`: a counted drop at landing. The job, live-jobs, queued, ended, refused, landing and unswept rows are gone. A new SURVIVOR row covers `jobs/box.jsonl`. The CHANGELOG says the daily launch quota restarts. The landing key moves `bed2839e795911e9`→`ec1e6b6a6f4a1556`, as expected, and the arc leaves it uncommitted.

**Readers edited (job-read lines only).**
- `run_state.py`: the refusal is read through `read_box(...).refusals`.
- `landing.py`: the survivor check is `BOX_LINE`.
- `scripts/offline_run.py::left`.

Shared `holders.py` lines, owned by x25-limits: `holder_of` and `hold_released` now read `read_box`.

Also changed:
- `errors.py`: `job_unreadable`→`box_log_unreadable`.
- The `QueuedLaunch` docstring.

**Gate.**
- `--changed`: green, except the landing key.
- Full gate at the tip: 30/31 ok. The one failure is `specs`, on the landing key only.
- Equals-main against the base home: 82/82 legs UNMOVED, derived UNMOVED.

## Rows closed
- "A promoted launch's stderr is discarded until its cycle exists".

## Rows to file
- The command id rides only a queued launch's line. Unqueued lines need `admission.py::admit` and `commands/launching.py`, which are outside Owns. This was cut.
- The box log grows without bound, and a cold start refolds all of it.
- A non-JSON box line refuses every read (`LineIndex` policy). A schema-invalid line, by contrast, is a counted fault.

## Symptoms
- The A/A diagnostic says `capo-pobb a-a: cut 5 of 25 arms (ABOVE ε 0.05)`. This is a report line, not a moved leg.
