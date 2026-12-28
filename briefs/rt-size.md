# rt-size: the size check keeps four counts (operator, 28 December: yes)

Base: `ad72984a52` on `origin/base/roots20`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5.

`scripts/complexity_ledger.py` (1,180 lines, 24 beside it) holds 27 rows. Since v0.9.0 its package-line ceiling rose 146 times and fell 46: it is moved at every landing and holds nothing back.

**It becomes four counts:** hand-written lines, functions, types, wrong-way imports. The first three each for the package, the scripts and the tests; the browser's lines beside them. Wrong-way imports are the two orders `scripts/gatehouse/layering.py` already walks (the import ladder, the pieces), read from there and never counted a second time. Everything else goes with its helpers, its kept facts and its cache: the served-field, record, command and member probes, the lax models, the copy updates, the enumerations.
Read each row you delete once before it goes: if it is at zero and guards a loss that is silent and cannot be undone (money, run data, a resume that decides otherwise, a leak between accounts), name it in the report. Do not build a replacement.

**How it holds:** keep the one rule that is useful, a landing says in its commit body why a count rose. `--rebaseline` stays, because the lander uses it. The run is a second or two on a cold tree, so it needs no store of its own.
Re-point or delete every mention: root `CLAUDE.md` § Working, `tests/CLAUDE.md`, `refactor-arcs.md`, `application/CLAUDE.md`, the CI file, `scripts/processes.py`, the comments in `layering.py`, R24's probe line in the debt ledger. The gate is yours to change here, for this check only.

**Size:** the script ends under 250 lines. One link.
