# s2-guards: Stage-2 move T5, one table per guard (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec:
`briefs/stage2-inner.md` § 5 row **T5**. It is re-sized by s2-measure: read
`git show origin/out/s2-measure-report:report.md` § "T5 guards over 3 tests", and the full grouping at
`git show origin/out/s2-measure-report:probes/out/guards_table.md`.

The measurement: 6 guards hold more than 3 tests each (36 tests, 839 lines). Expect ≈ −550 lines, not the
design's −1,500 to −2,500. 180 of the 301 tests raise no refusal. 101 of those are in `test_identity.py`
and hold identity-key facts, not access guards; leave them. They are a different concept (debt area 14,
"`test_identity.py` holds identity-key facts").

Do this:
- Turn each of the 6 guards into one parametrized table over its doors, where a row is a door and the
  refusal it must raise.
- The 4 guards with exactly 3 tests table only where the table is shorter.
- Every door tested before stays tested: name each test you delete and the table row that carries it.

Owns: `tests/test_security.py`, `tests/test_identity.py` and any shared fixture they import from
`tests/conftest.py` (that file's fixtures only, named in the report). `s2-notices`, running beside you,
may add tests to `test_security.py` for an account deleting itself. Leave tests you did not table
byte-identical, so the two merge.

Done when:
- the 6 tables stand;
- the report gives the delta in test lines against ≈ −550;
- the full gate is green and equals-main is unmoved (no production file changes).
