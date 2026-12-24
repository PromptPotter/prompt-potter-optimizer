# pa1: a pause reaches everything it names

Base f8de4a29a. `arc/pa1`: three commits, each its own defect.

- **1, fixed, 44516c130.** Ctrl+C, `cancel` and a host's stop are one act (`launching.py::cancel_launch`): a root on a cycle pauses, one with none ends `command_cancelled`, unspent.
  - Base: `none-landed` → `cancel: REFUSED task_uncancellable`, both jobs still `admitted`; `one-running` → refused, both ran to `rounds_budget`.
  - Tip: `none-landed` → accepted, both end `command_cancelled`; `one-running` → accepted, potter `paused`, capo `command_cancelled` with no cycle.
- **2, fixed, f7dcaf78b.** The cut files `presses_carried` (`opening.py::land_job`): the job's pauses and look-ahead stand on the fork. A skip or an arms answer still ends with the parent (it names that cycle's walk or gate).
  - Base: pause `voided | run boundary`, fork ran to `rounds_budget`; Max speed: parent True, fork False.
  - Tip: pause `applied`, fork `paused`; Max speed: fork True. A pause accepted just past the cut: base `voided`, tip `applied`.
- **Sweep, fixed, 917a63c3c.** Same mistake at the same cut: a `set-limits` made mid-run, its overshoot, and what is left of `--rounds` or a step.
  - Base: `set-limits` rounds 2 + overshoot reads `applied`, fork stands rounds 3, overshoot False; `--step 2` never pauses (4 cycles, `rounds_budget`).
  - Tip: fork stops at `rounds_budget` on its remaining 2, overshoot True; `--step 2` pauses on the first fork, `--step 3` on the second.

**Proof.** Full gate `--py --web --against f8de4a29a`: 31 of 32 green, 8 of them unchanged since an earlier green on this branch. Red: `equals-main`, `capo/interrupted` and `capo/interrupted/new`, `readout.log` alone, intended by 1: "Paused by command: Ctrl+C" now reads "… command cancelled", as `cancel` always did. Every decision and request UNMOVED. `gate.py --changed`: 2 green; 1 red on that same line and on two generated files, committed since and not re-run alone; 3 had the full gate only.
Not proven: the probes are offline-world scripts; Windows was not run.

**Digests.** `treatment:capo`, `capo-pobb`, `gepa` and `potter` moved, by `behaviour_keys.json` alone, and not by this chain: a full offline run at the base writes the same four keys, so the base's file was stale. `estimator`, `levi` unmoved. Landing key moved: the new command-log row.

**Counts.** `package_lines` 111188 → 111307 (+119; 1: +25, 2: +81, 3: +13), no paying deletion found; the base was already over its 111049 ceiling. `test_lines` 16926 → 16929, `test_facts` 230. No test added.

**Defs touched outside the brief's files.** `mint.py::_minted`; `cycle_acts.py::cancel`; `measure.py` (two calls); `runner/entry.py::_run_line`; `command_events.py::PressesCarried`; `command_log.py::_Inbox.drop`, `_State`, `CommandBook.void_cause`/`untaken`/`_stands`; `tests/edges/test_pass_cancel.py` (renamed call). `launch.py`, shared with `ln22`: `ctrl_c_cancels`, `_watch`, `_watch_all`.

**Scenarios wanted.** `--rebase` with a pause, Max speed, a set-limits or a step pressed as the line forks; a start of two roots cancelled before the second mints.

## Rows to file
- **A limit set on a cycle its run has left stands there alone.** `set-limits` on rounds or a clock, or an `auto` look-ahead, addressed to a parent already superseded is accepted and never reaches the fork (`admission.py::change_budget`, `cycle_acts.py::set_sample_lookahead`). Read, not run.
- **A rounds cap moved between a rebase's remainder and its cut is missed**: `runner/entry.py::_cut_rebase_fork` reads `fork_remainder` before `cut_run_fork` takes the gate. Seen in a probe pressing there.

## Symptoms
- `runner/entry.py:134`: a raise in the cut after its LAND leaves the parent `detached` with no stop; `Session.run_grant` raises in `close_cycle`, masking the first error. Seen at base and tip under an injected fault.
