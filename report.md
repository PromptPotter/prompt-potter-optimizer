# h24e report: holdout potter/resumed-tail (judges r24e link 1)

**Checklist:** (census 1) done: the leg asks at a host's door (`answer_read`), `Caller(served)` carries no signing, so `still_signed` holds every tick; the generator did not end after its first frame. Each ask takes frames until a `stream_snapshot`, one at or past the head, as many as its cursor leaves due (`head - since`, 1 with no cursor), or `TAIL_WAIT_S` = 5 s with none (`stalled`, never hit): the tail's first tick is immediate, so no ask waits a tick a right answer leaves empty. (census 2) done: `CycleEventsParams` at base takes `campaign_id`, `cycle_id`, `descend` only (`CycleAddressed`, strict): every cursor ask is refused `extra_forbidden`; each body is filed beside its frames or refusal text. (census 3) done: `gate.py --only offline-run,equals-main --against 598a66a62` before any edit: 86 legs `UNMOVED; derived UNMOVED`, `potter/served-presses` `no base`. WAITS-ON all held (count 2, `partial_panel` 1, `SERVED_PRESSES` 4, `since` in `event_stream.py` none). NOT LANDED held.

Base `2c4a9865b` (`origin/scn/r24d-bdn`); `<REL>` `598a66a62`; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100. Arc `arc/h24e` = `5a17b1b75`. `wip/h24e` holds link 1 plus a superseded `wip:` draft of link 2 (`ef8a998`), folded into `5a17b1b75`.

**Fact 1 at base (designed):**
```
no cursor: first frame {'kind': 'stream_snapshot', 'sequence': 713, 'landing': None}, not a stream_snapshot at the head 712 naming its landing
since 702: refused (ValidationError: 2 validation errors for CycleEventsParams)
… one line each for since 703 … 711, the same
```
(`since 711 with no landing` reads refused at base: for `since`, not for the landing.)
**Fact 2 at base:** `since 709 of another landing: refused (ValidationError: 2 validation errors for CycleEventsParams)`

**Echoes** (scratch worktree over `read_params.py`, `cycle_reads.py`, `event_stream.py`, the frame's `landing` on `CycleFrame`; nothing committed). A right build: both GREEN. (i) cursor ignored: fact 1 `since k: answered a stream_snapshot on a cursor of its own landing` ×10. (ii) tail at `since`: `since 702: served lines [702 … 711], the lines past it are 703..712` ×10. (iii) landing ignored: fact 2 `another landing: record frames [710, 711, 712] served before any stream_snapshot`. (iv) snapshot stamped the next line: fact 1 `no cursor: … 'sequence': 713 …`; fact 2 `the stream_snapshot is stamped 713, the head is 712`. Added: (v) landing optional and unstamped: `no cursor: … 'landing': None …`, `since 711 with no landing: answered [(712, 'run_phase')], not refused as input`; (vi) each frame the next line's kind: `since 702: frames [(703, 'priced_key') …] name a kind other than their line's record_type`. Every clause trips; fact 2's "no frame served" clause tripped by none and was folded into its stamp clause.

**Per link:**
- L1 `cc642393a` test(offline-run): scripts +70/−0 (`offline_run.py`); tests 0; test_lines 17669, test_facts 233, test_files 90 unchanged. Probe `git grep -cw RESUMED_TAIL` nothing → 4. Leg wall 4.8 s (713 ledger lines).
- L2 `5a17b1b75` test(journeys): tests +67 (`test_resumed_tail.py`), scripts +3/−3 (BASELINE); test_lines 17669 → 17736, test_facts 233 → 235, test_files 90 → 91.
- `git diff --stat 2c4a9865b HEAD -- promptpotter webapp examples` empty. LEAN: n/a. Wipes: none.

**Proof at tip:** full gate 31 checks, 1 failed = `journeys`, `4 failed, 39 passed`: these two and h24d's two (r24d's code not landed). `gate.py --against 598a66a62`: 86 legs UNMOVED, `potter/resumed-tail` and `potter/served-presses` `no base`. `--digests` unmoved base = tip (estimator e0fa60466fbdbb3b, potter 283d96c52150a752, capo 59b062d37b278ad1, gepa 2b99b32cae956b3b, levi 490f28c1c5edaa9c, capo-pobb 18fa9f081d40af63).

**Decided in-run:** asks run after `banked`, so the ledger the facts read raw is the one asked; another landing is `other-than-<landing>`; two echoes added.

## Lander's lines (verbatim)
- `docs/developer/offline-run.md`, after the `potter/served-presses/` row:
  `| `potter/resumed-tail/` | potter's one-round campaign, then reads only: its cycle's events read asked with no cursor, resumed on each of the ten offsets below the head under the landing its first frame names, once with no landing and once on another landing, each body and its frames or refusal filed beside the ledger's line count (`scripts/offline_run.py::run_resumed_tail`, its `read.json`): fails unless a resume is exactly the record frames past its cursor, each its line's kind, no snapshot, a cursor with no landing is refused as input, and a cursor of another landing is answered a snapshot at the head first (`tests/journeys/test_resumed_tail.py`) |`
- R24: judge chain r30i folds `test_resumed_tail.py`'s two rules into `served_leg.py::INVARIANTS` once r24e's link 1 has landed, as r30h's link 4 folds h24d's
- R24: a ledger shortened by a real step under a kept id is held by no leg; judge chain h24f (WAITS-ON h10b's committed step home and r24e link 1 landed) reads a cursor of the home's pre-landing stamp against the walked ledger
- CHANGELOG: none.
- BASELINE raise: test_facts +2, test_lines +67, test_files +1: admitted loss "a resumed chat that skips a frame keeps a stale activity with no later frame to correct it" (tests/CLAUDE.md § When a test exists: a state no surface reports).

## Not in this chain
The browser's reopen (r24e link 1's door); a root landed again (h24f's).

## Rows closed
None (holdout chain).

## Rows to file
None.

## Symptoms
- `scripts/offline_run.py::potter_legs` docstring enumerates potter's legs and omits served-presses and resumed-tail (a shared file's existing def; left).
- `promptpotter/infrastructure/projections/event_stream.py:35-36`: the snapshot is stamped `at_offset + 1` (the next line) while a record frame carries its own offset (r24e symptom 1, confirmed on the leg: 713 for a 713-line ledger).
- `promptpotter/application/cycle_reads.py:205`: the snapshot `read_new` yields when a ledger restarted carries `payload=None` though `CycleFrame` says a snapshot's payload is the dashboard (r24e symptom 3; not exercised by this leg).
