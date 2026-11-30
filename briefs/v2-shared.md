# v2-shared: backbone v2 waves (binds every `v2-*` brief; read beside `briefs/common.md`, nothing else shared)

**The goal**, decided by the operator on 2026-11-30, is in the repo at your BASE under `.scratch/`, which is not
checked in. So your brief carries what you need. In short:
- Seven pieces: Host, Accounts, Money, Pipelines, Runs, Records and Control. Layers stay, and a piece is a list of
  ladder entries.
- One spine: commands come in, events are appended to one log per subject through one appender type, state is a
  pure fold, workers react, views project, and ports sit at the edge.
- Every kind of change gets one recipe and one owner.
- No indirection, no import cycles, no unnecessary code. Performance is a property, never a trade.

**BASE.** Your brief names it. Base `arc/<id>` on it.

**The done rule.**
- A link is done when the old code its brief names is at 0, by def (the done-when greps), and its falsifier holds.
- Never land a narrowed version of a link. If you cannot finish its collapse, stop the link and report the def and
  the line that block it. Earlier links still land.
- Account for every deleted def's lines. A new def, module or record that absorbs them is a relocation, and a
  relocation fails the brief unless the brief names it as the end-state shape.

**Every fork your brief needs is decided in it.** A fork it does not decide is decided along the root and named
under "decided in-run". A stop rule in your brief is a stop.

**The falsifier, at your tip:**
1. **First, the missing fact.** Your brief names it. Write it as a test BEFORE the change, in `tests/CLAUDE.md`'s
   tier. It is green before and after, unless the brief says the behaviour is meant to move.
2. **Equals-main.** `python scripts/gate.py --only equals-main --against <base home> --derived`: every leg UNMOVED,
   derived UNMOVED.
3. **Digests.** `python scripts/offline_run.py --digests` at base and tip: `estimator` equal.
   - A `treatment:*` digest may re-key only where your brief says so, named old → new with its mechanism, and
     `promptpotter/assets/behaviour_keys.json` committed.
4. **The full gate.** `python scripts/gate.py` green, once, at the tip. While iterating, run `--changed` only.
5. **No regressions.** `scripts/complexity_ledger.py` (`type_cycles`, `deferred_imports`, `ladder_edges`) does not
   rise. Report the real values before and after.

**Files.** Edit only the files your brief owns. A needed edit elsewhere is a stop, unless it is a caller line the
brief's pinned signature already forces. There, keep the signature and do not edit the caller.

**Shared by every chain, resolved at landing:** the `tests/*.py` lines your change forces,
`scripts/complexity_ledger.py::BASELINE` (set a row you move to its measured count; the reason goes in the commit
body), the generated files (regenerated, never hand-edited), and your own rows in
`docs/specs/code-debt-cleanup.md`. Never edit `docs/specs/roadmap.md`.

**The member fence** (`gate.py::_MEMBER_FENCE`). A member (`application/optimizers/**`) may import only:
- `shared` and `domain`;
- `config`'s types;
- the grading and statistics modules of rank G;
- `optimizer_contract.py`, `optimizer_knobs.py` and `optimizer_identity.py`;
- the toolkit (the top-level modules of `application/optimizers/` and `optimizers/variation/`).

**Commits.**
- One commit per link, with its follow-ups folded in.
- Message under ~1000 characters; subject ≤ 72.
- A re-key never defers a fix.
- Every number and def a message names must be true of its own tree. Print the digests on that tree; never copy
  them.

**Windows.** The orchestrator lands on Windows: no symlink, and no rename of a file another process may hold open.

**Report, beyond common.md's:**
- per link: + / − package lines, the done-when greps before → after, and the falsifier's results;
- `complexity_ledger.py`'s real values before and after;
- every `[U]` claim in your brief, marked held or refuted with its command.
