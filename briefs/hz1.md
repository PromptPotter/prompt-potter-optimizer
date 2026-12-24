# hz1: a cell nobody could measure is a hole, never the candidate's zero

You are chain **hz1**. Root: the one that owns a cell's failure and its grade; name it from the ledger. Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `docs/architecture.md` §0 and §0.5, `docs/concepts/l4.md`. This
stub wins over all.

- **Model: Opus. BASE: `a5e7c642b`** (`origin/release/next`): `git fetch origin release/next && git checkout -B arc/hz1 a5e7c642b`.
- **Seen on 12-24, L4 round 2:** one seat died at its start on `BackendUnreachableError: Backend 'termnorm' is not ready: ConnectTimeout`. `sample_measurement.py::_failed_row` files every exception that is no `FailedSendError` as
  `ErrorCategory.UNKNOWN`, and `domain/phases.py::ERROR_CATEGORY_INFO` says UNKNOWN is **charged**: "the configuration's answer, replayed and never bought again". So the arm's cell was graded 0.0, its level read 0.4931 over 12 where 11 cells were
  measured, `panel_coverage` counted 0 holes, the round decided without a pause, and no resume will buy the cell again. `docs/concepts/l4.md` promises the opposite ("A cell that failed is not a cell that scored zero").

## Links, one commit each, `wip/hz1` after each
1. The case first, red on the base, by the repo's own rule for where it belongs (an offline leg or an existing scenario before any new test): a seat whose start finds no backend.
2. **The typed cause reaches the row.** An exception that already carries its own code (`BackendUnreachableError` and its kin, an inner run's stop) is filed under the category that names it, by one door; no second table and no match on message text.
   List every exception that can arrive there and where each now goes.
3. **Unknown is unknown.** Decide whether `UNKNOWN` may stay charged. §0 says the unobserved is never a zero, so the expected answer is: it is a hole, the round pauses and names it, a resume buys it again. State who relied on the charge (a candidate that
   really breaks its pipeline has `PIPELINE`, `CLIENT`, `PARAMETER_REFUSED`), and what stops a cell that fails the same way each time from pausing a run for ever without saying so. If you keep it charged for a case, name that case as its own category.
4. The words follow: `l4.md`, the stop's text, CHANGELOG in the user's words.
- **Beside you:** `op2` (same base) makes an inner seat's start wait out an outage (`backend.py`, `preflight.py`); `ag2` has the arm gate. Leave both to them.
- **Keys:** a move of the measuring or behaviour digests is accepted where the grade really changes; name each one and why. Potter's treatment does not move.
- **Proof:** before and after on the leg: the arm's level, its n, the holes counted, the stop, and the resume buying that one cell. Full gate `--py --web --against a5e7c642b`, moved legs attributed. No paid call, no migration code, no xdist, no WSL gate,
  never `--no-verify`.
- **Push:** `wip/hz1`, `arc/hz1`, `out/hz1-report`, under 60 lines.
