# wr2-standing: the run standing is the line fold's, never stored on a round close (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3 item 3, second bullet. Also read the row "A close stores the run standing because
narration folds one ledger" in `docs/specs/code-debt-cleanup.md` § 01, filed by wr-read. It names the blocker:
a fork's ledger holds only its branch.

**Old code.** Account for every item:
- `domain/records/rounds.py::RoundClosedRecord.run_standing` and `.panel_precision` (lines 51 and 53);
- `runner/round.py::close_round`'s `cycle.standing = close.run_standing`;
- `bench/node_context.py::closed_round`, where it builds the standing into the close;
- every reader of `.run_standing` and `.panel_precision` off a close. List them first with `git grep`.

**The collapse.** The run standing is derived by `domain/run_standing.py`'s line fold over the CHAIN's closes:
the fork chain's ledgers, root first, which the store already walks for a fork (`CHAIN` reads). Narration and
every reader take it from that fold. A round close records the round alone.

**Data.** This is a wipe: `RoundClosedRecord` loses two fields. Name the kind. No behaviour key should move.
If a digest moves, name the member-bound name that carries it. The standing every surface shows must be unmoved
on every leg, the fork and rebase legs above all (`potter/rebased`, `*/diverged`, `*/every-adoption`).

**Owns:**
- `domain/records/rounds.py`, `domain/run_standing.py`;
- the `close_round` and `closed_round` regions named in wr2-shared;
- the readers you list.

**Done when:**
- every item is accounted for;
- `git grep -nE "\.run_standing\b|\.panel_precision\b" -- promptpotter` shows no read off a close;
- the standings are unmoved on every leg;
- package lines are measured;
- the full gate is green.
