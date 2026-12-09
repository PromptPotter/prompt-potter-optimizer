# t1-test-tiers: the suite is filed by tier and production path, and a rule pays for no world

**BASE:** `90b96d35e` (release/next with s1-store-walk landed). `common.md` binds you; where it differs, this brief
wins.
**SPEC:** this brief and `tests/CLAUDE.md` (the charter, which this chain rewrites where it files by area); its
facts come from a recon critique at `469c355ab` (re-read each at BASE).

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch. No new dependency:
the suite stays one process (a parallel runner is the operator's later decision, on a number this chain
produces).

## Why

The charter already names three tiers (rules, edges, journeys), but the files are filed by area: five files hold
836 of 908 tests in 25,730 lines (`test_spend.py` 6,580, `test_security.py` 6,448, `test_identity.py` 5,010,
`test_scoring.py` 4,642, `test_archive.py` 3,050), each importing about 400 names; `test_identity.py`'s section 1
runs from line 428 to 4,981. Because tiers share files, no cheap tier can be selected, and every one of 908 tests
pays `own_home` and `refused_network` though only 117 take `world`. `factories.py` has 61 builders, 9 with one
call site; twelve helper names recur across files. The charter's own Shape rule causes it ("a new subject is a
function under the `# N.` section of the file that already owns its production path"). `test_world_edges.py` runs
eight `world.campaign(` calls for nine facts at 3.4–6.5 s each, asserting a stop's wording on a whole run.

## The shape

- `tests/rules/` (pure functions, tables, no fixture at all: no home, no network fixture, no event loop),
  `tests/edges/` (through a production door on the `world` fixture). Journeys stay offline-run legs here; a later
  chain moves their judging into pytest on the leg store.
- A file is named for one production path and stays under ~800 lines; its `# N.` sections become files where
  they are subjects of their own.
- Autouse fixtures move to where they are needed: an edge asks for its home and network; a rule asks for nothing.
- `factories.py` splits beside the tier that uses each builder; a single-call builder moves into its test file;
  one helper per idea across files.
- A stop's wording is a rule over the stop record (a table), and one world run per stop kind, not per fact.
- `tests/CLAUDE.md` § Shape and § Three tiers rewritten to file by tier and path.
- Report the serial suite's wall at BASE and at the tip on the cloud box, and `pytest tests/rules` alone.

## Order
Move first the files no running chain edits: `test_spend.py`, `test_archive.py`, `test_world_edges.py`,
`test_ruler.py`, `test_connectors.py`, `test_stream_stamp.py`, and every other file outside the list below. Then
stop and report; `test_security.py`, `test_identity.py` and `test_scoring.py` move in a second pass once their
chains (s0b-wake, s-scorer-presets) land, named in the report as left.

## Owns
`tests/` except `tests/test_security.py`, `tests/test_identity.py`, `tests/test_scoring.py` and `tests/test_gate.py`;
`pyproject.toml`'s pytest block (`testpaths` and markers only), `tests/CLAUDE.md`, docs naming test paths, the § 14
rows this closes.
**Never touch** `promptpotter/`, `scripts/`, `webapp/`, `uv.lock`.

## Proof
- Every fact that ran at BASE runs at the tip (count before and after, by name map), none weakened: a moved fact's
  assertions are byte-equal or its rewrite is named.
- `gate.py --changed` per link; the full gate once at the tip.
- equals-main per `common.md` (no production line moves: every leg UNMOVED).

**Push:** `arc/t1-test-tiers`. **Report** (`out/t1-test-tiers-report`, at most 400 words): links as +/−; files
and lines per tier; suite wall before and after, and the rules tier alone; files left for the second pass; Rows
closed; Rows to file; Symptoms.
