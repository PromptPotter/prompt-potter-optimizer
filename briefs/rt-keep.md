# rt-keep: four small costs of upkeep go

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/conventions.md`, `tests/CLAUDE.md`.

**The root.** Four places make a person or a program do again what is already known. Each is proven by count; build each as its own commit, and drop one that turns out to need more than it saves (say so in the report).

1. **The install lists say each package once.** In `pyproject.toml` the extra `all` is a hand copy of `api` and `excel`, and the version limit of `mcp` stands three times. An extra can name the others (`promptpotter[api,excel]`). Prove it: `uv lock` leaves the lock's packages as they are, `uv export --extra all` (as `deploy-linux/release-tree.sh` asks it) prints the same set before and after, `pip install 'promptpotter[all]'` from the built wheel resolves the same, and `shared/extras.py::require_extra` still names the right extra in its refusal. The reasons written beside a pin stay beside the one line that is left.
2. **The server loads the MCP package at the first call to `/mcp`.** Importing `promptpotter.main` takes about 4 s, of which about 1.1 s is the package behind `/mcp` (`main.py:54`, `:294`, `presentation/mcp/server.py:30`). Its start and stop hang on the server's own; keep both right, also when no client ever connects and when two connect at once for the first time. Measure ten starts before and after on one machine, in turn. If the first call becomes slower than the start became faster, or if it needs a lock or a second state, leave it and say so.
3. **The doc check re-aims a moved pointer.** Docs and `CLAUDE.md` files name code as `file::name`. When code moves, people correct the pointers by hand: about 270 in some 60 commits. Where the name stands in exactly one file of the tree, `scripts/gatehouse/doc_claims.py` can write the new path itself, in the way the gate's other rewriting checks do, and stay red where it is ambiguous. Only if the check does not grow by more than about 40 lines, and those are earned elsewhere in the same file or in `scripts/`.
4. **Leftovers.** `tests/edges/security_world.py:149` and `tests/journeys/served_leg.py:884` each hold a name nobody uses. `served_leg.py` is a judge: take out the dead name only. The run skill's page for a new machine (`.claude/skills/potter-run/`) asks for a Groq key first, where every other place says OpenRouter.

**Not yours:** another chain, `rt-made`, takes generated files out of git: `webapp/`, `scripts/build_*.py`, `scripts/gatehouse/graph.py`, `docs/specs/*.generated.json`, the package-data list in `pyproject.toml`. You share `pyproject.toml` with it: touch the extras alone.

**It must end no larger than it began** over the whole chain, in lines and in forms. No new check, script or setting. No optimizer's request, decision or key moves; nothing a user sees or types changes.

**Rules.** Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use is written nowhere, say only "one finding held back, ask me".
**Report:** at most 60 lines: per item what was, what is, the proof; what you left and why.
