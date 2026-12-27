# rt-start: the engine starts in half the time

Base: `813f927c58` on `origin/land/roots`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/conventions.md`, and the `CLAUDE.md` of each layer you touch.

**Why.** Every command, every worker, every test child and all 110 legs of the offline comparison pay the engine's import before the first line of work: about 2.7 s on the operator's desk, of which `promptpotter/application/maintenance/landing.py` 2.0 and in it `promptpotter/connectors/__init__.py` 1.1 (profiled on main c1b3cc6ec, 12-27; the earlier reading is in `docs/operations/gate-readings.md`, "A child's cold import"). After the import a campaign's start does more work that is the same each time (loading the whole estimator corpus, reading every manifest).

**The end state.** `python -X importtime -c "import promptpotter.application.maintenance.landing"` and the start of `python -m promptpotter --help`, of the API and of a leg each cost at most half, by less code and not by hiding imports inside functions. An import moves only when the thing imported does not belong there.

**Links, one commit each**
1. **The census, as a table in the report:** per door (the terminal's `--help`, `new --preview`, the API's start, a worker, a leg) the import tree's twenty dearest modules by own time, what each builds at import (pydantic models, `TypeAdapter`s, compiled patterns, read files), and who needs it at that door. Then what a campaign's start reads before its first call, with the seconds.
2. **Work done at import that nothing at that door reads**: models built twice, adapters over the same union, registries that read files, a module that exists to re-export. Delete or move it to its one owner.
3. **The start of a campaign**: a file read whole for one value, a manifest folded several times, a corpus loaded where nobody asks for a prior. Read once, at the edge, or not at all.

Stay out of `infrastructure/store/io.py`, `infrastructure/store/read_model.py`, `infrastructure/ledger.py` and `domain/standing.py`: other chains are in them.

**Proof.** Decisions, requests and digests of every leg equal (`gate.py --against <base>`). Seconds per door before and after, median of five, same box. Report the net lines.
