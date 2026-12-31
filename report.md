# nx-sweep: stopped at the census, nothing taken

Base `f8988914` (`base/roots84`); `origin/main` of Mon Dec 28 15:51:58 2026 +0100. No code commit, so no `arc/nx-sweep`
or `wip/nx-sweep` was pushed. The census is `census.md` on this branch.

**Why it stops.** The root cannot end clearly smaller under its own rules. `0420dd9f` already took the old round's edit
format with its schema, checks and web view. What no shipped setting reaches is about 135 lines, all potter's, and
every item moves potter's digest or a request.

**The rule that decides it.** Potter's behaviour key also hashes the code its straight run never ran, plus constants
and class fields. So code nobody reaches is the code that moves the key when deleted.
Tried on the smallest item, `Names.optional` (2 lines, no reader), then reverted:
- requests and traces of the five straight runs and the nested L4 run: identical;
- key: `potter 513edb8a3ae3db4a -> 1c1316de6c43562f`.

`offline_run.py --digests` prints the committed key file. Until the offline run has rewritten that file it answers
"identical" to any edit, so it proves something only after a full offline run.

## Listed, with the test that decides

| Item | Lines | Moves | Decided by |
|---|---|---|---|
| `Names.optional` (`library.py`), its clause in `dispatch-hub.md` | 2 | key | no run: nothing reads it |
| labelled half of `failing_samples` (`panels.py`), `MISS_PANEL_CHARS` | ~50 | key; the request of a campaign that puts the panel in the critique's, L2's or L3's set | that set against the shipped one |
| `answer_distribution`, `_tally`, `closed_set` | ~32 | key, L2's request | the panel in l1_critique's set against without |
| `notes_chars` with its ask and field | ~30 | key, perhaps the critique's request | 0 against 8000 |
| `transcript_rounds` | ~20 | key | 0 against 2 on l1_critique |
| `escalation_ladder: l1_l2` | 2 | key | keep while the ablation is wanted |

Each test: whole runs on the same tasks and seeds, points gained per cent and per minute. Line counts marked ~ are read
off the source, not measured by a deletion.

**Decision owed.** May potter's key move once for code whose removal moves no request and no decision? That voids the
origins banked under the present key. With a yes, the first row goes with no run, and the second if no campaign needs
that panel outside l1_generate: about 52 lines. The other rows need their runs first.

## Checks
- `gate.py --only doc-claims` on the base: green. The full gate was not run, as there is no tip to prove.
- `complexity_ledger.py`, base and tip alike: package_lines 104023, package_functions 6524, package_types 1761,
  tests_lines 9771, browser_lines 30219, ladder_edges 4.
- Four offline runs, three of them of the untouched base. The `potter/capped` leg is not repeatable: `holes_by_arm` of
  C2.1 reads 14 or 12 on the base itself. No key hashes it.

## Seen, not touched
- `l1.py::parse_population`: a comment names a "placeholder check below" that is not there.
- `served_dashboard.py::ServedDashboard.fork_remainder` and `pipeline_schema.py::NodeKind.ENRICHER` have no reader in
  this repository; neither belongs to the old round.

**What a user notices:** nothing.
