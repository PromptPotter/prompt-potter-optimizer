# hz1: a cell nobody could measure is a hole, never the candidate's zero

Base `a5e7c642b`; origin/main `Fri Dec 18 12:00:05 2026 +0100`. `arc/hz1` = 4 commits, tree identical to `wip/hz1`. Root: R14 (a fault is a filed fact), its grade side R32.

| link | commit | `promptpotter/` | test code | test_lines / test_facts |
|---|---|---|---|---|
| 1 the case | d87c082 | 0 | +45 (leg: +42 -6 in `scripts/`) | 16797 -> 16842 / 229 -> 230 |
| 2 typed cause | 055d03b | +7 -2 | 0 | same |
| 3 unknown is a hole | 3ef5e33 | +15 -4 (2 of each the landing key) | 0 | same |
| 4 words | 96544dd | +3 -2 | 0 | same |

LEAN: `package_lines` 110679 -> 110696, no deletion found that belonged to the root. Fact added: the leg's, for a zero nobody measured entering an election.

**Proof, leg `l4-seat-unreached`** (backend gone for the arm's second of four seats):

| | base | tip |
|---|---|---|
| seat | UNKNOWN, graded 0.0 | CONNECTION, no verdict |
| arm | level 0.75, n 4 (3 measured) | 1.0, n 4 (all measured, after the resume) |
| holes counted / stop | 0 / none, round 1 closed and elected | run stops `backend_unreachable`, naming it |
| resume | never buys it | replays the answered seat, buys the failed one once |

Same leg with the fault left untyped (scratch run, no fact): `panel_hole` naming it; the resume buys that one cell, the other 7 replay.

**What reaches `_failed_row`, and where it goes**
- `CellUnscoreableError` kin, an inner run's stop included: their own category, as before. `FailedSendError`: its close's category; a close naming none is now a hole.
- `BackendUnreachableError`: UNKNOWN -> CONNECTION, stops the run.
- Other `PotterError`s (`MissingExtraError`, `CycleBusyError`, admission, `FileUnreadableError`), raw httpx at a session's open, harness `RuntimeError`/`ValueError`, a DSPy metric's bug: UNKNOWN, now a hole.
- DSPy `AdapterParseError`: new `REPLY_UNPARSED`, charged. It alone relied on the charge; `PIPELINE` would end the walk on one bad reply.

**No silent endless pause:** each stop names category and error, and now says a hole that returns will not heal by resuming; `panel_gate: off` goes on.

**Gate** `--py --web --against a5e7c642b`: 32 checks green, every existing leg UNMOVED, one new leg. `--digests`, behaviour keys and corpus unchanged. The landing key moves (a category added). No wipe: archived UNKNOWN rows load and are bought again when next needed, which costs money on old runs.

**Decided in-run:** link 1's leg and invariant are the brief's, so I wrote the judge; links 2-4 do not touch it. On `wip/hz1` a leg fix is its own commit, folded into link 1 on the arc. Commit trailer is common.md's.

## Rows closed
None: no ledger row covered this.

## Rows to file
- **Three holes in a row are blamed on the arm** (R14): `walk.py::_abort_reason` counts uncharged errors, so three UNKNOWN, SERVER or UNSCOREABLE cells end the arm `Broken`, a failure `arm_states.py::read_breakage` gives to L1, and the panel gate skips an arm with no reading: the round goes on without a pause. Close: only charged errors break an arm. Read in the code, not run.
- **A session's open leaves its connector untyped** (R14): `termnorm.py::_post_terms` raises raw httpx, so a backend lost between the pipeline read and the session is UNKNOWN, not CONNECTION. Close: type it at the client's open (op2's file).

## Symptoms
- `application/inner/spawn.py::_resolve_inner_cell`: an arm's own refused mutation is UNSCOREABLE, a hole every resume meets again; suspected R32.
