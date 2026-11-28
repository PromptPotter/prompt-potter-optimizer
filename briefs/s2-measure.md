# s2-measure: Stage-2 move T0, measure before cutting tests (read-only · cloud · Opus)

`briefs/common.md` binds you for ENV FIRST, ECONOMY and the report. This is a **measurement pass: no code
lands.** Push only `out/s2-measure-report` (the report, plus probes under `probes/`). BASE:
`origin/release/next`. Spec: `briefs/stage2-inner.md` § 5 row **T0**, items (1) to (3). Item (4), a desk
gate under WSL, is the orchestrator's.

Measure:
1. For each child of the offline run, the package lines it ran that no other child of the same leg
   family and no straight run ran (by PEP 669 ran-lines, as `offline_run.py` traces them). Also each
   child's wall seconds, and which decisions it takes that no other child takes. Report the
   (leg, optimizer) children that add no line and no decision. Those are T7's candidates: the operator
   decided a leg runs only where it adds a line or a decision.
2. For each test in `tests/test_security.py` and `tests/test_identity.py`, the first production guard it
   reaches (a function in `promptpotter/`), and the tests grouped by guard. That says whether T5's "one
   table per guard" holds, and what it would delete.
3. File creates per offline-world campaign, by `store/data_root.py` kind. Report the kinds that create the
   most files per fact.

Report tables, not prose. Then the verdict for T5, T7 and T8: their measured size against § 5's
estimates, and what each would delete.
